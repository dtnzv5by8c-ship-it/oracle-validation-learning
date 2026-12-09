#!/usr/bin/env python3
"""Offline classification of persisted provider-side excess/duplicate rows.

This replaces API-based searching for unmatched governed fixtures. It uses only
persisted public reconciliation evidence and makes zero provider API calls.
"""
from __future__ import annotations
import csv, hashlib, json
from pathlib import Path

ROOT=Path(".")
RECON=ROOT/"recovery/fixtures/current/governed_fixture_reconciliation.csv"
RECON_META=ROOT/"recovery/fixtures/current/governed_fixture_reconciliation_summary.json"
PROVIDER_META=ROOT/"recovery/fixtures/current/intelligence/footystats_current_fixture_intelligence_summary.json"
SPINE=ROOT/"data/fixtures/governed_50league_current.csv"
MANIFEST=ROOT/"data/fixtures/governed_50league_current_manifest.json"
OUT=ROOT/"recovery/fixtures/current"
EXPECTED_PERIOD="OMI-2026-12-04_2026-12-16"


def read_json(path):
    if not path.is_file():
        raise SystemExit(f"BLOCKED_MISSING_SOURCE:{path}")
    return json.loads(path.read_text(encoding="utf-8"))


def read_csv(path):
    if not path.is_file():
        raise SystemExit(f"BLOCKED_MISSING_SOURCE:{path}")
    with path.open(newline="",encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def fixture_hash(ids):
    return hashlib.sha256("\n".join(sorted(ids)).encode("utf-8")).hexdigest()


def classify_from_persisted_evidence():
    recon=read_csv(RECON)
    recon_meta=read_json(RECON_META)
    provider_meta=read_json(PROVIDER_META)
    manifest=read_json(MANIFEST)
    spine=read_csv(SPINE)
    required={"fixture_id","identity_status","provider_fixture_id","provider_status","identity_reason"}
    if not recon or required-set(recon[0]):
        raise SystemExit("BLOCKED_RECONCILIATION_SCHEMA_INVALID")

    rec_ids=[str(r.get("fixture_id") or "").strip() for r in recon]
    spine_ids=[str(r.get("fixture_id") or "").strip() for r in spine]
    provider_ids=[str(r.get("provider_fixture_id") or "").strip() for r in recon]
    if any(not x for x in rec_ids+spine_ids+provider_ids):
        raise SystemExit("BLOCKED_BLANK_FIXTURE_ID")
    if len(rec_ids)!=len(set(rec_ids)) or len(spine_ids)!=len(set(spine_ids)):
        raise SystemExit("BLOCKED_DUPLICATE_FIXTURE_ID_IN_DEDUPED_SNAPSHOT")
    if set(rec_ids)!=set(spine_ids):
        raise SystemExit("BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH")
    if any(r.get("identity_status")!="MATCHED_EXACT_PROVIDER_FIXTURE_ID" for r in recon):
        raise SystemExit("BLOCKED_NON_EXACT_PROVIDER_IDENTITY_PRESENT")
    if any(str(r.get("fixture_id"))!=str(r.get("provider_fixture_id")) for r in recon):
        raise SystemExit("BLOCKED_PROVIDER_FIXTURE_ID_MISMATCH")

    # Reconciliation and MI summaries carry the two source hashes; the fixture
    # manifest carries period/row count/generation time rather than those hashes.
    # Independently recompute the sorted Fixture-ID-set hash from the deduped rows.
    hashes={
        "rolling_spine_sha256":recon_meta.get("rolling_spine_sha256"),
        "fixture_id_set_sha256":fixture_hash(rec_ids),
    }
    if not hashes["rolling_spine_sha256"]:
        raise SystemExit("BLOCKED_RECONCILIATION_ROLLING_HASH_MISSING")
    for source_name,source in (("reconciliation",recon_meta),("provider_intelligence",provider_meta)):
        if source.get("report_period_id")!=EXPECTED_PERIOD:
            raise SystemExit(f"BLOCKED_PERIOD_MISMATCH:{source_name}")
        if source.get("rolling_spine_sha256")!=hashes["rolling_spine_sha256"]:
            raise SystemExit(f"BLOCKED_HASH_MISMATCH:{source_name}:rolling_spine_sha256")
        if source.get("fixture_id_set_sha256")!=hashes["fixture_id_set_sha256"]:
            raise SystemExit(f"BLOCKED_HASH_MISMATCH:{source_name}:fixture_id_set_sha256")
    if manifest.get("report_period_id")!=EXPECTED_PERIOD:
        raise SystemExit("BLOCKED_FIXTURE_MANIFEST_PERIOD_MISMATCH")
    if int(manifest.get("fixture_rows") or 0)!=len(spine_ids):
        raise SystemExit("BLOCKED_FIXTURE_MANIFEST_COUNT_INCONSISTENT")
    if manifest.get("generated_utc")!=recon_meta.get("source_generated_utc"):
        raise SystemExit("BLOCKED_FIXTURE_MANIFEST_GENERATION_MISMATCH")

    governed_n=len(spine_ids)
    unique_provider=int(recon_meta.get("unique_provider_fixture_ids") or 0)
    provider_rows=int(recon_meta.get("provider_rows_retrieved") or 0)
    matched=int(recon_meta.get("matched_exact") or 0)
    unmatched=int(recon_meta.get("unmatched_current") or 0)
    if governed_n!=int(recon_meta.get("governed_fixture_rows") or -1):
        raise SystemExit("BLOCKED_GOVERNED_ROW_COUNT_MISMATCH")
    if unique_provider!=len(set(provider_ids)) or matched!=governed_n or unmatched!=0:
        raise SystemExit("BLOCKED_PROVIDER_MATCH_COUNTS_INCONSISTENT")
    if provider_rows<unique_provider:
        raise SystemExit("BLOCKED_PROVIDER_RAW_COUNT_BELOW_UNIQUE_COUNT")

    excess=provider_rows-unique_provider
    duplicate_note="Duplicate current provider rows are identical across all identity-bearing fields."
    duplicate_reason_rows=sum(duplicate_note in str(r.get("identity_reason") or "") for r in recon)
    # The producer persists a deduplicated identity ledger, not the raw 629-row
    # payload. Thus duplicate lineage is aggregate-only; do not invent per-row IDs.
    status=("NO_PROVIDER_DUPLICATE_EXCESS" if excess==0 else
            "AGGREGATE_CLASSIFIED_RAW_LINEAGE_LIMITED" if duplicate_reason_rows>0 else
            "AGGREGATE_DUPLICATE_EXCESS_NEEDS_SOURCE_LINEAGE")
    classifications=[
        {"classification":"EXACT_MATCHED_GOVERNED_FIXTURES","count":matched,
         "decision":"PASS","detail":"One exact provider Fixture ID per governed fixture; no unmatched governed fixture."},
        {"classification":"PROVIDER_DUPLICATE_EXCESS_ROWS","count":excess,
         "decision":"AGGREGATE_COUNTED_RAW_LINEAGE_NOT_PERSISTED" if excess>0 and duplicate_reason_rows>0 else "REVIEW_LINEAGE",
         "detail":"Raw provider row count minus unique provider Fixture IDs. Producer identity note records duplicate rows as identical; raw duplicate payload/row IDs are not retained in this persisted ledger."},
        {"classification":"UNMATCHED_GOVERNED_FIXTURES","count":unmatched,
         "decision":"PASS" if unmatched==0 else "BLOCKED","detail":"Governed fixtures without exact provider Fixture ID."},
    ]
    summary={
        "status":status,
        "generated_from_persisted_evidence_only":True,
        "provider_api_calls":0,
        "report_period_id":EXPECTED_PERIOD,
        "generated_utc":recon_meta.get("generated_utc"),
        "source_generated_utc":recon_meta.get("source_generated_utc"),
        "governed_leagues":int(recon_meta.get("governed_leagues") or 0),
        "governed_fixture_rows":governed_n,
        "provider_rows_retrieved":provider_rows,
        "unique_provider_fixture_ids":unique_provider,
        "matched_exact":matched,
        "unmatched_governed_fixtures":unmatched,
        "provider_duplicate_excess_rows":excess,
        "producer_duplicate_identity_note_rows":duplicate_reason_rows,
        "duplicate_lineage_granularity":"AGGREGATE_ONLY_RAW_PROVIDER_ROWS_NOT_PERSISTED",
        "coverage_pct":100.0*matched/governed_n if governed_n else 0.0,
        **hashes,
        "private_repository_used":False,
        "historical_fallback_used":False,
        "fuzzy_matching_used":False,
        "production_model_logic_changed":False,
        "master_omi_a_et_changed":False,
        "governance":"Offline aggregate reconciliation only. Do not mistake provider duplicate rows for additional governed fixtures. Exact Fixture IDs remain authoritative. The raw provider payload is not present, so duplicate excess is not given fabricated per-record identities."
    }
    (OUT/"unmatched_fixture_classification.csv").parent.mkdir(parents=True,exist_ok=True)
    with (OUT/"unmatched_fixture_classification.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(classifications[0].keys()))
        w.writeheader();w.writerows(classifications)
    (OUT/"unmatched_fixture_classification_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))


def _safe_rows(path):
    try:
        return read_csv(path)
    except Exception:
        return []


def build_blocked_summary(reason, reconciliation_ids=(), spine_ids=(), source_meta=None):
    """Create a durable BLOCKED result without converting bad input into a CI crash."""
    reconciliation_ids=[str(x).strip() for x in reconciliation_ids if str(x).strip()]
    spine_ids=[str(x).strip() for x in spine_ids if str(x).strip()]
    rec_set=set(reconciliation_ids)
    spine_set=set(spine_ids)
    meta=source_meta or {}
    block_code=str(reason).split(":",1)[0]
    return {
        "status":"BLOCKED",
        "decision":"BLOCKED",
        "block_code":block_code,
        "block_reason":str(reason),
        "generated_from_persisted_evidence_only":True,
        "provider_api_calls":0,
        "report_period_id":meta.get("report_period_id"),
        "reconciliation_fixture_rows":len(reconciliation_ids),
        "governed_spine_fixture_rows":len(spine_ids),
        "reconciliation_ids_not_in_spine":len(rec_set-spine_set),
        "spine_ids_not_in_reconciliation":len(spine_set-rec_set),
        "reconciliation_source_generated_utc":meta.get("reconciliation_source_generated_utc"),
        "fixture_manifest_generated_utc":meta.get("fixture_manifest_generated_utc"),
        "duplicate_excess_rows":None,
        "duplicate_lineage":"NOT_CLASSIFIED_WHILE_SOURCE_COHORT_IS_BLOCKED",
        "private_repository_used":False,
        "historical_fallback_used":False,
        "fuzzy_matching_used":False,
        "production_model_logic_changed":False,
        "master_omi_a_et_changed":False,
        "next_action":"Regenerate reconciliation and intelligence from the exact locked 50-league fixture ID set. Do not silently subset a 565-row source to 533 or infer raw duplicate lineage.",
    }


def write_blocked_artifacts(summary):
    OUT.mkdir(parents=True,exist_ok=True)
    detail=str(summary.get("block_reason") or "Unknown reconciliation gate failure")
    row={
        "classification":"SOURCE_COHORT_OR_SCHEMA_GATE",
        "count":"",
        "decision":"BLOCKED",
        "detail":detail,
    }
    with (OUT/"unmatched_fixture_classification.csv").open("w",newline="",encoding="utf-8") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(row))
        writer.writeheader()
        writer.writerow(row)
    (OUT/"unmatched_fixture_classification_summary.json").write_text(
        json.dumps(summary,indent=2,sort_keys=True)+"\\n",encoding="utf-8"
    )


def main():
    try:
        classify_from_persisted_evidence()
    except SystemExit as exc:
        reason=str(exc) or "BLOCKED_CLASSIFICATION_EXIT"
        recon_rows=_safe_rows(RECON)
        spine_rows=_safe_rows(SPINE)
        recon_ids=[r.get("fixture_id","") for r in recon_rows]
        spine_ids=[r.get("fixture_id","") for r in spine_rows]
        recon_meta={}
        manifest={}
        try:
            recon_meta=read_json(RECON_META)
        except Exception:
            pass
        try:
            manifest=read_json(MANIFEST)
        except Exception:
            pass
        summary=build_blocked_summary(
            reason,
            recon_ids,
            spine_ids,
            {
                "report_period_id":manifest.get("report_period_id") or recon_meta.get("report_period_id"),
                "reconciliation_source_generated_utc":recon_meta.get("source_generated_utc"),
                "fixture_manifest_generated_utc":manifest.get("generated_utc"),
            },
        )
        write_blocked_artifacts(summary)
        print(json.dumps(summary,indent=2,sort_keys=True))
    except Exception as exc:
        reason=f"UNEXPECTED_CLASSIFICATION_ERROR:{type(exc).__name__}:{exc}"
        summary=build_blocked_summary(reason)
        write_blocked_artifacts(summary)
        print(json.dumps(summary,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
