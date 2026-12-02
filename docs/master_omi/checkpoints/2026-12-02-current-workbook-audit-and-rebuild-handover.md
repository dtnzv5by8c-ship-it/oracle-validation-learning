# Project Oracle — Current Master OMI Workbook Audit & Handover
**Checkpoint date:** 2 December 2026 (SAST)  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning` only  
**Repository branch:** `main`  
**Observed HEAD at audit start:** `1bfaf5dd265ca9e670932043491a6ce8d31efbf7`

## 1. User objective and decisions
Nolan requests a durable, repeatable rebuild of the Master OMI data pipeline, not another one-off spreadsheet patch. Each column must be reviewed against its row-1 Excel comment, mapped to an authoritative source field, refreshed for the correct fixture, validated, and then treated as complete. The outcome must be repeatable for every future user-dated fixture extraction.

Agreed architecture:
- The existing `Market Intelligence` sheet remains the locked historical/canonical reference and is not to be overwritten with a new fixture window.
- `Market Intelligence CURRENT` is the current reporting-period input surface and the source for the rebuild.
- A new `OMI REBUILD` sheet is to be created as a separate, editable formula/calculation layer. **It does not exist in the uploaded 2 Dec workbook yet.**
- Keep raw source evidence and provenance separate from formulas/calculated values. Add missingness/status audit detail rather than embedding long error messages in numeric columns.
- Oracle V1.6 production logic, thresholds, calibration, eligibility and release gates remain unchanged unless Nolan explicitly approves a versioned change.

## 2. Exact workbook inspected
Uploaded workbook:
`Oracle_Master_OMI_Report_02Dec2026_N2_6NewFields(1).xlsx`

SHA-256:
`adee39156b87ee92b5bc1cc4ccb89815cc68db112027ef508ec9537f9b2c1de7`

Relevant structure verified directly from the XLSX package:
| Sheet | Dimensions | Fixture rows | Columns | Header comments |
|---|---:|---:|---|---:|
| `Market Intelligence` | 755 x 264 | 754 | A:JD | 264 |
| `Market Intelligence CURRENT` | 562 x 268 | 561 | A:JH | 268 |
| `Market Data Coverage` | 39 x 6 | summary | A:F | n/a |

The first 264 headings in `Market Intelligence CURRENT` exactly match `Market Intelligence` A:JD. The CURRENT sheet appends four fields at JE:JH:
- JE — FootyStats BTTS Potential %
- JF — FootyStats Over 1.5 Potential %
- JG — FootyStats Over 2.5 Potential %
- JH — FootyStats Under 4.5 Potential %

There are 264 row-1 comments on the historical/canonical sheet and 268 on CURRENT. These comments are the primary semantic definitions for the column-by-column review. No `OMI REBUILD` sheet is present. **The workbook has zero Excel formula cells across all worksheets.**

The `Report Metadata` sheet establishes the current report period as `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 inclusive in UTC; 50 governed leagues; 561 target fixture rows; 39 league seasons with fixtures; 561 exact FootyStats identities; 1,122 verified Last-3 PPG side values; 561 strict pre-kickoff source fixtures; and zero actual-result rows/verified actual results.

Only `Market Intelligence CURRENT` and the refreshed `Market Data Coverage` sheet represent this report window. Other supporting tabs in the same file are inherited/historical snapshots and must not be treated as current-window evidence without matching generation, fixture IDs, source timestamps and manifests.

## 3. Verified current-generation data status
- Fixture IDs in CURRENT: 561 nonblank, 561 unique, zero duplicates.
- FootyStats Match Potential: each of JE:JH has 517 numeric values and 44 unavailable values.
- The 44 missing potential records are explicitly labelled by the builder as `PROVIDER_MATCH_NOT_VERIFIED_AS_UPCOMING_HOME_AWAY_FIXTURE`; do not estimate, zero-fill or substitute.
- Home score, away score, score difference and evidence coverage fields are populated on all 561 rows in the current sheet.
- Team-score status: 74 `CALCULATED_FULL_EVIDENCE`, 487 `CALCULATED_PARTIAL_EVIDENCE`.
- Current report metadata states that Oracle V1.6 has no admitted same-generation authoritative production prediction ledger/certificate. The report is **ANALYSIS ONLY**; production and betting certification are not claimed.
- `Actual Results` are not populated for the current cohort.

The current sheet’s TEAM_SCORE_AS_OF example in the first data row is `2026-12-02T06:24:29.535889+00:00`. Treat this as that row’s recorded as-of timestamp, not as proof that every provider field in the workbook was freshly retrieved at that exact time. Future output must record actual retrieval time and source-specific freshness per source.

## 4. Critical semantic conflict: TFSI vs LTSS
The historical `Market Intelligence` sheet uses the IT/IU/IV score positions with legacy LTSS comments describing a 50–150 league-relative scale. The current sheet uses the same positions for `TFSI_V1.0`, a 0–100 descriptive score. The CURRENT sheet’s copied comments still describe the old LTSS 50–150 interpretation.

These scales and methods must not be silently conflated. `docs/master_omi/TFSI_V1_METHOD.md` defines TFSI V1.0 as experimental, descriptive and not yet historically backtested. It does not alter Oracle V1.6.

Recommended safe treatment for the rebuild:
1. Preserve the historical Market Intelligence IT:IU and existing comments unchanged.
2. Do not map a 0–100 TFSI score into a field whose documented contract is LTSS 50–150.
3. Recover and verify the locked LTSS V1.1 calculation before populating the legacy LTSS fields in CURRENT; otherwise use standard `N/A` with a reason.
4. Keep TFSI as a separate, explicitly named research-only extension after the current append boundary, with version, 0–100 scale, evidence coverage, status and as-of fields. Update only the CURRENT extension comments to match TFSI semantics.
5. Do not use either experimental score in Oracle V1.6 production or betting eligibility.

