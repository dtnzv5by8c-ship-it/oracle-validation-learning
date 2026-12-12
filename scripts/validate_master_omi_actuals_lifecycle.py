"""Independent exact-ID validation of actual-results lifecycle labels in a generated OMI workbook."""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook

from scripts.master_omi_actuals import (
    resolve_report_as_of_utc,
    verified_actuals_by_fixture,
)

ROOT = Path(__file__).resolve().parents[1]
SPINE = ROOT / "data/fixtures/governed_50league_current.csv"
ACTUALS = ROOT / "recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv"
ACTUAL_HEADERS = (
    "Actual Home Goals",
    "Actual Away Goals",
    "Actual Total Goals",
    "Actual Match Result",
    "Actual BTTS",
    "Actual Over 1.5",
    "Actual Over 2.5",
    "Actual Under 4.5",
    "Actual Settlement Status",
    "Actual Results Source",
)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def expected_pending(kickoff: datetime, as_of: datetime) -> dict[str, object]:
    if kickoff <= as_of:
        value = "PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED"
        return {
            **{heading: value for heading in ACTUAL_HEADERS[:8]},
            "Actual Settlement Status": "AWAITING_VERIFIED_FINAL_RESULT",
            "Actual Results Source": "PENDING: VERIFIED_FINAL_RESULT_SOURCE_NOT_RECEIVED",
        }
    value = "PENDING: FIXTURE_NOT_COMPLETED"
    return {
        **{heading: value for heading in ACTUAL_HEADERS[:8]},
        "Actual Settlement Status": "AWAITING_FIXTURE_COMPLETION",
        "Actual Results Source": "PENDING: FIXTURE_NOT_COMPLETED",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--as-of", required=True)
    args = parser.parse_args()

    as_of = resolve_report_as_of_utc(args.as_of)
    spine = read_csv(SPINE)
    actual_rows = read_csv(ACTUALS)
    admitted = verified_actuals_by_fixture(spine, actual_rows, now_utc=as_of)

    wb = load_workbook(args.workbook, read_only=True, data_only=True)
    try:
        if "Market Intelligence CURRENT" not in wb.sheetnames:
            raise SystemExit("OMI_ACTUALS_LIFECYCLE_BLOCKED_CURRENT_SHEET_MISSING")
        ws = wb["Market Intelligence CURRENT"]
        headers = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
        col = {str(value): index for index, value in enumerate(headers) if value is not None}
        required = ("Fixture ID", "Actual Settlement Status", *ACTUAL_HEADERS[:8], "Actual Results Source")
        missing = [heading for heading in required if heading not in col]
        if missing:
            raise SystemExit(f"OMI_ACTUALS_LIFECYCLE_BLOCKED_HEADERS_MISSING:{missing}")

        rows = list(ws.iter_rows(min_row=2, max_row=ws.max_row, values_only=True))
        by_id = {}
        for row in rows:
            fixture_id = str(row[col["Fixture ID"]] or "").strip()
            if not fixture_id or fixture_id in by_id:
                raise SystemExit(f"OMI_ACTUALS_LIFECYCLE_BLOCKED_DUPLICATE_OR_BLANK_FIXTURE_ID:{fixture_id}")
            by_id[fixture_id] = row

        spine_ids = {str(row.get("fixture_id") or "").strip() for row in spine}
        if set(by_id) != spine_ids or len(by_id) != len(spine):
            raise SystemExit("OMI_ACTUALS_LIFECYCLE_BLOCKED_EXACT_FIXTURE_ID_PARITY")

        past_unverified = 0
        future_pending = 0
        verified_count = 0
        mismatches = []
        for fixture in spine:
            fixture_id = str(fixture["fixture_id"]).strip()
            row = by_id[fixture_id]
            if fixture_id in admitted:
                expected = {k: v for k, v in admitted[fixture_id].items() if k in ACTUAL_HEADERS}
                verified_count += 1
            else:
                kickoff = datetime.fromisoformat(str(fixture["kickoff_utc"]).replace("Z", "+00:00"))
                if kickoff.tzinfo is None or kickoff.utcoffset() is None:
                    raise SystemExit(f"OMI_ACTUALS_LIFECYCLE_BLOCKED_NAIVE_KICKOFF:{fixture_id}")
                kickoff = kickoff.astimezone(timezone.utc)
                expected = expected_pending(kickoff, as_of)
                if kickoff <= as_of:
                    past_unverified += 1
                else:
                    future_pending += 1

            for heading, expected_value in expected.items():
                actual_value = row[col[heading]]
                if actual_value != expected_value:
                    if len(mismatches) < 20:
                        mismatches.append({
                            "fixture_id": fixture_id,
                            "heading": heading,
                            "expected": expected_value,
                            "actual": actual_value,
                        })

        result = {
            "status": "PASS" if not mismatches else "FAIL",
            "report_as_of_utc": as_of.isoformat(),
            "cohort_rows": len(spine),
            "verified_actuals": verified_count,
            "past_unverified": past_unverified,
            "future_not_completed": future_pending,
            "pending_total": past_unverified + future_pending,
            "field_checks_per_fixture": len(ACTUAL_HEADERS),
            "mismatch_count": len(mismatches),
            "mismatch_examples": mismatches,
        }
        print(json.dumps(result, indent=2))
        if mismatches:
            raise SystemExit("OMI_ACTUALS_LIFECYCLE_BLOCKED_FIELD_MISMATCH")
        if verified_count + past_unverified + future_pending != len(spine):
            raise SystemExit("OMI_ACTUALS_LIFECYCLE_BLOCKED_ROW_ACCOUNTING")
    finally:
        wb.close()


if __name__ == "__main__":
    main()
