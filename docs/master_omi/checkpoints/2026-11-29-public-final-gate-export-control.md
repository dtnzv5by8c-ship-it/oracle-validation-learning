# Public Master OMI Final-Gate Export Control — 2026-11-29

## Finding

The sequential public cohort coordinator treated a successful GitHub Actions conclusion from the final-gate audit as permission to launch Excel export. The final audit can complete successfully while its own release summary is still fail-closed. This caused avoidable exporter attempts against blocked cohorts and could misrepresent pre-export readiness as final completion.

## Root cause

- Coordinator: `.github/workflows/oracle-public-current-cohort-pipeline.yml` advanced to the exporter after `dispatch_and_wait()` returned a successful run.
- Final gate: `.github/workflows/oracle-public-final-gate-audit.yml` previously emitted `status=PASS`, `completion_percent=100` and `production_ready=true` when upstream source checks passed, even though workbook assembly, A:ET certification, formula-count preservation and final PIT certification were explicitly false/not yet performed.

## Permanent public-repository fix

PR #77:
https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/77

Merged to public `main`:
- Merge commit: `e790713aa62bbdbaf88493eb654b6e28eaa9f025`
- Coordinator file: `.github/workflows/oracle-public-current-cohort-pipeline.yml`
- Final audit file: `.github/workflows/oracle-public-final-gate-audit.yml`
- Regression tests: `tests/test_omi_pipeline_orchestration.py`

The coordinator now downloads and inspects the exact final-gate artifact from the same run. It launches Excel export only when all conditions hold:
- exact run artifact exists and is not expired;
- `status=READY_FOR_EXPORT`;
- `phase=PRE_EXPORT`;
- `pre_export_gate_pass=true`;
- `export_allowed=true`;
- `blockers=[]`;
- `report_period_id` equals the coordinator's explicit requested period.

The artifact download handler does not forward the GitHub token to the signed external artifact host.

The final-gate summary is now explicitly PRE_EXPORT. Overall completion remains capped at 90%; `production_ready=false` and `final_release_certified=false` until workbook assembly and independent final QA succeed. A pre-export audit can grant permission to attempt export but cannot certify the report.

## Validation

The final PR head passed both public GitHub checks:
- Oracle Locked Snapshot Alignment Tests: run `46273981443` — SUCCESS.
- H2H Exact-ID Join Tests: run `46273981411` — SUCCESS.

An earlier run failed only because the newly added test compared the helper function definition position instead of the runtime call ordering. The assertion was corrected and both suites passed on the updated PR head before merge.

No provider/API request was made. No private repository was accessed. Oracle V1.6, canonical workbook bytes, A:ET, the 264-column schema, provider data and model probabilities were not changed.

## Remaining release blockers — unchanged

1. The public V1.6 production engine scripts are absent:
   - `scripts/oracle_four_model_live_predict.py`
   - `scripts/oracle_all_markets_walk_forward_v1.py`
   - `scripts/oracle_btts_cohort_gate_v1.py`
2. The public current prediction ledger is RAW_ONLY_UNVALIDATED and lacks prediction timestamp, data cutoff, feature snapshot ID, source manifest hash, model code SHA and calibration ID. No research/challenger or raw ledger may be promoted.
3. The original executable A:ET serializer that reproduces locked hash `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564` remains unrecovered. Do not infer a substitute.
4. Last source generation (164 fixtures / 50 leagues) is stale under the 90-minute exporter freshness gate. The next refresh must use explicit dates `2026-11-27` to `2026-12-02` UTC, not a rolling seven-day window.

## Public-only rule

All continuing work must use public repository `dtnzv5by8c-ship-it/oracle-validation-learning`. The private `oracle-football-data` repository is exhausted and prohibited. If required production source or serializer material is missing from public evidence, report the precise public handoff required and remain fail-closed.

## Release posture

- Overall audit/control completion: 90% (not model accuracy).
- Master OMI workbook: not yet certified.
- Production/betting eligibility: FALSE.
- Next action: obtain the authorised V1.6 production source/strict-provenance ledger and original A:ET serializer source through a public-repository handoff; then refresh the user-locked fixture window and continue the sequenced public pipeline.
