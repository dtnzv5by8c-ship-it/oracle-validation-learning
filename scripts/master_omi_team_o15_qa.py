"""Workbook audit worksheet for derived exact-team rolling two-year Over 1.5."""
from __future__ import annotations

from typing import Any, Iterable, Mapping


def write_team_o15_qa_sheet(workbook, rows: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    from openpyxl.comments import Comment
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter

    sheet_name = "Team O1.5 Derivation QA"
    rows = list(rows)
    if sheet_name in workbook.sheetnames:
        del workbook[sheet_name]
    sheet = workbook.create_sheet(sheet_name)
    headers = list(rows[0]) if rows else [
        "Fixture ID", "FootyStats Home Team O1.5 %", "FootyStats Away Team O1.5 %",
        "Home Team O1.5 Sample N", "Away Team O1.5 Sample N",
        "Team O1.5 Derivation Status", "Team O1.5 Block Reason",
    ]
    for column, heading in enumerate(headers, start=1):
        cell = sheet.cell(1, column, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        cell.comment = Comment(
            "Derived empirical team-specific O1.5 rate from exact provider Team-ID completed match scorelines in the rolling two-year same-league competition window. Numerator is the team's own goals >=2; denominator is its qualifying completed matches. Requires a complete two-year source snapshot with max_time and actual retrieval strictly before target kickoff. Not a model probability.",
            "Project Oracle",
        )
    for row_number, row in enumerate(rows, start=2):
        for column, heading in enumerate(headers, start=1):
            sheet.cell(row_number, column, row.get(heading))
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{sheet.max_row}"
    sheet.sheet_view.showGridLines = False
    widths = {
        1:16, 2:23, 3:23, 4:20, 5:20, 6:48, 7:68,
        8:30, 9:24, 10:24, 11:48, 12:48,
    }
    for column, width in widths.items():
        sheet.column_dimensions[get_column_letter(column)].width = width
    sheet.row_dimensions[1].height = 46
    valid = sum(
        1 for row in rows
        if str(row.get("Team O1.5 Derivation Status") or "") == "VALIDATED_DERIVED_TWO_YEAR_EXACT_TEAM_SCORELINES"
    )
    return {
        "status": "PASS",
        "sheet": sheet_name,
        "fixture_rows": len(rows),
        "verified_derived_rows": valid,
        "blocked_rows": len(rows) - valid,
        "window_days": "Rolling 2-year calendar window",
        "numerator": "Exact team's own score >= 2",
        "denominator": "All qualifying completed matches for that exact provider Team ID",
        "oracle_v1_6_changed": False,
        "market_intelligence_a_et_changed": False,
    }
