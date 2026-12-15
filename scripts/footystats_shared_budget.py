"""Durable, race-safe FootyStats rolling-hour quota ledger and HTTP client.

The GitHub Contents API stores the shared state. Its blob SHA is used as a
compare-and-swap version. Provider calls require a parent run reservation,
a coordinator-run identity and a durably committed attempt block.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
import threading
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen

HARD_LIMIT = 1500
OPERATING_TARGET = 1350
PROTECTED_RESERVE = 150
ATTEMPT_BLOCK_SIZE = 25
PARENT_LEASE_HOURS = 14
MAX_CAS_RETRIES = 12

class _NoRedirectHandler(HTTPRedirectHandler):
    """Do not let urllib issue hidden follow-up HTTP requests."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _no_redirect_urlopen(request, timeout=60):
    """One transport invocation must map to exactly one accounted HTTP attempt."""
    return build_opener(_NoRedirectHandler()).open(request, timeout=timeout)


LEDGER_BRANCH_DEFAULT = "budget/footystats-global-ledger"
LEDGER_PATH_DEFAULT = "config/footystats_shared_rolling_budget.json"


class BudgetError(RuntimeError):
    """Quota policy or ledger integrity failure."""


class LedgerConflict(BudgetError):
    """Ledger changed since read; reload and retry."""


