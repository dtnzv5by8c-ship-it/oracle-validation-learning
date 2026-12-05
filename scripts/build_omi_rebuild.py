"""Build the Fixture-ID keyed OMI REBUILD mirror and truthful field-level QA."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

SOURCE_SHEET = "Market Intelligence CURRENT"
REBUILD_SHEET = "OMI REBUILD"
QA_SHEET = "OMI REBUILD QA"
FIXTURE_ID_HEADER = "Fixture ID"

UNAVAILABLE_PREFIXES = (
    "N/A",
    "UNAVAILABLE",
    "NOT_AVAILABLE",
    "UNVERIFIED",
    "NOT_CERTIFIED",
    "NOT VALIDATED",
    "NOT_VALIDATED",
    "BLOCKED",
)
PENDING_PREFIXES = ("PENDING",)

# These are intentionally pending post-match outcomes, not missing pre-match
# intelligence or provider retrievals. Keep the admission list narrow: only
# the actual-results fields and their source/review fields may use these exact
# lifecycle states without blocking workbook completeness.
EXPECTED_PENDING_ACTUAL_FIELDS = {
    "Actual Home Goals",
    "Actual Away Goals",
    "Actual Total Goals",
    "Actual Match Result",
    "Actual BTTS",
    "Actual Over 1.5",
    "Actual Over 2.5",
    "Actual Under 4.5",
    "Actual Results Source",
    "Actuals / Research Review Status",
}
EXPECTED_PENDING_ACTUAL_VALUES = {
    "PENDING: FIXTURE_NOT_COMPLETED",
    "PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED",
    "PENDING: VERIFIED_FINAL_RESULT_SOURCE_NOT_RECEIVED",
    "PENDING: WAITING_FOR_FINAL_RESULT",
    "PENDING: VERIFIED_FINAL_RESULT_AND_SETTLEMENT_JOIN",
}


def norm(value):
    return "" if value is None else str(value).strip()


def classify_value(value: object, heading: object | None = None) -> str:
    """Classify a source cell without confusing expected actuals with retrieval debt."""
    text = norm(value)
    if not text:
        return "blank"
    upper = text.upper()
    if upper.startswith(PENDING_PREFIXES):
        if (
            norm(heading) in EXPECTED_PENDING_ACTUAL_FIELDS
            and upper in EXPECTED_PENDING_ACTUAL_VALUES
        ):
            return "expected_pending"
        return "pending"
    if upper.startswith(UNAVAILABLE_PREFIXES):
        return "unavailable"
    # Numeric 0, legitimate text labels and NO_BET are all valid supplied values.
    return "usable"


def classify_column(
    usable: int,
    unavailable: int,
    pending: int,
    blank: int,
    expected_pending: int = 0,
) -> tuple[str, str]:
    if blank:
        return (
            "INCOMPLETE",
            "Fix unexplained blank cells in the upstream source before sign-off.",
        )
    if pending:
        return (
            "PENDING_RETRIEVAL",
            "Complete the pending provider retrieval, then rebuild and rerun QA.",
        )
    if expected_pending:
        return (
            "COMPLETE_WITH_EXCEPTIONS",
            "Expected post-match actual-result lifecycle statuses are explicitly recorded; they are not pre-match retrieval failures. Populate actuals only after a verified final result is admitted.",
        )
    if usable == 0 and unavailable:
        return (
            "ALL_UNAVAILABLE",
            "No usable values in this generation. Check source endpoint, identity, provider coverage and certification; retain explicit reasons and do not fabricate.",
        )
    if unavailable:
        return (
            "COMPLETE_WITH_EXCEPTIONS",
            "Usable values are present. Review unavailable rows and their row-level reasons; retain valid N/A exceptions.",
        )
    return (
        "COMPLETE",
        "All fixture rows have a supplied value or valid categorical status; revalidate on the next generation.",
    )


def build(input_path: Path, output_path: Path | None = None):
    wb = load_workbook(input_path, data_only=False, read_only=False)
    if SOURCE_SHEET not in wb.sheetnames:
        raise SystemExit("OMI_REBUILD_BLOCKED_SOURCE_SHEET_MISSING")
    src = wb[SOURCE_SHEET]
    headers = [src.cell(1, c).value for c in range(1, src.max_column + 1)]
    if FIXTURE_ID_HEADER not in headers:
        raise SystemExit("OMI_REBUILD_BLOCKED_FIXTURE_ID_HEADER_MISSING")
    id_col = headers.index(FIXTURE_ID_HEADER) + 1
    ids = [norm(src.cell(row, id_col).value) for row in range(2, src.max_row + 1)]
    if not ids or any(not value for value in ids) or len(ids) != len(set(ids)):
        raise SystemExit("OMI_REBUILD_BLOCKED_FIXTURE_ID_INVALID")

    for name in (REBUILD_SHEET, QA_SHEET):
        if name in wb.sheetnames:
            del wb[name]
    rebuild = wb.create_sheet(REBUILD_SHEET)
    qa = wb.create_sheet(QA_SHEET)

    rebuild_headers = [FIXTURE_ID_HEADER] + headers
    for col, heading in enumerate(rebuild_headers, 1):
        cell = rebuild.cell(1, col, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        source_header_col = id_col if col == 1 else col - 1
        comment = src.cell(1, source_header_col).comment
        if comment:
            cell.comment = comment

    source_id_letter = get_column_letter(id_col)
    for row, _fixture_id in enumerate(ids, 2):
        id_range = "'" + SOURCE_SHEET + "'!$" + source_id_letter + ":$" + source_id_letter
        # Fixture ID is the primary key itself, not a calculated output.
        # Writing the validated exact source ID as a value avoids the circular
        # A-row formula that would otherwise MATCH the cell against itself.
        rebuild.cell(row, 1, _fixture_id)
        for out_col, _heading in enumerate(headers, 2):
            source_col = get_column_letter(out_col - 1)
            source_range = "'" + SOURCE_SHEET + "'!$" + source_col + ":$" + source_col
            rebuild.cell(
                row,
                out_col,
                '=IFERROR(INDEX(' + source_range + ',MATCH($A' + str(row) + ',' + id_range + ',0)),"N/A")',
            )

    qa_headers = [
        "Source Column",
        "Heading",
        "Definition / Comment",
        "Fixture Rows",
        "Usable / Valid-Status Values",
        "Unavailable / Blocked",
        "Pending",
        "Blank",
        "Usable Coverage %",
        "Row Accounting %",
        "Status",
        "Recommended Action",
        "Expected Post-Match Pending",
    ]
    for col, heading in enumerate(qa_headers, 1):
        cell = qa.cell(1, col, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")

    total = len(ids)
    status_counts: dict[str, int] = {}
    for source_col, heading in enumerate(headers, 1):
        values = [src.cell(row, source_col).value for row in range(2, src.max_row + 1)]
        counts = {"usable": 0, "unavailable": 0, "pending": 0, "expected_pending": 0, "blank": 0}
        for value in values:
            counts[classify_value(value, heading)] += 1

        usable = counts["usable"]
        unavailable = counts["unavailable"]
        pending = counts["pending"]
        expected_pending = counts["expected_pending"]
        blank = counts["blank"]
        usable_coverage = round(usable / total * 100, 2) if total else 0
        row_accounting = round((usable + unavailable + pending + expected_pending) / total * 100, 2) if total else 0
        status, action = classify_column(usable, unavailable, pending, blank, expected_pending)
        status_counts[status] = status_counts.get(status, 0) + 1

        qa_row = source_col + 1
        qa.cell(qa_row, 1, get_column_letter(source_col))
        qa.cell(qa_row, 2, heading)
        comment = src.cell(1, source_col).comment
        qa.cell(qa_row, 3, comment.text if comment else "MISSING HEADER COMMENT — add approved field definition.")
        qa.cell(qa_row, 4, total)
        qa.cell(qa_row, 5, usable)
        qa.cell(qa_row, 6, unavailable)
        qa.cell(qa_row, 7, pending)
        qa.cell(qa_row, 8, blank)
        qa.cell(qa_row, 9, usable_coverage)
        qa.cell(qa_row, 10, row_accounting)
        qa.cell(qa_row, 11, status)
        qa.cell(qa_row, 12, action)
        qa.cell(qa_row, 13, expected_pending)

    qa["N1"] = "Rebuild Control"
    qa["N1"].font = Font(bold=True)
    controls = [
        ("Source sheet", SOURCE_SHEET),
        ("Fixture ID key", FIXTURE_ID_HEADER),
        ("Fixture rows", total),
        ("Source columns", len(headers)),
        ("Join method", "Exact Fixture ID; no row-number joins"),
        ("Missing-value rule", "N/A/unavailable is explicit; true zero remains numeric zero"),
        ("Status rule", "COMPLETE, COMPLETE_WITH_EXCEPTIONS, ALL_UNAVAILABLE, PENDING_RETRIEVAL or INCOMPLETE; expected post-match actuals are counted separately"),
        ("Expected pending rule", "Only the exact approved actual-results lifecycle statuses are expected pending; all other PENDING values remain retrieval blockers"),
        ("Production logic", "Oracle V1.6 unchanged; OMI REBUILD is a mirror/calculation and QA layer"),
        ("Weekly operation", "Run after Market Intelligence CURRENT refresh; formulas rebind by Fixture ID"),
    ]
    for row, (key, value) in enumerate(controls, 2):
        qa.cell(row, 14, key)
        qa.cell(row, 15, value)

    rebuild.freeze_panes = "B2"
    qa.freeze_panes = "A2"
    rebuild.auto_filter.ref = "A1:" + get_column_letter(rebuild.max_column) + str(rebuild.max_row)
    qa.auto_filter.ref = "A1:M" + str(qa.max_row)
    rebuild.sheet_view.showGridLines = False
    qa.sheet_view.showGridLines = False
    rebuild.column_dimensions["A"].width = 16
    for col in range(2, rebuild.max_column + 1):
        rebuild.column_dimensions[get_column_letter(col)].width = 18
    qa_widths = [16, 34, 72, 12, 18, 17, 11, 10, 15, 16, 25, 82, 22]
    for col, width in enumerate(qa_widths, 1):
        qa.column_dimensions[get_column_letter(col)].width = width
    qa.column_dimensions["N"].width = 24
    qa.column_dimensions["O"].width = 68

    output_path = output_path or input_path
    wb.save(output_path)
    return {
        "status": "PASS",
        "rows": total,
        "source_columns": len(headers),
        "rebuild_columns": len(rebuild_headers),
        "qa_status_counts": status_counts,
        "output": str(output_path),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--output")
    args = parser.parse_args()
    print(json.dumps(build(Path(args.input), Path(args.output) if args.output else None), indent=2))
