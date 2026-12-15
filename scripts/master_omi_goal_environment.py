"""Point-in-time league-relative goal-environment quartiles for Master OMI.

Uses only the persisted current FootyStats intelligence snapshot. For each
fixture, each league-season contributes at most one baseline, selected from its
latest provider max_time/retrieval that is strictly before the target kickoff.
The target fixture is classified against that eligible distribution only.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.comments import Comment


SHEET_NAME = "League Goal Environment QA"
MIN_REFERENCE_SEASONS = 10
FIELD_AVG = "league_2y_total_avg"
FIELD_N = "league_2y_sample_n"
FIELD_IDS = "league_2y_source_fixture_ids"
FIELD_MAX_TIME = "footystats_max_time_utc"
FIELD_RETRIEVED = "footystats_matches_retrieved_utc"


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


def _number(value: Any) -> float | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed if math.isfinite(parsed) else None


def _valid_reference(row: Mapping[str, Any], target_kickoff: datetime) -> bool:
    average = _number(row.get(FIELD_AVG))
    sample = _number(row.get(FIELD_N))
    max_time = _utc(row.get(FIELD_MAX_TIME))
    retrieved = _utc(row.get(FIELD_RETRIEVED))
    ids = [value for value in _norm(row.get(FIELD_IDS)).split("|") if value]
    return bool(
        average is not None
        and average >= 0
        and sample is not None
        and sample > 0
        and sample.is_integer()
        and len(ids) == int(sample)
        and len(set(ids)) == len(ids)
        and max_time is not None
        and retrieved is not None
        and max_time < target_kickoff
        and retrieved < target_kickoff
    )


def _linear_quantile(values: list[float], q: float) -> float:
    """Excel QUARTILE.INC-compatible linear quantile, q in [0, 1]."""
    if not values:
        raise ValueError("GOAL_ENVIRONMENT_EMPTY_REFERENCE_DISTRIBUTION")
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] + fraction * (ordered[upper] - ordered[lower])


def build_goal_environment_rows(
    spine_rows: Iterable[Mapping[str, Any]],
    intelligence_rows: Iterable[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Return one auditable classification per exact current Fixture ID."""
    spine = list(spine_rows)
    intelligence = list(intelligence_rows)
    spine_by_id: dict[str, Mapping[str, Any]] = {}
    for fixture in spine:
        fixture_id = _norm(fixture.get("fixture_id"))
        if not fixture_id or fixture_id in spine_by_id:
            raise ValueError("GOAL_ENVIRONMENT_BLOCKED_INVALID_SPINE_FIXTURE_IDS")
        spine_by_id[fixture_id] = fixture

    intel_by_id: dict[str, Mapping[str, Any]] = {}
    by_season: dict[str, list[Mapping[str, Any]]] = {}
    for row in intelligence:
        fixture_id = _norm(row.get("fixture_id"))
        season = _norm(row.get("league_season_id"))
        if not fixture_id or fixture_id in intel_by_id or fixture_id not in spine_by_id or not season:
            raise ValueError("GOAL_ENVIRONMENT_BLOCKED_INVALID_INTELLIGENCE_IDENTITY")
        fixture = spine_by_id[fixture_id]
        if (
            season != _norm(fixture.get("league_season_id"))
            or _norm(row.get("provider_home_id")) != _norm(fixture.get("provider_home_id"))
            or _norm(row.get("provider_away_id")) != _norm(fixture.get("provider_away_id"))
            or _norm(row.get("kickoff_utc")) != _norm(fixture.get("kickoff_utc"))
        ):
            raise ValueError(f"GOAL_ENVIRONMENT_BLOCKED_FIXTURE_IDENTITY_MISMATCH:{fixture_id}")
        intel_by_id[fixture_id] = row
        by_season.setdefault(season, []).append(row)

    if set(spine_by_id) != set(intel_by_id):
        raise ValueError("GOAL_ENVIRONMENT_BLOCKED_CURRENT_FIXTURE_ID_SET_MISMATCH")

    output: list[dict[str, Any]] = []
    for fixture in spine:
        fixture_id = _norm(fixture.get("fixture_id"))
        kickoff = _utc(fixture.get("kickoff_utc"))
        target_row = intel_by_id[fixture_id]
        target_season = _norm(fixture.get("league_season_id"))
        target_value = _number(target_row.get(FIELD_AVG))

        if _norm(fixture.get("temporal_data_lane")) == "HISTORICAL_ACTUALS_ONLY":
            status = "HISTORICAL_ACTUALS_ONLY"
            reason = "UNAVAILABLE: NO_PREMATCH_CAPTURE_AFTER_KICKOFF"
            target_value = reason
            q1 = q3 = ref_count = reason
            references = []
        elif kickoff is None:
            status, reason, q1, q3, ref_count = (
                "BLOCKED", "UNAVAILABLE: FIXTURE_KICKOFF_INVALID", None, None, 0
            )
            target_value = None
            references = []
        elif not _valid_reference(target_row, kickoff):
            status, reason, q1, q3, ref_count = (
                "BLOCKED", "UNAVAILABLE: TARGET_TWO_YEAR_BASELINE_NOT_POINT_IN_TIME_VERIFIED", None, None, 0
            )
            target_value = None
            references = []
        else:
            # One current snapshot per exact league-season. For the target
            # season, retain this fixture's exact row; for all others, select
            # the latest eligible max_time strictly before the target kickoff.
            references = []
            for season, season_rows in by_season.items():
                eligible = [
                    row for row in season_rows
                    if _valid_reference(row, kickoff)
                ]
                if not eligible:
                    continue
                if season == target_season:
                    selected = target_row
                else:
                    eligible.sort(
                        key=lambda row: (
                            _utc(row.get(FIELD_MAX_TIME)),
                            _utc(row.get(FIELD_RETRIEVED)),
                            _utc(row.get("kickoff_utc")),
                        )
                    )
                    selected = eligible[-1]
                references.append({
                    "season_id": season,
                    "league_code": _norm(selected.get("league_code")),
                    "average": _number(selected.get(FIELD_AVG)),
                    "sample_n": int(_number(selected.get(FIELD_N)) or 0),
                    "source_fixture_id": _norm(selected.get("fixture_id")),
                    "max_time_utc": _norm(selected.get(FIELD_MAX_TIME)),
                    "retrieved_utc": _norm(selected.get(FIELD_RETRIEVED)),
                })
            references.sort(key=lambda item: item["season_id"])
            ref_count = len(references)
            if target_value is None:
                status, reason, q1, q3 = (
                    "BLOCKED", "UNAVAILABLE: TARGET_TWO_YEAR_GOAL_AVG_INVALID", None, None
                )
            elif ref_count < MIN_REFERENCE_SEASONS:
                status = "BLOCKED"
                reason = f"UNAVAILABLE: INSUFFICIENT_ELIGIBLE_LEAGUE_SEASON_BASELINES:{ref_count}<{MIN_REFERENCE_SEASONS}"
                q1 = q3 = None
            elif len({item["season_id"] for item in references}) != ref_count:
                status, reason, q1, q3 = (
                    "BLOCKED", "UNAVAILABLE: DUPLICATE_LEAGUE_SEASON_REFERENCE", None, None
                )
            else:
                values = [float(item["average"]) for item in references]
                q1 = _linear_quantile(values, 0.25)
                q3 = _linear_quantile(values, 0.75)
                if target_value <= q1:
                    status, reason = "VERIFIED_PRE_KICKOFF_LOW", ""
                elif target_value <= q3:
                    status, reason = "VERIFIED_PRE_KICKOFF_MEDIUM", ""
                else:
                    status, reason = "VERIFIED_PRE_KICKOFF_HIGH", ""

        reference_seasons = "|".join(item["season_id"] for item in references)
        reference_fixture_ids = "|".join(item["source_fixture_id"] for item in references)
        reference_max_times = [item["max_time_utc"] for item in references]
        reference_retrievals = [item["retrieved_utc"] for item in references]
        output.append({
            "Fixture ID": fixture_id,
            "Fixture Date": _norm(fixture.get("date")),
            "League Season ID": target_season,
            "League": _norm(fixture.get("league_code")),
            "Fixture": _norm(fixture.get("home_team")) + " v " + _norm(fixture.get("away_team")),
            "Kickoff UTC": _norm(fixture.get("kickoff_utc")),
            "Target League 2Y Avg Total Goals": target_value,
            "Reference League-Seasons N": ref_count,
            "Reference Q1": q1,
            "Reference Q3": q3,
            "League Goal Environment": (
                status.removeprefix("VERIFIED_PRE_KICKOFF_")
                if status.startswith("VERIFIED_PRE_KICKOFF_") else reason
            ),
            "Status": status,
            "Reason": reason,
            "Reference Season IDs": reference_seasons,
            "Reference Fixture IDs": reference_fixture_ids,
            "Reference Max-Time UTC Min": min(reference_max_times) if reference_max_times else "",
            "Reference Max-Time UTC Max": max(reference_max_times) if reference_max_times else "",
            "Reference Retrieved UTC Min": min(reference_retrievals) if reference_retrievals else "",
            "Reference Retrieved UTC Max": max(reference_retrievals) if reference_retrievals else "",
            "Target Source Fixture IDs N": (
                "UNAVAILABLE: NO_PREMATCH_CAPTURE_AFTER_KICKOFF"
                if _norm(fixture.get("temporal_data_lane")) == "HISTORICAL_ACTUALS_ONLY"
                else len([v for v in _norm(target_row.get(FIELD_IDS)).split("|") if v])
            ),
        })
    return output


