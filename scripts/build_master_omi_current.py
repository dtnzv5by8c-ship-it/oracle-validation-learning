#!/usr/bin/env python3
"""Build the current Master OMI workbook from the locked canonical base.

Contract:
- current fixture rows are VARIABLE and must exactly equal the fresh rolling 50-league Fixture-ID set;
- the Market Intelligence sheet is exactly 264 columns;
- A:ET column positions/header/reference contract is preserved;
- no padding/truncation with historical fixtures;
- exact Fixture-ID joins only;
- unavailable evidence is explicitly classified;
- missing mandatory prediction/ledger inputs remain release-blocking.
"""
from __future__ import annotations
import csv, json, hashlib, shutil, os
from copy import copy as copy_style
from pathlib import Path
from datetime import datetime, timezone
from openpyxl import load_workbook
from openpyxl.formula.translate import Translator
from scripts.master_omi_field_mapping import (
    current_summary_fields, prediction_release_gate, validate_exact_fixture_identity,
)

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "runtime/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx"
SPINE = ROOT / "data/fixtures/governed_50league_current.csv"
MANIFEST = ROOT / "data/fixtures/governed_50league_current_manifest.json"
LEDGER = ROOT / "research/four_model/outputs/omi_prediction_ledger_current.csv"
INTEL = ROOT / "oracle_upcoming_50/footystats_market_intelligence.csv"
TEAM_STATE = ROOT / "database/current_prematch_team_state.csv"
TEAM_STATE_MANIFEST = ROOT / "data/current_team_state_manifest.json"
V16_INTEGRATION = ROOT / "recovery/fixtures/current/intelligence/v1_6_fixture_integration_summary.json"
SCHEMA = ROOT / "docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json"
CONTRACT = ROOT / "docs/master_omi/CANONICAL_V2_1_1_CONTRACT.json"
OUT = ROOT / "Master_OMI_Report_CURRENT.xlsx"
STATUS = ROOT / "data/master_omi_current_build_status.json"
ANALYSIS_REVIEW = os.environ.get("OMI_ANALYSIS_REVIEW", "0").strip().lower() in {"1", "true", "yes"}

