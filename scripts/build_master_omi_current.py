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
from openpyxl.comments import Comment
from openpyxl.formula.translate import Translator
from openpyxl.styles import Font, Alignment
from scripts.master_omi_ooxml import xlsx_sheet_part
from scripts.master_omi_excel_values import excel_cell_value
from scripts.master_omi_field_mapping import (
    current_summary_fields, footystats_match_potential_fields,
    footystats_team_intelligence_fields, footystats_goal_context_qa_row,
    team_strength_fields,
    prediction_release_gate, validate_exact_fixture_identity,
)
from scripts.master_omi_research_forecast_fields import research_six_field_fields
from scripts.master_omi_actuals import verified_actuals_by_fixture, pending_actuals_fields
from scripts.master_omi_legacy_evidence_metrics import build_legacy_evidence_metrics, write_evidence_risk_qa_sheet
from scripts.master_omi_data_currency import build_data_currency_map
from scripts.master_omi_market_implied import build_market_implied_sheet
from scripts.master_omi_goal_environment import build_goal_environment_rows, write_goal_environment_sheet
from scripts.master_omi_league_team_ranking import build_league_form_rank_rows
from scripts.master_omi_league_form_qa import write_league_form_qa_sheet
from scripts.master_omi_team_o15 import build_team_o15_rows
from scripts.master_omi_team_o15_qa import write_team_o15_qa_sheet

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "runtime/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx"
SPINE = ROOT / "data/fixtures/governed_50league_current.csv"
MANIFEST = ROOT / "data/fixtures/governed_50league_current_manifest.json"
LEDGER = ROOT / "research/four_model/outputs/omi_prediction_ledger_current.csv"
INTEL = ROOT / "oracle_upcoming_50/footystats_market_intelligence.csv"
POTENTIAL_CACHE = ROOT / "recovery/fixtures/current/intelligence/footystats_match_potential_cache.csv"
POTENTIAL_CACHE_MANIFEST = ROOT / "recovery/fixtures/current/intelligence/footystats_match_potential_cache_manifest.json"
TEAM_STATE = ROOT / "database/current_prematch_team_state.csv"
TEAM_STATE_MANIFEST = ROOT / "data/current_team_state_manifest.json"
ACTUALS = ROOT / "recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv"
MARKET_MATCHES = ROOT / "database/current_matches.csv"
LEAGUE_FORM_ROSTER = ROOT / "data/league_form/current_roster.csv"
LEAGUE_FORM_ROSTER_MANIFEST = ROOT / "data/league_form/current_roster_manifest.csv"
LEAGUE_FORM_MATCHES = ROOT / "data/league_form/current_fixture_match_history.csv"
LEAGUE_FORM_MATCH_MANIFEST = ROOT / "data/league_form/current_fixture_match_manifest.csv"
TEAM_O15_SEASON_MAP = ROOT / "data/team_o15/season_league_map.csv"
TEAM_O15_HISTORY = ROOT / "data/team_o15/two_year_scorelines.csv"
TEAM_O15_HISTORY_MANIFEST = ROOT / "data/team_o15/two_year_history_manifest.csv"
V16_INTEGRATION = ROOT / "recovery/fixtures/current/intelligence/v1_6_fixture_integration_summary.json"
SCHEMA = ROOT / "docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json"
CONTRACT = ROOT / "docs/master_omi/CANONICAL_V2_1_1_CONTRACT.json"
EXTENSION = ROOT / "docs/master_omi/CURRENT_MI_APPEND_V1.json"
OUT = ROOT / "Master_OMI_Report_CURRENT.xlsx"
STATUS = ROOT / "data/master_omi_current_build_status.json"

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
    "Goal Research Block Reason":"_no_locked_goal_research_block_reason",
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
    "Home 1X","Away X2","Over 1.5","Over 2.5","Under 4.5",
    "Home over 1.5 goals","Away over 1.5 goals",
    "Home 1X + Over 1.5","Away X2 + Over 1.5",
    "Home 1X + Under 4.5","Away X2 + Under 4.5",
    "M-1UP Home","M-1UP Away","Draw Probability (derived)",
    "Goal Line Call (O/U 2.5)","Most Likely Total-Goals Band (derived)",
}
NUMERIC_TYPE_CONTRACT = ROOT / "docs/master_omi/MASTER_OMI_NUMERIC_TYPE_CONTRACT_V1.json"
if not NUMERIC_TYPE_CONTRACT.is_file():
    raise SystemExit("MASTER_OMI_BLOCKED_NUMERIC_TYPE_CONTRACT_MISSING")
numeric_type_contract = json.loads(NUMERIC_TYPE_CONTRACT.read_text(encoding="utf-8"))
if numeric_type_contract.get("contract_version") != "MASTER_OMI_NUMERIC_TYPE_CONTRACT_V1":
    raise SystemExit("MASTER_OMI_BLOCKED_NUMERIC_TYPE_CONTRACT_VERSION")
numeric_headers = set(numeric_type_contract.get("numeric_headers", []))
integer_headers = set(numeric_type_contract.get("integer_headers", []))
text_identifier_headers = set(numeric_type_contract.get("text_identifier_headers", []))
allowed_numeric_status_prefixes = tuple(
    str(value).upper() for value in numeric_type_contract.get("allowed_status_prefixes", [])
)
if not numeric_headers or not integer_headers.issubset(numeric_headers):
    raise SystemExit("MASTER_OMI_BLOCKED_NUMERIC_TYPE_CONTRACT_INVALID")
if not text_identifier_headers.isdisjoint(numeric_headers):
    raise SystemExit("MASTER_OMI_BLOCKED_NUMERIC_IDENTIFIER_CONTRACT_CONFLICT")

def excel_typed_value(header, value):
    """Return a native Excel number for numeric contract fields; preserve identifiers/status text."""
    if value is None:
        return "UNAVAILABLE: NUMERIC_SOURCE_VALUE_MISSING" if header in numeric_headers else None
    if isinstance(value, bool):
        if header in numeric_headers:
            die("MASTER_OMI_BLOCKED_BOOLEAN_IN_NUMERIC_FIELD", header=header, value=value)
        return value
    if isinstance(value, str):
        stripped=value.strip()
        if not stripped:
            return "UNAVAILABLE: NUMERIC_SOURCE_VALUE_MISSING" if header in numeric_headers else None
        upper=stripped.upper()
        if upper.startswith(allowed_numeric_status_prefixes):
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
                die("MASTER_OMI_BLOCKED_NON_NUMERIC_VALUE_IN_NUMERIC_FIELD",
                    header=header,value=stripped)
            import math
            if not math.isfinite(numeric):
                die("MASTER_OMI_BLOCKED_NON_FINITE_NUMERIC_VALUE",header=header,value=stripped)
            if header in integer_headers:
                if not numeric.is_integer():
                    die("MASTER_OMI_BLOCKED_NON_INTEGER_VALUE_IN_COUNT_FIELD",
                        header=header,value=stripped)
                return int(numeric)
            return numeric
        if header in text_identifier_headers:
            return stripped
    elif header in numeric_headers and isinstance(value,(int,float)):
        import math
        if not math.isfinite(float(value)):
            die("MASTER_OMI_BLOCKED_NON_FINITE_NUMERIC_VALUE",header=header,value=value)
        if header in integer_headers:
            if int(value)!=value:
                die("MASTER_OMI_BLOCKED_NON_INTEGER_VALUE_IN_COUNT_FIELD",header=header,value=value)
            return int(value)
        return float(value)
    elif header in text_identifier_headers:
        return str(value)
    return value


blocked_fields = []
tfsi_research_rows = []
legacy_evidence_qa_rows = []
goal_context_qa_rows = []
actuals_kickoff_qa_rows = []
backtest_snapshot_path = ROOT / "reports/master_omi/research_backtest_snapshot.json"
backtest_snapshot = json.loads(backtest_snapshot_path.read_text(encoding="utf-8")) if backtest_snapshot_path.is_file() else {}
tfsi_backtest_record = next(
    (item for item in backtest_snapshot.get("experiments", [])
     if str(item.get("experiment") or "").upper().startswith("TFSI_V1.0")
     and item.get("metrics")),
    None,
)
tfsi_backtest_status = (
    "BACKTESTED_RESEARCH_ONLY"
    if tfsi_backtest_record and str(tfsi_backtest_record.get("status","")).startswith("RESEARCH_ONLY")
    else "NOT_BACKTESTED_RESEARCH_ONLY"
)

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
if not INTEL.is_file() or INTEL.stat().st_size == 0:
    die("MASTER_OMI_BLOCKED_CURRENT_INTELLIGENCE_MISSING")
if not TEAM_STATE.is_file() or TEAM_STATE.stat().st_size == 0:
    die("MASTER_OMI_BLOCKED_CURRENT_TEAM_STATE_MISSING")

manifest=json.loads(MANIFEST.read_text(encoding="utf-8"))
contract=json.loads(CONTRACT.read_text(encoding="utf-8"))
schema=json.loads(SCHEMA.read_text(encoding="utf-8"))
extension=json.loads(EXTENSION.read_text(encoding="utf-8"))
if (
    extension.get("base_columns") != 264
    or extension.get("append_only") is not True
    or len(extension.get("headers", [])) != 10
    or extension.get("append_start_column") != "JE"
    or extension.get("append_end_column") != "JN"
    or extension.get("research_fields_start_column") != "JI"
    or extension.get("research_fields_end_column") != "JN"
):
    die("MASTER_OMI_BLOCKED_CURRENT_MI_EXTENSION_CONTRACT_INVALID")
current_headers=schema["headers"]+extension["headers"]
missing_numeric_headers=sorted((numeric_headers | text_identifier_headers)-set(current_headers))
if missing_numeric_headers:
    die("MASTER_OMI_BLOCKED_NUMERIC_TYPE_CONTRACT_SCHEMA_MISMATCH",
        missing_headers=missing_numeric_headers)
extension_fields={row["heading"]:row for row in extension.get("fields", [])}
if set(extension_fields) != set(extension["headers"]):
    die("MASTER_OMI_BLOCKED_CURRENT_MI_EXTENSION_FIELD_DICTIONARY_INVALID")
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
ledger=read_csv(LEDGER)
intel=read_csv(INTEL)
team_state=read_csv(TEAM_STATE)
actual_rows=read_csv(ACTUALS) if ACTUALS.is_file() and ACTUALS.stat().st_size else []

# These are required producer outputs, not optional enrichment files. Older builds
# silently replaced absent dependencies with empty lists, which produced 533
# explicit-but-unhelpful UNAVAILABLE cells. Fail before workbook generation when
# any source artefact is missing; the producer now persists all seven from the
# already-budgeted catalogue, league-teams, and league-matches responses.
required_derivation_source_paths = [
    LEAGUE_FORM_ROSTER,
    LEAGUE_FORM_ROSTER_MANIFEST,
    LEAGUE_FORM_MATCHES,
    LEAGUE_FORM_MATCH_MANIFEST,
    TEAM_O15_SEASON_MAP,
    TEAM_O15_HISTORY,
    TEAM_O15_HISTORY_MANIFEST,
]
missing_derivation_sources = [
    str(path.relative_to(ROOT)) for path in required_derivation_source_paths
    if not path.is_file() or path.stat().st_size == 0
]
if missing_derivation_sources:
    die(
        "MASTER_OMI_BLOCKED_REQUIRED_DERIVATION_SOURCE_ARTIFACTS_MISSING",
        missing_paths=missing_derivation_sources,
        required_outputs="Oracle 50-League producer must persist exact PIT roster, current-season match, season crosswalk, and complete two-year team scoreline artifacts.",
    )
roster_rows=read_csv(LEAGUE_FORM_ROSTER)
roster_manifests=read_csv(LEAGUE_FORM_ROSTER_MANIFEST)
league_form_matches=read_csv(LEAGUE_FORM_MATCHES)
league_form_match_manifests=read_csv(LEAGUE_FORM_MATCH_MANIFEST)
team_o15_season_map=read_csv(TEAM_O15_SEASON_MAP)
team_o15_history=read_csv(TEAM_O15_HISTORY)
team_o15_history_manifests=read_csv(TEAM_O15_HISTORY_MANIFEST)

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
for label, source_ids in (("INTELLIGENCE",intel_ids),("TEAM_STATE",team_state_ids)):
    if any(not x for x in source_ids) or len(source_ids)!=len(set(source_ids)):
        die(f"MASTER_OMI_BLOCKED_{label}_FIXTURE_ID_IDENTITY_INVALID",
            spine_rows=len(spine_ids), source_rows=len(source_ids))
