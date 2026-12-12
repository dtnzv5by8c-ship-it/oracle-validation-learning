#!/usr/bin/env python3
"""Deterministic Master OMI column-contract and locked-surface validator.

This validator does NOT invent or replace the historical A:ET serializer hash.
It provides a direct workbook-level safety check:
- exactly 264 canonical Market Intelligence headings;
- exact equality for every populated canonical Market Intelligence column (currently A:JD), including value/type/format/comment;
- every canonical heading has a comment;
- optional current-surface Fixture-ID parity against the supplied current spine;
- no blank canonical headings; repeated labels are allowed only at their exact governed column positions;
- no Excel error literals in the current surface.

Use this as a pre-export and independent QA guard. It is intentionally read-only.
"""
from __future__ import annotations
import argparse, csv, json, sys
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json"
EXPECTED_AET = "b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564"

def die(msg: str, **extra):
    payload={"status":"FAIL","error":msg,**extra}
    print(json.dumps(payload, indent=2))
    raise SystemExit(1)

def read_ids(path: Path) -> set[str]:
    with path.open(newline="", encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    if not rows or "fixture_id" not in rows[0]:
        die("CURRENT_SPINE_MISSING_FIXTURE_ID_COLUMN", path=str(path))
    ids=[str(r["fixture_id"]).strip() for r in rows if str(r.get("fixture_id","")).strip()]
    if len(ids)!=len(set(ids)):
        die("CURRENT_SPINE_DUPLICATE_FIXTURE_IDS", path=str(path))
    return set(ids)

def cell_signature(cell):
    comment = cell.comment.text if cell.comment else None
    return (cell.value, cell.data_type, cell.number_format, comment)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--canonical", required=True)
    ap.add_argument("--current-spine")
    args=ap.parse_args()

    schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
    extension=json.loads((ROOT/"docs/master_omi/CURRENT_MI_APPEND_V1.json").read_text(encoding="utf-8"))
    supplemental=json.loads((ROOT/"docs/master_omi/CURRENT_MI_APPEND_V2.json").read_text(encoding="utf-8"))
    headers=schema.get("headers", [])
    append_headers=extension.get("headers", [])
    supplemental_headers=supplemental.get("headers", [])
    current_headers=headers+append_headers+supplemental_headers
    if len(headers)!=264:
        die("SCHEMA_HEADER_COUNT_NOT_264", count=len(headers))
    expected_append_headers = [
        "FootyStats BTTS Potential %",
        "FootyStats Over 1.5 Potential %",
        "FootyStats Over 2.5 Potential %",
        "FootyStats Under 4.5 Potential %",
        "Research Predicted Total Goals",
        "Research Total Goals Probability %",
        "Research Predicted Match Outcome",
        "Research Match Outcome Probability %",
        "Research Scoring Profile",
        "Research Scoring Profile Probability %",
    ]
    expected_supplemental_headers = [
        "TFSI Home Research Score (0-100)",
        "TFSI Away Research Score (0-100)",
        "TFSI Research Difference",
        "TFSI Research Status",
        "TFSI Evidence Weight Coverage (0-100)",
        "TFSI Research Version",
        "TFSI Research As Of UTC",
        "Fixture Evidence Risk Profile %",
        "Fixture Evidence Risk Failed Checks",
        "Market-Implied Home % (No-Vig)",
        "Market-Implied Draw % (No-Vig)",
        "Market-Implied Away % (No-Vig)",
        "Market-Implied 1X2 Status",
        "Market-Implied Source Retrieved UTC",
    ]
    if (
        extension.get("extension_version") != "CURRENT_MI_APPEND_V1.1"
        or extension.get("base_columns") != 264
        or extension.get("append_only") is not True
        or len(append_headers) != 10
        or append_headers != expected_append_headers
        or extension.get("append_start_column") != "JE"
        or extension.get("append_end_column") != "JN"
        or extension.get("research_fields_start_column") != "JI"
        or extension.get("research_fields_end_column") != "JN"
    ):
        die("CURRENT_MI_APPEND_CONTRACT_INVALID")
    if (
        supplemental.get("extension_version") != "CURRENT_MI_APPEND_V2.0"
        or supplemental.get("base_columns") != 274
        or supplemental.get("append_only") is not True
        or len(supplemental_headers) != 14
        or supplemental_headers != expected_supplemental_headers
        or supplemental.get("append_start_column") != "JO"
        or supplemental.get("append_end_column") != "KB"
        or set(row.get("heading") for row in supplemental.get("fields", [])) != set(supplemental_headers)
    ):
        die("CURRENT_MI_SUPPLEMENTAL_APPEND_CONTRACT_INVALID")
    blank_headers=[i+1 for i,h in enumerate(headers) if not isinstance(h,str) or not h.strip()]
    if blank_headers:
        die("SCHEMA_HEADERS_BLANK", columns=blank_headers[:20])
    if schema.get("immutable_range")!="A:ET" or schema.get("immutable_column_count")!=150:
        die("SCHEMA_IMMUTABLE_CONTRACT_INVALID")

    canonical=load_workbook(args.canonical, data_only=False, read_only=False)
    candidate=load_workbook(args.candidate, data_only=False, read_only=False)

    if "Market Intelligence" not in canonical.sheetnames:
        die("CANONICAL_MARKET_INTELLIGENCE_MISSING")
    if "Market Intelligence" not in candidate.sheetnames:
        die("CANDIDATE_MARKET_INTELLIGENCE_MISSING")

    cws=canonical["Market Intelligence"]
    aws=candidate["Market Intelligence"]

    if cws.max_column!=264:
        die("CANONICAL_MARKET_INTELLIGENCE_WIDTH_INVALID", columns=cws.max_column)
    last_protected_column = cws.max_column
    if aws.max_column < last_protected_column:
        die("CANDIDATE_PROTECTED_SURFACE_HAS_FEWER_COLUMNS",
            candidate_columns=aws.max_column, protected_columns=last_protected_column)
    if [cws.cell(1,c).value for c in range(1,265)] != headers:
        die("CANONICAL_HEADER_CONTRACT_MISMATCH")
    if [aws.cell(1,c).value for c in range(1,265)] != headers:
        die("CANDIDATE_HEADER_CONTRACT_MISMATCH")

    missing_comments=[
        {"column": aws.cell(1,c).coordinate, "heading": headers[c-1]}
        for c in range(1,265) if not aws.cell(1,c).comment
    ]
    if missing_comments:
        die("CANDIDATE_HEADING_COMMENTS_MISSING", count=len(missing_comments), columns=missing_comments[:20])

    # Some canonical labels intentionally recur in separate column positions.
    # Preserve and validate them positionally; never collapse by heading text.
    heading_positions={}
    for index,heading in enumerate(headers, start=1):
        heading_positions.setdefault(heading, []).append(index)
    duplicate_headings={
        heading: positions for heading,positions in heading_positions.items()
        if len(positions)>1
    }

    # Direct full-width comparison against the exact canonical binary.
    # The protected boundary is measured from the baseline sheet at runtime;
    # do not hard-code A:ET or A:JI. Existing columns through JD are protected.
    if aws.max_row < cws.max_row:
        die("CANDIDATE_CANONICAL_SURFACE_HAS_FEWER_ROWS", candidate_rows=aws.max_row, canonical_rows=cws.max_row)

    differences=[]
    for r in range(1,cws.max_row+1):
        for col in range(1,last_protected_column+1):
            a=cell_signature(cws.cell(r,col))
            b=cell_signature(aws.cell(r,col))
            if a!=b:
                differences.append({
                    "cell":aws.cell(r,col).coordinate,
                    "canonical":a,
                    "candidate":b,
                })
                if len(differences)>=25:
                    break
        if len(differences)>=25:
            break
    if differences:
        die("A_ET_DIRECT_COMPARISON_FAILED", difference_count_at_least=len(differences), examples=differences)

    current_ids=None
    if "Market Intelligence CURRENT" in candidate.sheetnames:
        cur=candidate["Market Intelligence CURRENT"]
        if cur.max_column!=len(current_headers):
            die("CURRENT_SURFACE_WIDTH_INVALID", expected=len(current_headers), columns=cur.max_column)
        if [cur.cell(1,c).value for c in range(1,len(current_headers)+1)] != current_headers:
            die("CURRENT_SURFACE_HEADER_CONTRACT_MISMATCH")
        extension_missing_comments=[
            cur.cell(1,c).coordinate for c in range(265,len(current_headers)+1)
            if not cur.cell(1,c).comment
        ]
        if extension_missing_comments:
            die("CURRENT_SURFACE_APPEND_HEADING_COMMENTS_MISSING", columns=extension_missing_comments)
        if args.current_spine:
            current_ids=read_ids(Path(args.current_spine))
            # Fixture ID is canonical column AM = 39.
            out_ids=[str(cur.cell(r,39).value).strip() for r in range(2,cur.max_row+1) if str(cur.cell(r,39).value).strip()]
            if len(out_ids)!=len(set(out_ids)):
                die("CURRENT_SURFACE_DUPLICATE_FIXTURE_IDS")
            if set(out_ids)!=current_ids:
                die("CURRENT_SURFACE_FIXTURE_ID_PARITY_FAILED",
                    current_surface=len(out_ids), spine=len(current_ids),
                    missing_from_surface=sorted(current_ids-set(out_ids))[:20],
                    unexpected_in_surface=sorted(set(out_ids)-current_ids)[:20])

        # Independent field-level certification for the new append-only research/
        # market-reference extension. Every row must carry an explicit value or status.
        def col_index(heading):
            return current_headers.index(heading)+1

        def number_value(value):
            if isinstance(value, bool) or value is None:
                return None
            try:
                number=float(value)
            except (TypeError,ValueError):
                return None
            return number if math.isfinite(number) else None

        import math
        numeric_research_headers = [
            "TFSI Home Research Score (0-100)",
            "TFSI Away Research Score (0-100)",
            "TFSI Research Difference",
            "TFSI Evidence Weight Coverage (0-100)",
            "Fixture Evidence Risk Profile %",
        ]
        market_probability_headers = [
            "Market-Implied Home % (No-Vig)",
            "Market-Implied Draw % (No-Vig)",
            "Market-Implied Away % (No-Vig)",
        ]
        for row_number in range(2,cur.max_row+1):
            values={h:cur.cell(row_number,col_index(h)).value for h in supplemental.get("headers",[])}
            if any(values.get(h) in (None,"") for h in supplemental.get("headers",[])):
                die("CURRENT_SURFACE_SUPPLEMENTAL_FIELD_BLANK", row=row_number)
            for heading in numeric_research_headers:
                numeric=number_value(values.get(heading))
                if numeric is None:
                    die("CURRENT_SURFACE_SUPPLEMENTAL_NUMERIC_INVALID", row=row_number, heading=heading, value=values.get(heading))
            for heading in (
                "TFSI Home Research Score (0-100)",
                "TFSI Away Research Score (0-100)",
                "TFSI Evidence Weight Coverage (0-100)",
                "Fixture Evidence Risk Profile %",
            ):
                numeric=number_value(values.get(heading))
                if numeric is None or not 0<=numeric<=100:
                    die("CURRENT_SURFACE_SUPPLEMENTAL_NUMERIC_OUT_OF_RANGE", row=row_number, heading=heading, value=values.get(heading))
            if values.get("TFSI Research Version") != "TFSI_V1.0":
                die("CURRENT_SURFACE_TFSI_VERSION_MISMATCH", row=row_number, value=values.get("TFSI Research Version"))
            if values.get("TFSI Research Status") not in {"CALCULATED_FULL_EVIDENCE","CALCULATED_PARTIAL_EVIDENCE"}:
                die("CURRENT_SURFACE_TFSI_STATUS_INVALID", row=row_number, value=values.get("TFSI Research Status"))
            market_status=str(values.get("Market-Implied 1X2 Status") or "")
            market_values=[number_value(values.get(h)) for h in market_probability_headers]
            if market_status=="VERIFIED_PRE_KICKOFF_MARKET_IMPLIED_1X2":
                if any(value is None or not 0<=value<=100 for value in market_values):
                    die("CURRENT_SURFACE_MARKET_IMPLIED_NUMERIC_INVALID", row=row_number, values=market_values)
                if abs(sum(market_values)-100.0)>0.02:
                    die("CURRENT_SURFACE_MARKET_IMPLIED_NO_VIG_SUM_INVALID", row=row_number, values=market_values)
            else:
                if not market_status.startswith("UNAVAILABLE:") or any(
                    str(values.get(h) or "")!=market_status for h in market_probability_headers
                ):
                    die("CURRENT_SURFACE_MARKET_IMPLIED_UNAVAILABLE_REASON_INCONSISTENT", row=row_number, status=market_status)
            for heading in ("Home Evidence Risk","Away Evidence Risk"):
                risk_value=str(cur.cell(row_number,col_index(heading)).value or "")
                if risk_value not in {"LOW EVIDENCE RISK","MODERATE EVIDENCE RISK","HIGH EVIDENCE RISK"}:
                    die("CURRENT_SURFACE_RECOVERED_EVIDENCE_RISK_INVALID", row=row_number, heading=heading, value=risk_value)
            for heading in ("Home Risk Rationale","Away Risk Rationale"):
                rationale=str(cur.cell(row_number,col_index(heading)).value or "").strip()
                if not rationale or rationale.startswith("NOT_GRADED:"):
                    die("CURRENT_SURFACE_RECOVERED_EVIDENCE_RISK_RATIONALE_MISSING", row=row_number, heading=heading)

        errors=[]
        for row in cur.iter_rows():
            for cell in row:
                if isinstance(cell.value,str) and cell.value.startswith("#"):
                    errors.append(cell.coordinate)
                    if len(errors)>=20:
                        break
            if len(errors)>=20:
                break
        if errors:
            die("CURRENT_SURFACE_EXCEL_ERROR_LITERALS", examples=errors)

    print(json.dumps({
        "status":"PASS",
        "schema_columns":264,
        "protected_columns":last_protected_column,
        "protected_range":f"A:{aws.cell(1,last_protected_column).column_letter}",
        "heading_comments":264,
        "duplicate_headings_by_position":duplicate_headings,
        "direct_full_protected_range_comparison":"PASS",
        "current_surface_present":"Market Intelligence CURRENT" in candidate.sheetnames,
        "current_fixture_id_parity":"PASS" if current_ids is not None else "NOT_REQUESTED",
        "historical_a_et_serializer_hash_reference":EXPECTED_AET,
        "note":"Approved active integrity gate compares every populated canonical Market Intelligence column through the dynamically measured baseline extent (currently A:JD). Historical A:ET serializer hash is retained for provenance only."
    }, indent=2))

if __name__=="__main__":
    main()