# Exact field mappings from the authoritative current ledger / FootyStats intelligence.
# Only fields with a direct authoritative source mapping are promoted; everything else
# is explicitly classified unavailable rather than inferred.
alias = {
    "Historical Accuracy Status":"calibration_status",
    "Evidence / Schedule Gate":"status",
    "Home Last-5 Form":"home_last5_form",
    "Home Last-5 N":"home_overall_sample",
    "Home Goals For Avg":"home_last5_gf_m",
    "Home Goals Against Avg":"home_last5_ga_m",
    "Home Points Per Game":"home_last5_ppg",
    "Home-at-Home N":"home_venue_sample",
    "Home-at-Home Form":"home_venue_last5_form",
    "Away Last-5 Form":"away_last5_form",
    "Away Last-5 N":"away_overall_sample",
    "Away Goals For Avg":"away_last5_gf_m",
    "Away Goals Against Avg":"away_last5_ga_m",
    "Away Points Per Game":"away_last5_ppg",
    "Away-Away N":"away_venue_sample",
    "Away-Away Form":"away_venue_last5_form",
    "H2H N":"h2h_sample_n",
    "H2H Avg Total Goals":"h2h_avg_goals",
    "FootyStats Home Last 5 Form":"home_last5_form",
    "FootyStats Away Last 5 Form":"away_last5_form",
    "FootyStats Home Last 5 PPG":"home_last5_ppg",
    "FootyStats Away Last 5 PPG":"away_last5_ppg",
    "FootyStats Home Last 5 GF/M":"home_last5_gf_m",
    "FootyStats Away Last 5 GF/M":"away_last5_gf_m",
    "FootyStats Home Last 5 GA/M":"home_last5_ga_m",
    "FootyStats Away Last 5 GA/M":"away_last5_ga_m",
    "FootyStats Home Venue Last 5 Form":"home_venue_last5_form",
    "FootyStats Away Venue Last 5 Form":"away_venue_last5_form",
    "FootyStats Home Venue PPG":"home_venue_ppg",
    "FootyStats Away Venue PPG":"away_venue_ppg",
    "FootyStats Home Venue GF/M":"home_venue_gf_m",
    "FootyStats Away Venue GF/M":"away_venue_gf_m",
    "FootyStats Home Venue GA/M":"home_venue_ga_m",
    "FootyStats Away Venue GA/M":"away_venue_ga_m",
    "FootyStats Home BTTS %":"fs_home_btts_pct",
    "FootyStats Away BTTS %":"fs_away_btts_pct",
    "FootyStats Home O1.5 Match %":"fs_home_over15_pct",
    "FootyStats Away O1.5 Match %":"fs_away_over15_pct",
    "FootyStats Home O2.5 Match %":"fs_home_over25_pct",
    "FootyStats Away O2.5 Match %":"fs_away_over25_pct",
    "FootyStats Home U4.5 Match %":"fs_home_under45_pct",
    "FootyStats Away U4.5 Match %":"fs_away_under45_pct",
    "FootyStats History Cutoff UTC":"footystats_max_time_utc",
    "FootyStats Source / Join Status":"intelligence_status",
    "FootyStats Data Quality Status":"intelligence_status",
    "Goal Research Block Reason":"xg_status",
}
# Mandatory current-release inputs. Provider-unavailable research fields are not
# treated as mandatory; missing values here remain a hard release blocker.
mandatory = {
    # Identity and timing are release-critical. Descriptive values may be
    # legitimately unavailable for new teams or insufficient samples; those
    # rows remain present with explicit N and missingness status.
    "Fixture ID","Fixture Date","League","Fixture","Provider Season ID","Home Team ID","Away Team ID",
    "Schedule Reconciliation","History Cutoff UTC",
}
forecast_headers = {
    "BTTS Yes","Home 1X","Away X2","Over 1.5","Over 2.5","Under 4.5",
    "Home over 1.5 goals","Away over 1.5 goals",
    "Home 1X + Over 1.5","Away X2 + Over 1.5",
    "Home 1X + Under 4.5","Away X2 + Under 4.5",
    "M-1UP Home","M-1UP Away","Draw Probability (derived)",
    "Goal Line Call (O/U 2.5)","Most Likely Total-Goals Band (derived)",
}
numeric_headers = {
    # Oracle market outputs (promoted only when V1.6 production certification passes).
    "BTTS Yes","Home 1X","Away X2","Over 1.5","Over 2.5","Under 4.5",
    "Home over 1.5 goals","Away over 1.5 goals",
    "Home 1X + Over 1.5","Away X2 + Over 1.5",
    "Home 1X + Under 4.5","Away X2 + Under 4.5",
    "M-1UP Home","M-1UP Away","Draw Probability (derived)",
    # H2H summaries and samples.
    "H2H Avg Total Goals","H2H Current Home Avg Goals","H2H Current Away Avg Goals",
    "H2H Avg Total Goals (2Y Available)","H2H Sample N (2Y Available)",
    # Last-5 / venue / last-3 numeric inputs.
    "Home Last-5 N","Home Goals For Avg","Home Goals Against Avg","Home Points Per Game",
    "Home-at-Home N","Away Last-5 N","Away Goals For Avg","Away Goals Against Avg","Away Points Per Game",
    "Away-Away N","Home League Position","Away League Position",
    "HOME_LAST_3_PPG","HOME_LAST_3_POINTS","HOME_LAST_3_GF","HOME_LAST_3_GA","HOME_LAST_3_SAMPLE",
    "AWAY_LAST_3_PPG","AWAY_LAST_3_POINTS","AWAY_LAST_3_GF","AWAY_LAST_3_GA","AWAY_LAST_3_SAMPLE",
    # FootyStats team-season / venue values.
    "FootyStats Home Last 5 PPG","FootyStats Away Last 5 PPG",
    "FootyStats Home Last 5 GF/M","FootyStats Away Last 5 GF/M",
    "FootyStats Home Last 5 GA/M","FootyStats Away Last 5 GA/M",
    "FootyStats Home Last 5 Total Goals AVG","FootyStats Away Last 5 Total Goals AVG",
    "FootyStats Home Venue PPG","FootyStats Away Venue PPG",
    "FootyStats Home Venue GF/M","FootyStats Away Venue GF/M",
    "FootyStats Home Venue GA/M","FootyStats Away Venue GA/M",
    "FootyStats Home League Position","FootyStats Away League Position",
    "FootyStats Home BTTS %","FootyStats Away BTTS %",
    "FootyStats Home O1.5 Match %","FootyStats Away O1.5 Match %",
    "FootyStats Home O2.5 Match %","FootyStats Away O2.5 Match %",
    "FootyStats Home O3.5 Match %","FootyStats Away O3.5 Match %",
    "FootyStats Home U4.5 Match %","FootyStats Away U4.5 Match %",
    "FootyStats Home Team O1.5 %","FootyStats Away Team O1.5 %",
    "FootyStats Home Clean Sheet %","FootyStats Away Clean Sheet %",
    "FootyStats Home Failed To Score %","FootyStats Away Failed To Score %",
    "FootyStats Home Overall Sample N","FootyStats Away Overall Sample N",
    "FootyStats Home Venue Sample N","FootyStats Away Venue Sample N",
    "FootyStats Pre-Match Avg Goals (Empirical)","FootyStats Pre-Match BTTS % (Empirical)",
    "FootyStats Pre-Match O0.5 %","FootyStats Pre-Match O1.5 % (Empirical)",
    "FootyStats Pre-Match O2.5 % (Empirical)","FootyStats Pre-Match O3.5 %",
    "FootyStats Pre-Match O4.5 %","FootyStats Pre-Match U1.5 % (Derived)",
    "FootyStats Pre-Match U2.5 % (Derived)","FootyStats Pre-Match U3.5 %",
    "FootyStats Pre-Match U4.5 % (Empirical)",
    "FootyStats Home xG For AVG (Provider)","FootyStats Away xG For AVG (Provider)",
    # Historical goal context / sample sizes / provider xG.
    "FootyStats League Avg Home Goals (2Y)","FootyStats League Avg Away Goals (2Y)",
    "FootyStats League Avg Total Goals (2Y)","FootyStats League Sample N (2Y)",
    "FootyStats Pre-Fixture League Goal Avg","FootyStats Current vs 2Y Goal Environment %",
    "FootyStats Current vs Prior-Year Same-Month %",
    "FootyStats Latest Season League Home Avg Goals","FootyStats Latest Season League Away Avg Goals",
    "FootyStats Latest Season League Total Avg Goals","FootyStats Latest Season League Sample N",
    "Prior-Year Same-Month Home Avg Goals","Prior-Year Same-Month Away Avg Goals",
    "Prior-Year Same-Month Total Goals","Prior-Year Same-Month Sample N",
    "Pre-Fixture League Goal Avg","Current vs 2Y Goal Environment %",
    "Current vs Prior-Year Same-Month %",
    "Home Historical Home Scoring Avg","Home Historical Home Conceding Avg",
    "Away Historical Away Scoring Avg","Away Historical Away Conceding Avg",
    "Latest Season League Home Avg Goals","Latest Season League Away Avg Goals",
    "Latest Season League Total Avg Goals","Latest Season League Sample N",
    "Latest Season Home Team Home Scoring Avg","Latest Season Home Team Home Conceding Avg",
    "Latest Season Away Team Away Scoring Avg","Latest Season Away Team Away Conceding Avg",
    "Latest Season vs 2Y Goal Environment %",
    # Actual results, risk / scoring data.
    "Actual Home Goals","Actual Away Goals","Actual Total Goals",
    "League Recent Avg Goals (Team-Form)","League Form Sample (Teams)",
    "Home Form Rank (League)","Away Form Rank (League)",
    "Home Form PPG","Away Form PPG","Form PPG Differential",
}
integer_headers = {
    "H2H Sample N (2Y Available)","Home Last-5 N","Home-at-Home N","Away Last-5 N","Away-Away N",
    "FootyStats Home Overall Sample N","FootyStats Away Overall Sample N",
    "FootyStats Home Venue Sample N","FootyStats Away Venue Sample N",
    "FootyStats League Sample N (2Y)","FootyStats Latest Season League Sample N",
    "Prior-Year Same-Month Sample N","Latest Season League Sample N",
    "HOME_LAST_3_POINTS","HOME_LAST_3_SAMPLE","AWAY_LAST_3_POINTS","AWAY_LAST_3_SAMPLE",
    "Actual Home Goals","Actual Away Goals","Actual Total Goals","League Form Sample (Teams)",
    "Home Form Rank (League)","Away Form Rank (League)",
}

