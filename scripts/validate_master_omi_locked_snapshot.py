#!/usr/bin/env python3
"""Requalify the pinned 4-16 Dec 2026 OMI snapshot for a safe Excel-only re-export.

This does not refresh data or relabel the snapshot as live. It proves that the exact
locked cohort and each stored direct provider value are still backed by the original
pre-kickoff capture. Any changed source blob fails closed.
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping

ROOT = Path(__file__).resolve().parents[1]
PERIOD_ID = "OMI-2026-12-04_2026-12-16"
EXPECTED_ROWS = 533
EXPECTED_DIRECT_FIELD_INSTANCES = 38_376
EXPECTED_UNAVAILABLE_FIELD_INSTANCES = 3_198

# Git blob IDs pin the original source generation. A subsequent refresh must use a
# new, explicitly reviewed allow-list; it must never inherit this exception.
PINNED_GIT_BLOBS = {
    "config/master_omi_reporting_period.json": "a47a88a34513cee3abc74eb0bb9bafd797c9ba57",
    "data/fixtures/governed_50league_current.csv": "03489e661c17fd55fdc6ce65c235afe139f4d071",
    "data/fixtures/governed_50league_current_manifest.json": "9d7018fadc78bfb97483e8b8bc8c8bf209d6478a",
    "database/current_prematch_team_state.csv": "282fbb58f8d28d2cc00ee3dd89375399d308e1c9",
    "data/current_team_state_manifest.json": "f5ed67e74083f7550f81c711c89b1979bf6f77ed",
    "oracle_upcoming_50/footystats_market_intelligence.csv": "8aef620b1a6b1f236d45c49eef11b7f4ffabcd95",
    "recovery/fixtures/current/intelligence/footystats_match_potential_cache.csv": "c50c20a28aecc8201e70014d818279fa277c929c",
    "recovery/fixtures/current/intelligence/footystats_match_potential_cache_manifest.json": "1f643e8a9555a14b09f4c34756fbe9d3aaaa0eb9",
}


def git_blob_sha1(raw: bytes) -> str:
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return hashlib.sha1(header + raw).hexdigest()


def parse_utc(value: object, label: str) -> datetime:
    raw = str(value or "").strip()
    if not raw:
        raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_MISSING_TIMESTAMP:{label}")
    parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_TIMEZONE_NAIVE:{label}")
    return parsed


def require_before_kickoff(value: object, kickoff: datetime, label: str) -> None:
    timestamp = parse_utc(value, label)
    if not timestamp < kickoff:
        raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_NON_PREMATCH_TIMESTAMP:{label}")


def validate_exact_fixture_ids(expected: Iterable[str], actual: Iterable[str], label: str) -> None:
    expected_list = [str(x).strip() for x in expected]
    actual_list = [str(x).strip() for x in actual]
    if not expected_list or len(expected_list) != len(set(expected_list)):
        raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_EXPECTED_IDS_INVALID:{label}")
    if len(actual_list) != len(set(actual_list)) or set(actual_list) != set(expected_list):
        raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_FIXTURE_ID_PARITY:{label}")


def _read_json(root: Path, relative: str) -> dict:
    return json.loads((root / relative).read_text(encoding="utf-8"))


def _read_csv(root: Path, relative: str) -> list[dict[str, str]]:
    with (root / relative).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def validate_post_match_actuals(
    spine_rows: list[dict[str, str]],
    actual_rows: list[dict[str, str]],
    now_utc: datetime | None = None,
) -> dict:
    """Validate the mutable post-match actuals lane independently of pre-match pins.

    The actuals CSV is expected to evolve as fixtures finish. It is therefore not
    part of the immutable pre-kickoff Git-blob allow-list. Exact current-cohort
    row parity, uniqueness, governance flags and the existing post-kickoff
    admission rules are checked on every export instead.
    """
    spine_ids = [str(row.get("fixture_id") or "").strip() for row in spine_rows]
    if not spine_ids or any(not value for value in spine_ids) or len(spine_ids) != len(set(spine_ids)):
        raise ValueError("LOCKED_SNAPSHOT_BLOCKED_ACTUALS_SPINE_IDS_INVALID")
    cohort = set(spine_ids)

    relevant = [
        row for row in actual_rows
        if str(row.get("provider_fixture_id") or "").strip() in cohort
    ]
    actual_ids = [str(row.get("provider_fixture_id") or "").strip() for row in relevant]
    if len(actual_ids) != len(set(actual_ids)) or set(actual_ids) != cohort:
        raise ValueError(
            "LOCKED_SNAPSHOT_BLOCKED_ACTUALS_FIXTURE_ID_PARITY:"
            f"spine={len(cohort)}:actual_rows={len(actual_ids)}:"
            f"unique_actual_ids={len(set(actual_ids))}"
        )

    for row in relevant:
        fixture_id = str(row.get("provider_fixture_id") or "").strip()
        if str(row.get("production_model_logic_changed") or "").strip().upper() != "FALSE":
            raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_ACTUALS_PRODUCTION_FLAG:{fixture_id}")
        if str(row.get("master_omi_a_et_changed") or "").strip().upper() != "FALSE":
            raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_ACTUALS_A_ET_FLAG:{fixture_id}")
        status = str(row.get("actuals_status") or "").strip()
        if status not in {"VERIFIED_ACTUALS", "NOT_COMPLETED"}:
            raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_ACTUALS_STATUS:{fixture_id}:{status}")

    # Reuse the existing strict exact-ID, teams/league/date, provider kickoff,
    # source, score arithmetic and retrieval-after-actual-kickoff admission gate.
    from scripts.master_omi_actuals import verified_actuals_by_fixture

    admitted = verified_actuals_by_fixture(spine_rows, relevant, now_utc=now_utc)
    delayed = sum(
        1 for row in admitted.values()
        if row.get("_actuals_kickoff_alignment_status") == "SAME_UTC_DATE_DELAYED_KICKOFF_CONFIRMED"
    )
    return {
        "status": "PASS",
        "mode": "MUTABLE_POST_MATCH_SOURCE_REVALIDATED",
        "current_cohort_rows": len(relevant),
        "verified_actuals_rows": len(admitted),
        "not_completed_or_unverified_rows": len(relevant) - len(admitted),
        "same_utc_date_delayed_kickoffs": delayed,
        "content_hash_is_not_a_pre_match_snapshot_pin": True,
    }


def validate_locked_snapshot(root: Path = ROOT, verify_git_blobs: bool = True) -> dict:
    if verify_git_blobs:
        for relative, expected_sha in PINNED_GIT_BLOBS.items():
            path = root / relative
            if not path.is_file():
                raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_SOURCE_MISSING:{relative}")
            actual_sha = git_blob_sha1(path.read_bytes())
            if actual_sha != expected_sha:
                raise ValueError(
                    f"LOCKED_SNAPSHOT_BLOCKED_SOURCE_BLOB_CHANGED:{relative}:"
                    f"expected={expected_sha}:actual={actual_sha}"
                )

    period = _read_json(root, "config/master_omi_reporting_period.json")
    spine_manifest = _read_json(root, "data/fixtures/governed_50league_current_manifest.json")
    team_manifest = _read_json(root, "data/current_team_state_manifest.json")

    for label, actual in (
        ("period.config", period.get("period_id")),
        ("spine.manifest", spine_manifest.get("report_period_id")),
        ("team_state.manifest", team_manifest.get("report_period_id")),
    ):
        if actual != PERIOD_ID:
            raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_PERIOD_MISMATCH:{label}:{actual}")
    if period.get("status") != "LOCKED" or period.get("api_request_ceiling") != 500:
        raise ValueError("LOCKED_SNAPSHOT_BLOCKED_PERIOD_CONFIG_INVALID")
    if (
        spine_manifest.get("report_period_status") != "LOCKED"
        or spine_manifest.get("window_start") != "2026-12-04"
        or spine_manifest.get("window_end") != "2026-12-16"
        or spine_manifest.get("governed_leagues") != 50
        or spine_manifest.get("fixture_rows") != EXPECTED_ROWS
        or spine_manifest.get("unique_provider_fixture_ids") != EXPECTED_ROWS
        or spine_manifest.get("api_requests_used") != 317
        or spine_manifest.get("api_request_ceiling") != 500
        or spine_manifest.get("pre_match_only") is not True
        or spine_manifest.get("private_repository_used") is not False
        or spine_manifest.get("fuzzy_matching_used") is not False
        or spine_manifest.get("historical_fallback_used") is not False
    ):
        raise ValueError("LOCKED_SNAPSHOT_BLOCKED_SPINE_MANIFEST_INVALID")
    if (
        team_manifest.get("status") != "PASS"
        or team_manifest.get("governed_leagues") != 50
        or team_manifest.get("rows") != EXPECTED_ROWS
        or team_manifest.get("unique_fixture_ids") != EXPECTED_ROWS
        or team_manifest.get("strict_pre_kickoff") is not True
        or team_manifest.get("fuzzy_matching_used") is not False
        or team_manifest.get("historical_fallback_used") is not False
    ):
        raise ValueError("LOCKED_SNAPSHOT_BLOCKED_TEAM_STATE_MANIFEST_INVALID")

    spine = _read_csv(root, "data/fixtures/governed_50league_current.csv")
    team_state = _read_csv(root, "database/current_prematch_team_state.csv")
    mi = _read_csv(root, "oracle_upcoming_50/footystats_market_intelligence.csv")
    actuals_rows = _read_csv(root, "recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv")
    actuals_validation = validate_post_match_actuals(spine, actuals_rows)
    ids = [row.get("fixture_id", "").strip() for row in spine]
    if len(spine) != EXPECTED_ROWS or len(set(ids)) != EXPECTED_ROWS:
        raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_SPINE_ROW_COUNT:{len(spine)}")
    if len({row.get("league_season_id", "") for row in spine}) != 39:
        raise ValueError("LOCKED_SNAPSHOT_BLOCKED_SEASON_COVERAGE")
    validate_exact_fixture_ids(ids, (row.get("fixture_id", "") for row in team_state), "team_state")
    validate_exact_fixture_ids(ids, (row.get("fixture_id", "") for row in mi), "footystats_mi")

    spine_by_id = {row["fixture_id"].strip(): row for row in spine}
    state_by_id = {row["fixture_id"].strip(): row for row in team_state}
    mi_by_id = {row["fixture_id"].strip(): row for row in mi}

    for fixture_id, source in spine_by_id.items():
        kickoff = parse_utc(source.get("kickoff_utc"), f"{fixture_id}.kickoff")
        if not ("2026-12-04" <= str(source.get("date", "")) <= "2026-12-16"):
            raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_FIXTURE_OUTSIDE_WINDOW:{fixture_id}")
        state = state_by_id[fixture_id]
        current = mi_by_id[fixture_id]
        for field in ("kickoff_utc",):
            if state.get(field) != source.get(field) or current.get(field) != source.get(field):
                raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_KICKOFF_IDENTITY:{fixture_id}:{field}")
        for field in ("home_team", "away_team", "league_season_id", "provider_home_id", "provider_away_id"):
            if state.get(field) != source.get(field) or current.get(field) != source.get(field):
                raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_FIXTURE_IDENTITY:{fixture_id}:{field}")
        if current.get("identity_status") != "EXACT_PROVIDER_FIXTURE_ID":
            raise ValueError(f"LOCKED_SNAPSHOT_BLOCKED_MI_IDENTITY_STATUS:{fixture_id}")
        for field in (
            "state_pit_cutoff_utc", "state_max_time_utc", "history_retrieved_utc",
            "home_last5_cutoff_utc", "away_last5_cutoff_utc",
            "home_venue_cutoff_utc", "away_venue_cutoff_utc",
        ):
            require_before_kickoff(state.get(field), kickoff, f"{fixture_id}.{field}")
        require_before_kickoff(current.get("footystats_snapshot_utc"), kickoff, f"{fixture_id}.footystats_snapshot_utc")

    cutoff_fields = [key for key in mi[0] if key.endswith("_snapshot_cutoff_utc")]
    direct_instances = 0
    unavailable_instances = 0
    for fixture_id, row in mi_by_id.items():
        kickoff = parse_utc(row.get("kickoff_utc"), f"{fixture_id}.kickoff")
        for cutoff_field in cutoff_fields:
            prefix = cutoff_field[:-len("_snapshot_cutoff_utc")]
            status = str(row.get(prefix + "_status") or "").strip()
            if status == "DIRECT_PROVIDER":
                direct_instances += 1
                require_before_kickoff(row.get(cutoff_field), kickoff, f"{fixture_id}.{cutoff_field}")
                require_before_kickoff(
                    row.get(prefix + "_snapshot_retrieved_utc"),
                    kickoff,
                    f"{fixture_id}.{prefix}_snapshot_retrieved_utc",
                )
            elif status in {"PROVIDER_FIELD_MISSING", "UNAVAILABLE", "UNAVAILABLE_SOURCE_SCHEMA"}:
                unavailable_instances += 1
    if direct_instances != EXPECTED_DIRECT_FIELD_INSTANCES:
        raise ValueError(
            f"LOCKED_SNAPSHOT_BLOCKED_DIRECT_FIELD_COUNT:{direct_instances}:"
            f"expected={EXPECTED_DIRECT_FIELD_INSTANCES}"
        )
    if unavailable_instances != EXPECTED_UNAVAILABLE_FIELD_INSTANCES:
        raise ValueError(
            f"LOCKED_SNAPSHOT_BLOCKED_UNAVAILABLE_FIELD_COUNT:{unavailable_instances}:"
            f"expected={EXPECTED_UNAVAILABLE_FIELD_INSTANCES}"
        )

    id_sha = hashlib.sha256("\n".join(sorted(ids)).encode("utf-8")).hexdigest()
    if id_sha != team_manifest.get("fixture_id_set_sha256"):
        raise ValueError("LOCKED_SNAPSHOT_BLOCKED_FIXTURE_ID_SET_HASH")
    return {
        "status": "PASS",
        "mode": "LOCKED_HISTORICAL_PREMATCH_SNAPSHOT_REUSE",
        "report_period_id": PERIOD_ID,
        "fixture_rows": len(spine),
        "governed_leagues": 50,
        "league_season_ids": 39,
        "direct_provider_field_instances": direct_instances,
        "explicit_unavailable_field_instances": unavailable_instances,
        "fixture_id_set_sha256": id_sha,
        "post_match_actuals_validation": actuals_validation,
        "live_freshness_claim": False,
    }


if __name__ == "__main__":
    print(json.dumps(validate_locked_snapshot(), indent=2, sort_keys=True))
