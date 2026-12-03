"""Admission-gated six-field research forecast mapping for Master OMI CURRENT.

The research model remains isolated from Oracle V1.6. Numeric outputs are admitted only
from an immutable current-cohort sidecar whose hashes match the live spine/manifest and
whose admission status is explicitly RESEARCH_ELIGIBLE. Otherwise every JI:JN field
receives a semantic UNAVAILABLE/UNCALIBRATED state.
"""
from __future__ import annotations
import csv, json, hashlib
from pathlib import Path
from typing import Mapping, Any

ROOT = Path(__file__).resolve().parents[2]
SIDECAR = ROOT / "research/six_field_forecasting/current_six_field_forecasts.csv"
META = ROOT / "research/six_field_forecasting/current_six_field_forecasts_meta.json"

HEADINGS = (
    "Research Predicted Total Goals",
    "Research Total Goals Probability %",
    "Research Predicted Match Outcome",
    "Research Match Outcome Probability %",
    "Research Scoring Profile",
    "Research Scoring Profile Probability %",
)

NUMERIC = {
    "Research Predicted Total Goals",
    "Research Total Goals Probability %",
    "Research Match Outcome Probability %",
    "Research Scoring Profile Probability %",
}

def _read_rows() -> tuple[dict[str,dict[str,str]], dict[str,Any]]:
    if not SIDECAR.is_file() or not META.is_file():
        return {}, {"admission_status":"UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_MISSING"}
    try:
        meta=json.loads(META.read_text(encoding="utf-8"))
        with SIDECAR.open(newline="",encoding="utf-8-sig") as f:
            rows=list(csv.DictReader(f))
    except Exception as exc:
        return {}, {"admission_status":f"UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_INVALID:{exc}"}
    by={}
    for row in rows:
        fid=str(row.get("fixture_id","")).strip()
        if not fid or fid in by:
            return {}, {"admission_status":"UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_FIXTURE_ID_INVALID"}
        by[fid]=row
    expected=meta.get("fixture_id_set_sha256")
    if expected:
        actual=hashlib.sha256("\n".join(sorted(by)).encode()).hexdigest()
        if actual != expected:
            return {}, {"admission_status":"UNAVAILABLE: CURRENT_RESEARCH_FIXTURE_SET_HASH_MISMATCH"}
    return by, meta

_CACHE=None

def research_six_field_fields(
    fixture: Mapping[str,Any],
    manifest: Mapping[str,Any],
    spine_sha256: str,
    fixture_id_set_sha256: str,
) -> dict[str,Any]:
    global _CACHE
    if _CACHE is None:
        _CACHE=_read_rows()
    by, meta=_CACHE
    fid=str(fixture.get("fixture_id","")).strip()
    base_reason=str(meta.get("admission_status","UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_MISSING"))
    eligible=(
        base_reason == "RESEARCH_ELIGIBLE"
        and meta.get("report_period_id") == manifest.get("report_period_id")
        and meta.get("rolling_spine_sha256") == spine_sha256
        and meta.get("fixture_id_set_sha256") == fixture_id_set_sha256
        and str(meta.get("model_version","")).strip()
        and str(meta.get("training_cutoff_exclusive","")).strip()
        and str(meta.get("status","")).startswith("RESEARCH_ONLY")
    )
    row=by.get(fid,{}) if eligible else {}
    if not row:
        reason=base_reason if base_reason.startswith("UNAVAILABLE") or base_reason.startswith("UNCALIBRATED") else "UNAVAILABLE: RESEARCH_SOURCE_NOT_ADMITTED"
        return {
            HEADINGS[0]: reason, HEADINGS[1]: reason, HEADINGS[2]: reason,
            HEADINGS[3]: reason, HEADINGS[4]: reason, HEADINGS[5]: reason,
        }
    out={}
    for h,key in zip(HEADINGS,(
        "research_predicted_total_goals",
        "research_total_goals_probability_pct",
        "research_predicted_match_outcome",
        "research_match_outcome_probability_pct",
        "research_scoring_profile",
        "research_scoring_profile_probability_pct",
    )):
        value=str(row.get(key,"")).strip()
        out[h]=value if value else f"UNAVAILABLE: RESEARCH_FIELD_MISSING:{key}"
    # Numeric bounds and semantic categories are checked before workbook admission.
    for h in NUMERIC:
        v=out[h]
        if isinstance(v,str) and v.startswith("UNAVAILABLE"):
            continue
        try:
            x=float(v)
        except Exception:
            return {k:"UNAVAILABLE: RESEARCH_FIELD_INVALID" for k in HEADINGS}
        if h=="Research Predicted Total Goals" and (x<0 or x>40 or x!=int(x)):
            return {k:"UNAVAILABLE: RESEARCH_FIELD_INVALID_TOTAL_GOALS" for k in HEADINGS}
        if h!="Research Predicted Total Goals" and not (0<=x<=100):
            return {k:"UNAVAILABLE: RESEARCH_FIELD_INVALID_PROBABILITY" for k in HEADINGS}
        out[h]=int(x) if h=="Research Predicted Total Goals" else x
    if out[HEADINGS[2]] not in ("HOME_WIN","DRAW","AWAY_WIN"):
        return {k:"UNAVAILABLE: RESEARCH_FIELD_INVALID_OUTCOME" for k in HEADINGS}
    if out[HEADINGS[4]] not in ("LOW","HIGH"):
        return {k:"UNAVAILABLE: RESEARCH_FIELD_INVALID_PROFILE" for k in HEADINGS}
    return out
