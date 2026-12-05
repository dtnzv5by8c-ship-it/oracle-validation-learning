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
    """Return verified exact-fixture results with date-confirmed provider kickoff.

    The canonical spine stores the scheduled kickoff. A provider's verified actual
    kickoff may move within the same UTC match date (for example, a delayed start).
    Admission therefore requires exact Fixture ID/team/league/date identity,
    MATCH_DATE_CONFIRMED chronology, provider kickoff UTC date equal to fixture date,
    and actual-result retrieval strictly after the provider's actual kickoff.
    Cross-date records remain blocked.

    Results are written exclusively to actual-results fields. Rows outside the
    cohort and unverified/incomplete actual rows are ignored.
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
        if _norm(source.get("kickoff_chronology_status")) != "MATCH_DATE_CONFIRMED":
            raise ValueError(f"OMI_ACTUALS_BLOCKED_KICKOFF_CHRONOLOGY:{fixture_id}")
        if _norm(source.get("source")) != "FootyStats Match Details API":
            raise ValueError(f"OMI_ACTUALS_BLOCKED_SOURCE_NOT_APPROVED:{fixture_id}")

        identity_fields = ("date", "league_code", "home_team", "away_team")
        for field in identity_fields:
            if _norm(source.get(field)) != _norm(fixture.get(field)):
                raise ValueError(f"OMI_ACTUALS_BLOCKED_FIXTURE_IDENTITY_MISMATCH:{fixture_id}:{field}")

        scheduled_kickoff = _utc(fixture.get("kickoff_utc"), f"{fixture_id}.kickoff_utc")
        try:
            provider_kickoff = datetime.fromtimestamp(int(_norm(source.get("provider_kickoff_unix"))), tz=timezone.utc)
        except (TypeError, ValueError, OverflowError, OSError):
            raise ValueError(f"OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_INVALID:{fixture_id}") from None

        fixture_date = _norm(fixture.get("date"))
        provider_date = provider_kickoff.date().isoformat()
        declared_provider_date = _norm(source.get("provider_kickoff_utc_date"))
        if (
            not fixture_date
            or provider_date != fixture_date
            or declared_provider_date != fixture_date
        ):
            raise ValueError(f"OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_DATE_MISMATCH:{fixture_id}")

        # Same-date delayed starts are valid only under MATCH_DATE_CONFIRMED
        # chronology plus exact Fixture ID/team/league/date identity. Validate
        # result retrieval against the provider's actual kickoff, not the
        # scheduled kickoff stored in the canonical fixture spine.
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
            "_actuals_scheduled_kickoff_utc": scheduled_kickoff.isoformat(),
            "_actuals_provider_kickoff_utc": provider_kickoff.isoformat(),
            "_actuals_kickoff_alignment_status": (
                "EXACT_SCHEDULED_KICKOFF_MATCH"
                if abs((provider_kickoff - scheduled_kickoff).total_seconds()) <= 1
                else "SAME_UTC_DATE_DELAYED_KICKOFF_CONFIRMED"
            ),
            "_actuals_kickoff_offset_seconds": int((provider_kickoff - scheduled_kickoff).total_seconds()),
            "_actuals_retrieved_utc": retrieved.isoformat(),
        }
    return admitted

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
