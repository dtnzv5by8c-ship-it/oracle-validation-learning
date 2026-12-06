#!/usr/bin/env python3
"""Fail-closed audit of native Excel numeric types on Market Intelligence CURRENT."""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = ROOT / "docs/master_omi/MASTER_OMI_NUMERIC_TYPE_CONTRACT_V1.json"
NUMERIC_TEXT = re.compile(r"^[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?:[eE][+-]?\d+)?$")


def load_contract(path: Path = CONTRACT_PATH) -> dict[str, Any]:
    contract = json.loads(path.read_text(encoding="utf-8"))
    if contract.get("contract_version") != "MASTER_OMI_NUMERIC_TYPE_CONTRACT_V1":
        raise ValueError("MASTER_OMI_NUMERIC_TYPE_CONTRACT_VERSION_INVALID")
    numeric = set(contract.get("numeric_headers", []))
    integer = set(contract.get("integer_headers", []))
    identifiers = set(contract.get("text_identifier_headers", []))
    if not numeric or not integer.issubset(numeric) or identifiers.intersection(numeric):
        raise ValueError("MASTER_OMI_NUMERIC_TYPE_CONTRACT_INVALID")
    if len(numeric) != len(contract.get("numeric_headers", [])):
        raise ValueError("MASTER_OMI_NUMERIC_TYPE_CONTRACT_DUPLICATE_NUMERIC_HEADER")
    if len(integer) != len(contract.get("integer_headers", [])):
        raise ValueError("MASTER_OMI_NUMERIC_TYPE_CONTRACT_DUPLICATE_INTEGER_HEADER")
    return contract


