"""Race-safe rolling-hour FootyStats API budget for all Project Oracle workflows.

Provider jobs reserve capacity in the shared GitHub ledger before making a request.
Every HTTPConnection.request to api.football-data-api.com is counted locally before
network I/O. A single cross-workflow Actions concurrency group serializes reservations.
Completed runs are conservatively accounted at completion time. An interrupted job's
reservation expires only after 120 minutes; provider jobs are capped at 55 minutes.
"""
from __future__ import annotations

import argparse
import base64
import fcntl
import http.client
import json
import os
import tempfile
import threading
import uuid
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

API_HOST = "api.football-data-api.com"
CONFIG_PATH = "config/footystats_shared_rolling_budget.json"
SCHEMA_VERSION = "FOOTYSTATS_SHARED_ROLLING_BUDGET_V1"
HARD_LIMIT = 1500
OPERATING_TARGET = 1350
RESERVE = 150
RESERVATION_HOLD_MINUTES = 120
MAX_PROVIDER_JOB_MINUTES = 55


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_utc(value: Any) -> datetime | None:
    raw = str(value or "").strip()
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _json_request(method: str, url: str, token: str, payload: dict[str, Any] | None = None) -> Any:
    body = json.dumps(payload, sort_keys=True).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Project-Oracle-Shared-FootyStats-Budget/1.0",
            **({"Content-Type": "application/json"} if body is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:2000]
        raise RuntimeError(f"GitHub budget ledger {method} failed ({exc.code}): {detail}") from exc
    if not raw:
        return None
    return json.loads(raw.decode("utf-8"))


def _fetch_config(repo: str, token: str) -> tuple[dict[str, Any], str]:
    url = f"https://api.github.com/repos/{repo}/contents/{CONFIG_PATH}?ref=main"
    result = _json_request("GET", url, token)
    if not isinstance(result, dict) or not result.get("content") or not result.get("sha"):
        raise RuntimeError("SHARED_BUDGET_LEDGER_MISSING_OR_EMPTY")
    raw = base64.b64decode(str(result["content"]).replace("\n", ""))
    config = json.loads(raw.decode("utf-8"))
    return config, str(result["sha"])


def _put_config(repo: str, token: str, config: dict[str, Any], sha: str, message: str) -> None:
    url = f"https://api.github.com/repos/{repo}/contents/{CONFIG_PATH}"
    payload = {
        "message": message,
        "content": base64.b64encode(
            (json.dumps(config, indent=2, sort_keys=True) + "\n").encode("utf-8")
        ).decode("ascii"),
        "branch": "main",
        "sha": sha,
    }
    _json_request("PUT", url, token, payload)


def _require_active(config: dict[str, Any]) -> None:
    expected = {
        "schema_version": SCHEMA_VERSION,
        "status": "ACTIVE",
        "limit_attempts_per_rolling_60_minutes": HARD_LIMIT,
        "operating_target_attempts_per_rolling_60_minutes": OPERATING_TARGET,
        "reserve_attempts": RESERVE,
        "race_safe": True,
        "all_provider_callers_guarded": True,
        "contract_tests_passed": True,
    }
    mismatches = {key: (config.get(key), value) for key, value in expected.items() if config.get(key) != value}
    if mismatches:
        raise RuntimeError(f"SHARED_BUDGET_GUARD_NOT_ACTIVE_OR_INVALID: {mismatches}")


