"""Exact Fixture-ID admission of verified post-match results into actuals-only columns."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable, Mapping


def _norm(value: object) -> str:
    return str(value or "").strip()


def _utc(value: object, field: str) -> datetime:
    raw = _norm(value)
    if not raw:
        raise ValueError(f"OMI_ACTUALS_BLOCKED_MISSING_TIMESTAMP:{field}")
    parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"OMI_ACTUALS_BLOCKED_TIMEZONE_NAIVE:{field}")
    return parsed.astimezone(timezone.utc)


def _goal(value: object, field: str) -> int:
    raw = _norm(value)
    try:
        result = int(raw)
    except (TypeError, ValueError):
        raise ValueError(f"OMI_ACTUALS_BLOCKED_INVALID_GOAL_COUNT:{field}:{raw}") from None
    if result < 0 or str(result) != raw:
        raise ValueError(f"OMI_ACTUALS_BLOCKED_INVALID_GOAL_COUNT:{field}:{raw}")
    return result


def verified_actuals_by_fixture(
    spine_rows: Iterable[Mapping[str, object]],
    actual_rows: Iterable[Mapping[str, object]],
    now_utc: datetime | None = None,
) -> dict[str, dict[str, object]]:
    """Return only verified results whose fixture ID, match identity and kickoff match exactly.

    Results are written exclusively to the report's actual-results columns. The function
    intentionally skips verified source rows outside this report cohort and ignores
    unverified/incomplete actual rows.
    """
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    spine = {}
    for row in spine_rows:
        fixture_id = _norm(row.get("fixture_id"))
        if not fixture_id or fixture_id in spine:
            raise ValueError(f"OMI_ACTUALS_BLOCKED_SPINE_FIXTURE_ID_INVALID:{fixture_id}")
        spine[fixture_id] = row

    admitted: dict[str, dict[str, object]] = {}
    for source in actual_rows:
        fixture_id = _norm(source.get("provider_fixture_id"))
        if not fixture_id or fixture_id not in spine:
            continue
        if _norm(source.get("actuals_status")) != "VERIFIED_ACTUALS":
            continue
        if fixture_id in admitted:
            raise ValueError(f"OMI_ACTUALS_BLOCKED_DUPLICATE_VERIFIED_ACTUALS:{fixture_id}")

        fixture = spine[fixture_id]
        if _norm(source.get("provider_status")).lower() != "complete":
            raise ValueError(f"OMI_ACTUALS_BLOCKED_PROVIDER_MATCH_NOT_COMPLETE:{fixture_id}")
        if _norm(source.get("kickoff_chronology_status")) != "EXACT_KICKOFF_CONFIRMED":
            raise ValueError(f"OMI_ACTUALS_BLOCKED_KICKOFF_CHRONOLOGY:{fixture_id}")
        if _norm(source.get("source")) != "FootyStats Match Details API":
            raise ValueError(f"OMI_ACTUALS_BLOCKED_SOURCE_NOT_APPROVED:{fixture_id}")

        identity_fields = (
            "date", "league_code", "home_team", "away_team",
            "league_season_id", "provider_home_id", "provider_away_id",
        )
        for field in identity_fields:
            if _norm(source.get(field)) != _norm(fixture.get(field)):
                raise ValueError(f"OMI_ACTUALS_BLOCKED_FIXTURE_IDENTITY_MISMATCH:{fixture_id}:{field}")
        if _norm(source.get("provider_competition_id")) != _norm(fixture.get("league_season_id")):
            raise ValueError(f"OMI_ACTUALS_BLOCKED_FIXTURE_IDENTITY_MISMATCH:{fixture_id}:provider_competition_id")

        kickoff = _utc(fixture.get("kickoff_utc"), f"{fixture_id}.kickoff_utc")
        provider_kickoff = _utc(source.get("provider_kickoff_utc"), f"{fixture_id}.provider_kickoff_utc")
        if provider_kickoff != kickoff:
            raise ValueError(f"OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:{fixture_id}")
        try:
            provider_kickoff_unix = int(_norm(source.get("provider_kickoff_unix")))
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_INVALID:{fixture_id}") from None
        if int(provider_kickoff.timestamp()) != provider_kickoff_unix:
            raise ValueError(f"OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:{fixture_id}")

        retrieved = _utc(source.get("retrieved_utc"), f"{fixture_id}.retrieved_utc")
        if not provider_kickoff < retrieved <= now:
            raise ValueError(f"OMI_ACTUALS_BLOCKED_RESULT_RETRIEVAL_CHRONOLOGY:{fixture_id}")

        home = _goal(source.get("home_goals_actual"), f"{fixture_id}.home_goals_actual")
        away = _goal(source.get("away_goals_actual"), f"{fixture_id}.away_goals_actual")
        total = home + away
        if _goal(source.get("total_goals_actual"), f"{fixture_id}.total_goals_actual") != total:
            raise ValueError(f"OMI_ACTUALS_BLOCKED_TOTAL_GOALS_MISMATCH:{fixture_id}")
        expected_btts = "YES" if home > 0 and away > 0 else "NO"
        if _norm(source.get("btts_actual")).upper() != expected_btts:
            raise ValueError(f"OMI_ACTUALS_BLOCKED_BTTS_MISMATCH:{fixture_id}")

        result = "HOME" if home > away else "AWAY" if away > home else "DRAW"
        admitted[fixture_id] = {
            "Actual Home Goals": home,
            "Actual Away Goals": away,
            "Actual Total Goals": total,
            "Actual Match Result": result,
            "Actual BTTS": expected_btts,
            "Actual Over 1.5": "YES" if total > 1 else "NO",
            "Actual Over 2.5": "YES" if total > 2 else "NO",
            "Actual Under 4.5": "YES" if total < 5 else "NO",
            "Actual Settlement Status": "SETTLED",
            "Actual Results Source": "FootyStats",
            "Actuals / Research Review Status": "ACTUAL VERIFIED",
            "_actuals_source_fixture_id": fixture_id,
            "_actuals_provider_kickoff_utc": provider_kickoff.isoformat(),
            "_actuals_retrieved_utc": retrieved.isoformat(),
        }
    return admitted


def resolve_report_as_of_utc(value: object = None, fallback: datetime | None = None) -> datetime:
    """Resolve one timezone-aware report timestamp for deterministic lifecycle labels."""
    raw = _norm(value)
    if raw:
        try:
            parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("OMI_ACTUALS_BLOCKED_REPORT_AS_OF_INVALID") from None
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("OMI_ACTUALS_BLOCKED_REPORT_AS_OF_TIMEZONE_NAIVE")
        return parsed.astimezone(timezone.utc)
    if fallback is not None:
        if fallback.tzinfo is None or fallback.utcoffset() is None:
            raise ValueError("OMI_ACTUALS_BLOCKED_REPORT_AS_OF_TIMEZONE_NAIVE")
        return fallback.astimezone(timezone.utc)
    return datetime.now(timezone.utc)

def pending_actuals_fields(
    fixture: Mapping[str, object],
    now_utc: datetime | None = None,
) -> dict[str, object]:
    """Return explicit pending states for results not yet verified.

    Actuals are post-match observations, never pre-match model inputs. A fixture
    without a verified final score is pending, not unavailable pre-match evidence.
    """
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    kickoff = _utc(fixture.get("kickoff_utc"), f"{_norm(fixture.get('fixture_id'))}.kickoff_utc")
    if kickoff > now:
        value = "PENDING: FIXTURE_NOT_COMPLETED"
        settlement = "AWAITING_FIXTURE_COMPLETION"
        source = "PENDING: FIXTURE_NOT_COMPLETED"
        review = "PENDING: WAITING_FOR_FINAL_RESULT"
    else:
        value = "PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED"
        settlement = "AWAITING_VERIFIED_FINAL_RESULT"
        source = "PENDING: VERIFIED_FINAL_RESULT_SOURCE_NOT_RECEIVED"
        review = "PENDING: VERIFIED_FINAL_RESULT_AND_SETTLEMENT_JOIN"
    return {
        "Actual Home Goals": value,
        "Actual Away Goals": value,
        "Actual Total Goals": value,
        "Actual Match Result": value,
        "Actual BTTS": value,
        "Actual Over 1.5": value,
        "Actual Over 2.5": value,
        "Actual Under 4.5": value,
        "Actual Settlement Status": settlement,
        "Actual Results Source": source,
        "Actuals / Research Review Status": review,
    }
