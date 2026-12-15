"""Temporal-lane and exact provider-identity rules for governed OMI cohorts."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

HISTORICAL_ACTUALS_ONLY = "HISTORICAL_ACTUALS_ONLY"
FUTURE_PREMATCH = "FUTURE_PREMATCH"
PREMATCH_CAPTURE_UNAVAILABLE = "UNAVAILABLE_NO_PREMATCH_CAPTURE_AFTER_KICKOFF"


def parse_utc(value: Any) -> datetime | None:
    if value in (None, ""):
        return None
    try:
        parsed = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def classify_temporal_lane(kickoff_utc: Any, captured_at_utc: Any) -> str:
    """A fixture at or before capture time is historical; future fixtures may be pre-match."""
    kickoff = parse_utc(kickoff_utc)
    captured = parse_utc(captured_at_utc)
    if kickoff is None or captured is None:
        raise ValueError("OMI_TEMPORAL_LANE_BLOCKED_INVALID_OR_TIMEZONE_NAIVE_TIMESTAMP")
    return FUTURE_PREMATCH if kickoff > captured else HISTORICAL_ACTUALS_ONLY


def prematch_capture_is_valid(kickoff_utc: Any, source_cutoff_utc: Any, retrieved_utc: Any) -> bool:
    """Both the provider data cutoff and retrieval timestamp must precede kickoff."""
    kickoff = parse_utc(kickoff_utc)
    cutoff = parse_utc(source_cutoff_utc)
    retrieved = parse_utc(retrieved_utc)
    return bool(kickoff and cutoff and retrieved and cutoff < kickoff and retrieved < kickoff)


def exact_provider_fixture_identity(fixture: Mapping[str, Any], provider_match: Mapping[str, Any]) -> tuple[bool, str]:
    """Require exact ID, ordered provider team IDs, season ID and kickoff instant."""
    expected_kickoff = parse_utc(fixture.get("kickoff_utc"))
    actual_kickoff_raw = provider_match.get("date_unix")
    try:
        actual_kickoff = datetime.fromtimestamp(float(actual_kickoff_raw), tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        actual_kickoff = None

    checks = (
        ("fixture_id", str(fixture.get("fixture_id") or "").strip(), str(provider_match.get("id") or "").strip()),
        ("provider_home_id", str(fixture.get("provider_home_id") or "").strip(), str(provider_match.get("homeID") or "").strip()),
        ("provider_away_id", str(fixture.get("provider_away_id") or "").strip(), str(provider_match.get("awayID") or "").strip()),
        ("league_season_id", str(fixture.get("league_season_id") or "").strip(), str(provider_match.get("competition_id") or "").strip()),
    )
    for field, expected, actual in checks:
        if not expected or actual != expected:
            return False, f"EXACT_IDENTITY_MISMATCH:{field}"
    if expected_kickoff is None or actual_kickoff is None:
        return False, "EXACT_IDENTITY_MISMATCH:kickoff_utc_missing_or_invalid"
    if actual_kickoff != expected_kickoff:
        return False, "EXACT_IDENTITY_MISMATCH:kickoff_utc"
    return True, "EXACT_PROVIDER_FIXTURE_ID_TEAM_SEASON_AND_KICKOFF"


def unavailable_lane_row(
    fieldnames: Sequence[str],
    fixture: Mapping[str, Any],
    *,
    identity_fields: Sequence[str],
    reason: str = PREMATCH_CAPTURE_UNAVAILABLE,
) -> dict[str, Any]:
    """Create an explicit historical-only row without inventing numeric zeroes."""
    row: dict[str, Any] = {field: "" for field in fieldnames}
    for field in identity_fields:
        if field in row:
            row[field] = fixture.get(field, "")
    for field in fieldnames:
        lowered = field.lower()
        if field.endswith("_status") or lowered in {
            "intelligence_status",
            "home_history_status",
            "away_history_status",
            "last5_status",
            "last3_status",
            "venue_last5_status",
            "h2h_status",
            "pre_match_capture_status",
        }:
            row[field] = reason
        if field in {"temporal_data_lane"}:
            row[field] = HISTORICAL_ACTUALS_ONLY
        if field in {"pre_match_unavailable_reason"}:
            row[field] = reason
        if field in {"post_kickoff_data_used_as_prematch"}:
            row[field] = False
        if field in {"provider", "source_provider"}:
            row[field] = "FootyStats"
        if field == "intelligence_status":
            row[field] = HISTORICAL_ACTUALS_ONLY
    # Provider season/team identities are copied explicitly from the governed spine.
    for field in ("provider_home_id", "provider_away_id", "league_season_id", "fixture_id", "kickoff_utc", "date", "home_team", "away_team", "league_code"):
        if field in row:
            row[field] = fixture.get(field, "")
    return row