def _prune(config: dict[str, Any], now: datetime) -> None:
    """Prune expired records, but fail closed on malformed ledger entries."""
    cutoff = now - timedelta(minutes=60)
    events = config.get("ledger_events")
    reservations = config.get("active_reservations")
    if not isinstance(events, list) or not isinstance(reservations, list):
        raise RuntimeError("SHARED_BUDGET_LEDGER_SCHEMA_INVALID")

    retained_events = []
    for event in events:
        if not isinstance(event, dict):
            raise RuntimeError("SHARED_BUDGET_LEDGER_EVENT_MALFORMED")
        accounted_at = parse_utc(event.get("accounted_at_utc"))
        attempts = event.get("attempts")
        if accounted_at is None or isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 0:
            raise RuntimeError("SHARED_BUDGET_LEDGER_EVENT_TIMESTAMP_OR_COUNT_INVALID")
        if accounted_at >= cutoff:
            retained_events.append(event)

    retained_reservations = []
    for item in reservations:
        if not isinstance(item, dict) or not str(item.get("reservation_id") or "").strip():
            raise RuntimeError("SHARED_BUDGET_RESERVATION_MALFORMED")
        reserved_at = parse_utc(item.get("reserved_at_utc"))
        expires_at = parse_utc(item.get("expires_at_utc"))
        count = item.get("reserved_attempts")
        if (
            reserved_at is None or expires_at is None or expires_at <= reserved_at
            or isinstance(count, bool) or not isinstance(count, int) or count < 1
        ):
            raise RuntimeError("SHARED_BUDGET_RESERVATION_TIMESTAMP_OR_COUNT_INVALID")
        if expires_at > now:
            retained_reservations.append(item)

    config["ledger_events"] = retained_events
    config["active_reservations"] = retained_reservations


def _usage(config: dict[str, Any]) -> tuple[int, int]:
    used = sum(event["attempts"] for event in config["ledger_events"])
    reserved = sum(item["reserved_attempts"] for item in config["active_reservations"])
    if used < 0 or reserved < 0:
        raise RuntimeError("SHARED_BUDGET_LEDGER_NEGATIVE_USAGE")
    return used, reserved


def _refresh_summary(config: dict[str, Any], now: datetime) -> None:
    used, reserved = _usage(config)
    total = used + reserved
    config["ledger_as_of_utc"] = iso(now)
    config["attempts_in_rolling_60_minutes"] = total
    config["active_reserved_attempts"] = reserved
    config["safe_attempts_remaining"] = max(0, OPERATING_TARGET - total)
    config["last_ledger_operation"] = iso(now)


def _commit_mutation(repo: str, token: str, mutate, message: str) -> dict[str, Any]:
    last_error: Exception | None = None
    for _ in range(5):
        config, sha = _fetch_config(repo, token)
        now = utc_now()
        _require_active(config)
        _prune(config, now)
        mutate(config, now)
        _refresh_summary(config, now)
        try:
            _put_config(repo, token, config, sha, message)
            return config
        except RuntimeError as exc:
            if "409" not in str(exc) and "422" not in str(exc):
                raise
            last_error = exc
    raise RuntimeError(f"SHARED_BUDGET_LEDGER_CONFLICT_AFTER_RETRIES: {last_error}")


def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=str(path.parent), delete=False) as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
        tmp = handle.name
    os.replace(tmp, path)