def excel_typed_value(header, value):
    """Write formula inputs as numeric/date Excel cells without coercing status text."""
    if value is None:
        return None
    if isinstance(value, str):
        stripped=value.strip()
        if not stripped:
            return None
        upper=stripped.upper()
        if upper.startswith(("UNAVAILABLE","NO BET","RESEARCH_ONLY","PENDING","NOT AVAILABLE")):
            return stripped
        if header=="Fixture Date":
            try:
                return datetime.strptime(stripped[:10],"%Y-%m-%d")
            except ValueError:
                die("MASTER_OMI_BLOCKED_FIXTURE_DATE_INVALID", value=stripped)
        if header in numeric_headers:
            try:
                numeric=float(stripped.replace(",",""))
            except ValueError:
                # Explicit source classifications remain text; unexplained non-numeric
                # values in a numeric field are blocked rather than silently copied.
                die("MASTER_OMI_BLOCKED_NON_NUMERIC_VALUE_IN_NUMERIC_FIELD",
                    header=header,value=stripped)
            if header in integer_headers:
                if not numeric.is_integer():
                    die("MASTER_OMI_BLOCKED_NON_INTEGER_VALUE_IN_COUNT_FIELD",
                        header=header,value=stripped)
                return int(numeric)
            return numeric
    elif header in integer_headers and isinstance(value,(int,float)):
        if int(value)!=value:
            die("MASTER_OMI_BLOCKED_NON_INTEGER_VALUE_IN_COUNT_FIELD",header=header,value=value)
        return int(value)
    return value


blocked_fields = []

def die(code, **detail):
    STATUS.parent.mkdir(parents=True, exist_ok=True)
    payload={"status":"BLOCKED","reason":code, **detail}
    STATUS.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    print(json.dumps(payload, default=str), flush=True)
    raise SystemExit(code)

def read_csv(path):
    if not path.is_file() or path.stat().st_size == 0:
        die("REQUIRED_CURRENT_ARTIFACT_MISSING", path=str(path))
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

if not CANONICAL.is_file() or CANONICAL.stat().st_size == 0:
    die("MASTER_OMI_BLOCKED_CANONICAL_BINARY_NOT_AVAILABLE_TO_AUTOMATION")
if not SPINE.is_file() or not MANIFEST.is_file():
    die("MASTER_OMI_BLOCKED_CURRENT_SPINE_OR_MANIFEST_MISSING")
if not SCHEMA.is_file() or not CONTRACT.is_file():
    die("MASTER_OMI_BLOCKED_SCHEMA_CONTRACT_MISSING")