if set(intel_ids)!=set(spine_ids):
    die("MASTER_OMI_BLOCKED_INTELLIGENCE_FIXTURE_ID_SET_MISMATCH", spine_rows=len(spine_ids), intelligence_rows=len(intel_ids))
if set(team_state_ids)!=set(spine_ids):
    die("MASTER_OMI_BLOCKED_TEAM_STATE_FIXTURE_ID_SET_MISMATCH", spine_rows=len(spine_ids), team_state_rows=len(team_state_ids))

# Each derived source needs exactly one fixture-keyed manifest row. This prevents
# a partial cohort from slipping through as a blank/unavailable workbook section.
def validate_fixture_manifest_coverage(label, rows):
    target_ids=[str(row.get("target_fixture_id") or "").strip() for row in rows]
    if (
        len(target_ids)!=len(spine_ids)
        or any(not value for value in target_ids)
        or len(target_ids)!=len(set(target_ids))
        or set(target_ids)!=set(spine_ids)
    ):
        die(
            f"MASTER_OMI_BLOCKED_{label}_FIXTURE_MANIFEST_PARITY",
            spine_rows=len(spine_ids),
            manifest_rows=len(target_ids),
            missing_fixture_ids=sorted(set(spine_ids)-set(target_ids))[:25],
            unexpected_fixture_ids=sorted(set(target_ids)-set(spine_ids))[:25],
        )

validate_fixture_manifest_coverage("LEAGUE_FORM_ROSTER",roster_manifests)
validate_fixture_manifest_coverage("LEAGUE_FORM_MATCH",league_form_match_manifests)
validate_fixture_manifest_coverage("TEAM_O15_HISTORY",team_o15_history_manifests)

current_season_ids={str(row.get("league_season_id") or "").strip() for row in spine}
season_map_by_id={}
for row in team_o15_season_map:
    season_id=str(row.get("league_season_id") or "").strip()
    if not season_id or season_id in season_map_by_id:
        die("MASTER_OMI_BLOCKED_TEAM_O15_SEASON_CROSSWALK_DUPLICATE_OR_MISSING")
    season_map_by_id[season_id]=row
if current_season_ids-set(season_map_by_id):
    die(
        "MASTER_OMI_BLOCKED_TEAM_O15_SEASON_CROSSWALK_INCOMPLETE",
        missing_season_ids=sorted(current_season_ids-set(season_map_by_id)),
    )
for fixture in spine:
    season_id=str(fixture.get("league_season_id") or "").strip()
    season_map=season_map_by_id[season_id]
    catalogue_time=parse_ts(season_map.get("catalogue_retrieved_utc"))
    kickoff=parse_ts(fixture.get("kickoff_utc"))
    if (
        str(season_map.get("status") or "").upper()!="VERIFIED_DIRECT_PROVIDER"
        or not str(season_map.get("provider_league_id") or "").strip()
        or not str(season_map.get("source_sha256") or "").strip()
        or catalogue_time is None or kickoff is None or catalogue_time>=kickoff
    ):
        die(
            "MASTER_OMI_BLOCKED_TEAM_O15_SEASON_CROSSWALK_NOT_POINT_IN_TIME_VERIFIED",
            fixture_id=fixture.get("fixture_id"),
            season_id=season_id,
        )

# Preserve exact row identity order from the fresh spine.
intel_by={str(r["fixture_id"]).strip():r for r in intel}
team_state_by={str(r["fixture_id"]).strip():r for r in team_state}
actuals_by_fixture=verified_actuals_by_fixture(spine, actual_rows)
# Release requires non-zero admitted source coverage for both derived field
# families. Partial fixture exceptions remain explicit in the QA sheets, but an
# all-blocked cohort is not a valid OMI release.
complete_roster_manifest_n=sum(
    1 for row in roster_manifests if str(row.get("status") or "").upper()=="VERIFIED_COMPLETE"
)
complete_league_match_manifest_n=sum(
    1 for row in league_form_match_manifests if str(row.get("status") or "").upper()=="VERIFIED_COMPLETE"
)
complete_team_o15_manifest_n=sum(
    1 for row in team_o15_history_manifests
    if str(row.get("status") or "").upper()=="VERIFIED_COMPLETE_TWO_YEAR_HISTORY"
)
if complete_roster_manifest_n==0 or complete_league_match_manifest_n==0:
    die(
        "MASTER_OMI_BLOCKED_NO_VERIFIED_LEAGUE_FORM_SOURCE_COVERAGE",
        complete_rosters=complete_roster_manifest_n,
        complete_current_season_matches=complete_league_match_manifest_n,
        fixture_rows=len(spine_ids),
    )
if complete_team_o15_manifest_n==0:
    die(
        "MASTER_OMI_BLOCKED_NO_VERIFIED_TWO_YEAR_TEAM_O15_SOURCE_COVERAGE",
        complete_two_year_history=complete_team_o15_manifest_n,
        fixture_rows=len(spine_ids),
    )

# Approved full-cohort league form calculation. Missing complete roster or
# per-fixture match snapshots are explicit blockers; no fixture-only ranking.
league_form_rows = build_league_form_rank_rows(
    spine, roster_rows, roster_manifests, league_form_matches, league_form_match_manifests
)
league_form_by_fixture = {row["Fixture ID"]: row for row in league_form_rows}

# Approved rolling two-year Team O1.5 derivation. Source requires a complete
# exact-provider-team scoreline archive and a pre-kickoff history snapshot per target fixture.
team_o15_rows = build_team_o15_rows(
    spine, team_o15_season_map, team_o15_history_manifests, team_o15_history
)
team_o15_by_fixture = {row["Fixture ID"]: row for row in team_o15_rows}
# Build the user-approved CZ league-relative goal-environment layer from
# exact current FootyStats 2Y snapshots. Each reference max_time and actual
# retrieval must be strictly before the target fixture kickoff.
goal_environment_rows = build_goal_environment_rows(spine, intel)
goal_environment_by_fixture = {
    row["Fixture ID"]: row for row in goal_environment_rows
}

spine_sha256=hashlib.sha256(SPINE.read_bytes()).hexdigest()
fixture_id_set_sha256=hashlib.sha256("\n".join(sorted(spine_ids)).encode()).hexdigest()

# Revalidate immutable FootyStats Match Details records by exact fixture identity.
# Original source-generation hashes remain untouched; current cohort hashes are
# stored separately and checked against this exact 50-league build.
if not POTENTIAL_CACHE.is_file() or not POTENTIAL_CACHE_MANIFEST.is_file():
    die("MASTER_OMI_BLOCKED_FOOTYSTATS_MATCH_POTENTIAL_CACHE_MISSING")
potential_cache_manifest=json.loads(POTENTIAL_CACHE_MANIFEST.read_text(encoding="utf-8"))
potential_cache_raw=POTENTIAL_CACHE.read_bytes()
potential_cache_git_blob=hashlib.sha1(
    b"blob "+str(len(potential_cache_raw)).encode("ascii")+b"\0"+potential_cache_raw
).hexdigest()
if (
    potential_cache_manifest.get("schema_version")!="FOOTYSTATS_MATCH_POTENTIAL_CACHE_V1"
    or potential_cache_manifest.get("status")!="VERIFIED_HISTORICAL_SOURCE_CACHE"
    or potential_cache_manifest.get("repository")!="dtnzv5by8c-ship-it/oracle-validation-learning"
    or potential_cache_manifest.get("source_commit")!="f8700d520c00d75dcc60ddad6dd9422dd4fcdbb6"
    or potential_cache_manifest.get("source_path")!="oracle_upcoming_50/footystats_market_intelligence.csv"
    or potential_cache_manifest.get("source_git_blob_sha")!="59e5a254337d350056c8134c67c3f66398f86b10"
    or potential_cache_manifest.get("cache_git_blob_sha")!=potential_cache_git_blob
    or not isinstance(potential_cache_manifest.get("source_generations"),list)
):
    die("MASTER_OMI_BLOCKED_FOOTYSTATS_MATCH_POTENTIAL_CACHE_PROVENANCE_INVALID",
        cache_git_blob=potential_cache_git_blob,
        expected_cache_git_blob=potential_cache_manifest.get("cache_git_blob_sha"))
potential_cache_rows=read_csv(POTENTIAL_CACHE)
potential_cache_ids=[str(r.get("fixture_id") or "").strip() for r in potential_cache_rows]
potential_source_generations=potential_cache_manifest.get("source_generations") or []
potential_generation_keys={
    (
        str(item.get("source_rolling_spine_sha256") or ""),
        str(item.get("source_fixture_id_set_sha256") or ""),
        str(item.get("source_report_period_id") or ""),
    )
    for item in potential_source_generations
}
root_generation=next((
    item for item in potential_source_generations
    if item.get("source_commit")=="f8700d520c00d75dcc60ddad6dd9422dd4fcdbb6"
    and item.get("source_git_blob_sha")=="59e5a254337d350056c8134c67c3f66398f86b10"
),None)
potential_cache_keys=[
    (
        str(r.get("fixture_id") or "").strip(),
        str(r.get("fs_match_potential_home_id") or "").strip(),
        str(r.get("fs_match_potential_away_id") or "").strip(),
        str(r.get("fs_match_potential_season_id") or "").strip(),
        str(r.get("fs_match_potential_kickoff_utc") or "").strip(),
    )
    for r in potential_cache_rows
]
potential_cache_record_keys=[
    key+(
        str(row.get("fs_match_potential_spine_sha256") or ""),
        str(row.get("fs_match_potential_fixture_id_set_sha256") or ""),
        str(row.get("fs_match_potential_report_period_id") or ""),
    )
    for key,row in zip(potential_cache_keys,potential_cache_rows)
]
if (
    len(potential_cache_rows)!=int(potential_cache_manifest.get("cache_rows") or 0)
    or not potential_cache_rows
    or any(not key[0] or not all(key[1:]) for key in potential_cache_keys)
    or len(potential_cache_record_keys)!=len(set(potential_cache_record_keys))
    or root_generation is None
):
    die("MASTER_OMI_BLOCKED_FOOTYSTATS_MATCH_POTENTIAL_CACHE_FIXTURE_SET_INVALID",
        cache_rows=len(potential_cache_rows), cache_unique_identities=len(set(potential_cache_keys)))
root_generation_key=(
    str(root_generation.get("source_rolling_spine_sha256") or ""),
    str(root_generation.get("source_fixture_id_set_sha256") or ""),
    str(root_generation.get("source_report_period_id") or ""),
)
root_generation_rows=[
    row for row in potential_cache_rows
    if (
        str(row.get("fs_match_potential_spine_sha256") or ""),
        str(row.get("fs_match_potential_fixture_id_set_sha256") or ""),
        str(row.get("fs_match_potential_report_period_id") or ""),
    )==root_generation_key
]
root_generation_ids=[str(row.get("fixture_id") or "").strip() for row in root_generation_rows]
if (
    len(root_generation_rows)!=int(root_generation.get("source_rows") or 0)
    or len(root_generation_ids)!=len(set(root_generation_ids))
    or hashlib.sha256("\n".join(sorted(root_generation_ids)).encode()).hexdigest()!=root_generation_key[1]
):
    die("MASTER_OMI_BLOCKED_FOOTYSTATS_MATCH_POTENTIAL_ROOT_SOURCE_GENERATION_INVALID")
for cache_row in potential_cache_rows:
    row_generation=(
        str(cache_row.get("fs_match_potential_spine_sha256") or ""),
        str(cache_row.get("fs_match_potential_fixture_id_set_sha256") or ""),
        str(cache_row.get("fs_match_potential_report_period_id") or ""),
    )
    if row_generation not in potential_generation_keys:
        die("MASTER_OMI_BLOCKED_FOOTYSTATS_MATCH_POTENTIAL_CACHE_ROW_LINEAGE_INVALID",
            fixture_id=cache_row.get("fixture_id"), source_generation=row_generation)