def reserve() -> dict[str, Any]:
    repo = os.environ.get("REPOSITORY") or os.environ.get("GITHUB_REPOSITORY") or ""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    state_file = os.environ.get("ORACLE_FOOTYSTATS_BUDGET_STATE_FILE") or ""
    run_id = os.environ.get("GITHUB_RUN_ID") or "local"
    run_attempt = os.environ.get("GITHUB_RUN_ATTEMPT") or "1"
    workflow = os.environ.get("GITHUB_WORKFLOW") or "unknown"
    try:
        requested = int(os.environ.get("ORACLE_FOOTYSTATS_RUN_REQUEST_LIMIT", ""))
        max_minutes = int(os.environ.get("ORACLE_FOOTYSTATS_MAX_JOB_MINUTES", MAX_PROVIDER_JOB_MINUTES))
    except ValueError as exc:
        raise RuntimeError("SHARED_BUDGET_REQUEST_LIMIT_AND_TIMEOUT_MUST_BE_INTEGER") from exc
    if not repo or not token or not state_file:
        raise RuntimeError("SHARED_BUDGET_RESERVATION_ENVIRONMENT_MISSING")
    if requested < 1 or requested > OPERATING_TARGET:
        raise RuntimeError("SHARED_BUDGET_REQUEST_LIMIT_OUT_OF_RANGE")
    if max_minutes < 1 or max_minutes > MAX_PROVIDER_JOB_MINUTES:
        raise RuntimeError("SHARED_BUDGET_PROVIDER_JOB_TIMEOUT_EXCEEDS_SAFE_RESERVATION_WINDOW")

    reservation_id = f"{run_id}-{run_attempt}-{uuid.uuid4().hex}"
    reservation: dict[str, Any] = {}

    def mutate(config: dict[str, Any], now: datetime) -> None:
        nonlocal reservation
        if config["active_reservations"]:
            active = [r.get("reservation_id") for r in config["active_reservations"]]
            raise RuntimeError(f"SHARED_BUDGET_ACTIVE_OR_ORPHANED_RESERVATION: {active}")
        used, _reserved = _usage(config)
        hard_remaining = HARD_LIMIT - used - RESERVE
        operating_remaining = OPERATING_TARGET - used
        available = min(hard_remaining, operating_remaining)
        if requested > available:
            raise RuntimeError(
                f"SHARED_BUDGET_INSUFFICIENT_CAPACITY: requested={requested} "
                f"used={used} available={max(0, available)}; no provider request was made"
            )
        expires = now + timedelta(minutes=RESERVATION_HOLD_MINUTES)
        reservation = {
            "reservation_id": reservation_id,
            "run_id": str(run_id),
            "run_attempt": str(run_attempt),
            "workflow": workflow,
            "reserved_at_utc": iso(now),
            "expires_at_utc": iso(expires),
            "reserved_attempts": requested,
            "max_provider_job_minutes": max_minutes,
        }
        config["active_reservations"].append(reservation)

    _commit_mutation(repo, token, mutate, f"Reserve FootyStats rolling-hour budget for run {run_id}")
    local_state = {
        "schema_version": SCHEMA_VERSION,
        "status": "RESERVED",
        **reservation,
        "attempts_used": 0,
        "last_attempt_utc": None,
    }
    _atomic_json(Path(state_file), local_state)
    print(json.dumps({
        "status": "RESERVED",
        "reservation_id": reservation_id,
        "reserved_attempts": requested,
        "expires_at_utc": reservation["expires_at_utc"],
        "workflow": workflow,
        "run_id": str(run_id),
    }, sort_keys=True))
    return local_state