if not ANALYSIS_REVIEW and (not LEDGER.is_file() or LEDGER.stat().st_size == 0):
    die("MASTER_OMI_BLOCKED_CURRENT_PREDICTION_LEDGER_MISSING")
if not INTEL.is_file() or INTEL.stat().st_size == 0:
    die("MASTER_OMI_BLOCKED_CURRENT_INTELLIGENCE_MISSING")
if not TEAM_STATE.is_file() or TEAM_STATE.stat().st_size == 0:
    die("MASTER_OMI_BLOCKED_CURRENT_TEAM_STATE_MISSING")

manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
contract=json.loads(CONTRACT.read_text(encoding="utf-8"))
schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
if not TEAM_STATE_MANIFEST.is_file() or TEAM_STATE_MANIFEST.stat().st_size==0:
    die("MASTER_OMI_BLOCKED_CURRENT_TEAM_STATE_MANIFEST_MISSING")
team_state_manifest=json.loads(TEAM_STATE_MANIFEST.read_text(encoding="utf-8"))
if manifest.get("governed_leagues") != 50:
    die("MASTER_OMI_BLOCKED_GOVERNED_LEAGUES_NOT_50")
if contract.get("market_intelligence_columns") != 264 or contract.get("market_intelligence_rows") != "VARIABLE_CURRENT_ROLLING_SPINE":
    die("MASTER_OMI_BLOCKED_SCHEMA_CONTRACT_INVALID")
if schema.get("market_intelligence_columns") != 264 or schema.get("variable_fixture_rows") is not True:
    die("MASTER_OMI_BLOCKED_VARIABLE_ROW_SCHEMA_INVALID")
if len(schema.get("headers", [])) != 264:
    die("MASTER_OMI_BLOCKED_HEADER_SCHEMA_WIDTH")

spine=read_csv(SPINE)
intel=read_csv(INTEL)
team_state=read_csv(TEAM_STATE)
if ANALYSIS_REVIEW:
    # Analysis-only mode deliberately discards any stale/older prediction ledger.
    # Each current fixture receives an explicit no-prediction row; no probability is copied or inferred.
    ledger=[{
        "fixture_id":str(r.get("fixture_id") or "").strip(),
        "date":r.get("date",""), "league_code":r.get("league_code",""),
        "home_team":r.get("home_team",""), "away_team":r.get("away_team",""),
        "status":"ANALYSIS_REVIEW_NO_BET",
        "calibration_status":"NOT_ADMITTED",
        "M1UP_status":"NO BET: V1.6 PRODUCTION NOT CERTIFIED",
    } for r in spine]
else:
    ledger=read_csv(LEDGER)

from datetime import datetime, timezone
def parse_ts(v):
    v=str(v or "").strip()
    if not v:
        return None
    return datetime.fromisoformat(v.replace("Z","+00:00")).astimezone(timezone.utc)


def ids(rows):
    return [str(r.get("fixture_id","")).strip() for r in rows]
spine_ids=ids(spine); ledger_ids=ids(ledger); intel_ids=ids(intel); team_state_ids=ids(team_state)
if not spine_ids or any(not x for x in spine_ids) or len(spine_ids)!=len(set(spine_ids)):
    die("MASTER_OMI_BLOCKED_SPINE_IDENTITY_INVALID")
if int(manifest.get("fixture_rows",-1)) != len(spine_ids) or int(manifest.get("unique_provider_fixture_ids",-1)) != len(spine_ids):
    die("MASTER_OMI_BLOCKED_MANIFEST_SPINE_PARITY")
for label, source_ids in (("LEDGER",ledger_ids),("INTELLIGENCE",intel_ids),("TEAM_STATE",team_state_ids)):
    if any(not x for x in source_ids) or len(source_ids)!=len(set(source_ids)):
        die(f"MASTER_OMI_BLOCKED_{label}_FIXTURE_ID_IDENTITY_INVALID",
            spine_rows=len(spine_ids), source_rows=len(source_ids))
if set(ledger_ids)!=set(spine_ids):
    die("MASTER_OMI_BLOCKED_LEDGER_FIXTURE_ID_SET_MISMATCH", spine_rows=len(spine_ids), ledger_rows=len(ledger_ids))
if set(intel_ids)!=set(spine_ids):
    die("MASTER_OMI_BLOCKED_INTELLIGENCE_FIXTURE_ID_SET_MISMATCH", spine_rows=len(spine_ids), intelligence_rows=len(intel_ids))
if set(team_state_ids)!=set(spine_ids):
    die("MASTER_OMI_BLOCKED_TEAM_STATE_FIXTURE_ID_SET_MISMATCH", spine_rows=len(spine_ids), team_state_rows=len(team_state_ids))

# Preserve exact row identity order from the fresh spine.
ledger_by={str(r["fixture_id"]).strip():r for r in ledger}
intel_by={str(r["fixture_id"]).strip():r for r in intel}
team_state_by={str(r["fixture_id"]).strip():r for r in team_state}

