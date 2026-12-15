#!/usr/bin/env python3
"""Fetch and verify post-kickoff results for the separate historical OMI lane.

No pre-match statistics are extracted from match details. Each HTTP request is
routed through the shared, coordinator-owned FootyStats quota reservation.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request

from scripts.footystats_historical_results import (
    fixture_id_hash,
    parse_utc,
    validate_historical_candidates,
    verify_match_detail,
)
from scripts.footystats_shared_budget import BudgetedFootyStatsClient


ROOT = Path(__file__).resolve().parents[1]
PERIOD = ROOT / "config/master_omi_reporting_period.json"
CANDIDATES = ROOT / "recovery/fixtures/current/historical/period_historical_fixture_candidates.csv"
CANDIDATE_MANIFEST = ROOT / "recovery/fixtures/current/historical/period_historical_fixture_candidates_manifest.json"
OUT_DIR = ROOT / "recovery/fixtures/current/historical"
OUT_CSV = OUT_DIR / "period_historical_results.csv"
OUT_MANIFEST = OUT_DIR / "period_historical_results_manifest.json"

RESULT_FIELDS = [
    "fixture_id", "date", "kickoff_utc", "league_code", "league_season_id",
    "home_team", "away_team", "provider_home_id", "provider_away_id",
    "provider_status", "provider_kickoff_unix", "retrieved_utc",
    "identity_verification", "actuals_status", "home_goals_actual",
    "away_goals_actual", "total_goals_actual", "match_result_actual",
    "btts_actual", "source", "pre_match_features_used",
    "production_prediction_eligible", "reason",
]


def read_json(path: Path) -> dict:
    if not path.is_file() or path.stat().st_size == 0:
        raise SystemExit(f"HISTORICAL_RESULTS_BLOCKED_REQUIRED_FILE_MISSING:{path.relative_to(ROOT)}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"HISTORICAL_RESULTS_BLOCKED_INVALID_JSON:{path.relative_to(ROOT)}") from exc


def read_csv(path: Path) -> list[dict]:
    if not path.is_file() or path.stat().st_size == 0:
        raise SystemExit(f"HISTORICAL_RESULTS_BLOCKED_REQUIRED_FILE_MISSING:{path.relative_to(ROOT)}")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def response_detail(payload: dict) -> dict:
    if payload.get("success") is not True:
        raise ValueError("FootyStats detail response did not report success=true")
    value = payload.get("data") or payload.get("result") or payload
    if isinstance(value, list):
        if len(value) != 1:
            raise ValueError("FootyStats detail response did not contain exactly one match")
        value = value[0]
    if not isinstance(value, dict):
        raise ValueError("FootyStats detail response was not a match object")
    return value


def failure_row(candidate: dict, status: str, reason: str, retrieved_utc: str) -> dict:
    return {
        "fixture_id": candidate.get("fixture_id", ""),
        "date": candidate.get("date", ""),
        "kickoff_utc": candidate.get("kickoff_utc", ""),
        "league_code": candidate.get("league_code", ""),
        "league_season_id": candidate.get("league_season_id", ""),
        "home_team": candidate.get("home_team", ""),
        "away_team": candidate.get("away_team", ""),
        "provider_home_id": candidate.get("provider_home_id", ""),
        "provider_away_id": candidate.get("provider_away_id", ""),
        "provider_status": "",
        "provider_kickoff_unix": "",
        "retrieved_utc": retrieved_utc,
        "identity_verification": "NOT_VERIFIED",
        "actuals_status": status,
        "home_goals_actual": "",
        "away_goals_actual": "",
        "total_goals_actual": "",
        "match_result_actual": "",
        "btts_actual": "",
        "source": "FootyStats Match Details API",
        "pre_match_features_used": False,
        "production_prediction_eligible": False,
        "reason": reason,
    }


def run() -> dict:
    period = read_json(PERIOD)
    expected_period_id=f"OMI-{period.get('report_start_date')}_{period.get('report_end_date')}"
    if (
        period.get("status") != "LOCKED"
        or period.get("provider") != "FootyStats"
        or period.get("governed_leagues") != 50
        or period.get("provider_dispatch_allowed") is not True
        or period.get("period_id") != expected_period_id
    ):
        raise SystemExit("HISTORICAL_RESULTS_BLOCKED_REPORT_PERIOD_OR_DISPATCH_LOCK")

    reservation_id = os.environ.get("FOOTYSTATS_BUDGET_RESERVATION_ID", "").strip()
    coordinator_run_id = os.environ.get("FOOTYSTATS_BUDGET_COORDINATOR_RUN_ID", "").strip()
    api_key = os.environ.get("FOOTYSTATS_API_KEY", "").strip()
    if not reservation_id or not coordinator_run_id or not api_key:
        raise SystemExit("HISTORICAL_RESULTS_BLOCKED_BUDGET_IDENTITY_OR_PROVIDER_SECRET_MISSING")

    candidates = read_csv(CANDIDATES)
    candidate_manifest = read_json(CANDIDATE_MANIFEST)
    candidate_bytes = CANDIDATES.read_bytes()
    if hashlib.sha256(candidate_bytes).hexdigest() != candidate_manifest.get("candidate_csv_sha256"):
        raise SystemExit("HISTORICAL_RESULTS_BLOCKED_CANDIDATE_CSV_HASH_MISMATCH")
    validate_historical_candidates(candidates, candidate_manifest, period)

    client = BudgetedFootyStatsClient(
        reservation_id,
        coordinator_run_id,
        workflow_name=os.environ.get("GITHUB_WORKFLOW", "Oracle Historical Results Snapshot"),
    )

    retrieved_start = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    results = []
    try:
        for candidate in candidates:
            fixture_id = str(candidate["fixture_id"]).strip()
            url = "https://api.football-data-api.com/match?" + urlencode({
                "key": api_key,
                "match_id": fixture_id,
            })
            request = Request(url, headers={"User-Agent": "Project-Oracle-Historical-Results/1.0"})
            retrieved = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
            try:
                with client.urlopen(request, timeout=45) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                detail = response_detail(payload)
                retrieved = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
                results.append(verify_match_detail(candidate, detail, retrieved))
            except HTTPError as exc:
                if exc.code in (401, 403):
                    raise SystemExit(f"HISTORICAL_RESULTS_BLOCKED_PROVIDER_AUTH_HTTP_{exc.code}")
                results.append(failure_row(candidate, "RETRIEVAL_FAILED", f"PROVIDER_HTTP_{exc.code}", retrieved))
            except Exception as exc:
                reason = str(exc)
                if "IDENTITY_MISMATCH" in reason or "TEAM_ID_MISMATCH" in reason or "SEASON_ID_MISMATCH" in reason or "KICKOFF_MISMATCH" in reason:
                    status = "IDENTITY_MISMATCH"
                elif "NOT_RETRIEVED_POST_KICKOFF" in reason:
                    status = "IDENTITY_MISMATCH"
                else:
                    status = "RETRIEVAL_FAILED"
                results.append(failure_row(candidate, status, reason[:240], retrieved))
    finally:
        client.close()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=RESULT_FIELDS)
        writer.writeheader()
        writer.writerows(results)

    statuses = {}
    for row in results:
        status = str(row.get("actuals_status") or "UNKNOWN")
        statuses[status] = statuses.get(status, 0) + 1

    result_ids = [str(row.get("fixture_id") or "") for row in results]
    candidate_ids = [str(row.get("fixture_id") or "") for row in candidates]
    if result_ids != candidate_ids:
        raise SystemExit("HISTORICAL_RESULTS_BLOCKED_OUTPUT_FIXTURE_ID_ORDER_OR_COUNT")
    result_sha = hashlib.sha256(OUT_CSV.read_bytes()).hexdigest()
    manifest = {
        "status": "RESULTS_CAPTURED",
        "report_period_id": period["period_id"],
        "window_start": period["report_start_date"],
        "window_end": period["report_end_date"],
        "governed_leagues": 50,
        "provider": "FootyStats",
        "candidate_manifest_sha256": hashlib.sha256(CANDIDATE_MANIFEST.read_bytes()).hexdigest(),
        "candidate_csv_sha256": hashlib.sha256(candidate_bytes).hexdigest(),
        "candidate_fixture_rows": len(candidates),
        "result_rows": len(results),
        "unique_fixture_ids": len(set(result_ids)),
        "fixture_id_set_sha256": fixture_id_hash(result_ids),
        "result_csv_sha256": result_sha,
        "retrieval_started_utc": retrieved_start,
        "retrieval_completed_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "provider_attempts": client.attempt_count,
        "global_budget_reservation_id": reservation_id,
        "coordinator_run_id": coordinator_run_id,
        "status_counts": statuses,
        "verified_actuals": statuses.get("VERIFIED_ACTUALS", 0),
        "not_completed": statuses.get("NOT_COMPLETED", 0),
        "unresolved_rows": statuses.get("IDENTITY_MISMATCH", 0) + statuses.get("RETRIEVAL_FAILED", 0) + statuses.get("ACTUALS_MISSING", 0),
        "pre_match_features_included": False,
        "pre_match_features_used": False,
        "production_prediction_eligible": False,
        "release_ready": not any(statuses.get(value, 0) for value in ("IDENTITY_MISMATCH", "RETRIEVAL_FAILED", "ACTUALS_MISSING")),
        "result_source": "FootyStats Match Details API",
    }
    OUT_MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    if not manifest["release_ready"]:
        raise SystemExit("HISTORICAL_RESULTS_BLOCKED_UNRESOLVED_ROWS")
    return manifest


if __name__ == "__main__":
    run()
