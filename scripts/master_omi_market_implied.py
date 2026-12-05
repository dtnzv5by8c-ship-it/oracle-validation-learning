"""Strict exact-ID, pre-kickoff market-implied 1X2 worksheet builder.

The source is the persisted FootyStats match odds snapshot. These outputs are
market-implied references only; they are not FootyStats historical rates,
Oracle V1.6 probabilities, or betting eligibility decisions.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.comments import Comment


SHEET_NAME = "Market-Implied 1X2"
SOURCE = "FootyStats persisted pre-match decimal odds snapshot"
ODDS_FIELDS = (
    "odds_ft_home_team_win",
    "odds_ft_draw",
    "odds_ft_away_team_win",
)
OUTPUT_HEADERS = (
    "Fixture ID",
    "Fixture Date",
    "Kickoff UTC",
    "League",
    "Fixture",
    "Home Decimal Odds",
    "Draw Decimal Odds",
    "Away Decimal Odds",
    "Market-Implied Home % (No-Vig)",
    "Market-Implied Draw % (No-Vig)",
    "Market-Implied Away % (No-Vig)",
    "Raw Overround %",
    "Source",
    "Source Match ID",
    "Source Retrieved UTC",
    "Status",
    "Reason",
)


def _norm(value: Any) -> str:
    return str(value if value is not None else "").strip()


def _utc(value: Any) -> datetime | None:
    raw = _norm(value)
    if not raw:
        return None
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _decimal_odds(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 1.0 or number > 1000.0:
        return None
    return number


def _unavailable_row(fixture: Mapping[str, Any], reason: str) -> dict[str, Any]:
    return {
        "Fixture ID": _norm(fixture.get("fixture_id")),
        "Fixture Date": _norm(fixture.get("date")),
        "Kickoff UTC": _norm(fixture.get("kickoff_utc")),
        "League": _norm(fixture.get("league_code")),
        "Fixture": _norm(fixture.get("home_team")) + " v " + _norm(fixture.get("away_team")),
        "Home Decimal Odds": None,
        "Draw Decimal Odds": None,
        "Away Decimal Odds": None,
        "Market-Implied Home % (No-Vig)": None,
        "Market-Implied Draw % (No-Vig)": None,
        "Market-Implied Away % (No-Vig)": None,
        "Raw Overround %": None,
        "Source": SOURCE,
        "Source Match ID": "",
        "Source Retrieved UTC": "",
        "Status": reason,
        "Reason": reason,
    }


def market_implied_row(
    fixture: Mapping[str, Any],
    source: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Calculate one row only after exact identity and strict pre-kickoff checks."""
    if source is None:
        return _unavailable_row(fixture, "UNAVAILABLE: NO_EXACT_ODDS_SNAPSHOT")

    fixture_id = _norm(fixture.get("fixture_id"))
    kickoff = _utc(fixture.get("kickoff_utc"))
    retrieved = _utc(source.get("source_retrieved_utc"))

    if _norm(source.get("source_match_id")) != fixture_id:
        return _unavailable_row(fixture, "UNAVAILABLE: SOURCE_FIXTURE_ID_MISMATCH")
    if _norm(source.get("source_provider")).lower() != "footystats":
        return _unavailable_row(fixture, "UNAVAILABLE: ODDS_SOURCE_NOT_APPROVED")
    if (
        _norm(source.get("home_id")) != _norm(fixture.get("provider_home_id"))
        or _norm(source.get("away_id")) != _norm(fixture.get("provider_away_id"))
        or _norm(source.get("league_id")) != _norm(fixture.get("league_season_id"))
    ):
        return _unavailable_row(fixture, "UNAVAILABLE: SOURCE_TEAM_OR_SEASON_ID_MISMATCH")
    source_kickoff = _utc(source.get("date_utc"))
    if kickoff is None or source_kickoff is None or source_kickoff != kickoff:
        return _unavailable_row(fixture, "UNAVAILABLE: SOURCE_KICKOFF_MISMATCH")
    if retrieved is None or retrieved >= kickoff:
        return _unavailable_row(fixture, "UNAVAILABLE: SOURCE_NOT_RETRIEVED_PRE_KICKOFF")

    odds = [_decimal_odds(source.get(key)) for key in ODDS_FIELDS]
    if any(value is None for value in odds):
        return _unavailable_row(fixture, "UNAVAILABLE: INVALID_OR_INCOMPLETE_1X2_ODDS")

    inverses = [1.0 / value for value in odds if value is not None]
    overround = sum(inverses)
    if not math.isfinite(overround) or overround <= 0:
        return _unavailable_row(fixture, "UNAVAILABLE: INVALID_1X2_OVERROUND")

    probabilities = [value / overround * 100.0 for value in inverses]
    return {
        "Fixture ID": fixture_id,
        "Fixture Date": _norm(fixture.get("date")),
        "Kickoff UTC": kickoff.isoformat(),
        "League": _norm(fixture.get("league_code")),
        "Fixture": _norm(fixture.get("home_team")) + " v " + _norm(fixture.get("away_team")),
        "Home Decimal Odds": odds[0],
        "Draw Decimal Odds": odds[1],
        "Away Decimal Odds": odds[2],
        "Market-Implied Home % (No-Vig)": round(probabilities[0], 6),
        "Market-Implied Draw % (No-Vig)": round(probabilities[1], 6),
        "Market-Implied Away % (No-Vig)": round(probabilities[2], 6),
        "Raw Overround %": round((overround - 1.0) * 100.0, 6),
        "Source": SOURCE,
        "Source Match ID": fixture_id,
        "Source Retrieved UTC": retrieved.isoformat(),
        "Status": "VERIFIED_PRE_KICKOFF_MARKET_IMPLIED_1X2",
        "Reason": "",
    }


