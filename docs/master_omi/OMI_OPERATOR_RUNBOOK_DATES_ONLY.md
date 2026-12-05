# Master OMI Operator Runbook — Dates Only

Status: ACTIVE
Repository: `dtnzv5by8c-ship-it/oracle-validation-learning`
Workflow: `Oracle Master OMI — One-Click Public Pipeline`

## Operator input

The operator enters only:
- `report_start_date` (YYYY-MM-DD, UTC)
- `report_end_date` (YYYY-MM-DD, UTC)

The reporting period must be inclusive, ordered, and no longer than 15 calendar dates.

No API request budget or snapshot-reuse checkbox is exposed to the operator.

## Automatic execution mode

The coordinator checks the requested period against the approved pinned generation.

- Exact approved period `OMI-2026-12-04_2026-12-16`: the coordinator verifies the reporting-period file and 50-league manifest, then dispatches only the exporter in pinned-snapshot requalification mode. The exporter independently verifies the nine pinned source Git blob hashes, the fixture ID set, pre-kickoff timestamps, 264-column contract, OMI REBUILD and immutable A:ET surface. No provider refresh is performed.
- Any other period: the coordinator performs the complete 50-league producer, reconciliation, FootyStats match intelligence, recent form, H2H, V1.6 integration, risk coverage, final gate, and named Excel export sequence.

For a fresh provider build, the coordinator supplies the existing hard ceiling of 500 FootyStats HTTP request attempts to the producer. The producer still counts every HTTP attempt, including retries, and fails closed when the ceiling is reached. The ceiling must not be silently raised to force a run through.

## Workbook rules

- The current fixture cohort is on `Market Intelligence CURRENT`.
- The 274-column current surface is composed of the 264-column canonical contract plus 10 append-only research fields.
- Columns A:ET (150 columns) remain immutable and are verified by direct cell-by-cell comparison.
- `OMI REBUILD` and `OMI REBUILD QA` are mandatory output layers.
- The current fixture set must match the requested date range and exact provider Fixture IDs. Do not present inherited historical tabs as current-window evidence.
- Explicit `UNAVAILABLE`, `NOT_GRADED`, or `BLOCKED` statuses must retain their reason. They are not to be replaced with fabricated values or silently treated as populated usable data.
- FootyStats empirical fields are evidence, not Oracle V1.6 calibrated probabilities.
- Oracle V1.6 production and betting certification remain separately governed. A green Excel export is not a production-certification statement.

## Release checks

A report is publishable only when:
1. The exact reporting period, 50-league scope, row count and fixture ID set reconcile.
2. Every current intelligence row maps to the exact fixture and team IDs.
3. All source cutoffs and retrieval timestamps are strictly pre-kickoff where the field requires it.
4. Current data and field-level coverage summaries are generated.
5. OMI REBUILD formulas and QA pass with explicit unavailable/exception accounting.
6. The canonical 264-column schema and immutable A:ET direct comparison pass.
7. The named Excel artifact is uploaded successfully.

## Run #7 incident correction

Run #7 failed because the operator supplied 183 attempts, which was insufficient to repeat the full provider build. The earlier 317 requests were from an existing completed generation, not a reusable remainder for a new full extraction. The interface is now dates-only; it chooses the approved same-period snapshot automatically and supplies the bounded 500-attempt ceiling for a fresh build.

Last implementation commits:
- `cedde7def6fb1aa019f930dd3d0ed697ef1a75f6` — dates-only coordinator and automatic pinned snapshot selection
- `e5f705edfca2130e4e608196e9ea09251f50b024` — budget-contract tests for the dates-only operator interface
- `7ba9154567867ef5f8e956bcdb5aa18cb407b9a1` — orchestration regression tests updated for the two execution branches


## Permanent current/historical and actuals rules (added 5 Dec 2026)

Every export from the current public main must include Data Currency & Coverage. It must compare exact distinct Fixture IDs for each worksheet with the current report cohort and expose row count, distinct IDs, current matches, overlap %, date range and permitted use. Historical support tabs must never be presented as if they are current-window fixtures. The original Market Intelligence tab remains canonical/historical; Market Intelligence CURRENT is the active report surface.