def write_goal_environment_sheet(workbook, rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Write the fixture-level PIT/quartile audit worksheet."""
    rows = list(rows)
    if SHEET_NAME in workbook.sheetnames:
        del workbook[SHEET_NAME]
    sheet = workbook.create_sheet(SHEET_NAME)
    headers = list(rows[0]) if rows else [
        "Fixture ID", "League Goal Environment", "Reference League-Seasons N", "Status", "Reason"
    ]
    for column, heading in enumerate(headers, start=1):
        cell = sheet.cell(1, column, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.comment = Comment(
            "Point-in-time league-relative quartile audit. Each reference is a distinct provider league-season and must have both max_time and actual retrieval strictly before the target kickoff. Q1/Q3 use linear interpolation equivalent to Excel QUARTILE.INC. Minimum reference population is 10 eligible league-seasons. This is descriptive context, not a forecast.",
            "Project Oracle",
        )
    for row_number, row in enumerate(rows, start=2):
        for column, heading in enumerate(headers, start=1):
            sheet.cell(row_number, column, row.get(heading))
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:{__import__('openpyxl').utils.get_column_letter(len(headers))}{sheet.max_row}"
    sheet.sheet_view.showGridLines = False
    widths = {
        1:16, 2:14, 3:17, 4:28, 5:42, 6:24, 7:24, 8:19, 9:14, 10:14,
        11:28, 12:34, 13:64, 14:240, 15:240, 16:25, 17:25, 18:25, 19:25, 20:22
    }
    for column, width in widths.items():
        sheet.column_dimensions[__import__('openpyxl').utils.get_column_letter(column)].width = width
    sheet.row_dimensions[1].height = 42
    valid = sum(1 for row in rows if _norm(row.get("Status")).startswith("VERIFIED_PRE_KICKOFF_"))
    return {
        "status": "PASS",
        "sheet": SHEET_NAME,
        "fixture_rows": len(rows),
        "verified_environment_rows": valid,
        "blocked_rows": len(rows) - valid,
        "minimum_reference_league_seasons": MIN_REFERENCE_SEASONS,
        "quantile_method": "LINEAR_EXCEL_QUARTILE_INC",
        "oracle_v1_6_changed": False,
        "market_intelligence_a_et_changed": False,
    }
