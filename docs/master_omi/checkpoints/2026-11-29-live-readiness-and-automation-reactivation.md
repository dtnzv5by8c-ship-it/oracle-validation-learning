# Master OMI Live Readiness and Automation Reactivation — 2026-11-29

## Disposition

**FAIL-CLOSED / NOT 100% COMPLETE.** The control-plane audit is 90%; this is not model prediction accuracy. No production or betting release is authorised. This checkpoint records what is currently evidenced and the prerequisites for the 2026-11-30 refresh.

## Source of truth and locked contract

- Public repository: `dtnzv5by8c-ship-it/oracle-validation-learning`; private `oracle-football-data` is not in scope.
- Main HEAD inspected: `58ea5f90da9f761cb1c7d997adbd88a6204c8ea2` (2026-11-29 13:33:03 UTC).
- Memory Pack: `docs/master_omi/ORACLE_MEMORY_PACK.md`.
- Canonical workbook: encrypted GPG payload `ci/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx.gpg`.
- Canonical whole-workbook SHA-256: `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`.
- Immutable Market Intelligence A:ET hash contract: `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`.
- Market Intelligence contract: 264 columns. A:ET (150 columns) is immutable. New evidence is append-only after ET. Never change the hashes, mutate protected cells/types/formats/comments, or infer a replacement serializer.
- Oracle V1.6 production logic, probabilities, thresholds, calibration, markets and eligibility remain unchanged.

## Reporting period and tomorrow's refresh

- Explicitly locked window: `OMI-2026-11-27_2026-12-02`.
- Start date: `2026-11-27`; end date: `2026-12-02`; timezone UTC.
- Source control: `config/master_omi_reporting_period.json`.
- The producer `.github/workflows/oracle-50league-upcoming-mi-build.yml` is workflow_dispatch-only and requires both `report_start_date` and `report_end_date`. It does not infer a rolling seven-day window.
- The sequential coordinator is `.github/workflows/oracle-public-current-cohort-pipeline.yml`. It dispatches and awaits producer, fixture reconciliation, FootyStats MI, recent form, H2H, V1.6 integration, risk coverage, final gate, then workbook export.
- For Monday 2026-11-30, preserve the same already locked period and pass exactly `report_start_date=2026-11-27` and `report_end_date=2026-12-02`.
- Coordinator URL: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-public-current-cohort-pipeline.yml
- This coordinator performs provider-backed fixture refresh. The three ChatGPT task prompts prohibit provider/API calls and spending. No provider call has been initiated from this checkpoint; ensure the required provider access/credits are available and explicitly authorise/launch the GitHub coordinator when ready.

## Last evidenced current-data generation

- Rolling source manifest: `data/fixtures/governed_50league_current_manifest.json`.
- Report period matched: Nov 27–Dec 2, 50 governed leagues, 164 fixtures, 164 unique provider Fixture IDs, 36 season IDs with fixtures.
- Manifest generated at `2026-11-29T05:56:37.214457Z`.
- Rolling spine SHA-256: `21f9657717521074ef82d332fa076dcdbfbf83ad6f063da87c20f61dcb1ba219`.
- Fixture-ID-set SHA-256: `83746c4e0412346783b97801cf71078aed2feee92771745a6cebd070b1c834e8`.
- Reconciliation: exact provider identity 164/164; zero ambiguous or unmatched.
- FootyStats summary: 5,576 metric rows across 17 requested metrics; 984 direct provider values, 4,592 unavailable, 0 unverified and 0 denominator-unavailable. Unavailable is not a pass and is not imputed.
- Current data source is stale for the exporter 90-minute freshness gate. Excel Export run `46251306556` failed at the fresh rolling 50-league spine gate with age 15,460 seconds. It decrypted and whole-workbook-SHA-verified the canonical workbook before stopping.

## V1.6, risk and final gate

- V1.6 Integration Readiness run: `46266554862` (2026-11-29 13:16 UTC), audit concluded `BLOCKED_MISSING_OR_INADMISSIBLE_PUBLIC_EVIDENCE`.
- Public V1.6 production engine source is not present at the checked candidate paths:
  - `scripts/oracle_four_model_live_predict.py`
  - `scripts/oracle_all_markets_walk_forward_v1.py`
  - `scripts/oracle_btts_cohort_gate_v1.py`
- Current prediction ledger exists at `research/four_model/outputs/omi_prediction_ledger_current.csv` with 164 rows but is RAW_ONLY_UNVALIDATED and lacks the required strict production provenance: prediction timestamp, data cutoff date, feature snapshot ID, source manifest hash, model code SHA and calibration ID.
- Current risk reconciliation run `46246443518` used the matching 164-fixture generation and exact Fixture-ID-set hash, but is `BLOCKED` because V1.6 current production certification is unavailable.
- Final Gate run `46246471503` recorded 90% audit/control completion, 164/164 exact identity, current-generation risk linkage verified, but `V1_6_PRODUCTION_CERTIFICATION_FALSE` and `RISK_COVERAGE_NOT_READY`. Workbook assembly, A:ET certification, formula-count preservation and PIT final certification were false/not verified.
- Do not substitute the raw/research ledger, old generation, adapter-only scripts or challenger outputs for V1.6 production evidence.

