import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from unittest.mock import MagicMock, Mock, patch
import base64
import json
from urllib.request import Request

from scripts.footystats_shared_budget import (
    BudgetError,
    BudgetedFootyStatsClient,
    GitHubContentsLedgerStore,
    _NoRedirectHandler,
    HARD_LIMIT,
    OPERATING_TARGET,
    PROTECTED_RESERVE,
    PARENT_LEASE_HOURS,
    MemoryLedgerStore,
    activate_ledger,
    active_reserved_attempts,
    available_attempts,
    new_ledger,
    parse_utc,
    reserve_attempt_block,
    reserve_parent,
    rolling_usage,
    seal_ledger,
    settle_attempt_block,
    settle_parent_reservation,
    validate_ledger,
)

NOW = datetime.now(timezone.utc).replace(microsecond=0)


def active_store(account_limit=1500, baseline_attempts=0):
    ledger = new_ledger(
        provider_account_limit=account_limit,
        provider_account_limit_verified=True,
        provider_usage_baseline_attempts=baseline_attempts,
        provider_usage_baseline_verified=True,
        provider_usage_baseline_at=NOW,
        provider_usage_baseline_source="offline test provider-account usage snapshot",
        now=NOW,
    )
    activate_ledger(
        ledger,
        evidence={
            "provider_account_limit_verified": True,
            "provider_usage_baseline_verified": True,
            "all_provider_callers_routed": True,
            "all_provider_jobs_share_queue": True,
            "atomic_cas_test_passed": True,
            "crash_recovery_test_passed": True,
            "rolling_boundary_test_passed": True,
            "independent_bypass_audit_passed": True,
            "integration_tests_passed": True,
        },
        now=NOW,
    )
    return MemoryLedgerStore(ledger)


def make_events(reservation_id, block_id, n, at=NOW):
    return [{
        "attempt_id": f"attempt-{n}-{i}",
        "provider": "FootyStats",
        "reservation_id": reservation_id,
        "block_id": block_id,
        "workflow_run_id": "child-run",
        "workflow": "test",
        "endpoint": "/match",
        "occurred_at_utc": at.isoformat().replace("+00:00", "Z"),
        "http_status": 200,
        "outcome": "HTTP_RESPONSE",
    } for i in range(n)]


def assumed_active_store(account_limit=1800, baseline_attempts=0):
    ledger = new_ledger(
        provider_account_limit=account_limit,
        provider_account_limit_verified=True,
        provider_usage_baseline_attempts=baseline_attempts,
        provider_usage_baseline_verified=False,
        provider_usage_baseline_at=NOW,
        provider_usage_baseline_source="Nolan-authorised zero non-Oracle usage assumption; bounded probe receipt 49557448425.",
        provider_usage_baseline_assumption_approved=True,
        provider_usage_baseline_assumption_note="User explicitly directed on 2026-12-15 to make an operational assumption and run a bounded test; not provider-verified.",
        now=NOW,
    )
    activate_ledger(
        ledger,
        evidence={
            "provider_account_limit_verified": True,
            "provider_usage_baseline_verified": False,
            "provider_usage_baseline_assumption_approved": True,
            "all_provider_callers_routed": True,
            "all_provider_jobs_share_queue": True,
            "atomic_cas_test_passed": True,
            "crash_recovery_test_passed": True,
            "rolling_boundary_test_passed": True,
            "independent_bypass_audit_passed": True,
            "integration_tests_passed": True,
        },
        now=NOW,
    )
    return MemoryLedgerStore(ledger)