potential_cache_by_identity={}
potential_cache_by_fixture={}
for cache_key,cache_row in zip(potential_cache_keys,potential_cache_rows):
    potential_cache_by_identity.setdefault(cache_key,[]).append(cache_row)
    potential_cache_by_fixture.setdefault(str(cache_row.get("fixture_id") or "").strip(),[]).append(cache_row)

potential_cache_audit={
    "cache_rows":len(potential_cache_rows),
    "current_rows_found":0,
    "current_generation_source_rows":0,
    "cache_rows_with_fixture_id_only":0,
    "exact_identity_and_pit_revalidated":0,
    "provider_unavailable":0,
    "current_fixture_identity_mismatch":0,
    "not_in_cache":0,
}
potential_copy_fields=(
    "fs_btts_potential","fs_o15_potential","fs_o25_potential","fs_u45_potential",
    "fs_btts_potential_status","fs_o15_potential_status","fs_o25_potential_status","fs_u45_potential_status",
    "fs_btts_potential_source_key","fs_o15_potential_source_key","fs_o25_potential_source_key","fs_u45_potential_source_key",
    "fs_match_potential_match_id","fs_match_potential_home_id","fs_match_potential_away_id",
    "fs_match_potential_season_id","fs_match_potential_kickoff_utc","fs_match_potential_retrieved_utc",
    "fs_match_potential_status","fs_match_potential_provider_match_status",
    "fs_match_potential_provider_no_home_away","fs_match_potential_spine_sha256",
    "fs_match_potential_fixture_id_set_sha256","fs_match_potential_report_period_id",
    "fs_match_potential_endpoint",
)
for current_fixture in spine:
    fid=str(current_fixture.get("fixture_id") or "").strip()
    cache_key=(
        fid,
        str(current_fixture.get("provider_home_id") or "").strip(),
        str(current_fixture.get("provider_away_id") or "").strip(),
        str(current_fixture.get("league_season_id") or "").strip(),
        str(current_fixture.get("kickoff_utc") or "").strip(),
    )
    cache_candidates=potential_cache_by_identity.get(cache_key,[])
    current_row=intel_by[fid]
    cached=None
    try:
        current_kickoff_for_cache=datetime.fromisoformat(
            str(current_fixture.get("kickoff_utc") or "").replace("Z","+00:00")
        )
        if current_kickoff_for_cache.tzinfo is not None:
            eligible_cache_candidates=[]
            for candidate_row in cache_candidates:
                candidate_capture=datetime.fromisoformat(
                    str(candidate_row.get("fs_match_potential_retrieved_utc") or "").replace("Z","+00:00")
                )
                same_team_labels=(
                    str(candidate_row.get("home_team") or "").strip()==str(current_fixture.get("home_team") or "").strip()
                    and str(candidate_row.get("away_team") or "").strip()==str(current_fixture.get("away_team") or "").strip()
                )
                if candidate_capture.tzinfo is not None and candidate_capture<current_kickoff_for_cache and same_team_labels:
                    eligible_cache_candidates.append(candidate_row)
            if eligible_cache_candidates:
                cached=max(
                    eligible_cache_candidates,
                    key=lambda item: datetime.fromisoformat(
                        str(item.get("fs_match_potential_retrieved_utc") or "").replace("Z","+00:00")
                    ),
                )
    except (TypeError,ValueError):
        cached=None
    if cached is None:
        prior_rows=potential_cache_by_fixture.get(fid,[])
        if prior_rows:
            potential_cache_audit["cache_rows_with_fixture_id_only"]+=1
            current_row["fs_match_potential_revalidation_spine_sha256"]=spine_sha256
            current_row["fs_match_potential_revalidation_fixture_id_set_sha256"]=fixture_id_set_sha256
            current_row["fs_match_potential_revalidation_report_period_id"]=manifest.get("report_period_id")
            current_row["fs_match_potential_revalidation_status"]="BLOCKED_CURRENT_FIXTURE_IDENTITY_MISMATCH"
            potential_cache_audit["current_fixture_identity_mismatch"]+=1
        else:
            potential_cache_audit["not_in_cache"]+=1
        continue
    potential_cache_audit["current_rows_found"]+=1
    # Prefer a fresh provider capture already materialised in the current MI
    # generation; the historical cache is only a fallback for missing fields.
    try:
        current_capture=datetime.fromisoformat(
            str(current_row.get("fs_match_potential_retrieved_utc") or "").replace("Z","+00:00")
        )
        current_kickoff=datetime.fromisoformat(
            str(current_fixture.get("kickoff_utc") or "").replace("Z","+00:00")
        )
        current_capture_pit_ok=(
            current_capture.tzinfo is not None and current_kickoff.tzinfo is not None
            and current_capture<current_kickoff
        )
    except (TypeError,ValueError):
        current_capture_pit_ok=False
    current_generation_source=(
        str(current_row.get("fs_match_potential_match_id") or "").strip()==fid
        and str(current_row.get("fs_match_potential_home_id") or "").strip()==str(current_fixture.get("provider_home_id") or "").strip()
        and str(current_row.get("fs_match_potential_away_id") or "").strip()==str(current_fixture.get("provider_away_id") or "").strip()
        and str(current_row.get("fs_match_potential_season_id") or "").strip()==str(current_fixture.get("league_season_id") or "").strip()
        and str(current_row.get("fs_match_potential_kickoff_utc") or "").strip()==str(current_fixture.get("kickoff_utc") or "").strip()
        and current_row.get("fs_match_potential_spine_sha256")==spine_sha256
        and current_row.get("fs_match_potential_fixture_id_set_sha256")==fixture_id_set_sha256
        and current_row.get("fs_match_potential_report_period_id")==manifest.get("report_period_id")
        and current_capture_pit_ok
    )
    if current_generation_source:
        potential_cache_audit["current_generation_source_rows"]+=1
        continue
    for field in potential_copy_fields:
        if field in cached:
            current_row[field]=cached[field]
    # Preserve original provider lineage and write separate current-generation revalidation.
    current_row["fs_match_potential_revalidation_spine_sha256"]=spine_sha256
    current_row["fs_match_potential_revalidation_fixture_id_set_sha256"]=fixture_id_set_sha256
    current_row["fs_match_potential_revalidation_report_period_id"]=manifest.get("report_period_id")
    cache_identity_ok=(
        str(cached.get("home_team") or "").strip()==str(current_fixture.get("home_team") or "").strip()
        and str(cached.get("away_team") or "").strip()==str(current_fixture.get("away_team") or "").strip()
    )
    try:
        captured=datetime.fromisoformat(
            str(cached.get("fs_match_potential_retrieved_utc") or "").replace("Z","+00:00")
        )
        kickoff=datetime.fromisoformat(
            str(current_fixture.get("kickoff_utc") or "").replace("Z","+00:00")
        )
        pit_ok=captured.tzinfo is not None and kickoff.tzinfo is not None and captured<kickoff
    except (TypeError,ValueError):
        pit_ok=False
    if cache_identity_ok and pit_ok:
        current_row["fs_match_potential_revalidation_status"]="VERIFIED_IDENTITY_AND_PRE_KICKOFF"
        potential_cache_audit["exact_identity_and_pit_revalidated"]+=1
        if cached.get("fs_match_potential_status")!="VERIFIED_PRE_KICKOFF":
            potential_cache_audit["provider_unavailable"]+=1
    else:
        current_row["fs_match_potential_revalidation_status"]="BLOCKED_CURRENT_FIXTURE_IDENTITY_MISMATCH"
        potential_cache_audit["current_fixture_identity_mismatch"]+=1

potential_fields=("fs_btts_potential","fs_o15_potential","fs_o25_potential","fs_u45_potential")
potential_cache_audit["direct_values_by_field"]={field:0 for field in potential_fields}
potential_cache_audit["all_four_direct_rows"]=0
for fid in spine_ids:
    current_row=intel_by[fid]
    all_four=True
    for field in potential_fields:
        try:
            number=float(current_row.get(field))
        except (TypeError,ValueError):
            number=None
        direct_ok=(
            current_row.get(field+"_status")=="DIRECT_PROVIDER"
            and current_row.get(field+"_source_key")=={
                "fs_btts_potential":"btts_potential",
                "fs_o15_potential":"o15_potential",
                "fs_o25_potential":"o25_potential",
                "fs_u45_potential":"u45_potential",
            }[field]
            and number is not None and 0<=number<=100
        )
        if direct_ok:
            potential_cache_audit["direct_values_by_field"][field]+=1
        else:
            all_four=False
    if all_four:
        potential_cache_audit["all_four_direct_rows"]+=1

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
# The workbook is an analysis artifact even when the V1.6 production prediction
# engine/ledger is unavailable. Never promote stale/raw predictions: when the
# release gate is closed, replace the ledger rows with fixture-keyed empty shells
# so no historical prediction values can leak into the current workbook.
ledger_for_gate=ledger if set(ledger_ids)==set(spine_ids) and len(ledger_ids)==len(spine_ids) else []
predictions_admitted,prediction_block_reason=prediction_release_gate(
    v16_integration, manifest, spine_sha256, fixture_id_set_sha256, len(spine), ledger_for_gate
)
if predictions_admitted:
    ledger_by={str(r["fixture_id"]).strip():r for r in ledger}
else:
    ledger_by={fid:{"fixture_id":fid,"status":"RAW_ONLY_UNVALIDATED"} for fid in spine_ids}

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
        # max_time fields are source-data cutoffs, not retrieval timestamps.
        # Do not compare a retrieval timestamp to max_time; each must independently
        # be strictly pre-kickoff. History captures may complete at slightly different
        # times across the two producer surfaces, so equality is not required.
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
# The canonical binary itself is the source of truth. The historical b790145... A:ET
# serializer hash is retained as a governance reference, but is not recomputed by
# this builder because the original Run 11 serializer implementation is unavailable.
EXPECTED_CANONICAL_WORKBOOK_SHA256="9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e"
HISTORICAL_A_ET_SERIALIZER_SHA256="b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564"

actual_canonical_sha256=hashlib.sha256(CANONICAL.read_bytes()).hexdigest()
if actual_canonical_sha256 != EXPECTED_CANONICAL_WORKBOOK_SHA256:
    die("MASTER_OMI_BLOCKED_CANONICAL_SHA_MISMATCH",
        actual=actual_canonical_sha256, expected=EXPECTED_CANONICAL_WORKBOOK_SHA256)

base_wb=load_workbook(CANONICAL, data_only=False)
if "Market Intelligence" not in base_wb.sheetnames:
    die("MASTER_OMI_BLOCKED_MARKET_INTELLIGENCE_SHEET_MISSING")
base_locked_ws=base_wb["Market Intelligence"]

# Deterministic value-only A:ET fingerprint retained for internal build lineage.
# The active integrity gate is the exact cell-by-cell validator executed by the
# exporter after the workbook is built; this fingerprint is not the governed
# historical serializer contract.
canonical_aet_value_payload=[
    (base_locked_ws.cell(r, col).coordinate, base_locked_ws.cell(r, col).value)
    for r in range(1, base_locked_ws.max_row + 1)
    for col in range(1, 151)
]
canonical_aet_value_sha256=hashlib.sha256(
    json.dumps(canonical_aet_value_payload, default=str, separators=(",", ":")).encode()
).hexdigest()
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
potential_style_col=schema["headers"].index("FootyStats Home BTTS %")+1
for c,h in enumerate(current_headers, start=1):
    source_col=c if c<=len(schema["headers"]) else potential_style_col
    src=locked_ws.cell(1,source_col)
    cell=ws.cell(1,c,h)
    if src.has_style:
        cell._style=copy_style(src._style)
    cell.number_format=src.number_format if c<=len(schema["headers"]) else extension_fields[h].get("format","0.0")
    cell.alignment=copy_style(src.alignment)
    cell.protection=copy_style(src.protection)
    if c<=len(schema["headers"]) and src.comment:
        cell.comment=src.comment
    elif c>len(schema["headers"]):
        cell.comment=Comment(extension_fields[h]["description"],"Project Oracle")
        ws.column_dimensions[cell.column_letter].width=17