## A:ET serializer blocker

- The encrypted canonical payload exists and whole-workbook SHA verification passed in Export run `46251306556`.
- Earlier export run `46230941898` failed the current A:ET hash implementation: computed `9c9dcd79876be8a82c33f9864bd8c70462822016ca23774f731d27cef6139acf`, expected `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`.
- Current builder serializes cell coordinate, value, native data type, number format and comment text to compact JSON; this implementation is known not to reproduce the governed hash.
- Library Run 11 workbooks include an earlier candidate with zero A:ET type differences, but no original executable serializer or exact implementation for the current hash contract was recovered. That historical candidate does not certify today's contract.
- Do not guess or replace the serialization contract. Recover the original immutable-hash implementation / authoritative Run 11 source, then test the exact function against the encrypted canonical workbook and require the exact expected A:ET hash before permitting export.

## Three ChatGPT task schedules — verified enabled

All three tasks were disabled on inspection, then re-enabled and recalibrated. They are hourly, Africa/Johannesburg, spaced twenty minutes apart:

| Task | Role | Schedule |
|---|---|---|
| Oracle Master OMI Build (`6af78f88b3948191b916dcae39ecece8`) | Single writer; inspect active GitHub runs first; no provider/API calls or spending | :00 hourly |
| Oracle Signal Validation (`6af78e170c68819191bf8b0447a0c2c2`) | Read-only signal and evidence validation | :20 hourly |
| Master OMI Accuracy QA (`6af78e9239308191aa06377ee1d85837`) | Read-only accuracy/settlement QA | :40 hourly |

Initial re-anchored schedule on 2026-11-29: Build 17:00 SAST, Signal 17:20 SAST, Accuracy 17:40 SAST. Automations API recheck confirmed all three enabled and next-run times. Build was invoked inline in this conversation; that is not evidence of a completed automation cycle. Only Build may write; Signal and Accuracy remain observers.

## Daily report naming

The main-branch Excel exporter already labels a successfully certified workbook as `OMI Report DD Mon YYYY N#`, counting successful exports for the day in Africa/Johannesburg. No sequence is allocated until an export succeeds.

## Next controlled actions

1. On 2026-11-30, run the sequential coordinator with the locked dates above to refresh the source and all dependent intelligence in one generation. Do not start individual consumers out of order.
2. Verify source freshness (<=90 minutes), 50-league/row manifest parity, exact Fixture-ID parity, current Team State and FootyStats metric coverage, recent form, H2H, same-generation links and provider provenance.
3. Obtain the authoritative Oracle V1.6 production engine and a fresh strict-provenance current ledger from an authorised production source. If unavailable, remain fail-closed and request the precise approved source handoff; do not use the private repo or fabricate a replacement.
4. Recover the exact original A:ET serializer and prove the b790… hash against the canonical baseline.
5. Only after all gates pass, run Excel export and independent read-only QA. Assign the daily N# only on successful certification.
6. Update this checkpoint and the Memory Pack from new evidence. Do not declare 100% until independent final QA passes.

**Current release posture:** 90% audit/control completion; production and betting eligibility FALSE; no certified Master OMI workbook yet.


## User instruction reaffirmed — public repository only

Nolan has explicitly directed that all configuration and ongoing Project Oracle work stay in public repository `dtnzv5by8c-ship-it/oracle-validation-learning`. The private `dtnzv5by8c-ship-it/oracle-football-data` repository is exhausted and prohibited. Do not access, search, fetch, clone, read, write, dispatch or depend on it. All workflows, code, manifests, evidence, templates/payloads, checkpoints and reports must be managed in the public repository. If any required item is missing from valid public evidence, record the public-side dependency and fail closed; never route execution through the private repository.


## 2026-11-29 — Public final-gate export authorization fix

- PR #77 merged to public `main`: `e790713aa62bbdbaf88493eb654b6e28eaa9f025`.
- The sequential coordinator now requires the exact same-run final-gate artifact to explicitly grant `READY_FOR_EXPORT` for the requested OMI period, with no blockers, before dispatching Excel export.
- Pre-export audit can no longer claim 100% overall completion or production readiness. It remains capped at 90% until workbook assembly and independent final QA.
- PR-head public checks passed: `46273981443` (Snapshot Alignment) and `46273981411` (H2H Exact-ID).
- Full checkpoint: `docs/master_omi/checkpoints/2026-11-29-public-final-gate-export-control.md`.
- Remaining blockers are the missing public V1.6 production source/strict-provenance ledger and unrecovered original A:ET serializer. The existing current fixture generation is stale. No private repository use or provider/API call occurred.
