# OMI 4–16 December 2026 — Run #7 incident and recovery record

Date recorded: 2026-12-05
Repository: `dtnzv5by8c-ship-it/oracle-validation-learning`
Reporting period: `OMI-2026-12-04_2026-12-16`

## Incident

- One-Click pipeline run: [47538932898](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47538932898)
- Failed producer run: [47538947681](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47538947681)
- The One-Click request-budget regex defect had already been corrected. Run #7 accepted the supplied input of 183 and passed the coordinator budget validation.
- The producer then made 183 FootyStats HTTP request attempts and failed closed at `183/183`. The last logged endpoint was `league-teams`; the producer had not completed the team snapshot extraction and had not reached the cross-season `league-matches` download.
- Because the producer build step failed, its persistence and artifact-upload steps were skipped. The repository's previously pinned current source files were not overwritten by this failed run.

## Budget accounting

The pinned 4–16 December source manifest records 317 requests used against a ceiling of 500. Run #7 then consumed the remaining 183 attempts supplied to its producer, giving an operational tally of 500/500. Do not dispatch another live provider build against this exhausted allowance or raise the ceiling simply to get past the failure.

## Existing pinned source generation

The exporter contains an explicit offline requalification path for this exact report period. All nine Git blob IDs required by `scripts/validate_master_omi_locked_snapshot.py` were rechecked against the current `main` branch and matched their pinned values:

- reporting-period configuration
- 50-league fixture spine and manifest
- current pre-match team state and manifest
- FootyStats market intelligence
- match-potential cache and manifest
- fixture actuals integrity file

The pinned validator requires the 533-row, 50-league, 39-season snapshot and verifies exact Fixture-ID parity, source provenance and strict pre-kickoff timestamps. Its reuse mode explicitly performs no provider refresh and does not claim live freshness.

## Permanent workflow correction

The One-Click coordinator now exposes a boolean `reuse_locked_snapshot` input.

- With this input enabled, it accepts only `OMI-2026-12-04_2026-12-16`, skips all provider, reconciliation and intermediate refresh workflows, and dispatches only `oracle-master-omi-excel.yml` with `reuse_locked_snapshot=true`.
- The standalone exporter then runs its hash-pinned snapshot qualification, mapping tests, workbook build, OMI REBUILD QA, and immutable A:ET checks before publishing an artifact.
- With the input disabled (default), the original fresh-provider pipeline remains in place and continues to require an explicit numeric request ceiling.

Changes:
- Coordinator snapshot mode: commit `1ec51811afc9ef4962ba508e472fa13b560488d3`
- Coordinator budget-regex correction: commit `27a29cc50abc438a57c408e36d6b194ceee87cf7`
- Regression tests for snapshot mode: commit `b32e98d8de926689eb1a41c3fdb13dbc423faa1a`

## Operator action

For this reporting period, run the One-Click workflow on `main` with:

- `report_start_date`: `2026-12-04`
- `report_end_date`: `2026-12-16`
- `reuse_locked_snapshot`: enabled
- `max_api_requests`: leave blank

This is a provider-free requalification and Excel export of the pinned historical pre-match snapshot. It is not a refreshed live cohort and does not, by itself, confer Oracle V1.6 production certification. A new live data generation requires a separately approved provider request budget and an optimized ingestion plan.