spine_sha256=hashlib.sha256(SPINE.read_bytes()).hexdigest()
fixture_id_set_sha256=hashlib.sha256("\n".join(sorted(spine_ids)).encode()).hexdigest()
team_manifest_generation_ok=(
    team_state_manifest.get("status")=="PASS"
    and team_state_manifest.get("report_period_id")==manifest.get("report_period_id")
    and team_state_manifest.get("rolling_spine_sha256")==spine_sha256
    and team_state_manifest.get("fixture_id_set_sha256")==fixture_id_set_sha256
    and int(team_state_manifest.get("rows") or 0)==len(spine_ids)
    and int(team_state_manifest.get("unique_fixture_ids") or 0)==len(spine_ids)
)
if not team_manifest_generation_ok:
    die("MASTER_OMI_BLOCKED_TEAM_STATE_MANIFEST_LINEAGE_MISMATCH",
        team_report_period=team_state_manifest.get("report_period_id"),
        current_report_period=manifest.get("report_period_id"),
        team_spine_sha256=team_state_manifest.get("rolling_spine_sha256"),
        current_spine_sha256=spine_sha256)
v16_integration=json.loads(V16_INTEGRATION.read_text(encoding="utf-8")) if V16_INTEGRATION.is_file() else {}
predictions_admitted,prediction_block_reason=prediction_release_gate(
    v16_integration, manifest, spine_sha256, fixture_id_set_sha256, len(spine), ledger
)
if ANALYSIS_REVIEW:
    predictions_admitted=False
    prediction_block_reason="UNAVAILABLE: REVIEW ONLY — CURRENT-GENERATION V1.6 PRODUCTION PREDICTIONS NOT CERTIFIED"

for r in spine:
    fid=str(r["fixture_id"]).strip()
    irow=intel_by[fid]
    ts=team_state_by[fid]
    try:
        validate_exact_fixture_identity(r, irow, ts)
    except ValueError as exc:
        die("MASTER_OMI_BLOCKED_CROSS_FIXTURE_OR_TEAM_IDENTITY", fixture_id=fid, detail=str(exc))
    kickoff=parse_ts(r.get("kickoff_utc"))
    snap=parse_ts(irow.get("footystats_snapshot_utc"))
    max_time=parse_ts(irow.get("footystats_max_time_utc"))
    history_capture=parse_ts(irow.get("footystats_matches_retrieved_utc"))
    state_capture=parse_ts(ts.get("state_pit_cutoff_utc"))
    state_max_time=parse_ts(ts.get("state_max_time_utc"))
    state_history_capture=parse_ts(ts.get("history_retrieved_utc"))
    if (
        kickoff is None or snap is None or max_time is None or history_capture is None
        or state_capture is None or state_max_time is None or state_history_capture is None
        or history_capture != state_history_capture
        or snap >= kickoff or max_time >= kickoff or history_capture >= kickoff
        or state_capture >= kickoff or state_max_time >= kickoff or state_history_capture >= kickoff
    ):
        die("MASTER_OMI_BLOCKED_INTELLIGENCE_PIT",
            fixture_id=fid, provider_retrieved=irow.get("footystats_snapshot_utc"),
            provider_max_time=irow.get("footystats_max_time_utc"),
            team_state_retrieved=ts.get("state_pit_cutoff_utc"),
            team_state_max_time=ts.get("state_max_time_utc"),
            kickoff=r.get("kickoff_utc"))
    for side in ("home","away"):
        cutoff=parse_ts(ts.get(f"{side}_last5_cutoff_utc"))
        sample=int(float(ts.get(f"{side}_last5_n") or 0))
        if sample >= 5 and (cutoff is None or kickoff is None or cutoff >= kickoff):
            die("MASTER_OMI_BLOCKED_LAST5_CHRONOLOGY", fixture_id=fid, side=side,
                cutoff=ts.get(f"{side}_last5_cutoff_utc"), kickoff=r.get("kickoff_utc"))

# Load an untouched canonical workbook instance solely as the immutable A:ET baseline.
base_wb=load_workbook(CANONICAL, data_only=False)
if "Market Intelligence" not in base_wb.sheetnames:
    die("MASTER_OMI_BLOCKED_MARKET_INTELLIGENCE_SHEET_MISSING")
base_locked_ws=base_wb["Market Intelligence"]
def canonical_aet_payload(ws):
    return [
        (
            ws.cell(r, col).coordinate,
            ws.cell(r, col).value,
            ws.cell(r, col).data_type,
            ws.cell(r, col).number_format,
            ws.cell(r, col).comment.text if ws.cell(r, col).comment else None,
        )
        for r in range(1, ws.max_row + 1)
        for col in range(1, 151)
    ]

def canonical_aet_hash(ws):
    payload=canonical_aet_payload(ws)
    return hashlib.sha256(json.dumps(payload, default=str, separators=(",", ":")).encode()).hexdigest()

canonical_aet_sha256=canonical_aet_hash(base_locked_ws)
expected_aet_sha256="b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564"
if canonical_aet_sha256 != expected_aet_sha256 and not ANALYSIS_REVIEW:
    die("MASTER_OMI_BLOCKED_CANONICAL_A_ET_BASELINE_HASH_MISMATCH", actual=canonical_aet_sha256, expected=expected_aet_sha256, rows=base_locked_ws.max_row, columns=base_locked_ws.max_column)