class LocalReservation:
    """Thread/process-safe local attempt counter tied to one durable reservation."""

    def __init__(self, state_file: str | Path):
        self.path = Path(state_file)

    def before_attempt(self) -> None:
        if not self.path.is_file():
            raise RuntimeError("FOOTYSTATS_BUDGET_RESERVATION_FILE_MISSING; provider request blocked")
        lock_path = self.path.with_suffix(self.path.suffix + ".lock")
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open("a+b") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                state = json.loads(self.path.read_text(encoding="utf-8"))
                if state.get("schema_version") != SCHEMA_VERSION or state.get("status") != "RESERVED":
                    raise RuntimeError("FOOTYSTATS_BUDGET_RESERVATION_NOT_ACTIVE; provider request blocked")
                expiry = parse_utc(state.get("expires_at_utc"))
                if expiry is None or expiry <= utc_now():
                    raise RuntimeError("FOOTYSTATS_BUDGET_RESERVATION_EXPIRED; provider request blocked")
                used = state.get("attempts_used", 0)
                reserved = state.get("reserved_attempts", 0)
                if isinstance(used, bool) or not isinstance(used, int) or used < 0:
                    raise RuntimeError("FOOTYSTATS_BUDGET_LOCAL_ATTEMPT_COUNT_INVALID")
                if isinstance(reserved, bool) or not isinstance(reserved, int) or reserved < 1:
                    raise RuntimeError("FOOTYSTATS_BUDGET_LOCAL_RESERVATION_COUNT_INVALID")
                if used >= reserved:
                    raise RuntimeError(
                        f"FOOTYSTATS_BUDGET_RESERVATION_EXHAUSTED ({used}/{reserved}); provider request blocked"
                    )
                state["attempts_used"] = used + 1
                state["last_attempt_utc"] = iso(utc_now())
                _atomic_json(self.path, state)
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def finalize() -> dict[str, Any]:
    repo = os.environ.get("REPOSITORY") or os.environ.get("GITHUB_REPOSITORY") or ""
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    state_file = os.environ.get("ORACLE_FOOTYSTATS_BUDGET_STATE_FILE") or ""
    if not repo or not token or not state_file:
        raise RuntimeError("SHARED_BUDGET_FINALIZE_ENVIRONMENT_MISSING")
    path = Path(state_file)
    if not path.is_file():
        print("No local reservation file exists; no provider request could pass the fail-closed HTTP hook.")
        return {"status": "NO_RESERVATION"}
    local = json.loads(path.read_text(encoding="utf-8"))
    if local.get("schema_version") != SCHEMA_VERSION:
        raise RuntimeError("SHARED_BUDGET_LOCAL_STATE_SCHEMA_INVALID")
    if local.get("status") == "FINALIZED":
        return {"status": "ALREADY_FINALIZED", "attempts_used": local.get("attempts_used", 0)}
    reservation_id = str(local.get("reservation_id") or "")
    if not reservation_id:
        raise RuntimeError("SHARED_BUDGET_RESERVATION_ID_MISSING")
    attempts = local.get("attempts_used")
    if isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 0:
        raise RuntimeError("SHARED_BUDGET_LOCAL_ATTEMPT_COUNT_INVALID")
    workflow = str(local.get("workflow") or "unknown")
    run_id = str(local.get("run_id") or "unknown")
    matched = False

    def mutate(config: dict[str, Any], now: datetime) -> None:
        nonlocal matched
        reservations = config["active_reservations"]
        before = len(reservations)
        config["active_reservations"] = [
            row for row in reservations if str(row.get("reservation_id") or "") != reservation_id
        ]
        matched = len(config["active_reservations"]) != before
        if not matched and attempts:
            if any(str(event.get("reservation_id") or "") == reservation_id for event in config["ledger_events"]):
                return
            raise RuntimeError("SHARED_BUDGET_RESERVATION_NOT_FOUND_DURING_FINALIZE")
        if attempts > 0:
            config["ledger_events"].append({
                "reservation_id": reservation_id,
                "run_id": run_id,
                "workflow": workflow,
                "attempts": attempts,
                "accounted_at_utc": iso(now),
                "accounting_method": "CONSERVATIVE_COMPLETION_TIME_BUCKET",
            })

    _commit_mutation(repo, token, mutate, f"Finalize FootyStats rolling-hour budget for run {run_id}")
    local["status"] = "FINALIZED"
    local["finalized_at_utc"] = iso(utc_now())
    _atomic_json(path, local)
    result = {"status": "FINALIZED", "reservation_id": reservation_id, "attempts_used": attempts, "reservation_found": matched}
    print(json.dumps(result, sort_keys=True))
    return result


def install_http_attempt_hook() -> None:
    """Count each HTTP/1.1 request to the FootyStats host before network I/O."""
    if os.environ.get("ORACLE_FOOTYSTATS_BUDGET_REQUIRED", "").lower() not in {"1", "true", "yes"}:
        return
    state_file = os.environ.get("ORACLE_FOOTYSTATS_BUDGET_STATE_FILE") or ""
    if not state_file:
        raise RuntimeError("FOOTYSTATS_BUDGET_STATE_FILE_REQUIRED; provider requests blocked")
    original = http.client.HTTPConnection.request
    if getattr(original, "_oracle_footystats_budget_hook", False):
        return
    local = LocalReservation(state_file)
    lock = threading.Lock()

    def wrapped(self, *args, **kwargs):
        host = str(getattr(self, "host", "") or "").split(":", 1)[0].lower()
        if host == API_HOST:
            with lock:
                local.before_attempt()
        return original(self, *args, **kwargs)

    wrapped._oracle_footystats_budget_hook = True
    http.client.HTTPConnection.request = wrapped


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("reserve", "finalize"))
    args = parser.parse_args()
    if args.command == "reserve":
        reserve()
    else:
        finalize()


if __name__ == "__main__":
    main()