# Keep the current-only empirical BTTS definition distinct from the locked historical
# Market Intelligence dictionary entry. Never repurpose the canonical D meaning.
if "LLM Data Dictionary" in wb.sheetnames:
    dictionary_ws = wb["LLM Data Dictionary"]
    btts_dictionary_entry = {
        "A": "Market Intelligence CURRENT",
        "B": "Current-period fixture evidence surface. Values are mapped by exact Fixture ID with field-level source and chronology checks.",
        "C": "4",
        "D": "BTTS Yes",
        "E": "Pooled percentage of the qualifying historical matches recorded for the current fixture's home and away teams in which both teams scored. This is empirical evidence, not an outcome forecast.",
        "F": "Weighted pooled rate = ((Home seasonBTTSPercentage_overall × Home seasonMatchesPlayed_overall) + (Away seasonBTTSPercentage_overall × Away seasonMatchesPlayed_overall)) ÷ (Home seasonMatchesPlayed_overall + Away seasonMatchesPlayed_overall). Both source values and denominators require DIRECT_PROVIDER status, exact side team ID, exact source key, valid numeric bounds, and cutoff and retrieval timestamps strictly before kickoff.",
        "G": "Percentage points, 0–100; numeric.",
        "H": "Not an Oracle V1.6 probability. The canonical historical Market Intelligence D dictionary entry remains unchanged.",
    }
    existing_btts_rows = [
        row for row in range(2, dictionary_ws.max_row + 1)
        if str(dictionary_ws.cell(row, 1).value or "").strip() == "Market Intelligence CURRENT"
        and str(dictionary_ws.cell(row, 3).value or "").strip() == "4"
        and str(dictionary_ws.cell(row, 4).value or "").strip() == "BTTS Yes"
    ]
    if len(existing_btts_rows) > 1:
        die("MASTER_OMI_BLOCKED_DUPLICATE_CURRENT_BTTS_DICTIONARY_ENTRIES",
            rows=existing_btts_rows)
    if existing_btts_rows:
        dictionary_row = existing_btts_rows[0]
    else:
        dictionary_row = dictionary_ws.max_row + 1
        style_source_row = max(2, dictionary_ws.max_row)
        for column in range(1, 9):
            source_cell = dictionary_ws.cell(style_source_row, column)
            target_cell = dictionary_ws.cell(dictionary_row, column)
            if source_cell.has_style:
                target_cell._style = copy_style(source_cell._style)
            target_cell.number_format = source_cell.number_format
            target_cell.alignment = copy_style(source_cell.alignment)
    for column, letter in enumerate("ABCDEFGH", start=1):
        dictionary_ws.cell(dictionary_row, column).value = btts_dictionary_entry[letter]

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
    # current_summary_fields already maps the source-backed historical-goal
    # consensus. Keep a separate fixture-keyed provenance QA row.
    goal_context_qa_rows.append(footystats_goal_context_qa_row(srow, irow))
    # Restore the Run 85 reporting-only attacking/defensive indices and
    # side-level evidence risk from its recovered Definitions sheet. This
    # calculation never feeds or changes Oracle V1.6 production probabilities.
    legacy_evidence_fields, legacy_evidence_qa = build_legacy_evidence_metrics(
        srow,
        irow,
        ts,
        home_position=row_data.get("Home League Position"),
        away_position=row_data.get("Away League Position"),
    )
    row_data.update(legacy_evidence_fields)
    legacy_evidence_qa_rows.append(legacy_evidence_qa)
    league_form = league_form_by_fixture[fid]
    for heading in (
        "League Recent Avg Goals (Team-Form)", "League Form Sample (Teams)",
        "Home Form Rank (League)", "Home Form Tier",
        "Away Form Rank (League)", "Away Form Tier",
    ):
        row_data[heading] = league_form.get(heading)
    team_o15 = team_o15_by_fixture[fid]
    row_data["FootyStats Home Team O1.5 %"] = team_o15["FootyStats Home Team O1.5 %"]
    row_data["FootyStats Away Team O1.5 %"] = team_o15["FootyStats Away Team O1.5 %"]
    row_data["League Goal Environment"] = (
        goal_environment_by_fixture[fid]["League Goal Environment"]
    )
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
    # The duplicate FootyStats position fields must use the same validated
    # positive-integer values as the core Market Intelligence position fields.
    # Do not copy raw provider zero/sentinel values into these parallel columns.
    row_data["FootyStats Home League Position"] = row_data["Home League Position"]
    row_data["FootyStats Away League Position"] = row_data["Away League Position"]
    # Team/season percentages are admitted individually through their own
    # provider status, exact side team ID, source key, cutoff and retrieval times.
    # A global fixture PIT check alone is not sufficient to validate each field.
    row_data.update(footystats_team_intelligence_fields(srow, irow))
    # current_summary_fields already applies exact source-key/PIT admission
    # for team-season xG-for; HC:HF remain unavailable as fixture xG is absent.
    # GV:GX must not be inferred from team-season win/draw/loss rates, and
    # GY:GZ are not evidence-risk fields. Keep these headings explicit.
    row_data.update({
        "FootyStats Home Win % (Provider)": "UNAVAILABLE: NO_FIXTURE_LEVEL_FOOTYSTATS_HOME_WIN_PROBABILITY_FIELD",
        "FootyStats Draw % (Provider)": "UNAVAILABLE: NO_FIXTURE_LEVEL_FOOTYSTATS_DRAW_PROBABILITY_FIELD",
        "FootyStats Away Win % (Provider)": "UNAVAILABLE: NO_FIXTURE_LEVEL_FOOTYSTATS_AWAY_WIN_PROBABILITY_FIELD",
        "FootyStats Home Prediction Risk %": "UNAVAILABLE: PROVIDER_PREDICTION_RISK_FIELD_SCALE_AND_DIRECTION_NOT_VERIFIED",
        "FootyStats Away Prediction Risk %": "UNAVAILABLE: PROVIDER_PREDICTION_RISK_FIELD_SCALE_AND_DIRECTION_NOT_VERIFIED",
    })
    # Match-level potential is separate from team/league empirical rates. Admit it
    # only with exact fixture/team/season IDs, source and fixture timestamps before
    # kickoff, and hashes bound to this exact current generation.
    fixture_mapping={
        **srow,
        "report_period_id":manifest.get("report_period_id"),
        "rolling_spine_sha256":spine_sha256,
        "fixture_id_set_sha256":fixture_id_set_sha256,
    }
    row_data.update(footystats_match_potential_fields(fixture_mapping,irow))
    # JI:JN are never guessed or populated from an unrelated prediction ledger.
    # The mapper admits them only from a research-approved, exact-generation,
    # pre-kickoff scoreline sidecar. Otherwise all six cells are explicitly unavailable.
    research_fields = research_six_field_fields(
        srow, manifest, spine_sha256, fixture_id_set_sha256
    )
    row_data.update(research_fields)
    scoreline_block_reason = next(
        (
            str(value) for value in research_fields.values()
            if isinstance(value, str) and value.startswith("UNAVAILABLE:")
        ),
        "UNAVAILABLE: NO_APPROVED_CURRENT_COHORT_SCORELINE_SIDECAR",
    )
    # The remaining historical goal-model columns are also scoreline-model
    # outputs. They must share the same admission reason, not generic blanks.
    for heading in (
        "Research Over 1.5 %", "Research Over 2.5 %", "Research Under 4.5 %",
        "Research Home Over 1.5 %", "Research Away Over 1.5 %",
        "Home Expected Goals Lambda", "Away Expected Goals Lambda",
        "Goal Research Home/Away Sample N", "Goal Research League Prior N",
        "Goal Research Over 1.5 %", "Goal Research Over 2.5 %",
        "Goal Research Under 4.5 %", "Goal Research Home Over 1.5 %",
        "Goal Research Away Over 1.5 %", "Goal Research Home λ",
        "Goal Research Away λ", "Goal Research Signal",
    ):
        row_data[heading] = scoreline_block_reason
    # TFSI_V1.0 is a 0-100 experimental research index. The existing IR:JD
    # fields are contractually LTSS_V1.1 (50-150). Never write TFSI values into
    # those legacy columns. Preserve TFSI separately in its own research worksheet.
    tfsi_fields = team_strength_fields(srow,irow,ts)
    tfsi_research_rows.append({
        "Fixture ID": fid,
        "Fixture Date": srow.get("date",""),
        "League": srow.get("league_code",""),
        "Fixture": f"{srow.get('home_team','')} vs {srow.get('away_team','')}",
        "Home TFSI (0-100)": tfsi_fields.get("HOME_TEAM_SCORE"),
        "Away TFSI (0-100)": tfsi_fields.get("AWAY_TEAM_SCORE"),
        "Home minus Away TFSI": tfsi_fields.get("TEAM_SCORE_DIFFERENCE"),
        "TFSI Status": tfsi_fields.get("TEAM_SCORE_STATUS"),
        "Evidence Weight Coverage (0-100)": tfsi_fields.get("TEAM_SCORE_CONFIDENCE"),
        "As Of UTC": tfsi_fields.get("TEAM_SCORE_AS_OF"),
        "Version": tfsi_fields.get("TEAM_STRENGTH_VERSION"),
        "H2H Reference Window Days": tfsi_fields.get("TEAM_SCORE_WINDOW_DAYS"),
        "Method / Governance Note": tfsi_fields.get("TEAM_SCORE_BACKTEST_NOTE"),
        "Backtest Status": tfsi_backtest_status,
        "Oracle V1.6 Use": "NO",
        "Betting Eligibility": "NO",
    })
    row_data.update({
        "TEAM_STRENGTH_VERSION":"UNAVAILABLE: LOCKED_LTSS_V1_1_SOURCE_NOT_RECOVERED",
        "TEAM_SCORE_WINDOW_DAYS":"UNAVAILABLE: LOCKED_LTSS_V1_1_WINDOW_NOT_VERIFIED",
        "HOME_TEAM_SCORE":"UNAVAILABLE: TFSI_V1_0_0_100_NOT_ADMISSIBLE_IN_LTSS_50_150_FIELD",
        "AWAY_TEAM_SCORE":"UNAVAILABLE: TFSI_V1_0_0_100_NOT_ADMISSIBLE_IN_LTSS_50_150_FIELD",
        "TEAM_SCORE_DIFFERENCE":"UNAVAILABLE: LEGACY_LTSS_SCORE_PAIR_NOT_ADMITTED",
        "HOME_ATTACK_SCORE":"UNAVAILABLE: LOCKED_LTSS_V1_1_ATTACK_SCORE_SOURCE_NOT_RECOVERED",
        "AWAY_ATTACK_SCORE":"UNAVAILABLE: LOCKED_LTSS_V1_1_ATTACK_SCORE_SOURCE_NOT_RECOVERED",
        "HOME_DEFENCE_SCORE":"UNAVAILABLE: LOCKED_LTSS_V1_1_DEFENCE_SCORE_SOURCE_NOT_RECOVERED",
        "AWAY_DEFENCE_SCORE":"UNAVAILABLE: LOCKED_LTSS_V1_1_DEFENCE_SCORE_SOURCE_NOT_RECOVERED",
        "TEAM_SCORE_STATUS":"BLOCKED_SEMANTIC_CONFLICT_TFSI_V1_0_VS_LTSS_V1_1",
        "TEAM_SCORE_BACKTEST_NOTE":"TFSI_V1.0 is stored separately on the TFSI Research tab; legacy IR:JD fields retain locked LTSS_V1.1 50-150 semantics.",
        "TEAM_SCORE_AS_OF":"UNAVAILABLE: LEGACY_LTSS_AS_OF_NOT_VERIFIED",
        "TEAM_SCORE_CONFIDENCE":"UNAVAILABLE: LEGACY_LTSS_CONFIDENCE_NOT_VERIFIED",
    })
    # No authoritative current field exists for this research-only reason. Keep it explicit.
    row_data["Goal Research Block Reason"]="UNAVAILABLE: NO_LOCKED_GOAL_RESEARCH_BLOCK_REASON"
    row_data["Schedule Reconciliation"]="EXACT_PROVIDER_FIXTURE_ID"
    row_data["History Cutoff UTC"]=irow.get("footystats_max_time_utc","")
    row_data["Historical Accuracy Status"]=(
        lrow.get("calibration_status","UNAVAILABLE")
        if predictions_admitted
        else "NOT_GRADED: NO_VERIFIED_PREDICTION_AND_SETTLEMENT_JOIN"
    )
    row_data["Evidence / Schedule Gate"]=(
        "EXACT FIXTURE-ID / TEAM-ID MATCH; V1.6 PRODUCTION CERTIFIED"
        if predictions_admitted else prediction_block_reason
    )
    row_data["Production Eligible"]="YES" if predictions_admitted else "NO"
    row_data["Betting Eligible"]="NO"

    # Give governance and actuals fields a meaningful state rather than a
    # generic blank. These are statuses, not fabricated statistical outputs.
    row_data["Home Evidence Risk"]="UNAVAILABLE: NO_APPROVED_EVIDENCE_RISK_FORMULA"
    row_data["Away Evidence Risk"]="UNAVAILABLE: NO_APPROVED_EVIDENCE_RISK_FORMULA"
    row_data["Home Risk Rationale"]="NOT_GRADED: EVIDENCE_RISK_METHOD_NOT_APPROVED; NOT AN OUTCOME PROBABILITY"
    row_data["Away Risk Rationale"]="NOT_GRADED: EVIDENCE_RISK_METHOD_NOT_APPROVED; NOT AN OUTCOME PROBABILITY"
    row_data["A+ Setup Status"]=(
        "NOT_GRADED: V1.6_PRODUCTION_AND_SETTLEMENT_GATES_NOT_PASSED"
        if not predictions_admitted else lrow.get("A+ Setup Status","NOT_GRADED")
    )
    row_data["Goal Research Status"]="RESEARCH_ONLY_NOT_PROMOTED"
    row_data["Goal Research Model ID"]="UNAVAILABLE: NO_APPROVED_CURRENT_COHORT_SCORELINE_MODEL"
    row_data["Goal Research Source"]="UNAVAILABLE: NO_APPROVED_SAME_GENERATION_SCORELINE_SIDECAR"
    row_data["Goal Research Block Reason"]=scoreline_block_reason

    kickoff_dt=parse_ts(r.get("kickoff_utc"))
    now_utc=datetime.now(timezone.utc)
    verified_actual=actuals_by_fixture.get(fid)
    if verified_actual:
        for heading,value in verified_actual.items():
            if not heading.startswith("_"):
                row_data[heading]=value
        actuals_kickoff_qa_rows.append({
            "Fixture ID": fid,
            "Fixture": f"{srow.get('home_team','')} vs {srow.get('away_team','')}",
            "Scheduled Kickoff UTC": verified_actual.get("_actuals_scheduled_kickoff_utc"),
            "Provider Actual Kickoff UTC": verified_actual.get("_actuals_provider_kickoff_utc"),
            "Kickoff Offset Minutes": round(
                float(verified_actual.get("_actuals_kickoff_offset_seconds") or 0) / 60.0, 2
            ),
            "Kickoff Alignment Status": verified_actual.get("_actuals_kickoff_alignment_status"),
            "Results Retrieved UTC": verified_actual.get("_actuals_retrieved_utc"),
            "Actual Results Source": verified_actual.get("Actual Results Source"),
            "Actual Settlement Status": verified_actual.get("Actual Settlement Status"),
        })
    else:
        # Actual-results fields are post-match outputs. Until a final score is
        # verified by exact Fixture ID, mark them PENDING rather than inserting
        # an unrelated pre-match missingness reason or numeric zero.
        row_data.update(pending_actuals_fields(r, now_utc=now_utc))

    # Descriptive evidence summary only: no win call, probability or betting advice.
    def display_metric(value):
        try:
            return f"{float(value):.2f}"
        except (TypeError,ValueError):
            return "N/A"
    h_ppg=row_data.get("Home Form PPG")
    a_ppg=row_data.get("Away Form PPG")
    h_gf=row_data.get("Home Goals For Avg")
    a_gf=row_data.get("Away Goals For Avg")
    h_ga=row_data.get("Home Goals Against Avg")
    a_ga=row_data.get("Away Goals Against Avg")
    if all(value is not None and not str(value).startswith("UNAVAILABLE") for value in (h_ppg,a_ppg,h_gf,a_gf,h_ga,a_ga)):
        row_data["Gem's Independent Match Analysis"]=(
            f"DESCRIPTIVE FORM ONLY — Home Last-5 PPG {display_metric(h_ppg)} vs Away {display_metric(a_ppg)}; "
            f"GF/M {display_metric(h_gf)} vs {display_metric(a_gf)}; "
            f"GA/M {display_metric(h_ga)} vs {display_metric(a_ga)}. "
            "No calibrated outcome probability or selection; Oracle V1.6 is not certified."
        )
    else:
        row_data["Gem's Independent Match Analysis"]=(
            "DESCRIPTIVE REVIEW ONLY — required Last-5 evidence is not fully verified; "
            "no calibrated outcome probability or selection is supplied."
        )
    # Forecasts are not descriptive FootyStats statistics. Admit only when the
    # independent same-generation V1.6 certificate and prediction provenance pass.
    if predictions_admitted:
        production_alias={
            "Home 1X":"DC_HOME_raw","Away X2":"DC_AWAY_raw",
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
    for h in current_headers:
        if h not in row_data or str(row_data[h]).strip()=="":
            # An intentional NO_BET row is a valid model outcome, not a missing prediction.
            # Prediction-market fields are explicitly classified as NO_BET rather than
            # treated as unexplained blanks; all non-prediction mandatory inputs remain blocking.
            if h in {"Home 1X","Away X2","Home 1X + Over 1.5","Away X2 + Over 1.5","M-1UP Home","M-1UP Away"} and str(lrow.get("status","")).strip()=="NO_BET":
                row_data[h]="NO_BET: MODEL_NOT_ELIGIBLE"
            else:
                row_data[h]="UNAVAILABLE: NO_AUTHORITATIVE_PREMATCH_EVIDENCE"
                if h in mandatory:
                    blocked_fields.append((fid,h))
    for c,h in enumerate(current_headers, start=1):
        cell=ws.cell(i,c)
        source_col=c if c<=len(schema["headers"]) else potential_style_col
        src=base_row[source_col-1]
        if src.has_style:
            cell._style=copy_style(src._style)
        cell.number_format=src.number_format if c<=len(schema["headers"]) else extension_fields[h].get("format","0.0")
        cell.alignment=copy_style(src.alignment)
        cell.protection=copy_style(src.protection)
        if c<=len(schema["headers"]) and src.comment:
            cell.comment=src.comment
        typed_value=excel_typed_value(h,row_data[h])
        cell.value=typed_value
        if h in numeric_headers and isinstance(typed_value,(int,float)) and not isinstance(typed_value,bool):
            # A numeric value must never retain Excel's Text number format.
            if cell.number_format == "@":
                cell.number_format = "0" if h in integer_headers else "0.0"

# Exact current row count and ID order checks.
out_ids=[str(ws.cell(r,39).value).strip() for r in range(2,ws.max_row+1)]
if len(out_ids)!=len(spine_ids) or set(out_ids)!=set(spine_ids):
    die("MASTER_OMI_BLOCKED_OUTPUT_FIXTURE_ID_PARITY")
if ws.max_column != len(current_headers):
    die("MASTER_OMI_BLOCKED_OUTPUT_WIDTH", expected=len(current_headers), actual=ws.max_column)
if blocked_fields:
    die("MASTER_OMI_BLOCKED_MANDATORY_INPUTS_MISSING", count=len(blocked_fields), examples=blocked_fields[:20])

# Current-cohort actual-results kickoff reconciliation. This worksheet
# preserves schedule vs actual kickoff evidence, including same-UTC-date delays.
if "Actuals Kickoff Reconciliation QA" in wb.sheetnames:
    del wb["Actuals Kickoff Reconciliation QA"]
actuals_kickoff_ws = wb.create_sheet("Actuals Kickoff Reconciliation QA")
actuals_kickoff_headers = [
    "Fixture ID", "Fixture", "Scheduled Kickoff UTC", "Provider Actual Kickoff UTC",
    "Kickoff Offset Minutes", "Kickoff Alignment Status", "Results Retrieved UTC",
    "Actual Results Source", "Actual Settlement Status",
]
actuals_kickoff_ws.append(actuals_kickoff_headers)
for item in actuals_kickoff_qa_rows:
    actuals_kickoff_ws.append([item.get(h) for h in actuals_kickoff_headers])
actuals_kickoff_ws.freeze_panes = "A2"
actuals_kickoff_ws.auto_filter.ref = actuals_kickoff_ws.dimensions
actuals_kickoff_ws.sheet_view.showGridLines = False
actuals_kickoff_ws.row_dimensions[1].height = 38
for cell in actuals_kickoff_ws[1]:
    cell.font = Font(bold=True)
    cell.alignment = Alignment(wrap_text=True, vertical="center")
    cell.comment = Comment(
        "Verified actuals are joined by exact Fixture ID/team/league/date. Scheduled kickoff and actual provider kickoff can differ only within the same confirmed UTC match date. Results must be retrieved strictly after provider actual kickoff. Cross-date mismatches remain blocked.",
        "Project Oracle",
    )
for col, width in {
    "A":16, "B":42, "C":28, "D":28, "E":22, "F":42, "G":28, "H":30, "I":26,
}.items():
    actuals_kickoff_ws.column_dimensions[col].width = width

actuals_kickoff_summary = {
    "verified_actuals": len(actuals_kickoff_qa_rows),
    "exact_scheduled_kickoff_matches": sum(
        1 for item in actuals_kickoff_qa_rows
        if item.get("Kickoff Alignment Status") == "EXACT_SCHEDULED_KICKOFF_MATCH"
    ),
    "same_date_delayed_kickoffs": sum(
        1 for item in actuals_kickoff_qa_rows
        if item.get("Kickoff Alignment Status") == "SAME_UTC_DATE_DELAYED_KICKOFF_CONFIRMED"
    ),
    "cross_utc_date_actuals_admitted": 0,
}

# Audit and materialise the approved CZ league-relative quartile calculation.
# Unavailable rows carry the precise pre-kickoff reference-population reason.
goal_environment_summary = write_goal_environment_sheet(wb, goal_environment_rows)

# Preserve field-level source, window, denominators, IDs and chronology for
# the historical-goal consensus family. This is an auditable support tab and
# is independent of Oracle V1.6 predictions.
if "Historical Goal Consensus QA" in wb.sheetnames:
    del wb["Historical Goal Consensus QA"]
goal_context_qa_ws = wb.create_sheet("Historical Goal Consensus QA")
goal_context_qa_headers = list(goal_context_qa_rows[0]) if goal_context_qa_rows else [
    "Fixture ID", "Source / Identity / PIT Status", "Historical Goal Consensus",
    "Historical Consensus Spread", "Potential Total Goals Research Range",
]
goal_context_qa_ws.append(goal_context_qa_headers)
for item in goal_context_qa_rows:
    goal_context_qa_ws.append([item.get(h) for h in goal_context_qa_headers])
goal_context_qa_ws.freeze_panes = "A2"
goal_context_qa_ws.auto_filter.ref = goal_context_qa_ws.dimensions
goal_context_qa_ws.sheet_view.showGridLines = False
goal_context_qa_ws.row_dimensions[1].height = 42
for cell in goal_context_qa_ws[1]:
    cell.font = Font(bold=True)
    cell.alignment = Alignment(wrap_text=True, vertical="center")
    cell.comment = Comment(
        "Fixture-ID keyed QA for approved descriptive historical-goal consensus. Each input baseline is admitted only with exact source match IDs, denominator and pre-kickoff source cutoffs/retrieval. 2Y/latest/prior-year windows may overlap; do not interpret them as independent samples. Consensus is the median of available baseline-type averages, spread is maximum minus minimum and the range is descriptive, not a prediction interval. No calibrated probability or signal strength is implied.",
        "Project Oracle",
    )
for column in range(1, len(goal_context_qa_headers) + 1):
    heading = str(goal_context_qa_ws.cell(1, column).value or "")
    width = (
        72 if "Fixture IDs" in heading else
        72 if heading in {"Historical Goal Evidence Quality", "Admitted Baseline Types", "Source / Identity / PIT Status"} else
        30 if "UTC" in heading else
        25 if "Avg Goals" in heading or "Consensus" in heading or "Spread" in heading or "Range" in heading else
        22
    )
    goal_context_qa_ws.column_dimensions[goal_context_qa_ws.cell(1, column).column_letter].width = width

goal_context_consensus_summary = {
    "fixtures": len(goal_context_qa_rows),
    "verified_source_rows": sum(1 for item in goal_context_qa_rows if item.get("Source / Identity / PIT Status") == "VERIFIED_EXACT_ID_PRE_KICKOFF"),
    "baseline_count_3": sum(1 for item in goal_context_qa_rows if item.get("Admitted Baseline Count") == 3),
    "baseline_count_2": sum(1 for item in goal_context_qa_rows if item.get("Admitted Baseline Count") == 2),
    "baseline_count_1": sum(1 for item in goal_context_qa_rows if item.get("Admitted Baseline Count") == 1),
    "baseline_count_0": sum(1 for item in goal_context_qa_rows if item.get("Admitted Baseline Count") == 0),
    "consensus_is_probability": False,
    "strength_scale_approved": False,
    "goal_signal_threshold_approved": False,
}

league_form_summary = write_league_form_qa_sheet(wb, league_form_rows)
team_o15_summary = write_team_o15_qa_sheet(wb, team_o15_rows)
write_evidence_risk_qa_sheet(wb, legacy_evidence_qa_rows)
legacy_evidence_metrics_summary = {
    "fixtures": len(legacy_evidence_qa_rows),
    "indices_verified": sum(1 for row in legacy_evidence_qa_rows if row.get("Status") == "VERIFIED"),
    "home_evidence_risk_counts": {
        key: sum(1 for row in legacy_evidence_qa_rows if row.get("Home Evidence Risk") == key)
        for key in ("LOW EVIDENCE RISK", "MODERATE EVIDENCE RISK", "HIGH EVIDENCE RISK")
    },
    "away_evidence_risk_counts": {
        key: sum(1 for row in legacy_evidence_qa_rows if row.get("Away Evidence Risk") == key)
        for key in ("LOW EVIDENCE RISK", "MODERATE EVIDENCE RISK", "HIGH EVIDENCE RISK")
    },
    "mean_fixture_evidence_risk_pct": round(
        sum(float(row.get("Risk Profile %") or 0) for row in legacy_evidence_qa_rows) / len(legacy_evidence_qa_rows), 2
    ) if legacy_evidence_qa_rows else None,
    "method_source": "Oracle_Run85_Curated_Report_16-19_Oct_2026_CORRECTED.xlsx; Definitions rows 15, 19 and 22",
    "production_model_logic_changed": False,
}

# Keep experimental 0-100 TFSI in a separate, explicitly research-only tab.
# This prevents semantic contamination of the legacy IR:JD LTSS_V1.1 (50-150) fields.
if "TFSI Research" in wb.sheetnames:
    del wb["TFSI Research"]
tfsi_ws = wb.create_sheet("TFSI Research")
tfsi_headers = [
    "Fixture ID","Fixture Date","League","Fixture",
    "Home TFSI (0-100)","Away TFSI (0-100)","Home minus Away TFSI",
    "TFSI Status","Evidence Weight Coverage (0-100)","As Of UTC",
    "Version","H2H Reference Window Days","Method / Governance Note",
    "Backtest Status","Oracle V1.6 Use","Betting Eligibility",
]
tfsi_ws.append(tfsi_headers)
for item in tfsi_research_rows:
    tfsi_ws.append([item.get(h) for h in tfsi_headers])
tfsi_ws.freeze_panes = "A2"
tfsi_ws.auto_filter.ref = f"A1:P{tfsi_ws.max_row}"
tfsi_ws.sheet_view.showGridLines = False
tfsi_ws.row_dimensions[1].height = 34
for cell in tfsi_ws[1]:
    cell.font = Font(bold=True)
    cell.alignment = Alignment(wrap_text=True, vertical="center")
for col, width in {
    "A":16,"B":18,"C":28,"D":38,"E":19,"F":19,"G":21,"H":34,
    "I":28,"J":26,"K":18,"L":22,"M":68,"N":30,"O":18,"P":18,
}.items():
    tfsi_ws.column_dimensions[col].width = width

# Report-level audit for all six append-only JI:JN research fields. This sheet
# distinguishes admitted numeric outputs from justified unavailable rows.
if "Research Forecast QA" in wb.sheetnames:
    del wb["Research Forecast QA"]
research_qa_ws=wb.create_sheet("Research Forecast QA")
research_qa_headers=[
    "Field","Definition","Fixture Rows","Usable / Admitted","Unavailable",
    "Unexplained Blank","Usable Coverage %","Field Admission Status","Research Governance"
]
research_qa_ws.append(research_qa_headers)
research_field_definitions={
    "Research Predicted Total Goals":"Modal total-goals count derived from the joint scoreline matrix.",
    "Research Total Goals Probability %":"Probability of the modal total-goals count, 0-100.",
    "Research Predicted Match Outcome":"Highest-probability HOME_WIN / DRAW / AWAY_WIN marginal.",
    "Research Match Outcome Probability %":"Probability of the selected 1X2 outcome, 0-100.",
    "Research Scoring Profile":"LOW = 0-2 total goals; HIGH = 3+ total goals.",
    "Research Scoring Profile Probability %":"Probability of the selected LOW/HIGH profile, 0-100."
}
research_status_path=ROOT/"research/six_field_forecasting/current_six_field_forecasts_meta.json"
research_meta=json.loads(research_status_path.read_text(encoding="utf-8")) if research_status_path.is_file() else {}
for heading in extension["headers"][4:]:
    col_num=current_headers.index(heading)+1
    usable=unavailable=blank=0
    for row_num in range(2,ws.max_row+1):
        value=ws.cell(row_num,col_num).value
        text_value=str(value or "").strip().upper()
        if not text_value:
            blank+=1
        elif text_value.startswith(("UNAVAILABLE","UNCALIBRATED","NOT ADMITTED")):
            unavailable+=1
        else:
            usable+=1
    coverage=round(usable/len(spine_ids)*100,2) if spine_ids else 0.0
    if blank:
        field_status="INCOMPLETE"
    elif usable==0:
        field_status="NOT_ADMITTED_RESEARCH_ONLY"
    elif usable<len(spine_ids):
        field_status="PARTIALLY_ADMITTED_RESEARCH_ONLY"
    else:
        field_status="RESEARCH_ONLY_FULL_COVERAGE"
    research_qa_ws.append([
        heading,research_field_definitions[heading],len(spine_ids),usable,unavailable,blank,
        coverage,field_status,
        "Research-only; Oracle V1.6 use=NO; betting eligibility=NO."
    ])
research_qa_ws.freeze_panes="A2"
research_qa_ws.auto_filter.ref=f"A1:I{research_qa_ws.max_row}"
research_qa_ws.sheet_view.showGridLines=False
research_qa_ws.row_dimensions[1].height=32
for cell in research_qa_ws[1]:
    cell.font=Font(bold=True)
    cell.alignment=Alignment(wrap_text=True,vertical="center")
for col,width in {"A":42,"B":66,"C":16,"D":18,"E":16,"F":18,"G":18,"H":32,"I":58}.items():
    research_qa_ws.column_dimensions[col].width=width

# Optional backtest evidence snapshot is copied into the public repository only
# after the isolated research run is complete and audited. Until then the sheet
# explicitly records that no report-level evidence snapshot is attached.
if "Backtest Evidence" in wb.sheetnames:
    del wb["Backtest Evidence"]
backtest_ws=wb.create_sheet("Backtest Evidence")
backtest_ws.append(["Experiment","Cohort / Holdout","Sample N","Metric","Value","Status / Interpretation"])
backtest_snapshot_path=ROOT/"reports/master_omi/research_backtest_snapshot.json"
if backtest_snapshot_path.is_file():
    backtest_snapshot=json.loads(backtest_snapshot_path.read_text(encoding="utf-8"))
    for experiment in backtest_snapshot.get("experiments",[]):
        metrics=experiment.get("metrics",{})
        if not metrics:
            backtest_ws.append([
                experiment.get("experiment"),experiment.get("cohort"),
                experiment.get("sample_n"),"No metric rows supplied","N/A",
                experiment.get("status","RESEARCH_ONLY")
            ])
        else:
            for metric_name,metric_value in metrics.items():
                backtest_ws.append([
                    excel_cell_value(value) for value in [
                        experiment.get("experiment"),experiment.get("cohort"),
                        experiment.get("sample_n"),metric_name,metric_value,
                        experiment.get("status","RESEARCH_ONLY")
                    ]
                ])
    backtest_ws.append(["Evidence provenance","", "", "Source workflow run",
                        backtest_snapshot.get("source_run_id","N/A"),
                        f"Commit {backtest_snapshot.get('source_head_sha','N/A')}; source {backtest_snapshot.get('source_sha256','N/A')}"])
else:
    backtest_ws.append([
        "Research backtest evidence","Not yet attached to this workbook","0",
        "Status","UNAVAILABLE",
        "The separate research workflow must complete; audited summary evidence is then copied into reports/master_omi/research_backtest_snapshot.json."
    ])
backtest_ws.freeze_panes="A2"
backtest_ws.auto_filter.ref=f"A1:F{backtest_ws.max_row}"
backtest_ws.sheet_view.showGridLines=False
backtest_ws.row_dimensions[1].height=30
for cell in backtest_ws[1]:
    cell.font=Font(bold=True)
    cell.alignment=Alignment(wrap_text=True,vertical="center")
for col,width in {"A":34,"B":38,"C":14,"D":40,"E":24,"F":78}.items():
    backtest_ws.column_dimensions[col].width=width

# Dedicated TFSI league scorecard and strength-difference bands. These are
# historical research diagnostics; they are not calibrated probabilities.
tfsi_experiment=next(
    (item for item in backtest_snapshot.get("experiments",[])
     if item.get("experiment")=="TFSI_V1.0_CHRONOLOGICAL_BACKTEST"),
    {},
)
if "TFSI League Backtest" in wb.sheetnames:
    del wb["TFSI League Backtest"]
tfsi_league_ws=wb.create_sheet("TFSI League Backtest")
tfsi_league_headers=[
    "League Code","Holdout Fixtures","Numeric Score Pairs","Score Coverage %",
    "Decisive Fixtures","TFSI Direction Accuracy %","95% CI Lower %",
    "95% CI Upper %","Last-5 PPG Baseline Accuracy %",
    "TFSI Lift vs Last-5 (pp)","Pearson vs Goal Difference",
    "Spearman vs Goal Difference","Mean Evidence Coverage %",
]
tfsi_league_ws.append(tfsi_league_headers)
for record in tfsi_experiment.get("per_league_holdout",[]):
    ci=record.get("directional_accuracy_95ci_pct") or [None,None]
    tfsi_league_ws.append([
        record.get("league"),record.get("fixture_rows"),record.get("numeric_both_team_scores"),
        record.get("score_coverage_pct"),record.get("decisive_fixtures"),
        record.get("directional_accuracy_decisive_pct"),ci[0],ci[1],
        record.get("last5_ppg_baseline_directional_accuracy_decisive_pct"),
        record.get("tfsi_minus_last5_direction_lift_pp"),
        record.get("pearson_corr_tfsi_difference_vs_goal_difference"),
        record.get("spearman_corr_tfsi_difference_vs_goal_difference"),
        record.get("mean_evidence_weight_coverage"),
    ])
if tfsi_league_ws.max_row==1:
    tfsi_league_ws.append(["UNAVAILABLE","No per-league evidence attached","","","","","","","","","","",""])
tfsi_league_ws.freeze_panes="A2"
tfsi_league_ws.auto_filter.ref=f"A1:M{tfsi_league_ws.max_row}"
tfsi_league_ws.sheet_view.showGridLines=False
tfsi_league_ws.row_dimensions[1].height=34
for cell in tfsi_league_ws[1]:
    cell.font=Font(bold=True)
    cell.alignment=Alignment(wrap_text=True,vertical="center")
for col,width in {
    "A":16,"B":17,"C":19,"D":18,"E":18,"F":24,"G":17,"H":17,
    "I":26,"J":24,"K":24,"L":24,"M":23,
}.items():
    tfsi_league_ws.column_dimensions[col].width=width

if "TFSI Strength Bands" in wb.sheetnames:
    del wb["TFSI Strength Bands"]
tfsi_band_ws=wb.create_sheet("TFSI Strength Bands")
tfsi_band_headers=[
    "Home Minus Away TFSI Band","Fixtures","Home Wins %","Draws %",
    "Away Wins %","Mean Goal Difference"
]
tfsi_band_ws.append(tfsi_band_headers)
for record in tfsi_experiment.get("holdout_strength_difference_bands",[]):
    tfsi_band_ws.append([
        record.get("difference_band"),record.get("n"),record.get("home_win_pct"),
        record.get("draw_pct"),record.get("away_win_pct"),record.get("mean_goal_difference")
    ])
if tfsi_band_ws.max_row==1:
    tfsi_band_ws.append(["UNAVAILABLE","No strength-band evidence attached","","","",""])
tfsi_band_ws.freeze_panes="A2"
tfsi_band_ws.auto_filter.ref=f"A1:F{tfsi_band_ws.max_row}"
tfsi_band_ws.sheet_view.showGridLines=False
tfsi_band_ws.row_dimensions[1].height=32
for cell in tfsi_band_ws[1]:
    cell.font=Font(bold=True)
    cell.alignment=Alignment(wrap_text=True,vertical="center")
for col,width in {"A":30,"B":16,"C":16,"D":14,"E":16,"F":24}.items():
    tfsi_band_ws.column_dimensions[col].width=width

# Refresh report-facing metadata and the compact A:ET coverage table for this exact
# rolling generation. The 264-column canonical Market Intelligence sheet remains
# untouched; all current fixture rows live on Market Intelligence CURRENT.
fs_summary_path = ROOT / "recovery/fixtures/current/intelligence/footystats_current_fixture_intelligence_summary.json"
fs_summary = json.loads(fs_summary_path.read_text(encoding="utf-8")) if fs_summary_path.is_file() else {}
if fs_summary:
    if (
        fs_summary.get("report_period_id") != manifest.get("report_period_id")
        or fs_summary.get("rolling_spine_sha256") != spine_sha256
        or fs_summary.get("fixture_id_set_sha256") != fixture_id_set_sha256
        or int(fs_summary.get("governed_fixture_rows") or 0) != len(spine_ids)
    ):
        die("MASTER_OMI_BLOCKED_FOOTYSTATS_SUMMARY_LINEAGE_MISMATCH",
            summary_period=fs_summary.get("report_period_id"),
            current_period=manifest.get("report_period_id"),
            summary_spine_sha256=fs_summary.get("rolling_spine_sha256"),
            current_spine_sha256=spine_sha256)

# Count exact, non-unavailable Last-3 PPG side inputs for the current generation.
last3_ppg_side_rows = sum(
    1
    for team_row in team_state
    for field in ("home_last3_ppg", "away_last3_ppg")
    if str(team_row.get(field) or "").strip()
    and not str(team_row.get(field) or "").strip().upper().startswith(("UNAVAILABLE", "UNVERIFIED"))
)
actual_value_headers = ("Actual Home Goals", "Actual Away Goals", "Actual Total Goals")
actual_value_columns = [schema["headers"].index(h) + 1 for h in actual_value_headers]
actual_value_rows = sum(
    1
    for row_num in range(2, ws.max_row + 1)
    if any(
        ws.cell(row_num, col).value not in (None, "")
        and not str(ws.cell(row_num, col).value).strip().upper().startswith(("UNAVAILABLE", "PENDING"))
        for col in actual_value_columns
    )
)

metadata = wb["Report Metadata"] if "Report Metadata" in wb.sheetnames else wb.create_sheet("Report Metadata", 0)
legacy_ltss_note = metadata["B18"].value
start_date = str(manifest.get("window_start") or manifest.get("fixture_date_min"))
end_date = str(manifest.get("window_end") or manifest.get("fixture_date_max"))
active_seasons = len({str(row.get("league_season_id") or "").strip() for row in spine if str(row.get("league_season_id") or "").strip()})
report_metadata = [
    ("Report", f"{start_date} to {end_date} UTC — {manifest.get('report_period_id')}"),
    ("Date range", f"{start_date} to {end_date} inclusive (UTC)"),
    ("Governed universe", "50-League Universe — 50 governed leagues"),
    ("Target fixture rows", len(spine_ids)),
    ("League seasons with fixtures", active_seasons),
    ("Exact FootyStats identities", len(spine_ids)),
    ("Verified Last-3 PPG side values", last3_ppg_side_rows),
    ("Actual result rows populated", actual_value_rows),
    ("Actual results verified", len(actuals_by_fixture)),
    ("Strict pre-kickoff source fixtures", len(spine_ids)),
    ("Last-3 PPG definition", "Points per game across each team's three most recent completed matches strictly before the fixture kickoff; no same-time or post-kickoff match is included."),
    ("Source", "Public FootyStats current fixture snapshot, exact provider Fixture IDs, current FootyStats intelligence and current Team State generation; verified final scores are admitted separately by exact Fixture ID."),
    ("Oracle V1.6", "UNCHANGED. No same-generation authoritative production prediction ledger/certificate is admitted; this export is analysis-only."),
    ("A:ET", "Canonical sheet preserved unchanged. Publication is permitted only after exact cell-by-cell A:ET comparison passes."),
    ("Current Market Intelligence", f"Live fixture rows are on 'Market Intelligence CURRENT' ({len(spine_ids)} rows x {len(current_headers)} columns). 'Market Intelligence' remains the locked 264-column canonical reference."),
    ("FootyStats Match Potential", "Four appended provider match-level pre-match potentials in JE:JH. They are FootyStats provider indicators, not Oracle-calibrated probabilities. Exact match/team/season IDs and strictly pre-kickoff capture are required."),
    ("Team Strength Index", f"TFSI_V1.0 is a separate experimental 0-100 research-only score on the 'TFSI Research' tab; backtest status: {tfsi_backtest_status}. It is not written into legacy IR:JD LTSS_V1.1 50-150 fields. Oracle V1.6 and betting eligibility remain unchanged."),
    ("Six Research Forecast Fields", "JI:JN are append-only research fields derived from a single joint scoreline distribution. They are populated only from an approved exact-generation pre-kickoff sidecar with independent source-trust approval; otherwise all six cells carry explicit UNAVAILABLE classifications. Never used by Oracle V1.6 or betting eligibility."),
    ("Actuals admission", f"{len(actuals_by_fixture)} verified final results admitted by exact Fixture ID, date, league, home/away teams, provider kickoff and post-kickoff retrieval. Results are written only to actual-results fields."),
    ("Production certification", "ANALYSIS ONLY — Oracle V1.6 production and betting certification are not claimed."),
    ("FootyStats evidence", f"{fs_summary.get('intelligence_rows', 0)} field instances; {fs_summary.get('direct_provider_value_rows', 0)} direct provider values; {fs_summary.get('unavailable_value_rows', 0)} explicitly unavailable; {fs_summary.get('unverified_value_rows', 0)} unverified; {fs_summary.get('denominator_unavailable_rows', 0)} denominator unavailable."),
    ("Supporting tabs", "'Market Intelligence CURRENT', 'Market Data Coverage', 'TFSI Research', 'Research Forecast QA', 'Backtest Evidence', 'TFSI League Backtest' and 'TFSI Strength Bands' are generated for this report. TFSI and JI:JN are research-only; other inherited supporting tabs retain historical snapshots and must not be read as current-window evidence."),
    ("Data Currency & Coverage", "See the Data Currency & Coverage tab for exact Fixture-ID overlap and explicit CURRENT / HISTORICAL / RESEARCH / METADATA classification of every worksheet."),
    ("Market-Implied 1X2", "Separate market reference worksheet. Decimal odds are admitted only by exact Fixture ID, team IDs, season, kickoff and pre-kickoff source retrieval; inverse odds are normalised to remove overround. These are not Oracle V1.6 probabilities."),
    ("Legacy Indices / Evidence Risk", "AA:AC and AG:AJ are restored from the recovered Run 85 Definitions: attack = 50 × team Last-5 GF/M / pre-fixture league goals per team-match; defence = 50 × league goals per team-match / team Last-5 GA/M; each clipped 0–100; TOTAL = attack + defence. Evidence risk uses the original HIGH/MODERATE/LOW sample, index and standings rules. Report-only; no Oracle V1.6 use."),
    ("Evidence Risk QA", "The Evidence Risk QA worksheet records the six-check fixture evidence-risk percentage and all point-in-time source/denominator evidence. The percentage is not an outcome probability."),
    ("League Goal Environment QA", "CZ is assigned only by the approved point-in-time two-year league-goal quartile method. The supporting QA sheet shows eligible distinct league-season reference counts and the precise reason where the minimum 10 reference seasons are unavailable."),
    ("League Form Cohort QA", "CP:CQ and CR:CU require a complete paginated league-season team roster and a separate per-fixture Last-5 match-history snapshot for every roster team. Ranking only upcoming teams is prohibited."),
    ("Team O1.5 Derivation QA", "FW:FX are derived from exact provider Team-ID scorelines in a complete rolling two-year same-league archive, with a separate pre-kickoff history snapshot for each target Fixture ID. No GF/M or full-match O1.5 substitution is allowed."),
]
for row_num, (label, value) in enumerate(report_metadata, start=1):
    metadata.cell(row_num, 1).value = label
    metadata.cell(row_num, 2).value = value
metadata["A19"].value = "LTSS V1.1 reference note"
metadata["B19"].value = legacy_ltss_note or "Team Score fields are only populated from authoritative current Team State values; otherwise they remain explicitly unavailable."
for col in (1, 2):
    src_cell = metadata.cell(18, col)
    dst_cell = metadata.cell(19, col)
    if src_cell.has_style:
        dst_cell._style = copy_style(src_cell._style)
    dst_cell.number_format = src_cell.number_format
    dst_cell.alignment = copy_style(src_cell.alignment)
    dst_cell.protection = copy_style(src_cell.protection)

# Regenerate Report Configuration from the live, locked run inputs.
# Never carry forward legacy workflow names, stale column boundaries or template-era values.
configuration_ws = wb["Report Configuration"] if "Report Configuration" in wb.sheetnames else wb.create_sheet("Report Configuration")
for row in configuration_ws.iter_rows():
    for cell in row:
        cell.value = None

manifest_path_sha256 = hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
spine_file_sha256 = hashlib.sha256(SPINE.read_bytes()).hexdigest()
intel_file_sha256 = hashlib.sha256(INTEL.read_bytes()).hexdigest()
team_state_file_sha256 = hashlib.sha256(TEAM_STATE.read_bytes()).hexdigest()
schema_file_sha256 = hashlib.sha256(SCHEMA.read_bytes()).hexdigest()
extension_file_sha256 = hashlib.sha256(EXTENSION.read_bytes()).hexdigest()
manifest_generated = str(manifest.get("generated_utc") or "")
try:
    manifest_generated_dt = datetime.fromisoformat(manifest_generated.replace("Z", "+00:00"))
    if manifest_generated_dt.tzinfo is None:
        manifest_generated_dt = manifest_generated_dt.replace(tzinfo=timezone.utc)
    source_age_seconds = max(0, int((datetime.now(timezone.utc) - manifest_generated_dt).total_seconds()))
    source_freshness_status = (
        "STALE_OVER_60_MINUTES_FOR_LIVE_RELEASE"
        if source_age_seconds > 3600 else "WITHIN_60_MINUTES_AT_BUILD"
    )
except (TypeError, ValueError):
    source_age_seconds = None
    source_freshness_status = "UNVERIFIED_GENERATION_TIMESTAMP"

configuration_entries = [
    ("report_name", "Oracle Master OMI Report"),
    ("configuration_version", "MASTER_OMI_RUN_CONFIGURATION_V2"),
    ("report_period_id", str(manifest.get("report_period_id") or "")),
    ("report_start_date_utc", str(manifest.get("window_start") or start_date)),
    ("report_end_date_utc_inclusive", str(manifest.get("window_end") or end_date)),
    ("timezone", "UTC"),
    ("governed_league_universe", int(manifest.get("governed_leagues") or 50)),
    ("fixture_rows", int(len(spine_ids))),
    ("unique_fixture_ids", int(len(set(spine_ids)))),
    ("league_seasons_with_fixtures", int(manifest.get("season_ids_with_fixtures") or active_seasons)),
    ("canonical_workbook", "Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx"),
    ("canonical_workbook_sha256", EXPECTED_CANONICAL_WORKBOOK_SHA256),
    ("canonical_market_intelligence_columns", int(len(schema["headers"]))),
    ("canonical_market_intelligence_surface", "Market Intelligence"),
    ("protected_canonical_range", "A:ET"),
    ("current_market_intelligence_sheet", CURRENT_SHEET),
    ("current_market_intelligence_columns", int(len(current_headers))),
    ("current_market_intelligence_extension", f'{extension.get("append_start_column")}:{extension.get("append_end_column")}'),
    ("current_extension_contract_version", str(extension.get("extension_version") or "")),
    ("schema_contract_version", str(schema.get("contract_version") or "")),
    ("schema_contract_sha256", schema_file_sha256),
    ("extension_contract_sha256", extension_file_sha256),
    ("source_manifest_path", str(MANIFEST.relative_to(ROOT))),
    ("source_manifest_sha256", manifest_path_sha256),
    ("source_manifest_generated_utc", manifest_generated),
    ("source_freshness_status", source_freshness_status),
    ("source_age_seconds_at_build", source_age_seconds if source_age_seconds is not None else "UNAVAILABLE"),
    ("current_fixture_spine_path", str(SPINE.relative_to(ROOT))),
    ("current_fixture_spine_sha256", spine_file_sha256),
    ("fixture_id_set_sha256", fixture_id_set_sha256),
    ("footystats_market_intelligence_path", str(INTEL.relative_to(ROOT))),
    ("footystats_market_intelligence_sha256", intel_file_sha256),
    ("team_state_path", str(TEAM_STATE.relative_to(ROOT))),
    ("team_state_sha256", team_state_file_sha256),
    ("upstream_workflow_path", ".github/workflows/oracle-50league-upcoming-mi-build.yml"),
    ("export_workflow_path", ".github/workflows/oracle-master-omi-excel.yml"),
    ("execution_mode", "Operator-dispatched One-Click pipeline; hourly Signal & Forecast Validation is a separate read-only lane and does not publish this workbook."),
    ("source_generation_mode", "Persisted governed snapshot; freshness must pass its separate gate before live release."),
    ("provider_api_requests_used", int(manifest.get("api_requests_used") or 0)),
    ("provider_api_request_ceiling", int(manifest.get("api_request_ceiling") or 0)),
    ("private_repository_used", bool(manifest.get("private_repository_used", False))),
    ("fuzzy_matching_used", bool(manifest.get("fuzzy_matching_used", False))),
    ("historical_fallback_used", bool(manifest.get("historical_fallback_used", False))),
    ("numeric_type_contract", str(NUMERIC_TYPE_CONTRACT.relative_to(ROOT))),
    ("numeric_type_contract_version", str(numeric_type_contract.get("contract_version") or "")),
    ("oracle_v1_6_status", "UNCHANGED"),
    ("production_status", "ANALYSIS ONLY — production certification not claimed"),
    ("betting_eligibility", "NO"),
    ("export_workflow_run_id", os.environ.get("GITHUB_RUN_ID", "NOT_AVAILABLE")),
    ("build_commit_sha", os.environ.get("GITHUB_SHA", "NOT_AVAILABLE")),
    ("coordinated_pipeline_run_id", os.environ.get("COORDINATED_PIPELINE_RUN_ID", "NOT_SUPPLIED")),
]
configuration_ws.cell(1, 1).value = "Configuration Key"
configuration_ws.cell(1, 2).value = "Generated Value"
for column in (1, 2):
    source_cell = metadata.cell(1, column)
    target_cell = configuration_ws.cell(1, column)
    if source_cell.has_style:
        target_cell._style = copy_style(source_cell._style)
    target_cell.alignment = Alignment(wrap_text=True, vertical="center")
    target_cell.font = Font(bold=True)
for row_num, (key, value) in enumerate(configuration_entries, start=2):
    key_cell = configuration_ws.cell(row_num, 1)
    value_cell = configuration_ws.cell(row_num, 2)
    key_cell.value = key
    value_cell.value = value
    for cell, source_cell in (
        (key_cell, metadata.cell(min(row_num, max(2, metadata.max_row)), 1)),
        (value_cell, metadata.cell(min(row_num, max(2, metadata.max_row)), 2)),
    ):
        if source_cell.has_style:
            cell._style = copy_style(source_cell._style)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    if isinstance(value, int) and not isinstance(value, bool):
        value_cell.number_format = "0"
configuration_ws.freeze_panes = "A2"
configuration_ws.auto_filter.ref = f"A1:B{configuration_ws.max_row}"
configuration_ws.sheet_view.showGridLines = False
configuration_ws.column_dimensions["A"].width = 38
configuration_ws.column_dimensions["B"].width = 112
configuration_ws.row_dimensions[1].height = 28

# Refresh the small A:ET market coverage summary using the current surface.
# UNAVAILABLE/NO BET are counted separately from unverified/pending/blank values.
if "Market Data Coverage" in wb.sheetnames:
    coverage_ws = wb["Market Data Coverage"]
    first_position = {}
    for position, heading in enumerate(current_headers, start=1):
        first_position.setdefault(heading, position)
    for coverage_row in range(2, coverage_ws.max_row + 1):
        heading = str(coverage_ws.cell(coverage_row, 1).value or "").strip()
        if not heading:
            continue
        if heading not in first_position:
            die("MASTER_OMI_BLOCKED_MARKET_DATA_COVERAGE_HEADING_UNMAPPED", heading=heading)
        source_col = first_position[heading]
        counts = {"populated": 0, "unavailable": 0, "not_validated": 0}
        for current_row in range(2, ws.max_row + 1):
            value = ws.cell(current_row, source_col).value
            text_value = str(value or "").strip().upper()
            if not text_value:
                counts["not_validated"] += 1
            elif text_value.startswith(("UNAVAILABLE", "NO BET", "NOT AVAILABLE")):
                counts["unavailable"] += 1
            elif text_value.startswith(("UNVERIFIED", "RESEARCH_ONLY", "PENDING", "NOT GRADED", "NOT VALIDATED")):
                counts["not_validated"] += 1
            else:
                counts["populated"] += 1
        coverage_ws.cell(coverage_row, 2).value = len(spine_ids)
        coverage_ws.cell(coverage_row, 3).value = counts["populated"]
        coverage_ws.cell(coverage_row, 4).value = counts["unavailable"]
        coverage_ws.cell(coverage_row, 5).value = counts["not_validated"]
        coverage_ws.cell(coverage_row, 6).value = round(counts["populated"] / len(spine_ids) * 100, 2) if spine_ids else 0

# Add a separate, explicitly labelled market-implied 1X2 reference sheet.
# The persisted odds source is used offline; no API call or provider refresh occurs.
if not MARKET_MATCHES.is_file() or MARKET_MATCHES.stat().st_size == 0:
    market_odds_rows = []
else:
    with MARKET_MATCHES.open(newline="", encoding="utf-8-sig") as handle:
        market_odds_rows = list(csv.DictReader(handle))
market_implied_summary = build_market_implied_sheet(wb, spine, market_odds_rows)

# Add a visible currency/fixture-ID map so historical support tabs cannot be
# mistaken for current-window data. This is a new worksheet only; existing source
# tabs and the protected canonical A:ET surface are not modified.
data_currency_map_summary = build_data_currency_map(
    wb,
    spine_ids,
    report_period_id=str(manifest.get("report_period_id") or ""),
    window_start=start_date,
    window_end=end_date,
)

OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)

