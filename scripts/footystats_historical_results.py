"""Exact-identity and post-kickoff verification for historical OMI fixtures.

This module deliberately handles only schedule identity and final results. It
must never expose or construct pre-match feature values from post-kickoff data.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone


def parse_utc(value: object, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_MISSING_{field.upper()}")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_INVALID_{field.upper()}") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_NAIVE_{field.upper()}")
    return result.astimezone(timezone.utc)


def normalized(value: object) -> str:
    return "".join(ch.lower() for ch in str(value or "").strip() if ch.isalnum())


def fixture_id_hash(ids: list[str]) -> str:
    return hashlib.sha256("\n".join(sorted(ids)).encode("utf-8")).hexdigest()


def validate_historical_candidates(rows: list[dict], manifest: dict, period: dict) -> None:
    expected_period = str(period.get("period_id") or "")
    if period.get("status") != "LOCKED" or not expected_period:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_REPORT_PERIOD_NOT_LOCKED")
    if manifest.get("status") != "CANDIDATES_CAPTURED":
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_CANDIDATE_MANIFEST_STATUS")
    if manifest.get("report_period_id") != expected_period:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_REPORT_PERIOD_MISMATCH")
    if manifest.get("window_start") != period.get("report_start_date") or manifest.get("window_end") != period.get("report_end_date"):
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_WINDOW_MISMATCH")
    if manifest.get("governed_leagues") != 50 or manifest.get("provider") != "FootyStats":
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_PROVIDER_OR_UNIVERSE")
    if manifest.get("pre_match_features_included") is not False or manifest.get("results_verified") is not False:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_CANDIDATE_LANE_CONTAMINATION")
    if manifest.get("exact_fixture_id_required") is not True or manifest.get("home_away_order_preserved") is not True:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_IDENTITY_CONTRACT")
    if manifest.get("season_id_required") is not True or manifest.get("kickoff_utc_required") is not True:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_SEASON_OR_KICKOFF_CONTRACT")

    generated = parse_utc(manifest.get("as_of_utc"), "candidate_as_of_utc")
    start = str(period.get("report_start_date") or "")
    end = str(period.get("report_end_date") or "")
    if not start or not end or end < start:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_PERIOD_DATES")

    ids = []
    for row in rows:
        fixture_id = str(row.get("fixture_id") or "").strip()
        if not fixture_id:
            raise ValueError("HISTORICAL_RESULTS_BLOCKED_BLANK_FIXTURE_ID")
        ids.append(fixture_id)
        if row.get("identity_status") != "EXACT_PROVIDER_FIXTURE_ID":
            raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_FIXTURE_IDENTITY:{fixture_id}")
        if row.get("provider") != "FootyStats":
            raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_PROVIDER:{fixture_id}")
        required = (
            "home_team", "away_team", "league_code", "league_season_id",
            "provider_home_id", "provider_away_id", "date", "kickoff_utc",
        )
        if any(not str(row.get(field) or "").strip() for field in required):
            raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_INCOMPLETE_EXACT_IDENTITY:{fixture_id}")
        if str(row["date"]) < start or str(row["date"]) > end:
            raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_OUT_OF_WINDOW:{fixture_id}")
        kickoff = parse_utc(row["kickoff_utc"], f"{fixture_id}_kickoff_utc")
        if kickoff.date().isoformat() != row["date"]:
            raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_DATE_KICKOFF_MISMATCH:{fixture_id}")
        if kickoff > generated:
            raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_FUTURE_FIXTURE_IN_PAST_LANE:{fixture_id}")
    if len(ids) != len(set(ids)):
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_DUPLICATE_FIXTURE_IDS")
    if len(rows) != int(manifest.get("candidate_rows", -1)):
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_CANDIDATE_ROW_COUNT")
    if len(ids) != int(manifest.get("unique_fixture_ids", -1)):
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_CANDIDATE_ID_COUNT")
    if fixture_id_hash(ids) != manifest.get("fixture_id_set_sha256"):
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_CANDIDATE_ID_HASH")


def _integer_goal(value: object, field: str) -> int:
    if isinstance(value, bool) or value in (None, ""):
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_MISSING_SCORE:{field}")
    try:
        number = float(str(value).strip())
    except (TypeError, ValueError) as exc:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_INVALID_SCORE:{field}") from exc
    if not number.is_integer() or number < 0:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_INVALID_SCORE:{field}")
    return int(number)


def _provider_epoch(detail: dict) -> int:
    value = detail.get("date_unix")
    if value in (None, ""):
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_PROVIDER_KICKOFF_MISSING")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_PROVIDER_KICKOFF_INVALID") from exc
    if not number.is_integer():
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_PROVIDER_KICKOFF_INVALID")
    return int(number)


def verify_match_detail(candidate: dict, detail: dict, retrieved_utc: str) -> dict:
    """Verify exact match identity and final score; return result-only values."""
    fixture_id = str(candidate.get("fixture_id") or "").strip()
    retrieved = parse_utc(retrieved_utc, "retrieved_utc")
    kickoff = parse_utc(candidate.get("kickoff_utc"), f"{fixture_id}_kickoff_utc")
    if not fixture_id:
        raise ValueError("HISTORICAL_RESULTS_BLOCKED_BLANK_FIXTURE_ID")
    if retrieved <= kickoff:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_RESULT_NOT_RETRIEVED_POST_KICKOFF:{fixture_id}")

    detail_id = str(detail.get("id") or detail.get("match_id") or detail.get("fixture_id") or "").strip()
    if detail_id != fixture_id:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_FIXTURE_ID_MISMATCH:{fixture_id}")

    home_id = str(detail.get("homeID") or detail.get("home_team_id") or "").strip()
    away_id = str(detail.get("awayID") or detail.get("away_team_id") or "").strip()
    if home_id != str(candidate.get("provider_home_id") or "").strip():
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_HOME_TEAM_ID_MISMATCH:{fixture_id}")
    if away_id != str(candidate.get("provider_away_id") or "").strip():
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_AWAY_TEAM_ID_MISMATCH:{fixture_id}")

    season_id = str(
        detail.get("competition_id")
        or detail.get("season_id")
        or detail.get("league_season_id")
        or ""
    ).strip()
    if season_id != str(candidate.get("league_season_id") or "").strip():
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_LEAGUE_SEASON_ID_MISMATCH:{fixture_id}")

    provider_kickoff_unix = _provider_epoch(detail)
    candidate_kickoff_unix = int(kickoff.timestamp())
    if provider_kickoff_unix != candidate_kickoff_unix:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_KICKOFF_MISMATCH:{fixture_id}")

    provider_date = datetime.fromtimestamp(provider_kickoff_unix, tz=timezone.utc).date().isoformat()
    if provider_date != str(candidate.get("date") or ""):
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_KICKOFF_DATE_MISMATCH:{fixture_id}")

    status = str(detail.get("status") or "").strip().lower()
    base = {
        "fixture_id": fixture_id,
        "date": candidate["date"],
        "kickoff_utc": candidate["kickoff_utc"],
        "league_code": candidate["league_code"],
        "league_season_id": candidate["league_season_id"],
        "home_team": candidate["home_team"],
        "away_team": candidate["away_team"],
        "provider_home_id": candidate["provider_home_id"],
        "provider_away_id": candidate["provider_away_id"],
        "provider_status": status,
        "provider_kickoff_unix": provider_kickoff_unix,
        "retrieved_utc": retrieved.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "identity_verification": "EXACT_FIXTURE_HOME_AWAY_SEASON_KICKOFF_MATCH",
        "source": "FootyStats Match Details API",
        "pre_match_features_used": False,
        "production_prediction_eligible": False,
        "reason": "",
        "home_goals_actual": "",
        "away_goals_actual": "",
        "total_goals_actual": "",
        "match_result_actual": "",
        "btts_actual": "",
    }

    if status != "complete":
        base.update({
            "actuals_status": "NOT_COMPLETED",
            "reason": "Provider match status is not final complete.",
        })
        return base

    try:
        home = _integer_goal(
            next((detail.get(key) for key in ("homeGoalCount", "home_goals", "homeGoals", "home_score") if detail.get(key) not in (None, "")), None),
            "home_goals",
        )
        away = _integer_goal(
            next((detail.get(key) for key in ("awayGoalCount", "away_goals", "awayGoals", "away_score") if detail.get(key) not in (None, "")), None),
            "away_goals",
        )
    except ValueError as exc:
        base.update({
            "actuals_status": "ACTUALS_MISSING",
            "identity_verification": "EXACT_FIXTURE_HOME_AWAY_SEASON_KICKOFF_MATCH",
            "reason": str(exc),
        })
        return base

    total = home + away
    supplied_total = next(
        (detail.get(key) for key in ("totalGoalCount", "overallGoalCount", "total_goals") if detail.get(key) not in (None, "")),
        None,
    )
    if supplied_total not in (None, "") and _integer_goal(supplied_total, "total_goals") != total:
        raise ValueError(f"HISTORICAL_RESULTS_BLOCKED_TOTAL_GOALS_MISMATCH:{fixture_id}")

    base.update({
        "actuals_status": "VERIFIED_ACTUALS",
        "home_goals_actual": home,
        "away_goals_actual": away,
        "total_goals_actual": total,
        "match_result_actual": "HOME" if home > away else "AWAY" if away > home else "DRAW",
        "btts_actual": "YES" if home > 0 and away > 0 else "NO",
        "reason": "",
    })
    return base