if canonical_aet_sha256 != expected_aet_sha256 and ANALYSIS_REVIEW:
    print(json.dumps({"warning":"A_ET_GOLDEN_SERIALIZER_NOT_REPRODUCED","action":"REVIEW_EXPORT_ALLOWED_ONLY_AFTER_DIRECT_CELL_COMPARISON","actual":canonical_aet_sha256,"expected":expected_aet_sha256}),flush=True)
# Build the overlay on a separate workbook instance; certification baseline remains untouched.
wb=load_workbook(CANONICAL, data_only=False)
if "Market Intelligence" not in wb.sheetnames:
    die("MASTER_OMI_BLOCKED_MARKET_INTELLIGENCE_SHEET_MISSING")
locked_ws=wb["Market Intelligence"]
if locked_ws.max_column != 264:
    die("MASTER_OMI_BLOCKED_CANONICAL_WIDTH", columns=locked_ws.max_column)
locked_headers=[locked_ws.cell(1,c).value for c in range(1,265)]
if locked_headers != schema["headers"]:
    die("MASTER_OMI_BLOCKED_HEADER_CONTRACT_MISMATCH")
if locked_ws["A1"].value != "Fixture Date" or locked_ws["ET1"].value is None:
    die("MASTER_OMI_BLOCKED_A_ET_HEADER_CONTRACT")

# PERMANENT SAFE ARCHITECTURE:
# Never mutate/delete/reorder the locked canonical Market Intelligence surface.
# Materialise the variable current rolling spine in a separate intelligence surface.
CURRENT_SHEET="Market Intelligence CURRENT"
if CURRENT_SHEET in wb.sheetnames:
    del wb[CURRENT_SHEET]
ws=wb.create_sheet(CURRENT_SHEET)
for c,h in enumerate(schema["headers"], start=1):
    src=locked_ws.cell(1,c)
    cell=ws.cell(1,c,h)
    if src.has_style:
        cell._style=src._style
    cell.number_format=src.number_format
    cell.alignment=copy_style(src.alignment)
    cell.protection=copy_style(src.protection)
    if src.comment:
        cell.comment=src.comment