# openpyxl rewrites the entire XLSX package on save and can alter the locked
# Market Intelligence XML representation (for example, a canonical ISO timestamp
# string with General format can be re-serialised as a date-formatted cell). The
# locked A:ET surface is immutable by contract, so restore its exact worksheet XML
# from the verified canonical binary after saving the append-only current surface.
# This preserves the candidate's new current sheet while making the canonical
# Market Intelligence sheet byte-identical at the worksheet-part level.
from zipfile import ZipFile, ZIP_DEFLATED

locked_tmp = OUT.with_suffix(".locked-preserve.xlsx")
with ZipFile(CANONICAL, "r") as canonical_zip, ZipFile(OUT, "r") as candidate_zip:
    canonical_part = xlsx_sheet_part(canonical_zip, "Market Intelligence")
    candidate_part = xlsx_sheet_part(candidate_zip, "Market Intelligence")
    if canonical_part != candidate_part:
        raise RuntimeError(
            f"MASTER_OMI_BLOCKED_CANONICAL_SHEET_PART_MISMATCH canonical={canonical_part} candidate={candidate_part}"
        )
    with ZipFile(locked_tmp, "w", ZIP_DEFLATED) as out_zip:
        for info in candidate_zip.infolist():
            data = canonical_zip.read(canonical_part) if info.filename == candidate_part else candidate_zip.read(info.filename)
            out_zip.writestr(info, data)