OMI REBUILD is a formula mirror of CURRENT keyed by exact Fixture ID. It does not fetch or repair missing upstream values. Always inspect OMI REBUILD QA usable coverage separately from row accounting.

Actual-result fields are post-match outputs:
- Before fixture completion: PENDING: FIXTURE_NOT_COMPLETED.
- After kickoff but without a verified final score: PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED.
- Only a fully verified final result with exact Fixture ID, date, league, home/away identity, provider kickoff and post-kickoff retrieval may populate actual results.
- Do not place 0–0 in actual columns as a missing-data placeholder. Do not feed actual scores back into pre-match features.

The permanent remediation register is docs/master_omi/P1_P2_P3_FIELD_REMEDIATION_REGISTER_2026-12-05.md. All new formula definitions, index scales, risk thresholds, source substitutions and research models require Nolan's explicit approval and must be separately versioned. Keep V1.6 and A:ET locked.

## User-approved methodology lock — 5 Dec 2026

All eight P1/P2/P3 decisions are recorded in docs/master_omi/P1_P2_P3_APPROVED_DECISIONS_2026-12-05.md. Apply only those decisions. Do not reopen the user's choices unless an implementation conflict is demonstrated.

- V1.6, AA:AC / AG:AJ and LTSS V1.1 are recovery-first; do not invent replacement formulas or engine logic.
- CP:CQ / CR:CU use the complete provider league-season team cohort, Last-5 PPG rankings, tie-break order Last-5 goal difference, GF/M, then numeric provider Team ID, and full-cohort Q1-Q4 tiers. CP is full-cohort mean Last-5 GF/M; CQ is roster teams with valid Last-5 samples.
- CZ uses common-cutoff two-year league-goal baselines and quartiles across distinct league-season values; LOW <= Q1, MEDIUM > Q1 through Q3, HIGH > Q3.
- FW:FX derives from exact provider Team-ID scorelines over the rolling two-year window; full source history and cutoff proof are required.
- GV:GX market-implied 1X2 is separate from FootyStats and Oracle probabilities; use inverse decimal odds normalised to remove overround and preserve source timestamp.
- Goal/xG forecasts stay research-only and derive from one joint scoreline matrix; OOS validation and an independent admission gate are required before any six-field values are released.
- Do not reset/overrun the previous 500-call FootyStats request ceiling; no private repository; no A:ET changes.

## Run 85 index and evidence-risk reporting rules — 5 Dec 2026

The current builder now restores AA:AC and AG:AJ from the recovered Run 85 Definitions sheet. The index methods, sample thresholds and six-check evidence-risk percentage are documented in docs/master_omi/P2_RUN85_INDEX_RISK_RECOVERY_2026-12-05.md. Indices are descriptive 0–100 values; evidence risk is a source-completeness classification, never an outcome probability.

Every export must include Evidence Risk QA with exact Fixture IDs, source IDs, sample N, denominator, cutoffs, retrieval times, H2H status and failed checks. Verify all 533 rows. The successful CI run validates code/tests, not the previously published workbook; a new N4 replacement artifact is still required.

## OMI REBUILD expected post-match pending rule — 5 Dec 2026

The OMI REBUILD QA must distinguish expected actual-results lifecycle states from genuine missing-provider retrievals.

- On the exact approved actual-result, actual-results-source and actuals/research-review headings, only the five exact lifecycle values documented in `scripts/master_omi_actuals.py::pending_actuals_fields` may be classified as `Expected Post-Match Pending`.
- Those values are accounted for, but do not count as usable pre-match coverage.
- The QA exposes their count separately in appended column M. QA columns A:L remain in their existing positions.
- Any other `PENDING` value remains `PENDING_RETRIEVAL` and blocks export. Any unexplained blank remains `INCOMPLETE` and blocks export.
- Verified actual scores are still admitted only after exact fixture identity and verified final-result provenance. Never use 0–0 placeholders or pass actual scores into pre-match inputs.

The fix and reason are documented in `docs/master_omi/checkpoints/2026-12-05-omi-rebuild-expected-post-match-pending-remediation.md`. Regression run [47553050342](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47553050342) passed all 11 CI stages; one workbook-dependent test was skipped because the generated workbook was not in the source checkout. A new pinned-snapshot Excel export and independent artifact QA are still required.