class LedgerWriteAmbiguous(BudgetError):
    """A PUT response was lost; reload and reconcile via the idempotency key."""


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso_utc(value: datetime) -> str:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Naive timestamps are not permitted")
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_utc(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise BudgetError("Ledger timestamp is missing")
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise BudgetError(f"Invalid ledger timestamp: {value!r}") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise BudgetError("Naive ledger timestamps are not permitted")
    return dt.astimezone(timezone.utc)


def _canonical_bytes(payload: dict) -> bytes:
    body = {k: v for k, v in payload.items() if k != "integrity_sha256"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def seal_ledger(ledger: dict) -> dict:
    ledger["integrity_sha256"] = hashlib.sha256(_canonical_bytes(ledger)).hexdigest()
    return ledger


def new_ledger(
    *,
    provider_account_limit: int | None = None,
    provider_account_limit_verified: bool = False,
    provider_usage_baseline_attempts: int | None = None,
    provider_usage_baseline_verified: bool = False,
    provider_usage_baseline_at: datetime | None = None,
    provider_usage_baseline_source: str | None = None,
    provider_usage_baseline_assumption_approved: bool = False,
    provider_usage_baseline_assumption_note: str | None = None,
    now: datetime | None = None,
) -> dict:
    """Create a fail-closed ledger. It remains NOT_CERTIFIED until gate approval."""
    now = now or utc_now()
    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    ledger = {
        "schema_version": 1,
        "status": "NOT_CERTIFIED",
        "policy": {
            "hard_limit_attempts_per_rolling_60_minutes": HARD_LIMIT,
            "operating_target_attempts_per_rolling_60_minutes": OPERATING_TARGET,
            "protected_reserve_attempts": PROTECTED_RESERVE,
            "accounting_scope": "Global FootyStats HTTP attempts across every workflow, retry, pagination page, error and timeout.",
        },
        "provider_account_limit_attempts_per_rolling_60_minutes": provider_account_limit,
        "provider_account_limit_verified": bool(provider_account_limit_verified),
        "provider_usage_baseline": {
            "verified": bool(provider_usage_baseline_verified),
            "attempts_in_rolling_60_minutes": provider_usage_baseline_attempts,
            "measured_at_utc": iso_utc(provider_usage_baseline_at) if provider_usage_baseline_at else None,
            "source": provider_usage_baseline_source,
            "assumption_approved": bool(provider_usage_baseline_assumption_approved),
            "assumption_note": provider_usage_baseline_assumption_note,
        },
        "events": [],
        "reservations": {},
        "operations": {},
        "created_at_utc": iso_utc(now),
        "updated_at_utc": iso_utc(now),
        "activation_evidence": {},
    }
    return seal_ledger(ledger)


def validate_ledger(ledger: dict) -> None:
    if not isinstance(ledger, dict) or ledger.get("schema_version") != 1:
        raise BudgetError("Unsupported or malformed ledger schema")
    expected_policy = {
        "hard_limit_attempts_per_rolling_60_minutes": HARD_LIMIT,
        "operating_target_attempts_per_rolling_60_minutes": OPERATING_TARGET,
        "protected_reserve_attempts": PROTECTED_RESERVE,
        "accounting_scope": "Global FootyStats HTTP attempts across every workflow, retry, pagination page, error and timeout.",
    }
    if ledger.get("policy") != expected_policy:
        raise BudgetError("Ledger policy differs from the approved 1,500 / 1,350 / 150 policy")
    account_limit = ledger.get("provider_account_limit_attempts_per_rolling_60_minutes")
    account_limit_verified = ledger.get("provider_account_limit_verified")
    if account_limit is not None and (
        isinstance(account_limit, bool) or not isinstance(account_limit, int) or account_limit <= 0
    ):
        raise BudgetError("Provider account-side limit must be a positive whole number")
    if not isinstance(account_limit_verified, bool):
        raise BudgetError("Provider account-side verification flag is invalid")
    if account_limit_verified and account_limit is None:
        raise BudgetError("Verified provider account-side limit is missing")
    baseline = ledger.get("provider_usage_baseline")
    if not isinstance(baseline, dict) or not isinstance(baseline.get("verified"), bool):
        raise BudgetError("Provider usage baseline is missing or malformed")
    assumption_approved = baseline.get("assumption_approved", False)
    if not isinstance(assumption_approved, bool):
        raise BudgetError("Provider usage baseline assumption flag is invalid")
    if baseline["verified"] and assumption_approved:
        raise BudgetError("Provider usage baseline cannot be both verified and assumption-approved")
    if baseline["verified"] or assumption_approved:
        baseline_attempts = baseline.get("attempts_in_rolling_60_minutes")
        if (
            isinstance(baseline_attempts, bool)
            or not isinstance(baseline_attempts, int)
            or baseline_attempts < 0
        ):
            raise BudgetError("Provider usage baseline count is invalid")
        if not account_limit_verified or account_limit is None:
            raise BudgetError("Provider usage baseline requires a verified provider account limit")
        if baseline_attempts > account_limit:
            raise BudgetError("Provider usage baseline exceeds the verified provider account limit")
        parse_utc(baseline.get("measured_at_utc", ""))
        if not str(baseline.get("source") or "").strip():
            raise BudgetError("Provider usage baseline source is missing")
        if assumption_approved and not str(baseline.get("assumption_note") or "").strip():
            raise BudgetError("User-authorised baseline assumption requires an explicit audit note")
    elif any(baseline.get(key) is not None for key in ("attempts_in_rolling_60_minutes", "measured_at_utc", "source", "assumption_note")):
        raise BudgetError("Unverified provider usage baseline must not carry assumed usage values")
    if ledger.get("status") not in {"NOT_CERTIFIED", "BLOCKED", "ACTIVE"}:
        raise BudgetError("Unknown ledger status")
    if not isinstance(ledger.get("events"), list):
        raise BudgetError("Ledger events must be an array")
    if not isinstance(ledger.get("reservations"), dict) or not isinstance(ledger.get("operations"), dict):
        raise BudgetError("Ledger reservations/operations must be objects")
    seen = set()
    for event in ledger["events"]:
        parse_utc(event.get("occurred_at_utc", ""))
        if event.get("provider") != "FootyStats":
            raise BudgetError("Non-FootyStats event found in provider ledger")
        attempt_id = event.get("attempt_id")
        if not attempt_id or attempt_id in seen:
            raise BudgetError("Missing or duplicate attempt identity in provider ledger")
        seen.add(attempt_id)
        if not event.get("reservation_id") or not event.get("block_id") or not event.get("endpoint"):
            raise BudgetError("Attempt event is missing identity fields")
        if not str(event["endpoint"]).startswith("/"):
            raise BudgetError("Attempt endpoint must be a path, not a URL or query string")
    expected_hash = ledger.get("integrity_sha256")
    actual_hash = hashlib.sha256(_canonical_bytes(ledger)).hexdigest()
    if not expected_hash or expected_hash != actual_hash:
        raise BudgetError("Ledger integrity hash mismatch")


def _prune_rolling_events(ledger: dict, now: datetime) -> None:
    cutoff = now - timedelta(minutes=60)
    ledger["events"] = [
        event for event in ledger["events"]
        if cutoff < parse_utc(event["occurred_at_utc"]) <= now
    ]


def _expire_due_reservations(ledger: dict, now: datetime) -> None:
    for reservation in ledger["reservations"].values():
        if reservation.get("status") != "ACTIVE":
            continue
        if parse_utc(reservation["lease_expires_at_utc"]) <= now:
            reservation["status"] = "EXPIRED"
            reservation["expired_at_utc"] = iso_utc(now)
            for block in reservation.get("blocks", {}).values():
                if block.get("status") == "ACTIVE":
                    block["status"] = "EXPIRED"
                    block["expired_at_utc"] = iso_utc(now)
            reservation["remaining_attempts"] = 0


def rolling_usage(ledger: dict, now: datetime | None = None) -> int:
    now = now or utc_now()
    start = now - timedelta(minutes=60)
    return sum(1 for event in ledger["events"] if start < parse_utc(event["occurred_at_utc"]) <= now)


def active_reserved_attempts(ledger: dict, now: datetime | None = None) -> int:
    now = now or utc_now()
    total = 0
    for reservation in ledger["reservations"].values():
        if reservation.get("status") != "ACTIVE":
            continue
        if parse_utc(reservation["lease_expires_at_utc"]) <= now:
            continue
        total += int(reservation.get("remaining_attempts", 0))
        total += sum(
            int(block.get("reserved_attempts", 0))
            for block in reservation.get("blocks", {}).values()
            if block.get("status") == "ACTIVE"
        )
    return total


def available_attempts(ledger: dict, now: datetime | None = None) -> int:
    """Calculate safe new capacity after real rolling use and all active reservations."""
    now = now or utc_now()
    validate_ledger(ledger)
    if ledger.get("status") != "ACTIVE":
        raise BudgetError("Shared FootyStats ledger is not ACTIVE")
    account_limit = ledger.get("provider_account_limit_attempts_per_rolling_60_minutes")
    if not ledger.get("provider_account_limit_verified") or not isinstance(account_limit, int):
        raise BudgetError("Provider account-side capacity is not independently verified")
    baseline = ledger.get("provider_usage_baseline") or {}
    baseline_verified = baseline.get("verified") is True
    baseline_assumption = baseline.get("assumption_approved") is True
    if not (baseline_verified or baseline_assumption):
        raise BudgetError("Current rolling-hour provider usage baseline is neither verified nor explicitly user-authorised")
    activation = ledger.get("activation_evidence") or {}
    if baseline_assumption and activation.get("provider_usage_baseline_assumption_approved") is not True:
        raise BudgetError("Ledger baseline assumption has no matching activation approval")
    measured_at = parse_utc(baseline.get("measured_at_utc", ""))
    baseline_age = (now - measured_at).total_seconds()
    if baseline_age < 0:
        raise BudgetError("Provider usage baseline timestamp is in the future")
    baseline_used = (
        int(baseline["attempts_in_rolling_60_minutes"])
        if baseline_age < 3600 else 0
    )
    effective_hard = min(HARD_LIMIT, account_limit)
    safe_ceiling = min(OPERATING_TARGET, effective_hard - PROTECTED_RESERVE)
    if safe_ceiling <= 0:
        return 0
    return max(
        0,
        safe_ceiling - baseline_used - rolling_usage(ledger, now) - active_reserved_attempts(ledger, now),
    )


def activate_ledger(ledger: dict, *, evidence: dict, now: datetime | None = None) -> None:
    """Activate only after every independent safety and integration gate passes."""
    required = (
        "provider_account_limit_verified",
        "all_provider_callers_routed",
        "all_provider_jobs_share_queue",
        "atomic_cas_test_passed",
        "crash_recovery_test_passed",
        "rolling_boundary_test_passed",
        "independent_bypass_audit_passed",
        "integration_tests_passed",
    )
    missing = [key for key in required if evidence.get(key) is not True]
    if missing:
        raise BudgetError("Activation evidence incomplete: " + ", ".join(missing))
    account_limit = ledger.get("provider_account_limit_attempts_per_rolling_60_minutes")
    if not ledger.get("provider_account_limit_verified") or not isinstance(account_limit, int):
        raise BudgetError("Provider account-side capacity is not verified")
    baseline = ledger.get("provider_usage_baseline") or {}
    baseline_verified = (
        evidence.get("provider_usage_baseline_verified") is True
        and baseline.get("verified") is True
    )
    baseline_assumption = (
        evidence.get("provider_usage_baseline_assumption_approved") is True
        and baseline.get("assumption_approved") is True
        and bool(str(baseline.get("assumption_note") or "").strip())
    )
    if not (baseline_verified or baseline_assumption):
        raise BudgetError(
            "Current rolling-hour provider usage baseline requires provider verification "
            "or explicit user-authorised assumption evidence"
        )
    measured_at = parse_utc(baseline.get("measured_at_utc", ""))
    activation_time = now or utc_now()
    age_seconds = (activation_time - measured_at).total_seconds()
    if age_seconds < 0 or age_seconds >= 3600:
        raise BudgetError("Provider usage baseline is not fresh for the current rolling hour")
    ledger["activation_evidence"] = dict(evidence)
    ledger["status"] = "ACTIVE"
    ledger["updated_at_utc"] = iso_utc(now or utc_now())
    seal_ledger(ledger)


class MemoryLedgerStore:
    """Atomic compare-and-swap store used only by offline tests."""

    def __init__(self, ledger: dict):
        import threading
        self._lock = threading.Lock()
        self._ledger = copy.deepcopy(ledger)
        self._version = 1

    def read(self):
        with self._lock:
            return copy.deepcopy(self._ledger), str(self._version)

    def write(self, ledger: dict, expected_version: str, message: str = ""):
        with self._lock:
            if str(self._version) != str(expected_version):
                raise LedgerConflict("Memory ledger compare-and-swap conflict")
            validate_ledger(ledger)
            self._ledger = copy.deepcopy(ledger)
            self._version += 1
            return str(self._version)


class GitHubContentsLedgerStore:
    """Persistent JSON ledger using GitHub Contents API blob-SHA compare-and-swap."""

    def __init__(
        self,
        repository: str,
        token: str,
        *,
        branch: str = LEDGER_BRANCH_DEFAULT,
        path: str = LEDGER_PATH_DEFAULT,
        timeout: int = 30,
    ):
        if not repository or "/" not in repository or not token:
            raise BudgetError("GitHub repository and token are required for the shared ledger")
        self.repository = repository
        self.token = token
        self.branch = branch
        self.path = path
        self.timeout = timeout
        self.api_url = f"https://api.github.com/repos/{repository}/contents/{quote(path, safe='/')}"

    @classmethod
    def from_env(cls):
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
        return cls(
            os.environ.get("GITHUB_REPOSITORY", ""),
            token,
            branch=os.environ.get("FOOTYSTATS_BUDGET_STATE_REF", LEDGER_BRANCH_DEFAULT),
            path=os.environ.get("FOOTYSTATS_BUDGET_STATE_PATH", LEDGER_PATH_DEFAULT),
        )

    def _api(self, method: str, url: str, payload: dict | None = None):
        data = None if payload is None else json.dumps(payload, separators=(",", ":")).encode("utf-8")
        request = Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "Content-Type": "application/json",
                "User-Agent": "Project-Oracle-FootyStats-Budget-Controller/1.0",
            },
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8")) if response.status != 204 else {}
        except HTTPError as exc:
            if exc.code in (409, 422):
                raise LedgerConflict(f"GitHub ledger compare-and-swap conflict HTTP {exc.code}") from exc
            raise BudgetError(f"GitHub ledger API failed HTTP {exc.code}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            if method.upper() == "PUT":
                raise LedgerWriteAmbiguous(f"GitHub ledger PUT outcome is ambiguous: {exc}") from exc
            raise BudgetError(f"GitHub ledger API transport failure: {exc}") from exc

    def read(self):
        result = self._api("GET", self.api_url + "?ref=" + quote(self.branch, safe="/"))
        if result.get("type") != "file" or not result.get("sha") or not result.get("content"):
            raise BudgetError("Shared quota ledger file is missing or not a regular file")
        try:
            raw = base64.b64decode(result["content"], validate=False)
            ledger = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            raise BudgetError("Shared quota ledger content is unreadable") from exc
        validate_ledger(ledger)
        return ledger, result["sha"]

    def write(self, ledger: dict, expected_sha: str, message: str = ""):
        validate_ledger(ledger)
        encoded = base64.b64encode(
            (json.dumps(ledger, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
        ).decode("ascii")
        payload = {
            "message": message or "Update Project Oracle FootyStats rolling budget ledger",
            "content": encoded,
            "sha": expected_sha,
            "branch": self.branch,
        }
        result = self._api("PUT", self.api_url, payload)
        content = result.get("content") or {}
        if not result.get("commit", {}).get("sha") or not content.get("sha"):
            raise BudgetError("GitHub ledger write did not return commit and blob identities")
        return content["sha"]


def _transact(
    store,
    operation_id: str,
    mutate: Callable[[dict], Any],
    *,
    now: datetime | None = None,
    message: str = "",
):
    """Idempotent CAS transaction; reconcile ambiguous writes by operation ID."""
    if not operation_id:
        raise BudgetError("Every ledger transaction requires an idempotency key")
    now = now or utc_now()
    for _ in range(MAX_CAS_RETRIES):
        ledger, version = store.read()
        validate_ledger(ledger)
        previous = ledger["operations"].get(operation_id)
        if previous is not None:
            return copy.deepcopy(previous["result"])
        working = copy.deepcopy(ledger)
        result = mutate(working)
        working["operations"][operation_id] = {
            "result": copy.deepcopy(result),
            "applied_at_utc": iso_utc(now),
        }
        if len(working["operations"]) > 2048:
            ordered = sorted(
                working["operations"].items(),
                key=lambda item: parse_utc(item[1]["applied_at_utc"]),
            )
            working["operations"] = dict(ordered[-2048:])
        working["updated_at_utc"] = iso_utc(now)
        seal_ledger(working)
        try:
            store.write(working, version, message)
            return result
        except LedgerConflict:
            continue
        except LedgerWriteAmbiguous:
            continue
    raise BudgetError("Could not commit a quota-ledger transaction after CAS retries")


def reserve_parent(
    store,
    *,
    owner_run_id: str,
    owner_workflow: str,
    requested_attempts: int | None = None,
    reservation_id: str | None = None,
    now: datetime | None = None,
) -> dict:
    now = now or utc_now()
    reservation_id = reservation_id or str(uuid.uuid4())
    operation_id = "reserve-parent:" + reservation_id

    def mutate(ledger):
        if ledger.get("status") != "ACTIVE":
            raise BudgetError("Shared FootyStats ledger is not ACTIVE")
        _expire_due_reservations(ledger, now)
        _prune_rolling_events(ledger, now)
        seal_ledger(ledger)
        safe_available = available_attempts(ledger, now)
        amount = safe_available if requested_attempts is None else requested_attempts
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise BudgetError("A positive integer run reservation is required")
        if amount > safe_available:
            raise BudgetError(f"Requested reservation {amount} exceeds safe available capacity {safe_available}")
        if reservation_id in ledger["reservations"]:
            raise BudgetError("Reservation ID already exists")
        lease_until = now + timedelta(hours=PARENT_LEASE_HOURS)
        ledger["reservations"][reservation_id] = {
            "reservation_id": reservation_id,
            "kind": "PARENT_RUN",
            "owner_run_id": str(owner_run_id),
            "owner_workflow": str(owner_workflow),
            "created_at_utc": iso_utc(now),
            "lease_expires_at_utc": iso_utc(lease_until),
            "status": "ACTIVE",
            "max_attempts": amount,
            "remaining_attempts": amount,
            "settled_attempts": 0,
            "blocks": {},
        }
        return {
            "reservation_id": reservation_id,
            "max_attempts": amount,
            "safe_available_before_reservation": safe_available,
            "lease_expires_at_utc": iso_utc(lease_until),
        }

    return _transact(store, operation_id, mutate, now=now, message="Reserve dynamic FootyStats run capacity")


def reserve_attempt_block(
    store,
    *,
    reservation_id: str,
    coordinator_run_id: str,
    child_run_id: str,
    child_workflow: str,
    block_id: str | None = None,
    block_size: int = ATTEMPT_BLOCK_SIZE,
    now: datetime | None = None,
) -> dict:
    now = now or utc_now()
    block_id = block_id or str(uuid.uuid4())
    operation_id = "reserve-block:" + block_id

    def mutate(ledger):
        if ledger.get("status") != "ACTIVE":
            raise BudgetError("Shared FootyStats ledger is not ACTIVE")
        _expire_due_reservations(ledger, now)
        parent = ledger["reservations"].get(reservation_id)
        if not parent or parent.get("status") != "ACTIVE":
            raise BudgetError("Parent run reservation is missing, expired or settled")
        if str(parent.get("owner_run_id")) != str(coordinator_run_id):
            raise BudgetError("Coordinator run identity does not own this parent reservation")
        if parse_utc(parent["lease_expires_at_utc"]) <= now:
            raise BudgetError("Parent run reservation lease has expired")
        if not isinstance(block_size, int) or isinstance(block_size, bool) or block_size <= 0:
            raise BudgetError("Attempt block size must be a positive integer")
        amount = min(block_size, int(parent.get("remaining_attempts", 0)))
        if amount <= 0:
            raise BudgetError("Parent run reservation has no unused attempt capacity")
        if block_id in parent["blocks"]:
            raise BudgetError("Attempt block ID already exists")
        parent["remaining_attempts"] -= amount
        parent["blocks"][block_id] = {
            "block_id": block_id,
            "child_run_id": str(child_run_id),
            "child_workflow": str(child_workflow),
            "reserved_attempts": amount,
            "status": "ACTIVE",
            "created_at_utc": iso_utc(now),
            "events": [],
        }
        return {
            "reservation_id": reservation_id,
            "block_id": block_id,
            "reserved_attempts": amount,
        }

    return _transact(store, operation_id, mutate, now=now, message="Reserve FootyStats HTTP attempt block")


def settle_attempt_block(
    store,
    *,
    reservation_id: str,
    block_id: str,
    events: list[dict],
    now: datetime | None = None,
) -> dict:
    now = now or utc_now()
    operation_id = "settle-block:" + block_id

    def mutate(ledger):
        _expire_due_reservations(ledger, now)
        seal_ledger(ledger)
        parent = ledger["reservations"].get(reservation_id)
        if not parent:
            raise BudgetError("Parent run reservation not found during block settlement")
        block = parent.get("blocks", {}).get(block_id)
        if not block:
            raise BudgetError("Attempt block not found during settlement")
        if block.get("status") == "SETTLED":
            return {"block_id": block_id, "attempts": int(block.get("settled_attempts", 0)), "status": "SETTLED"}
        if block.get("status") != "ACTIVE" or parent.get("status") != "ACTIVE":
            raise BudgetError("Attempt block or parent reservation is not active")
        reserved = int(block["reserved_attempts"])
        if len(events) > reserved:
            raise BudgetError("Actual attempt count exceeds the durably reserved block")
        attempt_ids = {event.get("attempt_id") for event in ledger["events"]}
        normalized = []
        for event in events:
            item = dict(event)
            if not item.get("attempt_id") or item["attempt_id"] in attempt_ids:
                raise BudgetError("Missing or duplicate provider attempt ID")
            if item.get("provider") != "FootyStats":
                raise BudgetError("Attempt event provider must be FootyStats")
            if item.get("reservation_id") != reservation_id or item.get("block_id") != block_id:
                raise BudgetError("Attempt event is not bound to the active reservation block")
            occurred = parse_utc(item.get("occurred_at_utc", ""))
            if occurred < parse_utc(block["created_at_utc"]) or occurred > now + timedelta(minutes=1):
                raise BudgetError("Attempt timestamp falls outside the reserved block window")
            endpoint = str(item.get("endpoint") or "")
            if not endpoint.startswith("/") or "?" in endpoint:
                raise BudgetError("Attempt endpoint must be a path without query-string credentials")
            item["http_status"] = int(item["http_status"]) if item.get("http_status") is not None else None
            normalized.append(item)
            attempt_ids.add(item["attempt_id"])
        _prune_rolling_events(ledger, now)
        ledger["events"].extend(normalized)
        parent["settled_attempts"] += len(normalized)
        parent["remaining_attempts"] += reserved - len(normalized)
        block["status"] = "SETTLED"
        block["settled_at_utc"] = iso_utc(now)
        block["settled_attempts"] = len(normalized)
        block["settled_event_ids_sha256"] = hashlib.sha256(
            "\n".join(sorted(item["attempt_id"] for item in normalized)).encode("utf-8")
        ).hexdigest()
        return {
            "block_id": block_id,
            "attempts": len(normalized),
            "released_unused": reserved - len(normalized),
            "status": "SETTLED",
        }

    return _transact(store, operation_id, mutate, now=now, message="Settle FootyStats attempt block and persist actual events")


def settle_parent_reservation(
    store,
    *,
    reservation_id: str,
    coordinator_run_id: str,
    now: datetime | None = None,
) -> dict:
    now = now or utc_now()
    operation_id = "settle-parent:" + reservation_id

    def mutate(ledger):
        _expire_due_reservations(ledger, now)
        _prune_rolling_events(ledger, now)
        seal_ledger(ledger)
        parent = ledger["reservations"].get(reservation_id)
        if not parent or parent.get("status") != "ACTIVE":
            raise BudgetError("Parent reservation is missing, expired or already settled")
        if parse_utc(parent["lease_expires_at_utc"]) <= now:
            raise BudgetError("Parent reservation lease has expired; unused capacity cannot be settled early")
        if str(parent.get("owner_run_id")) != str(coordinator_run_id):
            raise BudgetError("Coordinator run identity does not own this parent reservation")
        active_blocks = [
            block_id for block_id, block in parent.get("blocks", {}).items()
            if block.get("status") == "ACTIVE"
        ]
        if active_blocks:
            raise BudgetError("Cannot release parent reservation while child attempt blocks remain active")
        released = int(parent.get("remaining_attempts", 0))
        parent["remaining_attempts"] = 0
        parent["status"] = "SETTLED"
        parent["settled_at_utc"] = iso_utc(now)
        return {
            "reservation_id": reservation_id,
            "settled_attempts": int(parent.get("settled_attempts", 0)),
            "released_unused_attempts": released,
            "status": "SETTLED",
        }

    return _transact(store, operation_id, mutate, now=now, message="Settle completed FootyStats parent run reservation")


class BudgetedFootyStatsClient:
    """Count every FootyStats attempt against a durable block before the HTTP call."""

    def __init__(
        self,
        reservation_id: str,
        coordinator_run_id: str,
        *,
        store=None,
        block_size: int = ATTEMPT_BLOCK_SIZE,
        transport: Callable | None = None,
        workflow_run_id: str | None = None,
        workflow_name: str | None = None,
    ):
        if not reservation_id or not coordinator_run_id:
            raise BudgetError("Parent budget reservation and coordinator run ID are mandatory")
        self.reservation_id = reservation_id
        self.coordinator_run_id = str(coordinator_run_id)
        self.store = store or GitHubContentsLedgerStore.from_env()
        self.block_size = block_size
        self.transport = transport or _no_redirect_urlopen
        self.workflow_run_id = str(workflow_run_id or os.environ.get("GITHUB_RUN_ID") or "unknown")
        self.workflow_name = str(workflow_name or os.environ.get("GITHUB_WORKFLOW") or "unknown")
        self._block_id = None
        self._block_limit = 0
        self._block_events = []
        self.attempt_count = 0
        self._closed = False
        self._request_lock = threading.RLock()

    def _settle_current_block(self):
        if self._block_id is None:
            return
        settle_attempt_block(
            self.store,
            reservation_id=self.reservation_id,
            block_id=self._block_id,
            events=self._block_events,
        )
        self._block_id = None
        self._block_limit = 0
        self._block_events = []

    def _ensure_block(self):
        if self._closed:
            raise BudgetError("FootyStats client is already closed")
        if self._block_id is not None and len(self._block_events) < self._block_limit:
            return
        if self._block_id is not None:
            self._settle_current_block()
        result = reserve_attempt_block(
            self.store,
            reservation_id=self.reservation_id,
            coordinator_run_id=self.coordinator_run_id,
            child_run_id=self.workflow_run_id,
            child_workflow=self.workflow_name,
            block_size=self.block_size,
        )
        self._block_id = result["block_id"]
        self._block_limit = result["reserved_attempts"]
        self._block_events = []

    def _assert_active_block(self):
        """Revalidate the live parent lease before every HTTP attempt in a child block."""
        if not self._block_id:
            raise BudgetError("No durable FootyStats attempt block is active")
        ledger, _ = self.store.read()
        now = utc_now()
        if ledger.get("status") != "ACTIVE":
            raise BudgetError("Shared FootyStats ledger is no longer ACTIVE")
        parent = ledger.get("reservations", {}).get(self.reservation_id)
        if not parent or parent.get("status") != "ACTIVE":
            raise BudgetError("Parent FootyStats reservation is missing, expired or inactive")
        if str(parent.get("owner_run_id")) != self.coordinator_run_id:
            raise BudgetError("Coordinator run identity no longer owns the active parent reservation")
        if parse_utc(parent.get("lease_expires_at_utc", "")) <= now:
            raise BudgetError("Parent FootyStats reservation lease expired; refusing further HTTP attempts")
        block = parent.get("blocks", {}).get(self._block_id)
        if not block or block.get("status") != "ACTIVE":
            raise BudgetError("Child FootyStats attempt block is missing, expired or inactive")
        if str(block.get("child_run_id")) != self.workflow_run_id:
            raise BudgetError("Child workflow run identity does not own this attempt block")
        if str(block.get("child_workflow")) != self.workflow_name:
            raise BudgetError("Child workflow name does not match the reserved attempt block")
        if int(block.get("reserved_attempts", 0)) != self._block_limit:
            raise BudgetError("Local attempt-block allowance differs from the durable reservation")

    def urlopen(self, request, timeout=60):
        """Thread-safe provider attempt. Caller retries must call this again."""
        with self._request_lock:
            return self._urlopen_locked(request, timeout=timeout)

    def _urlopen_locked(self, request, timeout=60):
        url = request.full_url if isinstance(request, Request) else str(request)
        parsed = urlsplit(url)
        if (
            parsed.scheme.lower() != "https"
            or parsed.hostname not in {"api.football-data-api.com", "www.football-data-api.com"}
            or parsed.port not in (None, 443)
            or parsed.username is not None
            or parsed.password is not None
            or parsed.fragment
        ):
            raise BudgetError("BudgetedFootyStatsClient only permits direct HTTPS requests to the FootyStats API host")
        self._ensure_block()
        self._assert_active_block()
        self.attempt_count += 1
        event = {
            "attempt_id": str(uuid.uuid4()),
            "provider": "FootyStats",
            "reservation_id": self.reservation_id,
            "block_id": self._block_id,
            "workflow_run_id": self.workflow_run_id,
            "workflow": self.workflow_name,
            "endpoint": parsed.path,
            "occurred_at_utc": iso_utc(utc_now()),
            "http_status": None,
            "outcome": "ATTEMPT_STARTED",
        }
        # If the process is killed, the complete block remains reserved in the ledger.
        self._block_events.append(event)
        try:
            response = self.transport(request, timeout=timeout)
        except HTTPError as exc:
            event["http_status"] = exc.code
            event["outcome"] = "HTTP_ERROR"
            raise
        except (URLError, TimeoutError, OSError) as exc:
            event["outcome"] = "TRANSPORT_ERROR"
            event["error_class"] = type(exc).__name__
            raise
        except Exception as exc:
            event["outcome"] = "REQUEST_ERROR"
            event["error_class"] = type(exc).__name__
            raise
        else:
            event["http_status"] = getattr(response, "status", None) or getattr(response, "code", None)
            event["outcome"] = "HTTP_RESPONSE"
            return response
        finally:
            if len(self._block_events) >= self._block_limit:
                self._settle_current_block()

    def close(self):
        with self._request_lock:
            if self._closed:
                return
            self._settle_current_block()
            self._closed = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
        return False


def store_from_env():
    return GitHubContentsLedgerStore.from_env()