locked_tmp.replace(OUT)

sha=hashlib.sha256(OUT.read_bytes()).hexdigest()
STATUS.write_text(json.dumps({
    "status":"PASS","rows":len(spine_ids),"columns":len(current_headers),"base_columns":264,"append_columns":10,"research_forecast_append_columns":6,"fixture_ids_sha256":hashlib.sha256("\n".join(sorted(spine_ids)).encode()).hexdigest(),
    "spine_sha256":hashlib.sha256(SPINE.read_bytes()).hexdigest(),"workbook_sha256":sha,
    "footystats_match_potential_cache_audit":potential_cache_audit,
    "actuals_integrity":{"verified_current_fixture_rows":len(actuals_by_fixture),"source_path":str(ACTUALS),"exact_fixture_id_join":True,"pre_match_features_modified":False},
    "data_currency_map":data_currency_map_summary,
    "market_implied_1x2":market_implied_summary,
    "league_goal_environment":goal_environment_summary,
    "league_form_cohort":league_form_summary,
    "team_o15_derivation":team_o15_summary,
    "legacy_evidence_metrics":legacy_evidence_metrics_summary,
    "historical_goal_consensus":goal_context_consensus_summary,
    "actuals_kickoff_reconciliation":actuals_kickoff_summary,
    "a_et_contract":"LOCKED_CANONICAL_SHEET_UNCHANGED","canonical_a_et_surface_sha256":canonical_aet_value_sha256,"canonical_a_et_historical_serializer_sha256":HISTORICAL_A_ET_SERIALIZER_SHA256,"canonical_workbook_sha256":actual_canonical_sha256,"current_surface":"Market Intelligence CURRENT","locked_canonical_surface":"Market Intelligence","model_logic_changed":False
},indent=2),encoding="utf-8")
print(json.dumps({"status":"PASS","rows":len(spine_ids),"columns":len(current_headers),"base_columns":264,"append_columns":10,"research_forecast_append_columns":6,"workbook":str(OUT),"sha256":sha}))

# 2026-11-28: permanent prediction-ledger alias fix — presentation headings now resolve from authoritative machine-readable ledger fields before provider fallback.

# 2026-11-28: permanent Team State authority fix — release-critical Last-5 numeric fields use exact-ID current Team State.

# 2026-11-28: permanent M-1UP availability fix — stale event-truth M-1UP values are explicitly unavailable/NO_BET and are not mandatory release inputs.

# 2026-11-28: permanent NO_BET contract fix — intentional model-ineligible rows are explicitly classified rather than treated as missing mandatory predictions.
