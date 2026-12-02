"""Build the formula-driven OMI REBUILD layer from Market Intelligence CURRENT."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

SOURCE_SHEET = "Market Intelligence CURRENT"
REBUILD_SHEET = "OMI REBUILD"
QA_SHEET = "OMI REBUILD QA"
FIXTURE_ID_HEADER = "Fixture ID"

def norm(value):
    return "" if value is None else str(value).strip()

def build(input_path: Path, output_path: Path | None = None):
    wb = load_workbook(input_path, data_only=False, read_only=False)
    if SOURCE_SHEET not in wb.sheetnames:
        raise SystemExit("OMI_REBUILD_BLOCKED_SOURCE_SHEET_MISSING")
    src = wb[SOURCE_SHEET]
    headers = [src.cell(1, c).value for c in range(1, src.max_column + 1)]
    if FIXTURE_ID_HEADER not in headers:
        raise SystemExit("OMI_REBUILD_BLOCKED_FIXTURE_ID_HEADER_MISSING")
    id_col = headers.index(FIXTURE_ID_HEADER) + 1
    ids = [norm(src.cell(r, id_col).value) for r in range(2, src.max_row + 1)]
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
        rebuild.cell(row, 1, '=IFERROR(INDEX(' + id_range + ',MATCH($A' + str(row) + ',' + id_range + ',0)),"N/A")')
        for out_col, _heading in enumerate(headers, 2):
            source_col = get_column_letter(out_col - 1)
            source_range = "'" + SOURCE_SHEET + "'!$" + source_col + ":$" + source_col
            rebuild.cell(row, out_col, '=IFERROR(INDEX(' + source_range + ',MATCH($A' + str(row) + ',' + id_range + ',0)),"N/A")')

    qa_headers = ["Source Column","Heading","Definition / Comment","Fixture Rows","Populated","N/A / Unavailable","Blank","Coverage %","Status"]
    for col, heading in enumerate(qa_headers, 1):
        cell = qa.cell(1, col, heading)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="top")

    total = len(ids)
    for source_col, heading in enumerate(headers, 1):
        values = [src.cell(r, source_col).value for r in range(2, src.max_row + 1)]
        populated = sum(value not in (None, "") and not norm(value).upper().startswith(("N/A","UNAVAILABLE","PENDING")) for value in values)
        unavailable = sum(value is not None and norm(value).upper().startswith(("N/A","UNAVAILABLE")) for value in values)
        blank = sum(value in (None, "") for value in values)
        coverage = round(populated / total * 100, 2) if total else 0
        status = "READY" if blank == 0 and populated + unavailable == total else "REVIEW"
        qa.cell(source_col + 1, 1, get_column_letter(source_col))
        qa.cell(source_col + 1, 2, heading)
        comment = src.cell(1, source_col).comment
        qa.cell(source_col + 1, 3, comment.text if comment else "")
        qa.cell(source_col + 1, 4, total)
        qa.cell(source_col + 1, 5, populated)
        qa.cell(source_col + 1, 6, unavailable)
        qa.cell(source_col + 1, 7, blank)
        qa.cell(source_col + 1, 8, coverage)
        qa.cell(source_col + 1, 9, status)

    qa["K1"] = "Rebuild Control"
    qa["K1"].font = Font(bold=True)
    controls = [
        ("Source sheet", SOURCE_SHEET),
        ("Fixture ID key", FIXTURE_ID_HEADER),
        ("Fixture rows", total),
        ("Source columns", len(headers)),
        ("Join method", "Exact Fixture ID; no row-number joins"),
        ("Missing-value rule", "N/A is explicit; never converted to zero"),
        ("Production logic", "Oracle V1.6 unchanged; OMI REBUILD is calculation/reconciliation only"),
        ("Weekly operation", "Run after Market Intelligence CURRENT refresh; formulas rebind by Fixture ID"),
    ]
    for row, (key, value) in enumerate(controls, 2):
        qa.cell(row, 11, key)
        qa.cell(row, 12, value)

    rebuild.freeze_panes = "B2"
    qa.freeze_panes = "A2"
    rebuild.auto_filter.ref = "A1:" + get_column_letter(rebuild.max_column) + str(rebuild.max_row)
    qa.auto_filter.ref = "A1:I" + str(qa.max_row)
    rebuild.sheet_view.showGridLines = False
    qa.sheet_view.showGridLines = False
    rebuild.column_dimensions["A"].width = 16
    for col in range(2, rebuild.max_column + 1):
        rebuild.column_dimensions[get_column_letter(col)].width = 18
    for col, width in enumerate([16,34,72,12,12,16,10,12,14], 1):
        qa.column_dimensions[get_column_letter(col)].width = width
    qa.column_dimensions["K"].width = 24
    qa.column_dimensions["L"].width = 60

    output_path = output_path or input_path
    wb.save(output_path)
    return {"status":"PASS","rows":total,"source_columns":len(headers),"rebuild_columns":len(rebuild_headers),"output":str(output_path)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("--output")
    args = parser.parse_args()
    print(json.dumps(build(Path(args.input), Path(args.output) if args.output else None), indent=2))