class FootyStatsSharedBudgetTests(unittest.TestCase):
    def test_policy_is_exactly_1500_1350_150(self):
        self.assertEqual(HARD_LIMIT, 1500)
        self.assertEqual(OPERATING_TARGET, 1350)
        self.assertEqual(PROTECTED_RESERVE, 150)

    def test_new_ledger_is_fail_closed_without_account_limit_verification(self):
        ledger = new_ledger(now=NOW)
        self.assertEqual(ledger["status"], "NOT_CERTIFIED")
        with self.assertRaises(BudgetError):
            available_attempts(ledger, NOW)

    def test_activation_requires_every_gate(self):
        ledger = new_ledger(provider_account_limit=1500, provider_account_limit_verified=True, now=NOW)
        with self.assertRaises(BudgetError):
            activate_ledger(ledger, evidence={"provider_account_limit_verified": True}, now=NOW)
        self.assertEqual(ledger["status"], "NOT_CERTIFIED")

    def test_user_authorised_assumption_mode_is_explicit_and_keeps_baseline_unverified(self):
        store = assumed_active_store(baseline_attempts=0)
        ledger, _ = store.read()
        self.assertEqual(ledger["status"], "ACTIVE")
        self.assertIs(ledger["provider_usage_baseline"]["verified"], False)
        self.assertIs(ledger["provider_usage_baseline"]["assumption_approved"], True)
        self.assertIs(ledger["activation_evidence"]["provider_usage_baseline_assumption_approved"], True)
        self.assertEqual(available_attempts(ledger, NOW), 1350)

    def test_assumption_mode_counts_the_one_request_probe_in_rolling_usage(self):
        store = assumed_active_store(baseline_attempts=0)
        ledger, version = store.read()
        ledger["events"] = make_events(
            "BOOTSTRAP_QUOTA_PROBE_49557448425",
            "BOOTSTRAP_SINGLE_ATTEMPT_49557448425",
            1,
            at=NOW,
        )
        seal_ledger(ledger)
        store.write(ledger, version)
        ledger, _ = store.read()
        self.assertEqual(rolling_usage(ledger, NOW), 1)
        self.assertEqual(available_attempts(ledger, NOW), 1349)

    def test_assumed_baseline_requires_matching_activation_approval(self):
        store = assumed_active_store()
        ledger, version = store.read()
        ledger["activation_evidence"]["provider_usage_baseline_assumption_approved"] = False
        seal_ledger(ledger)
        store.write(ledger, version)
        ledger, _ = store.read()
        with self.assertRaisesRegex(BudgetError, "no matching activation approval"):
            available_attempts(ledger, NOW)

    def test_available_capacity_preserves_the_150_attempt_reserve(self):
        store = active_store()
        ledger, version = store.read()
        ledger["events"] = make_events("old-parent", "old-block", 1350)
        seal_ledger(ledger)
        store.write(ledger, version)
        self.assertEqual(rolling_usage(ledger, NOW), 1350)
        self.assertEqual(available_attempts(ledger, NOW), 0)

    def test_provider_usage_baseline_is_subtracted_from_dynamic_capacity(self):
        store = active_store(baseline_attempts=425)
        ledger, _ = store.read()
        self.assertEqual(available_attempts(ledger, NOW), 925)

    def test_verified_provider_usage_baseline_expires_after_one_rolling_hour(self):
        store = active_store(baseline_attempts=425)
        ledger, _ = store.read()
        self.assertEqual(available_attempts(ledger, NOW + timedelta(minutes=59)), 925)
        self.assertEqual(available_attempts(ledger, NOW + timedelta(minutes=60)), 1350)

    def test_activation_rejects_stale_provider_usage_baseline(self):
        ledger = new_ledger(
            provider_account_limit=1500,
            provider_account_limit_verified=True,
            provider_usage_baseline_attempts=0,
            provider_usage_baseline_verified=True,
            provider_usage_baseline_at=NOW - timedelta(hours=2),
            provider_usage_baseline_source="stale account snapshot",
            now=NOW,
        )
        evidence = {
            "provider_account_limit_verified": True,
            "provider_usage_baseline_verified": True,
            "all_provider_callers_routed": True,
            "all_provider_jobs_share_queue": True,
            "atomic_cas_test_passed": True,
            "crash_recovery_test_passed": True,
            "rolling_boundary_test_passed": True,
            "independent_bypass_audit_passed": True,
            "integration_tests_passed": True,
        }
        with self.assertRaises(BudgetError):
            activate_ledger(ledger, evidence=evidence, now=NOW)

    def test_lower_account_limit_reduces_safe_ceiling(self):
        store = active_store(account_limit=1000)
        ledger, _ = store.read()
        self.assertEqual(available_attempts(ledger, NOW), 850)

    def test_provider_account_limit_above_oracle_hard_cap_is_preserved_without_raising_oracle_ceiling(self):
        store = active_store(account_limit=1800)
        ledger, _ = store.read()
        self.assertEqual(
            ledger["provider_account_limit_attempts_per_rolling_60_minutes"],
            1800,
        )
        self.assertEqual(available_attempts(ledger, NOW), 1350)

    def test_provider_usage_baseline_above_oracle_hard_cap_blocks_new_capacity(self):
        store = active_store(account_limit=1800, baseline_attempts=1650)
        ledger, _ = store.read()
        self.assertEqual(
            ledger["provider_usage_baseline"]["attempts_in_rolling_60_minutes"],
            1650,
        )
        self.assertEqual(available_attempts(ledger, NOW), 0)

    def test_verified_provider_usage_baseline_cannot_exceed_verified_account_limit(self):
        store = active_store(account_limit=1800, baseline_attempts=1801)
        ledger, _ = store.read()
        with self.assertRaisesRegex(BudgetError, "exceeds the verified provider account limit"):
            validate_ledger(ledger)

    def test_parent_reservation_is_dynamic_not_a_fixed_500_or_1350(self):
        store = active_store()
        ledger, version = store.read()
        ledger["events"] = make_events("prior", "prior-block", 225)
        seal_ledger(ledger)
        store.write(ledger, version)
        result = reserve_parent(
            store,
            owner_run_id="one-click-run",
            owner_workflow="Oracle Master OMI — One-Click Public Pipeline",
            now=NOW,
        )
        self.assertEqual(result["max_attempts"], 1125)
        self.assertEqual(result["safe_available_before_reservation"], 1125)
        updated, _ = store.read()
        self.assertEqual(available_attempts(updated, NOW), 0)
        reservation = updated["reservations"][result["reservation_id"]]
        elapsed = parse_utc(reservation["lease_expires_at_utc"]) - parse_utc(reservation["created_at_utc"])
        self.assertEqual(int(elapsed.total_seconds() // 3600), PARENT_LEASE_HOURS)

    def test_requested_parent_reservation_cannot_overbook(self):
        store = active_store()
        with self.assertRaises(BudgetError):
            reserve_parent(
                store,
                owner_run_id="run",
                owner_workflow="test",
                requested_attempts=1351,
                now=NOW,
            )

    def test_atomic_concurrent_reservations_cannot_overbook(self):
        store = active_store()
        results = []
        failures = []

        def reserve(run_id):
            try:
                results.append(reserve_parent(
                    store,
                    owner_run_id=run_id,
                    owner_workflow="test",
                    requested_attempts=900,
                    reservation_id=f"reservation-{run_id}",
                    now=NOW,
                ))
            except BudgetError as exc:
                failures.append(str(exc))

        threads = [threading.Thread(target=reserve, args=(str(i),)) for i in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        ledger, _ = store.read()
        self.assertEqual(len(results), 1)
        self.assertEqual(len(failures), 1)
        self.assertLessEqual(active_reserved_attempts(ledger, NOW), OPERATING_TARGET)

    def test_block_reservation_is_durable_before_attempts_and_settlement_releases_unused(self):
        store = active_store()
        parent = reserve_parent(
            store,
            owner_run_id="coordinator",
            owner_workflow="one-click",
            requested_attempts=80,
            now=NOW,
        )
        reserve_attempt_block(
            store,
            reservation_id=parent["reservation_id"],
            coordinator_run_id="coordinator",
            child_run_id="child-1",
            child_workflow="producer",
            block_id="block-1",
            block_size=25,
            now=NOW,
        )
        ledger, _ = store.read()
        self.assertEqual(active_reserved_attempts(ledger, NOW), 80)
        events = make_events(parent["reservation_id"], "block-1", 17)
        settled = settle_attempt_block(
            store,
            reservation_id=parent["reservation_id"],
            block_id="block-1",
            events=events,
            now=NOW + timedelta(seconds=2),
        )
        ledger, _ = store.read()
        self.assertEqual(settled["attempts"], 17)
        self.assertEqual(settled["released_unused"], 8)
        self.assertEqual(rolling_usage(ledger, NOW + timedelta(seconds=2)), 17)
        self.assertEqual(active_reserved_attempts(ledger, NOW + timedelta(seconds=2)), 63)

    def test_parent_cannot_settle_with_an_active_child_block(self):
        store = active_store()
        parent = reserve_parent(store, owner_run_id="run", owner_workflow="coord", requested_attempts=40, now=NOW)
        reserve_attempt_block(
            store, reservation_id=parent["reservation_id"], coordinator_run_id="run",
            child_run_id="child", child_workflow="producer", block_id="open-block", block_size=25, now=NOW,
        )
        with self.assertRaises(BudgetError):
            settle_parent_reservation(store, reservation_id=parent["reservation_id"], coordinator_run_id="run", now=NOW)

    def test_successful_parent_settlement_releases_only_unused_capacity(self):
        store = active_store()
        parent = reserve_parent(store, owner_run_id="run", owner_workflow="coord", requested_attempts=40, now=NOW)
        reserve_attempt_block(
            store, reservation_id=parent["reservation_id"], coordinator_run_id="run",
            child_run_id="child", child_workflow="producer", block_id="b1", block_size=25, now=NOW,
        )
        settle_attempt_block(
            store, reservation_id=parent["reservation_id"], block_id="b1",
            events=make_events(parent["reservation_id"], "b1", 4), now=NOW + timedelta(seconds=1),
        )
        result = settle_parent_reservation(
            store, reservation_id=parent["reservation_id"], coordinator_run_id="run", now=NOW + timedelta(seconds=2)
        )
        ledger, _ = store.read()
        self.assertEqual(result["settled_attempts"], 4)
        self.assertEqual(result["released_unused_attempts"], 36)
        self.assertEqual(rolling_usage(ledger, NOW + timedelta(seconds=2)), 4)
        self.assertEqual(active_reserved_attempts(ledger, NOW + timedelta(seconds=2)), 0)

    def test_crashed_attempt_block_remains_fully_reserved_until_14_hour_lease_expires(self):
        store = active_store()
        parent = reserve_parent(store, owner_run_id="run", owner_workflow="coord", requested_attempts=100, now=NOW)
        reserve_attempt_block(
            store, reservation_id=parent["reservation_id"], coordinator_run_id="run",
            child_run_id="child", child_workflow="producer", block_id="crashed", block_size=25, now=NOW,
        )
        ledger, _ = store.read()
        self.assertEqual(active_reserved_attempts(ledger, NOW + timedelta(hours=6)), 100)
        self.assertEqual(active_reserved_attempts(ledger, NOW + timedelta(hours=13, minutes=59)), 100)
        self.assertEqual(active_reserved_attempts(ledger, NOW + timedelta(hours=14, seconds=1)), 0)

    def test_existing_child_block_cannot_make_http_calls_after_parent_lease_expires(self):
        from types import SimpleNamespace
        from scripts.footystats_shared_budget import iso_utc

        store = active_store()
        parent = reserve_parent(
            store, owner_run_id="coordinator", owner_workflow="coord",
            requested_attempts=40, now=NOW,
        )
        transport = Mock(return_value=SimpleNamespace(status=200))
        client = BudgetedFootyStatsClient(
            parent["reservation_id"], "coordinator", store=store, transport=transport,
            workflow_run_id="child-run", workflow_name="expiry-test",
        )
        request = Request("https://api.football-data-api.com/match?key=redacted")
        client.urlopen(request)

        ledger, version = store.read()
        ledger["reservations"][parent["reservation_id"]]["lease_expires_at_utc"] = iso_utc(
            datetime.now(timezone.utc) - timedelta(seconds=1)
        )
        seal_ledger(ledger)
        store.write(ledger, version)

        with self.assertRaisesRegex(BudgetError, "lease expired"):
            client.urlopen(request)
        self.assertEqual(client.attempt_count, 1)
        self.assertEqual(transport.call_count, 1)


    def test_parent_reservation_cannot_be_settled_after_its_lease_expires(self):
        store = active_store()
        parent = reserve_parent(
            store, owner_run_id="run", owner_workflow="coord",
            requested_attempts=40, now=NOW,
        )
        with self.assertRaises(BudgetError):
            settle_parent_reservation(
                store,
                reservation_id=parent["reservation_id"],
                coordinator_run_id="run",
                now=NOW + timedelta(hours=PARENT_LEASE_HOURS, seconds=1),
            )

    def test_integrity_hash_corruption_fails_closed(self):
        ledger = new_ledger(provider_account_limit=1500, provider_account_limit_verified=True, now=NOW)
        ledger["policy"]["hard_limit_attempts_per_rolling_60_minutes"] = 1700
        with self.assertRaises(BudgetError):
            validate_ledger(ledger)

    def test_http_429_and_transport_timeout_are_each_attempts(self):
        store = active_store()
        parent = reserve_parent(store, owner_run_id="coordinator", owner_workflow="coord", requested_attempts=40, now=NOW)
        fake = Mock()
        fake.side_effect = [
            HTTPError("https://api.football-data-api.com/match", 429, "too many", {}, None),
            URLError("timed out"),
        ]
        client = BudgetedFootyStatsClient(
            parent["reservation_id"], "coordinator", store=store, transport=fake,
            workflow_run_id="child", workflow_name="test",
        )
        request = Request("https://api.football-data-api.com/match?key=secret&match_id=1")
        with self.assertRaises(HTTPError):
            client.urlopen(request)
        with self.assertRaises(URLError):
            client.urlopen(request)
        client.close()
        ledger, _ = store.read()
        self.assertEqual(rolling_usage(ledger, datetime.now(timezone.utc) + timedelta(seconds=5)), 2)
        self.assertTrue(all("key=" not in event["endpoint"] for event in ledger["events"]))
        self.assertEqual({event["outcome"] for event in ledger["events"]}, {"HTTP_ERROR", "TRANSPORT_ERROR"})

    def test_parallel_child_workers_share_one_serialized_budget_client_safely(self):
        from types import SimpleNamespace
        store = active_store()
        parent = reserve_parent(
            store, owner_run_id="coordinator", owner_workflow="coord",
            requested_attempts=80, now=NOW,
        )
        client = BudgetedFootyStatsClient(
            parent["reservation_id"], "coordinator", store=store,
            block_size=25, transport=lambda request, timeout: SimpleNamespace(status=200),
            workflow_run_id="parallel-child", workflow_name="parallel-test",
        )
        request = Request("https://api.football-data-api.com/match?key=redacted&match_id=99")
        with ThreadPoolExecutor(max_workers=12) as pool:
            list(pool.map(lambda _: client.urlopen(request, timeout=10), range(50)))
        client.close()
        ledger, _ = store.read()
        self.assertEqual(client.attempt_count, 50)
        self.assertEqual(rolling_usage(ledger, NOW + timedelta(seconds=10)), 50)
        self.assertEqual(active_reserved_attempts(ledger, NOW + timedelta(seconds=10)), 30)
        parent_record = ledger["reservations"][parent["reservation_id"]]
        self.assertTrue(all(block["status"] == "SETTLED" for block in parent_record["blocks"].values()))
        self.assertEqual(sum(block["settled_attempts"] for block in parent_record["blocks"].values()), 50)

    def test_missing_parent_reservation_or_coordinator_identity_prevents_any_provider_transport_call(self):
        transport = Mock()
        with self.assertRaises(BudgetError):
            BudgetedFootyStatsClient("", "coordinator", store=active_store(), transport=transport)
        with self.assertRaises(BudgetError):
            BudgetedFootyStatsClient("reservation", "", store=active_store(), transport=transport)
        transport.assert_not_called()

    def test_github_contents_store_api_uses_imported_urlopen_transport(self):
        response = MagicMock()
        response.__enter__.return_value = response
        response.status = 200
        response.read.return_value = b'{"ok":true}'
        store = GitHubContentsLedgerStore("owner/repo", "test-token")
        with patch("scripts.footystats_shared_budget.urlopen", return_value=response) as transport:
            payload = store._api("GET", "https://api.github.com/repos/owner/repo/contents/ledger.json")
        self.assertEqual(payload, {"ok": True})
        transport.assert_called_once()
        request = transport.call_args.args[0]
        self.assertEqual(request.get_header("Authorization"), "Bearer test-token")
        self.assertEqual(request.get_header("Accept"), "application/vnd.github+json")

    def test_github_ledger_writer_stores_parseable_json_with_real_newline(self):
        ledger = new_ledger(now=NOW)
        store = GitHubContentsLedgerStore("owner/repo", "token")
        store._api = Mock(return_value={"commit": {"sha": "commit-sha"}, "content": {"sha": "blob-sha"}})
        self.assertEqual(store.write(ledger, "old-blob-sha"), "blob-sha")
        method, url, payload = store._api.call_args.args
        self.assertEqual(method, "PUT")
        written = base64.b64decode(payload["content"])
        self.assertTrue(written.endswith(b"\n"))
        self.assertEqual(json.loads(written.decode("utf-8")), ledger)

    def test_github_ledger_reader_accepts_the_serialized_writer_payload(self):
        ledger = new_ledger(now=NOW)
        serialized = (json.dumps(ledger, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
        store = GitHubContentsLedgerStore("owner/repo", "token")
        store._api = Mock(return_value={
            "type": "file",
            "sha": "blob-sha",
            "content": base64.b64encode(serialized).decode("ascii"),
        })
        recovered, version = store.read()
        self.assertEqual(recovered, ledger)
        self.assertEqual(version, "blob-sha")

    def test_provider_client_rejects_non_https_and_non_provider_hosts_before_transport(self):
        store = active_store()
        transport = Mock()
        client = BudgetedFootyStatsClient("reservation", "coordinator", store=store, transport=transport)
        for url in (
            "http://api.football-data-api.com/match?key=secret",
            "https://api.football-data-api.com:8443/match?key=secret",
            "https://attacker.example/match?key=secret",
            "https://user:pass@api.football-data-api.com/match?key=secret",
        ):
            with self.subTest(url=url):
                with self.assertRaises(BudgetError):
                    client.urlopen(Request(url))
        transport.assert_not_called()

    def test_redirect_handler_refuses_unaccounted_redirect_followups(self):
        handler = _NoRedirectHandler()
        request = Request("https://api.football-data-api.com/match?key=secret")
        result = handler.redirect_request(
            request, None, 302, "Found", {"Location": "https://www.football-data-api.com/match"}, 
            "https://www.football-data-api.com/match",
        )
        self.assertIsNone(result)



if __name__ == "__main__":
    unittest.main()