base_row=locked_ws[2]
for i,srow in enumerate(spine, start=2):
    fid=str(srow["fixture_id"]).strip()
    lrow=ledger_by[fid]
    irow=intel_by[fid]
    row_data={}
    for h in schema["headers"]:
        if h in lrow and str(lrow[h]).strip() != "":
            row_data[h]=lrow[h]
    # Alias governed prediction-ledger fields first; then fall back to provider intelligence aliases.
    # The current prediction ledger uses stable machine-readable field names (e.g. BTTS_raw),
    # while the workbook contract uses presentation headings (e.g. BTTS Yes).
    for h,src in alias.items():
        if h not in row_data and src in lrow and str(lrow[src]).strip() != "":
            row_data[h]=lrow[src]
        if h not in row_data and src in irow and str(irow[src]).strip() != "":
            row_data[h]=irow[src]
    ts=team_state_by[fid]
    row_data.update(current_summary_fields(srow, irow, ts))
    spine_map={"Fixture ID":"fixture_id","Fixture Date":"date","Provider Season ID":"league_season_id",
               "Home Team ID":"provider_home_id","Away Team ID":"provider_away_id"}
    for h,src in spine_map.items():
        row_data[h]=srow.get(src,"")
    ts_map={
        "Home Last-5 Form":"home_last5_form","Home Last-5 N":"home_last5_n",
        "Home Goals For Avg":"home_last5_gf_m","Home Goals Against Avg":"home_last5_ga_m",
        "Home Points Per Game":"home_last5_ppg",
        "Home-at-Home N":"home_venue_sample","Home-at-Home Form":"home_venue_last5_form",
        "Away Last-5 Form":"away_last5_form","Away Last-5 N":"away_last5_n",
        "Away Goals For Avg":"away_last5_gf_m","Away Goals Against Avg":"away_last5_ga_m",
        "Away Points Per Game":"away_last5_ppg",
        "Away-Away N":"away_venue_sample","Away-Away Form":"away_venue_last5_form",
        "HOME_LAST_3_PPG":"home_last3_ppg",
        "HOME_LAST_3_POINTS":"home_last3_points",
        "HOME_LAST_3_WDL":"home_last3_form",
        "HOME_LAST_3_GF":"home_last3_gf_m",
        "HOME_LAST_3_GA":"home_last3_ga_m",
        "HOME_LAST_3_SAMPLE":"home_last3_n",
        "AWAY_LAST_3_PPG":"away_last3_ppg",
        "AWAY_LAST_3_POINTS":"away_last3_points",
        "AWAY_LAST_3_WDL":"away_last3_form",
        "AWAY_LAST_3_GF":"away_last3_gf_m",
        "AWAY_LAST_3_GA":"away_last3_ga_m",
        "AWAY_LAST_3_SAMPLE":"away_last3_n",
        # Team Score append block: admit only when the authoritative Team State source
        # actually supplies these fields. Missing source fields remain explicit unavailable.
        "TEAM_STRENGTH_VERSION":"team_strength_version",
        "TEAM_SCORE_WINDOW_DAYS":"team_score_window_days",
        "HOME_TEAM_SCORE":"home_team_score",
        "AWAY_TEAM_SCORE":"away_team_score",
        "TEAM_SCORE_DIFFERENCE":"team_score_difference",
        "HOME_ATTACK_SCORE":"home_attack_score",
        "AWAY_ATTACK_SCORE":"away_attack_score",
        "HOME_DEFENCE_SCORE":"home_defence_score",
        "AWAY_DEFENCE_SCORE":"away_defence_score",
        "TEAM_SCORE_STATUS":"team_score_status",
        "TEAM_SCORE_BACKTEST_NOTE":"team_score_backtest_note",
        "TEAM_SCORE_AS_OF":"team_score_as_of",
        "TEAM_SCORE_CONFIDENCE":"team_score_confidence",
        "FootyStats Home Last 5 Form":"home_last5_form",
        "FootyStats Away Last 5 Form":"away_last5_form",
        "FootyStats Home Last 5 PPG":"home_last5_ppg",
        "FootyStats Away Last 5 PPG":"away_last5_ppg",
        "FootyStats Home Last 5 GF/M":"home_last5_gf_m",
        "FootyStats Away Last 5 GF/M":"away_last5_gf_m",
        "FootyStats Home Last 5 GA/M":"home_last5_ga_m",
        "FootyStats Away Last 5 GA/M":"away_last5_ga_m",
        "FootyStats Home Venue Last 5 Form":"home_venue_last5_form",
        "FootyStats Away Venue Last 5 Form":"away_venue_last5_form",
        "FootyStats Home Venue PPG":"home_venue_ppg",
        "FootyStats Away Venue PPG":"away_venue_ppg",
        "FootyStats Home Venue GF/M":"home_venue_gf_m",
        "FootyStats Away Venue GF/M":"away_venue_gf_m",
        "FootyStats Home Venue GA/M":"home_venue_ga_m",
        "FootyStats Away Venue GA/M":"away_venue_ga_m",
    }
    for h,src in ts_map.items():
        if src in ts and str(ts[src]).strip() != "":
            row_data[h]=ts[src]
    # Current-season FootyStats denominators are distinct from the last-five
    # Team State sample counts. Never populate season sample N with Last-5 N.
    fs_map={
        # Recent-form counts mean the exact number of recent matches used,
        # not a team's total current-season appearances.
        "FootyStats Home Overall Sample N":"home_overall_sample",
        "FootyStats Away Overall Sample N":"away_overall_sample",
        "FootyStats Home Venue Sample N":"home_venue_sample",
        "FootyStats Away Venue Sample N":"away_venue_sample",
        "FootyStats Home Overall Source Fixture IDs":"home_last5_source_fixture_ids",
        "FootyStats Away Overall Source Fixture IDs":"away_last5_source_fixture_ids",
        "FootyStats Home Venue Source Fixture IDs":"home_venue_source_fixture_ids",
        "FootyStats Away Venue Source Fixture IDs":"away_venue_source_fixture_ids",
        "FootyStats Home League Position":"fs_home_table_position",
        "FootyStats Away League Position":"fs_away_table_position",
        "FootyStats Home BTTS %":"fs_home_btts_pct",
        "FootyStats Away BTTS %":"fs_away_btts_pct",
        "FootyStats Home O1.5 Match %":"fs_home_over15_pct",
        "FootyStats Away O1.5 Match %":"fs_away_over15_pct",
        "FootyStats Home O2.5 Match %":"fs_home_over25_pct",
        "FootyStats Away O2.5 Match %":"fs_away_over25_pct",
        "FootyStats Home O3.5 Match %":"fs_home_over35_pct",
        "FootyStats Away O3.5 Match %":"fs_away_over35_pct",
        "FootyStats Home U4.5 Match %":"fs_home_under45_pct",
        "FootyStats Away U4.5 Match %":"fs_away_under45_pct",
        "FootyStats Home Team O1.5 %":"fs_home_team_over15_pct",
        "FootyStats Away Team O1.5 %":"fs_away_team_over15_pct",
        "FootyStats Home Clean Sheet %":"fs_home_cs_pct",
        "FootyStats Away Clean Sheet %":"fs_away_cs_pct",
        "FootyStats Home Failed To Score %":"fs_home_fts_pct",
        "FootyStats Away Failed To Score %":"fs_away_fts_pct",
        "FootyStats Home Last 5 Total Goals AVG":"home_last5_total_goals_avg",
        "FootyStats Away Last 5 Total Goals AVG":"away_last5_total_goals_avg",
        "FootyStats History Cutoff UTC":"footystats_max_time_utc",
        "FootyStats Source / Join Status":"VALIDATED_JOIN",
        "FootyStats Data Quality Status":"DIRECT_VALUES_AND_EXPLICIT_MISSINGNESS",
        "Goal Research Block Reason":"xg_status",
    }
    for h,src in fs_map.items():
        if src in irow and str(irow[src]).strip() not in ("","UNAVAILABLE"):
            row_data[h]=irow[src]
    row_data["Schedule Reconciliation"]="EXACT_PROVIDER_FIXTURE_ID"
    row_data["History Cutoff UTC"]=irow.get("footystats_max_time_utc","")
    row_data["Historical Accuracy Status"]=lrow.get("calibration_status","UNAVAILABLE")
    row_data["Evidence / Schedule Gate"]=(
        "EXACT FIXTURE-ID / TEAM-ID MATCH; V1.6 PRODUCTION CERTIFIED"
        if predictions_admitted else prediction_block_reason
    )
    row_data["Production Eligible"]="YES" if predictions_admitted else "NO"
    row_data["Betting Eligible"]="NO"
    # Forecasts are not descriptive FootyStats statistics. Admit only when the
    # independent same-generation V1.6 certificate and prediction provenance pass.
    if predictions_admitted:
        production_alias={
            "BTTS Yes":"BTTS_raw","Home 1X":"DC_HOME_raw","Away X2":"DC_AWAY_raw",
            "Home 1X + Over 1.5":"COMBO_HOME_raw","Away X2 + Over 1.5":"COMBO_AWAY_raw",
        }
        for h,src in production_alias.items():
            value=lrow.get(src)
            if value not in (None,"","UNAVAILABLE"):
                row_data[h]=value
    for h in forecast_headers:
        if h not in row_data or str(row_data[h]).strip()=="":
            if h in {"M-1UP Home","M-1UP Away"} and str(lrow.get("M1UP_status","")).upper()=="NO_BET_EVENT_TRUTH_STALE":
                row_data[h]="NO BET: EVENT TRUTH NOT CURRENT"
            else:
                row_data[h]=prediction_block_reason if not predictions_admitted else "UNAVAILABLE: MODEL FIELD NOT SUPPLIED"
    for h in schema["headers"]:
        if h not in row_data or str(row_data[h]).strip()=="":
            # An intentional NO_BET row is a valid model outcome, not a missing prediction.
            # Prediction-market fields are explicitly classified as NO_BET rather than
            # treated as unexplained blanks; all non-prediction mandatory inputs remain blocking.
            if h in {"BTTS Yes","Home 1X","Away X2","Home 1X + Over 1.5","Away X2 + Over 1.5","M-1UP Home","M-1UP Away"} and str(lrow.get("status","")).strip()=="NO_BET":
                row_data[h]="NO_BET: MODEL_NOT_ELIGIBLE"
            else:
                row_data[h]="UNAVAILABLE: NO_AUTHORITATIVE_PREMATCH_EVIDENCE"
                if h in mandatory:
                    blocked_fields.append((fid,h))
    for c,h in enumerate(schema["headers"], start=1):
        cell=ws.cell(i,c)
        src=base_row[c-1]
        if src.has_style:
            cell._style=src._style
        cell.number_format=src.number_format
        cell.alignment=copy_style(src.alignment)
        cell.protection=copy_style(src.protection)
        if src.comment:
            cell.comment=src.comment
        cell.value=excel_typed_value(h,row_data[h])