def audit_current_worksheet(ws, contract: dict[str, Any]) -> dict[str, Any]:
    headers = [ws.cell(1, col).value for col in range(1, ws.max_column + 1)]
    positions: dict[str, list[int]] = {}
    for col, heading in enumerate(headers, start=1):
        if isinstance(heading, str):
            positions.setdefault(heading, []).append(col)

    numeric_headers = contract["numeric_headers"]
    integer_headers = set(contract["integer_headers"])
    identifier_headers = contract["text_identifier_headers"]
    prefixes = tuple(str(x).upper() for x in contract["allowed_status_prefixes"])

    missing_headers = [h for h in numeric_headers + identifier_headers if h not in positions]
    errors: list[dict[str, Any]] = []
    summary: dict[str, dict[str, int]] = {}
    if missing_headers:
        errors.append({
            "code": "NUMERIC_CONTRACT_HEADERS_MISSING",
            "headers": missing_headers,
        })

    for heading in numeric_headers:
        cols = positions.get(heading, [])
        field = {
            "numeric_cells": 0,
            "accepted_status_cells": 0,
            "numeric_looking_text_cells": 0,
            "other_text_cells": 0,
            "blank_cells": 0,
            "invalid_cells": 0,
        }
        for col in cols:
            for row in range(2, ws.max_row + 1):
                cell = ws.cell(row, col)
                value = cell.value
                coordinate = cell.coordinate
                if value is None or (isinstance(value, str) and not value.strip()):
                    field["blank_cells"] += 1
                    field["invalid_cells"] += 1
                    errors.append({
                        "code": "NUMERIC_FIELD_BLANK",
                        "cell": coordinate,
                        "heading": heading,
                    })
                    continue
                if isinstance(value, bool):
                    field["invalid_cells"] += 1
                    errors.append({
                        "code": "BOOLEAN_IN_NUMERIC_FIELD",
                        "cell": coordinate,
                        "heading": heading,
                        "value": value,
                    })
                    continue
                if isinstance(value, (int, float)):
                    if cell.data_type != "n" or not math.isfinite(float(value)):
                        field["invalid_cells"] += 1
                        errors.append({
                            "code": "NON_NATIVE_OR_NONFINITE_NUMERIC_CELL",
                            "cell": coordinate,
                            "heading": heading,
                            "data_type": cell.data_type,
                            "value": value,
                        })
                        continue
                    if cell.number_format == "@":
                        field["invalid_cells"] += 1
                        errors.append({
                            "code": "NUMERIC_CELL_WITH_TEXT_NUMBER_FORMAT",
                            "cell": coordinate,
                            "heading": heading,
                        })
                        continue
                    if heading in integer_headers and int(value) != value:
                        field["invalid_cells"] += 1
                        errors.append({
                            "code": "NON_INTEGER_VALUE_IN_INTEGER_FIELD",
                            "cell": coordinate,
                            "heading": heading,
                            "value": value,
                        })
                        continue
                    field["numeric_cells"] += 1
                    continue
                if isinstance(value, str):
                    upper = value.strip().upper()
                    if upper.startswith(prefixes):
                        field["accepted_status_cells"] += 1
                    elif NUMERIC_TEXT.fullmatch(value.strip()):
                        field["numeric_looking_text_cells"] += 1
                        field["invalid_cells"] += 1
                        errors.append({
                            "code": "NUMERIC_LOOKING_TEXT",
                            "cell": coordinate,
                            "heading": heading,
                            "value": value,
                        })
                    else:
                        field["other_text_cells"] += 1
                        field["invalid_cells"] += 1
                        errors.append({
                            "code": "UNCLASSIFIED_TEXT_IN_NUMERIC_FIELD",
                            "cell": coordinate,
                            "heading": heading,
                            "value": value,
                        })
                    continue
                field["invalid_cells"] += 1
                errors.append({
                    "code": "UNSUPPORTED_CELL_TYPE_IN_NUMERIC_FIELD",
                    "cell": coordinate,
                    "heading": heading,
                    "python_type": type(value).__name__,
                })
        summary[heading] = field

    identifier_summary: dict[str, int] = {}
    for heading in identifier_headers:
        count = 0
        for col in positions.get(heading, []):
            for row in range(2, ws.max_row + 1):
                cell = ws.cell(row, col)
                if not isinstance(cell.value, str) or not cell.value.strip() or cell.data_type != "s":
                    errors.append({
                        "code": "IDENTIFIER_NOT_STORED_AS_TEXT",
                        "cell": cell.coordinate,
                        "heading": heading,
                        "value": cell.value,
                        "data_type": cell.data_type,
                    })
                else:
                    count += 1
        identifier_summary[heading] = count

    totals = {
        key: sum(item[key] for item in summary.values())
        for key in (
            "numeric_cells",
            "accepted_status_cells",
            "numeric_looking_text_cells",
            "other_text_cells",
            "blank_cells",
            "invalid_cells",
        )
    }
    return {
        "status": "PASS" if not errors else "FAIL",
        "worksheet": ws.title,
        "fixture_rows": max(0, ws.max_row - 1),
        "numeric_contract_fields": len(numeric_headers),
        "integer_contract_fields": len(integer_headers),
        "text_identifier_fields": len(identifier_headers),
        "totals": totals,
        "identifier_text_cells": identifier_summary,
        "field_summary": summary,
        "errors": errors[:250],
        "error_count": len(errors),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", required=True)
    parser.add_argument("--contract", default=str(CONTRACT_PATH))
    args = parser.parse_args()

    contract = load_contract(Path(args.contract))
    workbook_path = Path(args.workbook)
    if not workbook_path.is_file() or workbook_path.stat().st_size == 0:
        raise SystemExit("MASTER_OMI_BLOCKED_NUMERIC_QA_WORKBOOK_MISSING")

    wb = load_workbook(workbook_path, data_only=False, read_only=False)
    sheet_name = contract.get("scope_sheet", "Market Intelligence CURRENT")
    if sheet_name not in wb.sheetnames:
        raise SystemExit("MASTER_OMI_BLOCKED_NUMERIC_QA_CURRENT_SHEET_MISSING")
    result = audit_current_worksheet(wb[sheet_name], contract)
    print(json.dumps(result, indent=2, default=str))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