## 5. FootyStats potential admission rule
The current repository implementation is in `scripts/master_omi_field_mapping.py`, function `footystats_match_potential_fields`. A potential may be admitted only when the exact Fixture ID, home team ID, away team ID, provider season ID, report-period ID, fixture kickoff and generation hashes match; source retrieval is strictly before kickoff; provider match status and home/away status pass the expected checks; source status/key are direct provider values; and the numeric value is between 0 and 100. Otherwise it remains unavailable with a reason. These are provider match-level potentials, **not Oracle probabilities**.

Relevant implementation files to audit column-by-column:
- `scripts/build_master_omi_current.py`
- `scripts/master_omi_field_mapping.py`
- `docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json`
- `docs/master_omi/WEEKLY_OMI_REPORTING_RUNBOOK.md`
- `docs/master_omi/TFSI_V1_METHOD.md`
- `MASTER_OMI_START_HERE.md`

## 6. Standard missing-value contract
Use a consistent visible value of `N/A` for unavailable data in formula-facing numeric columns, while preserving the reason in a separate status/missingness field. Do not confuse missingness with zero:
- valid numeric source value → native numeric Excel cell;
- real observed zero → numeric 0;
- unavailable / invalid / identity mismatch / insufficient sample → `N/A` plus explicit reason;
- still retrieving → `PENDING` plus status;
- Oracle output blocked by production certification → `N/A` plus `NOT_CERTIFIED` status;
- research-only value → keep the value, with version and `RESEARCH_ONLY` status.

No fuzzy matching, row-number joins, historical fallback, cross-league substitution, zero-fill, estimation or silent source substitution. All historical evidence must be completed and strictly pre-kickoff. Partial samples retain their real N and must not be labelled as complete Last-3/Last-5.

## 7. Required column-by-column operating method
For every column, maintain a register with:
1. sheet, exact column letter and exact heading;
2. full source comment/definition;
3. output data type, unit, format and permitted values;
4. authoritative upstream source (file/API/table), endpoint and exact source field/key;
5. exact join keys (Fixture ID, Home/Away Team ID, provider season/competition and report period as applicable);
6. retrieval/as-of timestamp and strict pre-kickoff rule;
7. sample-size and history-window rule;
8. missingness reason and visible standard value;
9. formula/derivation (if any), with version;
10. downstream dependencies;
11. field-level tests and coverage result;
12. status: NOT STARTED / MAPPED / BUILT / VALIDATED / RELEASED.

Build one field at a time. A field is not complete merely because it is nonblank or the workflow is green. It is complete only when source identity, chronology, type, sample, formula and row-level output are independently reconciled for the full current fixture set.

The initial build sequence is documented in `docs/master_omi/MI_COLUMN_REBUILD_PLAN_2026-12-02.md`.

## 8. Current live GitHub / output checkpoint
- Public-only repository boundary: `dtnzv5by8c-ship-it/oracle-validation-learning`.
- Private repo `dtnzv5by8c-ship-it/oracle-football-data` is prohibited for this work.
- Latest known successful Excel export: workflow run `46866149420`, artifact `15596955288`, artifact name `OMI Report 02 Dec 2026 N2`.
- Export run head at that checkpoint: `1bfaf5dd265ca9e670932043491a6ce8d31efbf7`.
- Downloaded workbook hash is recorded above.

Existing active automations (do not duplicate):
1. OMI Market Intelligence Column QA — `Automation_c7f6bb8beef88191a3b6fb2f7ad3efc4`, hourly at minute 40; read-only MI column/pull-through audit.
2. Oracle Signal Validation V2 — `Automation_a28a323f81f0819184d0c1facf5474c5`, hourly at minute 20; read-only signal/source/release-gate validation.
3. Oracle OMI Build V2 — `Automation_6aa2d1acda8c819189ebefc3238db39f`, hourly at minute 0; single-writer build/remediation lane.

## 9. Editing status and recovery
The supported spreadsheet editing service returned a broken-pipe/transport error when importing this uploaded workbook and even when creating a blank test workbook. No workbook modifications were saved during the attempted edits. The uploaded N2 workbook remains unchanged. Do not claim that `OMI REBUILD`, RAW, missingness or formula tabs have already been created.

Resume from the repository state, not from a fresh design. First recheck live main HEAD and this handover. Then audit the column builder and mappings against the uploaded workbook comments and build the data pipeline with the existing governed GitHub workflows. Preserve all current release gates.


## 2026-12-02 — permanent rebuild implementation checkpoint

The requested permanent rebuild has now been implemented in the public repository rather than remaining a design exercise.

### Implemented
- `scripts/build_omi_rebuild.py` creates `OMI REBUILD` and `OMI REBUILD QA` from `Market Intelligence CURRENT`.
- All current fields are rebound by exact Fixture ID.
- Every current source field receives a formula in OMI REBUILD.
- QA exposes populated, unavailable, blank and coverage status per field.
- Export workflow runs and certifies the rebuild before artifact publication.
- Workflow remains manual/coordinated-only; the rebuild is invoked inside the governed export sequence.

### Captured N2 validation
- 561 current fixture rows.
- 268 current Market Intelligence fields.
- 269 OMI REBUILD columns including the explicit Fixture ID key.
- 150,408 formula cells are expected from 561 x 268; the workflow computes this deterministically.
- Local captured workbook test: all 268 QA source fields returned READY; no blank source cells were hidden.

### Next release gate
The next successful public OMI export must prove the new sheets are materialised in the published workbook and pass the existing A:ET contract gate. Do not claim final release merely from code commit status.