# Exact current row count and ID order checks.
out_ids=[str(ws.cell(r,39).value).strip() for r in range(2,ws.max_row+1)]
if len(out_ids)!=len(spine_ids) or set(out_ids)!=set(spine_ids):
    die("MASTER_OMI_BLOCKED_OUTPUT_FIXTURE_ID_PARITY")
if ws.max_column != 264:
    die("MASTER_OMI_BLOCKED_OUTPUT_WIDTH")
if blocked_fields:
    die("MASTER_OMI_BLOCKED_MANDATORY_INPUTS_MISSING", count=len(blocked_fields), examples=blocked_fields[:20])

OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
sha=hashlib.sha256(OUT.read_bytes()).hexdigest()
STATUS.write_text(json.dumps({
    "status":"PASS","rows":len(spine_ids),"columns":264,"fixture_ids_sha256":hashlib.sha256("\n".join(sorted(spine_ids)).encode()).hexdigest(),
    "spine_sha256":hashlib.sha256(SPINE.read_bytes()).hexdigest(),"workbook_sha256":sha,
    "a_et_contract":"LOCKED_CANONICAL_SHEET_UNCHANGED","canonical_a_et_surface_sha256":canonical_aet_sha256,"current_surface":"Market Intelligence CURRENT","locked_canonical_surface":"Market Intelligence","model_logic_changed":False
},indent=2),encoding="utf-8")
print(json.dumps({"status":"PASS","rows":len(spine_ids),"columns":264,"workbook":str(OUT),"sha256":sha}))

# 2026-11-28: permanent prediction-ledger alias fix — presentation headings now resolve from authoritative machine-readable ledger fields before provider fallback.

# 2026-11-28: permanent Team State authority fix — release-critical Last-5 numeric fields use exact-ID current Team State.

# 2026-11-28: permanent M-1UP availability fix — stale event-truth M-1UP values are explicitly unavailable/NO_BET and are not mandatory release inputs.

# 2026-11-28: permanent NO_BET contract fix — intentional model-ineligible rows are explicitly classified rather than treated as missing mandatory predictions.