def build_market_implied_rows(
    spine_rows: Iterable[Mapping[str, Any]],
    source_rows: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Return one current-cohort row per fixture, keyed only by exact Fixture ID."""
    spine = list(spine_rows)
    sources = list(source_rows)

    fixture_ids = [_norm(row.get("fixture_id")) for row in spine]
    if not fixture_ids or any(not value for value in fixture_ids):
        raise ValueError("MARKET_IMPLIED_BLOCKED_FIXTURE_ID_MISSING")
    if len(fixture_ids) != len(set(fixture_ids)):
        raise ValueError("MARKET_IMPLIED_BLOCKED_DUPLICATE_FIXTURE_ID")

    source_by_id: dict[str, Mapping[str, Any]] = {}
    for row in sources:
        fixture_id = _norm(row.get("source_match_id"))
        if not fixture_id:
            continue
        if fixture_id in source_by_id:
            raise ValueError(f"MARKET_IMPLIED_BLOCKED_DUPLICATE_SOURCE_MATCH_ID:{fixture_id}")
        source_by_id[fixture_id] = row

    return [market_implied_row(fixture, source_by_id.get(_norm(fixture.get("fixture_id")))) for fixture in spine]


def build_market_implied_sheet(
    workbook,
    spine_rows: Iterable[Mapping[str, Any]],
    source_rows: Iterable[Mapping[str, Any]],
) -> dict[str, Any]:
    """Create the separately labelled market reference worksheet."""
    rows = build_market_implied_rows(spine_rows, source_rows)
    if SHEET_NAME in workbook.sheetnames:
        del workbook[SHEET_NAME]
    sheet = workbook.create_sheet(SHEET_NAME)

    for column, heading in enumerate(OUTPUT_HEADERS, start=1):
        cell = sheet.cell(1, column, heading)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.comment = Comment(
            {
                "Market-Implied Home % (No-Vig)": "Normalised home-win probability from inverse decimal odds. Market-implied reference only; not an Oracle forecast.",
                "Market-Implied Draw % (No-Vig)": "Normalised draw probability from inverse decimal odds. Market-implied reference only; not an Oracle forecast.",
                "Market-Implied Away % (No-Vig)": "Normalised away-win probability from inverse decimal odds. Market-implied reference only; not an Oracle forecast.",
                "Raw Overround %": "Sum of inverse decimal odds minus one, expressed as a percentage before normalisation.",
                "Status": "Field-level source/identity/chronology admission status. A full fixture row does not imply valid odds.",
                "Reason": "Specific unavailable or validation reason. Blank only when the odds observation is admitted.",
            }.get(heading, "Fixture-level market-implied 1X2 reference. Exact Fixture ID, team IDs, season, kickoff and pre-kickoff retrieval are mandatory."),
            "Project Oracle",
        )

    valid = 0
    for row_number, row in enumerate(rows, start=2):
        if row["Status"] == "VERIFIED_PRE_KICKOFF_MARKET_IMPLIED_1X2":
            valid += 1
        for column, heading in enumerate(OUTPUT_HEADERS, start=1):
            sheet.cell(row_number, column, row.get(heading))
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:Q{sheet.max_row}"
    sheet.sheet_view.showGridLines = False
    widths = [16, 14, 24, 28, 42, 16, 16, 16, 22, 21, 22, 16, 42, 17, 26, 44, 54]
    for column, width in enumerate(widths, start=1):
        sheet.column_dimensions[chr(64 + column)].width = width
    sheet.row_dimensions[1].height = 42

    return {
        "status": "PASS",
        "sheet": SHEET_NAME,
        "fixture_rows": len(rows),
        "verified_market_odds_rows": valid,
        "unavailable_rows": len(rows) - valid,
        "market_odds_source": SOURCE,
        "market_odds_source_is_oracle_probability": False,
        "oracle_v1_6_changed": False,
        "market_intelligence_a_et_changed": False,
    }
