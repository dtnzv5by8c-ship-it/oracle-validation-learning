import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import http.client

from scripts.footystats_shared_budget import (
    API_HOST, LocalReservation, _prune, install_http_attempt_hook
)


class SharedFootyStatsBudgetTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "reservation.json"
        self.state = {
            "schema_version": "FOOTYSTATS_SHARED_ROLLING_BUDGET_V1",
            "status": "RESERVED",
            "reservation_id": "test-1",
            "reserved_at_utc": "2026-12-09T16:00:00Z",
            "expires_at_utc": "2099-12-09T16:00:00Z",
            "reserved_attempts": 2,
            "attempts_used": 0,
            "workflow": "unit-test",
            "run_id": "1",
        }
        self.path.write_text(json.dumps(self.state), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_local_reservation_counts_attempt_before_send(self):
        LocalReservation(self.path).before_attempt()
        updated = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(updated["attempts_used"], 1)
        self.assertIsNotNone(updated["last_attempt_utc"])

    def test_local_reservation_blocks_attempt_over_cap(self):
        self.state["attempts_used"] = 2
        self.path.write_text(json.dumps(self.state), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "RESERVATION_EXHAUSTED"):
            LocalReservation(self.path).before_attempt()

    def test_local_reservation_blocks_expired_lease(self):
        self.state["expires_at_utc"] = "2000-01-01T00:00:00Z"
        self.path.write_text(json.dumps(self.state), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "RESERVATION_EXPIRED"):
            LocalReservation(self.path).before_attempt()

    def test_malformed_ledger_event_fails_closed(self):
        config = {
            "ledger_events": [{"attempts": 12, "accounted_at_utc": "not-a-date"}],
            "active_reservations": [],
        }
        with self.assertRaisesRegex(RuntimeError, "LEDGER_EVENT"):
            _prune(config, __import__("datetime").datetime.now(__import__("datetime").timezone.utc))

    def test_http_hook_counts_retries_and_ignores_non_provider_hosts(self):
        old_required = os.environ.get("ORACLE_FOOTYSTATS_BUDGET_REQUIRED")
        old_path = os.environ.get("ORACLE_FOOTYSTATS_BUDGET_STATE_FILE")
        os.environ["ORACLE_FOOTYSTATS_BUDGET_REQUIRED"] = "true"
        os.environ["ORACLE_FOOTYSTATS_BUDGET_STATE_FILE"] = str(self.path)
        try:
            class DummyConnection:
                def __init__(self, host):
                    self.host = host

            with patch.object(http.client.HTTPConnection, "request", lambda self, *a, **k: "sent"):
                install_http_attempt_hook()
                http.client.HTTPConnection.request(DummyConnection(API_HOST), "GET", "/match")
                http.client.HTTPConnection.request(DummyConnection(API_HOST), "GET", "/match-retry")
                http.client.HTTPConnection.request(DummyConnection("api.github.com"), "GET", "/repos")
            updated = json.loads(self.path.read_text(encoding="utf-8"))
            self.assertEqual(updated["attempts_used"], 2)
        finally:
            if old_required is None:
                os.environ.pop("ORACLE_FOOTYSTATS_BUDGET_REQUIRED", None)
            else:
                os.environ["ORACLE_FOOTYSTATS_BUDGET_REQUIRED"] = old_required
            if old_path is None:
                os.environ.pop("ORACLE_FOOTYSTATS_BUDGET_STATE_FILE", None)
            else:
                os.environ["ORACLE_FOOTYSTATS_BUDGET_STATE_FILE"] = old_path


class ProviderWorkflowBudgetGuardsTests(unittest.TestCase):
    def test_all_direct_provider_workflows_share_gate_and_concurrency(self):
        root = Path(__file__).resolve().parents[1]
        workflows = (
            "oracle-public-fixture-reconciliation.yml",
            "oracle-public-fixture-actuals-integrity.yml",
            "oracle-public-schedule-difference-diagnostic.yml",
            "footystats-selected50-catalogue-resolver.yml",
            "oracle-public-selected50-current-gap-probe.yml",
            "oracle-50league-upcoming-mi-build.yml",
            "oracle-public-footystats-market-intelligence.yml",
            "oracle-public-current-footystats-fixture-intelligence.yml",
            "oracle-footystats-form-rebuild.yml",
        )
        for name in workflows:
            text = (root / ".github" / "workflows" / name).read_text(encoding="utf-8")
            self.assertIn("group: oracle-footystats-shared-rolling-budget", text, name)
            self.assertIn("github.ref == 'refs/heads/main'", text, name)
            self.assertIn("vars.FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'", text, name)
            self.assertIn("footystats_shared_budget.py reserve", text, name)
            self.assertIn("footystats_shared_budget.py finalize", text, name)
            self.assertIn("ORACLE_FOOTYSTATS_BUDGET_REQUIRED: \"true\"", text, name)
            self.assertIn("contents: write", text, name)
            timeout = __import__("re").search(r"timeout-minutes:\s*(\d+)", text)
            self.assertIsNotNone(timeout, name)
            self.assertLessEqual(int(timeout.group(1)), 55, name)


if __name__ == "__main__":
    unittest.main()
