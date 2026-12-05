"""Workbook audit worksheet for approved full-cohort league Last-5 ranking."""
from __future__ import annotations

from typing import Any, Iterable, Mapping


def write_league_form_qa_sheet(workbook, rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter

    sheet_name = "League Form Cohort QA"
    rows = list(rows)
    if sheet_name in workbook.sheetnames:
        del workbook[sheet_name]
    sheet = workbook.create_sheet(sheet_name)
    headers = list(rows[0]) if rows else [
        "Fixture ID", "League Recent Avg Goals (Team-Form)",
        "League Form Sample (Teams)", "Home Form Rank (League)",
        "Home Form Tier", "Away Form Rank (League)", "Away Form Tier",
        "Status", "Reason",
    ]
    for column, heading in enumerate(headers, start=1):
        cell = sheet.cell(1, column, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.comment = Comment(
            "Full provider league-season cohort QA. The current home/away fixture pair is not treated as the league population. Every roster team must be included from a complete paginated provider roster, with five exact-ID same-league matches strictly before the target kickoff.",
            "Project Oracle",
        )
    for row_number, row in enumerate(rows, start=2):
        for column, heading in enumerate(headers, start=1):
            sheet.cell(row_number, column, row.get(heading))
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{sheet.max_row}"
    sheet.sheet_view.showGridLines = False
    widths = {
        1:16, 2:28, 3:20, 4:18, 5:16, 6:18, 7:16, 8:38,
        9:64, 10:20, 11:24, 12:32, 13:36, 14:32, 15:34,
        16:64, 17:64, 18:32, 19:32, 20:32, 21:32,
    }
    for column, width in widths.items():
        sheet.column_dimensions[get_column_letter(column)].width = width
    sheet.row_dimensions[1].height = 44
    valid = sum(1 for row in rows if str(row.get("Status") or "") == "VERIFIED_FULL_PROVIDER_COHORT_LAST5")
    return {
        "status": "PASS",
        "sheet": sheet_name,
        "fixture_rows": len(rows),
        "verified_full_cohort_rows": valid,
        "blocked_or_incomplete_rows": len(rows) - valid,
        "ranking_method": "LAST5_PPG_THEN_LAST5_GOAL_DIFFERENCE_THEN_LAST5_GF_M_THEN_PROVIDER_TEAM_ID",
        "tier_method": "FULL_ROSTER_RANK_QUARTILES_Q1_TO_Q4",
        "oracle_v1_6_changed": False,
        "market_intelligence_a_et_changed": False,
    }
