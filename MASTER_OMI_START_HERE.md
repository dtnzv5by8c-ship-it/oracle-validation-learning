# PROJECT ORACLE — MASTER OMI START HERE

**Purpose:** This is the first file to read whenever Project Oracle / Master OMI is resumed.


**Current operating checkpoint — 15 December 2026:** Live main verified at `b8d825dc70a0e5b6e9f2220c212730da40ebc98c`. Current report is `OMI-2026-12-11_2026-12-23`, 50 leagues, cohort NOT GENERATED; FootyStats only, no provider dispatch; shared rolling-hour controller absent/not certified; all three Oracle automations paused. N3 remains an immutable historical stale-source analysis-only review artifact. See handover Section 45 for the live code, workbook and automation audit. Do not act on old 4–16 December / 533-fixture / 500-cap / A:ET instructions below unless explicitly studying historical evidence.

## Current reporting window lock — 15 December 2026

- **Current report:** `OMI-2026-12-11_2026-12-23`, 11–23 December 2026 UTC inclusive.
- **Governed universe:** 50 leagues.
- **Provider:** FootyStats only; OpenFoot retired.
- **New fixture cohort:** NOT GENERATED. The previous 533 IDs belong to the historical 4–16 December cohort and must not be reused.
- **Provider dispatch:** BLOCKED until the shared race-safe rolling-hour ledger, atomic reservation controller and all-caller coverage are independently certified.
- **Request policy:** 1,500 hard cap / rolling 60 minutes; 1,350 operating target; 150 protected reserve. The former 500 cumulative cap is superseded.
- **Live config:** `config/master_omi_reporting_period.json`.
- **Detailed lock and next steps:** `docs/master_omi/checkpoints/2026-12-15-reporting-window-lock-2026-12-11-to-2026-12-23.md`.
- **Historical preservation:** 4–16 December config archived; offline historical validator pinned to archived config.

## Provider source lock — 15 December 2026

Read `docs/master_omi/FOOTYSTATS_ONLY_PROVIDER_LOCK_2026-12-15.md` before any fixture refresh. FootyStats is the sole approved provider. OpenFoot workflows have been retired; legacy scripts and reports are archival only and fail closed. Do not dispatch the FootyStats producer until the shared atomic 1,500-per-rolling-60-minute budget controller is independently certified.

## Live operating audit — 15 December 2026

**Latest verified public main:** `b8d825dc70a0e5b6e9f2220c212730da40ebc98c` (documentation checkpoint; recheck live HEAD before any future execution).

- **Report:** `OMI-2026-12-11_2026-12-23`, 11–23 December 2026 UTC inclusive, 50 governed leagues. The new cohort is **NOT GENERATED**. Do not reuse the historical 533-fixture 4–16 December cohort or the separate 565-row generation.
- **Provider:** FootyStats only. OpenFoot is retired. The shared budget manifest `config/footystats_shared_rolling_budget.json` is absent; provider dispatch remains blocked.
- **Budget:** 1,500 actual HTTP attempts maximum per rolling 60 minutes; 1,350 operating target; 150 protected reserve. The controller must account for every caller, page, retry, failure, timeout and concurrent request. A concurrency queue or per-run counter is not sufficient.
- **Coordinator defect:** `.github/workflows/oracle-public-current-cohort-pipeline.yml` still hardcodes `APPROVED_MAX_API_REQUESTS=500`. The existing request-budget test currently asserts that obsolete value. Neither must be treated as the active approved allowance.
- **Producer limitation:** `.github/workflows/oracle-50league-upcoming-mi-build.yml` excludes kickoffs at or before generation time. The exact report needs separate past-fixture actuals and future-fixture pre-match lanes. Never use post-kickoff retrieval as pre-match evidence.
- **Direct caller coverage:** the live code search identifies direct FootyStats calls in three scripts and seven workflows. All must route through one shared, tested client before the provider guard can be enabled.
- **Workbook QA:** in the four uploaded review workbooks, no worksheet is protected. In N1 and N3, all 533 `BK` H2H-N values are stored as text; the 6 December numeric-type-fixed copy stores these 533 values as native numbers. N3 has `Market Intelligence CURRENT` through KB and `OMI REBUILD` through KC with 153,504 formula cells. XML inspection found no cached formula-error cells, but did not recalculate the formulas.
- **Automation:** Builder, Signal and Artifact QA task prompts have been consolidated to the current scope and all three remain paused. Do not resume them until the upstream provider/date gates are certified.
- **User data request:** an offline completed-results export covering already-played fixtures in the 11–23 December period is useful if already available. Required identity/provenance: Fixture ID, ordered Home/Away Team IDs, league-season ID, kickoff UTC, final status, scores, source/export provenance and retrieval timestamp. It is actuals-only; it does not restore missing pre-kickoff snapshots.

The older dated checkpoints below are retained for audit history. Their old reporting-period, 500-cap, A:ET and automation-active instructions are historical and are superseded by this current operating audit and the current locked config.

## Historical continuation checkpoint — 11 December 2026

**Code/evidence baseline verified at 11 Dec 2026 16:56 UTC:** `515e435c06a5a3fb6e62a2876d72228501c5ea7c`. Subsequent commits in this checkpoint update documentation only; always recheck live main.




## Current verified status — 11 December 2026, 20:00 SAST
- Locked cohort: `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 UTC inclusive, 50 leagues, 533 exact target Fixture IDs.
- The 533-row current fixture snapshot is stale (generated 4 Dec 22:31 UTC; 60-minute freshness gate fails). Exact comparison against the old 565-row reconciliation confirms 533 shared IDs and 32 explicit old-generation-only IDs; see the living handover checkpoint for the full list.
- PR #84 and #85 remain draft/unmerged. #84's targeted window tests passed, but its broader H2H test is blocked by a missing pinned archive ingestion manifest. #85 has no confirmed green CI on its exact head and still depends on #84.
- Shared race-safe 1,500-attempt rolling-hour budget guard remains uncertified. Provider requests in the latest build run: zero. Do not dispatch provider refresh, one-click pipeline, final gate or Excel export.
- No fresh controlled XLSX has passed independent QA. Previous Library N3/N4/N5 files are older snapshots/review copies. V1.6 remains UNAVAILABLE/BLOCKED; analysis-only classification only.
- Three Project Oracle automations are enabled and active: Build :00 (single writer), Signal Validation :20 (read-only), Artifact QA :40 (read-only), Africa/Johannesburg.
- Latest append-only checkpoint: `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`, Section 21.

## Always-on continuation and current operator check

- Reusable prompt: `docs/master_omi/PROJECT_ORACLE_ALWAYS_ON_PROMPT.md`. Use at every new chat and manual continuation.
- Living handover: `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`. Update after each build run and material discovery.
- Safe secret check [completed successfully](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48836676716): both `FOOTYSTATS_API_KEY` and `MASTER_OMI_CANONICAL_PASSPHRASE` are PRESENT. Zero provider calls/quota used; values not printed.
- The Actions UI Run workflow dropdown was non-responsive. A restricted push-marker bypass is now available at `.github/ORACLE_SAFE_SECRET_CHECK_TRIGGER`; no further user action is required for secret presence.
- Priority delivery remains a fresh analysis-only OMI workbook with updated Market Intelligence CURRENT once current-source, identity, budget and workbook QA gates pass. Do not dispatch provider refreshes before the shared budget guard is certified.

## Canonical Master OMI

- Canonical workbook foundation: `Oracle_Master_OMI_Report_FINAL_14Nov2026_FOOTYSTATS_APPENDED_ET_FIXED.xlsx`
- Foundation SHA-256: `84f557fdc297169a47a66458ba6ea9421ae94d003f71e7b55ccc96fbcd1761f1`
- Description-complete template: `Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_15Nov2026.xlsx`
- Description-complete template SHA-256: `781bfba120751e1a5995f762729639e1cc3b7317c4e44aa42dc5c77eae152c19`
- GitHub template path: `docs/master_omi/templates/Oracle_Master_OMI_Report_FINAL_14Nov2026_FOOTYSTATS_APPENDED_ET_FIXED.xlsx`

## Non-negotiable workbook contract — current rule

1. Preserve the canonical workbook structure, existing values, formulas, headings, types, formatting, metadata and column order.
2. Measure each candidate worksheet's actual last populated column independently. Protect that worksheet through its own measured extent; do not assume one universal A:ET, A:JD or other boundary.
3. Append new intelligence only after the relevant worksheet's protected existing extent. Never insert, delete, rename or reorder existing columns.
4. Keep Fixture IDs, Team IDs and league-season IDs as text. Store numeric measures and numeric model outputs as native numeric cells, not numeric-looking text.
5. Require source provenance, source/retrieval timestamps and strict pre-kickoff cutoffs for all pre-match fields. Actual results must remain in the actuals lane.
6. Preserve unavailable values with explicit status/reason; do not fabricate or zero-fill.
7. Do not alter Oracle V1.6 logic, probabilities, thresholds, calibration or eligibility without separate approval.
8. Every non-empty Market Intelligence heading must retain its documented description/comment.
9. The uploaded N3 workbook is a historical interim review artifact, not the source template for the new reporting period.

## What to read next

- `docs/master_omi/ORACLE_MEMORY_PACK.md`
- `docs/master_omi/MASTER_OMI_TEMPLATE_LOCK_2026-11-15.md`
- `docs/master_omi/MASTER_OMI_TEMPLATE_CHECKPOINT.json`
- `docs/master_omi/WORKFLOW_RUNBOOK.md`

## Recovery rule

If anything conflicts with memory from a conversation, use the GitHub checkpoint and canonical workbook as the source of truth, then verify the workbook structure before making changes.

## Current binary alignment

The GitHub template file was uploaded by Nolan on 2026-11-15, but that uploaded binary is an older 150-column version. The corrected 239-column, description-complete template is stored in Nolan's Library and must replace the GitHub binary once. After that one replacement, daily manual workbook uploads should not be required for the normal workflow.


## Latest checkpoint — 2026-12-02

Before continuing current-period column repairs, read:
- `docs/master_omi/checkpoints/2026-12-02-current-workbook-audit-and-rebuild-handover.md`
- `docs/master_omi/MI_COLUMN_REBUILD_PLAN_2026-12-02.md`
- `docs/master_omi/ORACLE_MEMORY_PACK.md`

The 2 Dec N2 input has a locked historical `Market Intelligence` sheet (754 fixture rows x 264 columns) and a current `Market Intelligence CURRENT` sheet (561 fixture rows x 268 columns). Its first 264 headings match the historical contract; JE:JH contain four FootyStats match-potential fields. `OMI REBUILD` and `OMI REBUILD QA` are now implemented as a separate formula-driven mirror and field coverage view; they do not themselves acquire or repair missing values in CURRENT. Use `docs/master_omi/MI_COLUMN_REBUILD_EXECUTION_PROTOCOL_2026-12-02.md` for the source-field rebuild sequence. The TFSI_V1.0 0–100 versus legacy LTSS 50–150 semantic conflict remains unresolved and must not be conflated. Production/betting certification remains separate from an analysis-only export.


## Latest column-rebuild remediation — 2 December 2026

Before any continuation, review:
- `docs/master_omi/MI_COLUMN_REBUILD_EXECUTION_PROTOCOL_2026-12-02.md`
- `docs/master_omi/MI_COLUMN_REBUILD_REGISTER_2026-12-02.md`
- `docs/master_omi/ORACLE_MEMORY_PACK.md`

Field-level provider mapping now separately validates each FootyStats metric's DIRECT_PROVIDER status, source key, exact team ID, provider value bounds, actual retrieval UTC and query max-time cutoff. Both timestamps must be strictly before kickoff, but retrieval may precede the max-time cutoff. The prior opposite-order requirement was a defect. The current source audit had 561 fixture rows and found 561/561 admissible values for the supplied team-season percentage, goal and xG fields; league position was 540/561 valid with zero sentinel rejection; home/away Team O1.5 was genuinely absent in the current provider response. Empirical goal summaries are descriptive, not prediction probabilities. Team-season xG is research-only. See the register for each field's status and reason.

The latest source code, test and workflow changes are saved, but they are not yet verified in a newly exported workbook. Do not claim full workbook completion until the controlled current-HEAD export and independent artifact QA pass, including zero unexplained blanks, zero pending retrievals, accurate usable coverage, current OMI REBUILD pull-through, exact heading order and protected A:ET comparison.


## Latest checkpoint — 2026-12-04: additional calculations and backtest handover
Before continuing the additional calculation and report integration work, read:
- `docs/master_omi/checkpoints/2026-12-04-additional-calculations-and-backtest-handover.md`
- `docs/master_omi/RESEARCH_FORECAST_EXTENSION_V1.md`
- `docs/master_omi/MI_COLUMN_REBUILD_EXECUTION_PROTOCOL_2026-12-02.md`
- `docs/master_omi/MI_COLUMN_REBUILD_REGISTER_2026-12-02.md`

This checkpoint explicitly preserves Last-3 PPG, TFSI V1.0 on a separate worksheet, the separate LTSS V1.1 50–150 contract, all six JI:JN research forecast fields, historical backtesting requirements, current research-run status, and the 4–16 December 50-league release blockers. Do not claim workbook completion or research promotion until the stated gates pass.


## Latest continuation — 2026-12-04 (274-column CURRENT + research/backtest gate)

Read this checkpoint before continuing:
- `docs/master_omi/checkpoints/2026-12-04-additional-calculations-and-backtest-handover.md`

Current schema:
- Canonical Market Intelligence remains 264 columns; protected A:ET remains unchanged.
- Market Intelligence CURRENT is now designed for 274 columns: original 264, JE:JH four FootyStats match potentials, and JI:JN six scoreline-derived research forecast fields.
- JI:JN require a research-admitted, same-generation sidecar with approved result-source trust, exact fixture/team/season/kickoff identity, strict pre-kickoff chronology and a valid normalized joint scoreline probability matrix. Until then all six fields are explicit UNAVAILABLE, never guessed or populated from V1.6.
- The builder creates separate TFSI Research, Research Forecast QA and Backtest Evidence tabs. TFSI is a 0–100 descriptive research score; legacy LTSS remains 50–150 and blocked until its exact implementation/calibration can be verified.
- The current 4–16 Dec cohort snapshot is stale (90-minute freshness gate failed); do not export until an authorized fresh generation is available.
- Provider reconciliation is 565/565 exact with 0 unmatched; 64 is aggregate excess provider response rows beyond 565 unique provider IDs. Raw duplicate row IDs were not retained, so do not fabricate individual duplicate identities.
- Current six-field historical evidence spans 30 league codes, not the governed 50-league current universe.

## Latest TFSI historical backtest — 4 Dec 2026

The dedicated TFSI V1.0 chronological backtest has completed successfully:
- Workflow: [47424527490](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424527490)
- Artifact: [TFSI V1.0 Chronological Historical Backtest](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424527490/artifacts/15890003831)
- Historical archive: 11,128 unique matches, 30 league codes, 21 Mar 2025–20 Sep 2026.
- Untouched holdout: 2,854 fixtures; both-team TFSI numeric coverage 2,531/2,854 (88.68%); 1,857 decisive fixtures evaluated (draws excluded from directional metric).
- TFSI directional accuracy 60.90% versus Last-5 PPG baseline 58.54%; paired lift +2.37 pp, bootstrap 95% CI +0.86 to +3.82 pp, exact McNemar p=0.00228.
- Directional score is not a calibrated 1X2 probability and does not predict draws. TFSI remains BACKTESTED_RESEARCH_ONLY, not production and not betting eligible.
- Per-league scorecards (23 leagues with at least 30 holdout fixtures) and eight strength-difference bands are stored in reports/master_omi/research_backtest_snapshot.json and rendered by the TFSI League Backtest and TFSI Strength Bands report tabs.
- Historical team reconstruction uses unique immutable match IDs and normalized same-league team labels; the historical archive does not retain provider Team ID lineage. Keep this caveat visible.
- The current 50-league fixture generation remains stale and blocked by the 90-minute freshness rule. No current Master OMI export is yet certified.
- Full continuation record: docs/master_omi/checkpoints/2026-12-04-additional-calculations-and-backtest-handover.md, Section 9.

## Latest refresh control update — 4 December 2026 late

This block supersedes earlier stale-source timing and pre-backtest status notes above.

- Locked cohort: `OMI-2026-12-04_2026-12-16`, exact UTC inclusive, 50-league governed universe.
- Current main fixture manifest is 565 rows / 565 unique provider Fixture IDs, generated `2026-12-03T15:59:44.722528Z). At `2026-12-04T21:27:00Z`, age was 29.45 hours and 32 fixture kickoffs had passed. 39 league/season IDs currently appear with fixtures; this does not change the configured 50-league universe.
- The current watchdog freshness ceiling is **60 minutes** (not 90). Do not build/export from the stale spine.
- The manual FootyStats refresh workflow now requires a numeric `max_api_requests` input, integer 1–5000, with no default. It increments before every HTTP request attempt, counts all retries, fails closed at the ceiling, and persists request usage and ceiling in the refreshed manifest. Contract test: `tests/test_footystats_request_budget_contract.py`, run before provider access; [Run 47429416991 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47429416991), tested at main commit `2aac036db30e905a920f48da488e02cf1fd139fb`.
- A plentiful credit balance is not itself a numerical run budget. No paid API refresh has been dispatched. The next operator dispatch must use exact dates `2026-12-04` to `2026-12-16` and an approved numeric request ceiling.
- After refresh, run the current 274-column builder and full artifact QA: exact 565-or-new-count Fixture-ID parity, 50-league manifest identity, hashes, Team State and FootyStats provenance, pre-kickoff cutoffs, formulas/REBUILD QA, research tabs and direct A:ET immutability comparison. Only then release.
- TFSI V1.0 historical backtest is complete, but research-only across 30 historical league codes. It does not create calibrated 1X2 probabilities or predict draws. JI:JN numeric forecasts remain blocked pending independently approved result-source trust and same-generation scoreline sidecar; LTSS remains unavailable pending exact legacy method recovery.



### Operator approval — FootyStats refresh request ceiling confirmed
- User explicitly approved a maximum of **500 total HTTP request attempts** for the exact `OMI-2026-12-04_2026-12-16` refresh. Retries count toward the same 500 ceiling. If reached, the workflow must stop before the next request; do not auto-increase the ceiling.
- This approval supersedes the earlier outstanding numeric-cap question. A larger cap requires a new explicit user approval.
- The GitHub Actions integration available in this session exposes repository/file and run-inspection actions but no workflow-dispatch action. Therefore the manual workflow cannot be launched from this session; it must be started in GitHub Actions UI with `report_start_date=2026-12-04`, `report_end_date=2026-12-16`, and `max_api_requests=500`. This is an execution-interface limitation, not a request for further authorization.


## Certified Master OMI release — 5 December 2026

This is the latest controlling status and supersedes all earlier stale-source and pending-export notes in this file.

- **Final report:** [OMI Report 05 Dec 2026 N1](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47442952664/artifacts/15897957903)
- **Final export:** [Run 47442952664 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47442952664)
- **Period:** 4–16 December 2026 UTC inclusive; locked ID `OMI-2026-12-04_2026-12-16`.
- **Universe:** 50 governed leagues; 533 unique fixtures; 39 league-season IDs.
- **FootyStats use:** 317/500 approved HTTP attempts; 183 remaining. Workbook export and the offline evidence rebuild used no further API calls.
- **Workbook:** Market Intelligence CURRENT = 533 rows x 274 columns A:JN; OMI REBUILD = 533 rows x 275 columns, 146,042 formulas; 38 worksheets in final workbook.
- **QA:** all workflow stages passed, including REBUILD QA/pull-through, current workbook structure, exact Fixture-ID parity and direct canonical A:ET comparison. A:ET is unchanged.
- **Classification:** ANALYSIS ONLY. The current V1.6 prediction ledger has only 164 rows versus 533 fixtures and fails exact cohort parity; no production prediction/betting release is certified.
- **Open data limitations:** JE:JH match potentials are explicitly unavailable because exact-generation enrichment identity is not verified; JI:JN research forecasts are explicitly unavailable because the approved same-generation scoreline sidecar is absent. Do not fill these from stale runs or guessed values. Existing supporting legacy tabs remain historical snapshots unless their current-cohort lineage is separately certified.

Permanent detailed record, hashes, validation counts, data limitations and corrective code changes: `docs/master_omi/ORACLE_MEMORY_PACK.md` under “Master OMI completion checkpoint — 5 December 2026”.

Public repo boundary remains `dtnzv5by8c-ship-it/oracle-validation-learning` only. Keep the 264-column canonical sheet and A:ET immutable; preserve append-only JE:JN; do not change Oracle V1.6 production logic.


### Post-release status — freshness qualification (5 December 2026)
The final artifact above passed the export and integrity gates, but it is an **as-of snapshot**, not a live-fresh workbook. The 60-minute watchdog later flagged the 533-row source stale (6,613.9 seconds old at 02:21 SAST) with one past kickoff and requested an explicit refresh; no API request was made. The remaining 183/500 attempts are insufficient to assume a complete 533-fixture re-pull. Do not dispatch a second 500-attempt run without renewed budget approval.

Other independent monitor caveats: Run 47463249556 returned 50 DATA_GATED / 0 live-window fixtures; duplicate reconciliation Run 47477948685 is blocked by the old 565-vs-533 input mismatch; schedule diagnostic Run 47478921225 has 0 timestamp-bearing rows, so does not certify schedule timestamps. V1.6 remains analysis-only due missing public production engine/current exact-cohort ledger.

See the detailed “Post-release freshness and scheduled-monitoring note — 5 December 2026” in `docs/master_omi/ORACLE_MEMORY_PACK.md`.


## Latest section review — JE:JN remediation (5 December 2026)

The 5 December workbook review found missing values on `Market Intelligence CURRENT`, JE:JN. Read the latest remediation section in `docs/master_omi/ORACLE_MEMORY_PACK.md` before changing these columns.

- JE:JH: permanent exact-Fixture-ID, per-fixture FootyStats cache revalidation has been committed. Source audit recovered 487 rows with all four direct pre-kickoff values; 45 request failures and one changed-kickoff row remain blocked.
- Automated regression: [Run 47517310529 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47517310529). Includes 9 mapping tests, 7 persistent-cache tests, compile and cache provenance checks. [Snapshot alignment Run 47517305240 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47517305240); [research contract Run 47517305221 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47517305221).
- JI:JN: remain unavailable until independent research source-trust approval and a current-cohort forecast sidecar are delivered. Do not fill from unrelated historical research.
- No provider requests were made during this remediation. Preserve the existing 500-attempt approval and 183 remaining count; do not reset or exceed the ceiling.
- The released 5 December workbook has not been rebuilt with this correction and remains stale under the 60-minute watchdog. Do not represent it as the repaired live workbook.
- Next: fresh, budget-compliant source run; rebuild CURRENT from the persistent cache; check JE:JH row/field coverage, OMI REBUILD pull-through, A:ET immutability, workbook QA and freshness before issuing a replacement artifact.

Standing instruction: continue the report audit section by section. Each defect must be corrected upstream and downstream, regression-tested, recorded here and in the Memory Pack. Avoid spreadsheet-only patches.


## Latest OMI REBUILD QA correction — 5 December 2026

Before the next export after failed runs 47552492156 / 47552509949, read:
- `docs/master_omi/checkpoints/2026-12-05-omi-rebuild-expected-post-match-pending-remediation.md`
- `docs/master_omi/OMI_OPERATOR_RUNBOOK_DATES_ONLY.md` — OMI REBUILD expected post-match pending rule
- Latest corresponding section in `docs/master_omi/ORACLE_MEMORY_PACK.md`

Root cause was semantic conflation: expected post-match actual-result lifecycle values were being classified as provider retrieval debt. Public main now has a narrow allow-list for the approved actuals headings and exact lifecycle states; these are tracked in separate OMI REBUILD QA column M, not counted as usable coverage. Generic/unknown `PENDING` and unexplained blanks still block export. Regression CI [47553050342](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47553050342) passed all 11 stages, with one workbook-dependent skip. The next exact-period dates-only One-Click run must materialise and independently verify the new workbook; no provider refresh is needed or authorised for this pinned-snapshot route. Do not claim workbook certification until the new artifact is inspected.


## Current status — 11 December 2026 18:56 SAST

- Locked target remains `OMI-2026-12-04_2026-12-16`, 4–16 December UTC, 50 leagues, original 533 exact provider Fixture IDs.
- The 533-row fixture manifest was generated 4 December and is approximately 162h 25m old; freshness gate is 60 minutes. No current analysis-only XLSX has passed independent QA.
- 565-row reconciliation remains blocked (32 out-of-scope IDs); the live 50-league validator still hard-codes November dates and is not December evidence.
- Shared atomic rolling-hour FootyStats ledger is absent; all provider calls remain OFF. Do not dispatch provider or export workflows.
- Verified code/evidence baseline before this checkpoint's documentation-only commits: `515e435c06a5a3fb6e62a2876d72228501c5ea7c`. Latest actual decisions: duplicate reconciliation BLOCKED; V1.6 readiness BLOCKED. V1.6 recovery remains separate from the priority analysis-only report.
- Latest handover: `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`. Read it after the always-on prompt for the full current blockers, PR/run state, source gaps and next action.
- User action: run only the safe secret-presence check on main, select main, tick `confirm_safe_check`, and run. It makes zero provider calls and reports PRESENT/MISSING only.


## Current continuation checkpoint — 11 December 2026

- Safe diagnostic is complete: [Run 48836676716](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48836676716) confirms both FOOTYSTATS_API_KEY and MASTER_OMI_CANONICAL_PASSPHRASE are PRESENT; zero provider calls and zero quota used.
- 50-League validator date defect is under controlled review: [PR #84](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/84) fixes the validator to load the locked report-period config and fail closed on mismatched inputs; [PR #85](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/85) wires manual inputs and scheduled config checkout, with regression tests before OpenFoot requests. Merge #84 first, then #85, only after CI checks pass.
- Six date-window behavior scenarios were exercised locally; the committed regression test suite still requires GitHub CI confirmation.
- No provider refresh, FootyStats request, one-click OMI pipeline, final gate or Excel export was dispatched. Do not manually dispatch these while the shared atomic rolling-hour budget ledger is absent.
- Remaining release blockers are unchanged: stale 533-fixture generation; 533-vs-565 reconciliation mismatch; shared atomic 1,500-per-rolling-hour FootyStats ledger and full-run reservation; seven missing derivation files/two full season archives; canonical workbook hash discrepancy; and absence of a fresh, independently QA-passed analysis-only XLSX.
- Current repair sequence and evidence are recorded in docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md, Section 17. Public repository only: dtnzv5by8c-ship-it/oracle-validation-learning.

## Current verified continuation — 11 December 2026, 19:49 SAST

- Secret-presence diagnostic [Run 48836676716 — PASS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48836676716): FOOTYSTATS_API_KEY and MASTER_OMI_CANONICAL_PASSPHRASE both PRESENT; zero provider calls/quota.
- Canonical V2.1.2 encrypted workbook [Run 48840255313 — PASS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48840255313): decrypted SHA-256 equals 9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e, ZIP integrity passed, plaintext not published. The 84f557 foundation and 781bf description-complete template hashes were separately verified from Library; they are different workbook versions.
- 50-league date-window correction is in draft PRs #84 and #85. PR #84 adds locked-config date resolution, fail-closed mismatch checks, six regression tests and an offline CI workflow; PR #85 wires manual inputs and scheduled main-config checkout. Merge #84 to the research base first, then #85 to main, after CI validation.
- All three Oracle schedules are now active and rechecked: Build V3 hourly :00, Signal Validation V3 :20, Artifact QA V3 :40 SAST. Build and QA were re-enabled after being found paused; no new scheduled run has completed as of this checkpoint.
- Do not dispatch any FootyStats/API producer, one-click pipeline, final gate, resume-export or Excel export. Shared atomic 1,500-per-rolling-hour budget ledger/full-run reservation remains absent; 533-fixture snapshot remains stale; 533-vs-565 reconciliation remains blocked; seven derivation inputs and full seasons 16708/17326 remain absent; no fresh controlled XLSX has passed independent QA.
- Latest detailed evidence and exact next actions: docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md Sections 17–20. Public repository only: dtnzv5by8c-ship-it/oracle-validation-learning.

## Three-lane hourly automation — 11 December 2026

- All three tasks enabled, verified in Africa/Johannesburg timezone: build :00, read-only signal validation :20, read-only artifact QA :40, each hourly.
- Next scheduled executions at verification: 20:00, 20:20 and 20:40 SAST.
- Build is the sole writer; validator and workbook QA are independent read-only lanes.
- Provider jobs, API calls, one-click pipeline and Excel export remain blocked until the real shared 1,500/60-minute atomic ledger and full-run reservation pass. The three schedules do not bypass this safety gate.
- Details and task IDs: docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md, Section 18.


## Latest handover pointer — 11 December 2026, 20:01 SAST
- Latest checkpoint: Section 22 of `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`.
- Auxiliary workflow-window CI correction passed Run 48842796717, but it is not PR #85 CI. PR #84 remains blocked by its H2H archive-manifest failure; PR #85 remains dependent and unverified.
- All source, budget, workbook and V1.6 blockers from Section 21 remain unchanged.

## Current continuation checkpoint — 11 December 2026, 20:07 SAST

- **50-league date validator corrected and merged:** PR #87 merged into research as `b24bd2e960f5dd108acbf45749b86f8be2ba3510`; six offline tests passed in Run 48842289123. PR #90 merged to main as `41e8a380e5ff77606fa4ed6082bf97bd0393e77e`; five workflow-window tests passed in Run 48843276744. The previous hard-coded November date window is removed. A real post-merge December source-validator run is still needed before treating source validation as evidence.
- **FootyStats serialization PR #91** is draft and its 20 offline queue/orchestration tests passed in Run 48843738593. This is only a single provider concurrency queue; it does not implement the actual shared rolling-hour ledger or atomic reservations. Keep all provider workflows OFF.
- Superseded PRs #84/#85/#88 and old queue PRs #86/#89 are closed. Current queue PR: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/91.
- Build automation ran at 20:00 SAST, but the live task registry subsequently showed it paused. Signal Validation :20 and Artifact QA :40 remain enabled. Re-enable Build V3 and check actual subsequent run state before claiming all three active.
- Current OMI release remains BLOCKED: 533-row source is stale; separate 565-row reconciliation includes 32 old-only IDs; shared atomic 1,500/1,350/150 ledger and full 500 request reservation absent; seven source files and full seasons 16708/17326 absent; no fresh controlled XLSX or independent release QA; authentic V1.6 evidence still unavailable.
- No user-side workflow dispatch is required. Do not launch provider, one-click, final-gate or Excel export workflows until all gates pass. Full current checkpoint: Section 23 of `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`.

## Current continuation checkpoint — 11 December 2026, 20:12 SAST

- PR #92 merged the non-cancelling provider queue into main as `4a637f873a63cb456d95de4c2c6eb0b4f8bd5903`; Run 48844615743 passed 20 offline tests. All nine direct FootyStats workflows retain the disabled guard. This is serialization only, not the shared rolling-hour ledger or atomic reservation.
- Independent Signal Validation V3 found the current MI CSV is 533/533 exact Fixture-ID parity with the locked spine (sorted-set SHA `a135d8301e52feec2747090f259f79a867915ecf2f768e7b78fcd64a338f4a3b`). The old 565-row reconciliation is a separate legacy source with 32 old-only IDs; do not conflate it with current MI membership.
- The MI/spine snapshot is still from 4 December and approximately 162.78 hours old at the independent audit, failing the 60-minute freshness gate. The audit found 276 past kickoffs, all 533 last-5 records pre-kickoff, and H2H verified for 417 with 116 explicitly unavailable. This does not certify current freshness or result lifecycle.
- All three scheduled tasks currently show enabled after Build V3 was re-enabled following its 20:00 SAST run. Next Build is 21:00 SAST; Signal/QA are :20/:40.
- Still blocked: real shared 1,500/1,350/150 rolling-hour ledger and full 500-attempt reservation; fresh exact-cohort generation; lifecycle requalification; seven derivation files and full seasons 16708/17326; new controlled XLSX plus independent QA and direct A:ET comparison; authentic V1.6 production evidence.
- No user workflow dispatch required. Keep provider, one-click, final gate and Excel export off until all gates pass. Latest full evidence: Section 24 of `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`.


## Latest single-writer checkpoint — 11 December 2026, 21:02 SAST

Read Section 25 of docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md before continuing. Live main baseline at inspection: 292baa097f998550226bab1738346f16b2622616; checkpoint documentation commit: 924512bf88b0d6b76eaba6329d66e8197e7a9c07. Locked period remains OMI-2026-12-04_2026-12-16 (4–16 Dec UTC, 50 leagues, 533 exact IDs). Manifest generated 4 Dec 22:31:22 UTC is approximately 164.52 hours old and fails the 60-minute freshness gate. Exact MI/spine membership was previously verified 533/533; separate legacy 565-row set still has 32 explicit old-only IDs. PR #87, #90 and #92 are merged with their stated offline CI passes; open drafts #81 and #83 remain non-release work. Shared rolling-hour quota ledger and atomic 500-attempt reservation are still NOT IMPLEMENTED / NOT CERTIFIED; provider requests this cycle: zero. Seven exact League Form / Team O1.5 files and complete seasons 16708/17326 were not recovered in authorised Library search. No new controlled XLSX passed independent QA; V1.6 remains UNAVAILABLE/BLOCKED. Build and Signal Validation tasks are active; Artifact QA V3 was re-enabled and confirmed active for its read-only :40 lane. No user action or provider dispatch is required. A:ET and Oracle V1.6 remain untouched.


## Latest live continuation — 11 December 2026, 23:21 SAST

Read Section 26 of `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md` before continuing. The live main HEAD at this audit was `b155f18143d6a9745c118c7fc4ae64f425e5ba14`. The locked report remains OMI-2026-12-04_2026-12-16 (4–16 Dec UTC, 50 leagues, 533 exact fixture IDs). Fixture spine and current MI CSV were independently re-fetched: 533/533 exact ID parity and zero kickoff/team-ID/season/league mismatches, but the manifest generated 4 Dec is approximately 166.8 hours old against the 60-minute SLA; watchdog Run 48870080996 returned EXPLICIT_REFRESH_REQUIRED and 294 past kickoffs. PR #87, #90, #92 are merged with six/five/twenty offline tests passed; a live December refresh is not proven. Shared atomic 1,500/1,350/150 budget ledger and full run reservation remain uncertified; keep provider calls off. The seven required historical source files and complete season archives 16708/17326 were not found. No new controlled XLSX exists; latest is 6 Dec N1 (Run 47617088257 / artifact 15974150965), so independent workbook QA remains RELEASE_QA_BLOCKED. V1.6 remains unavailable; release can only be analysis-only when all non-V1.6 gates pass. All three schedules are registry-active; Build and QA latest run records still carry failed labels without a surfaced exception, while Signal latest audit completed. See handover Section 26 for evidence and ranked actions.

## API allowance clarification — 11 December 2026, 23:27 SAST

The locked 4–16 Dec manifest records 317 of the previously approved 500 cumulative period attempts used; only 183 remain. This is separate from the 1,500-attempt rolling-hour limit. Never reset to a fresh 500. A 183-attempt refresh may be insufficient and must stop before the first provider request if it cannot complete within that amount. An increase requires Nolan's explicit aggregate approval. The shared controller must enforce both period allowance and rolling-hour limits. See handover Section 27.


## Latest continuation checkpoint — 11 December 2026, 23:55 SAST
- Live `main` HEAD at the checkpoint: `baf65e01fa858864ffbbb9cd939e5640993e66b2`.
- Locked target remains `OMI-2026-12-04_2026-12-16`, 4–16 Dec UTC inclusive, 50 leagues, 533 exact Fixture IDs.
- Current manifest remains stale (generated 4 Dec 22:31:22 UTC; 317/500 cumulative attempts used, at most 183 remaining). Watchdog Run 48870080996 made the actual decision `EXPLICIT_REFRESH_REQUIRED`; provider calls remain zero.
- No fresh controlled XLSX exists; independent QA remains `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED`. V1.6 remains unavailable/blocked.
- Re-enabled the intended independent read-only Artifact QA V3 :40 schedule after live registry inspection found it paused. See Section 28 of the living handover for full hashes, PR/run states, safety controls and next action.


## Latest live checkpoint — 12 December 2026, 05:47 SAST

Read Section 29 of `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`. Locked target remains OMI-2026-12-04_2026-12-16 (4–16 Dec UTC, 50 leagues, 533 exact IDs). Manifest generated 4 Dec 22:31:22 UTC is approximately 173h 16m old against a 60-minute SLA; 317/500 cumulative provider attempts have been used, leaving at most 183. Latest Signal audit at 05:15 SAST completed and confirms no fresh source generation or controlled XLSX. Latest QA at 00:41 SAST returned NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED; 6 Dec N1 remains the latest export. At 05:47 SAST, Build and QA schedules were paused and Signal was active; all three were re-enabled and registry-verified active with :00/:20/:40 SAST cadence (next runs 06:00/06:20/06:40). The prior Build/QA failed labels have no surfaced exception, so next runs must be verified. Shared atomic rolling-hour and cumulative period budget control is not certified; no provider dispatch/export is safe. No defensible report ETA until source gates pass and a new controlled XLSX passes independent QA. See Section 29 for evidence and next actions.


## FINAL USER DECISIONS — 12 DECEMBER 2026 (SUPERSEDES OLDER BUDGET / RANGE INSTRUCTIONS)

Nolan has explicitly approved the following final operating decisions. These decisions supersede any conflicting earlier text in this document, prior handovers, manifests, workflow prompts or audit notes:

1. **Provider allowance:** The former 500 cumulative reporting-period allowance is superseded and must not be enforced. The previously recorded 317 consumed / 183 remaining is historical usage information only, not a current cumulative cap. Use only actual available provider-account capacity and never exceed **1,500 actual provider requests in any rolling 60-minute window**. Count every request, including retries, pagination, failures and all concurrent workflows. Maintain the conservative 1,350 operating target / 150 reserve unless the provider's own available capacity or limits require less. User approval does not create credits or override provider-side limits.
2. **Budget safety remains mandatory:** No provider requests or provider workflow dispatch until a durable, shared, race-safe rolling-hour controller is implemented at every caller and independently certified. Workflow queue serialization alone is insufficient. Once certified, the builder may use available account capacity within the rolling-hour ceiling; do not reintroduce the old 500 cumulative cap.
3. **Workbook protection:** Protect each worksheet through that worksheet's own actual last populated column, measured from the current candidate workbook. Do not use one universal fixed range and do not assume A:JI. Latest inspected 6-Dec workbook reference extents were Market Intelligence CURRENT A:JN (274 columns), OMI REBUILD A:JO (275 columns), and Market Intelligence A:JD (264 columns). These are reference measurements for that binary only; re-measure each candidate. Preserve existing values, formulas, headings, types, formats, metadata and column order; no insertion, deletion, renaming, reordering or overwrite of existing columns. Append new fields only beyond each sheet's measured protected boundary.
4. **Delivery classification:** Continue the locked OMI-2026-12-04_2026-12-16 period (4–16 Dec 2026 UTC inclusive), governed 50-league universe and original 533 exact Fixture IDs. Include completed matches as clearly labelled actuals and future matches as forecasts. Analysis-only release is authorised without V1.6; V1.6-dependent fields must be explicitly unavailable and the workbook must not be labelled production- or betting-certified. Use verified alternatives for missing historical evidence and mark unsupported fields unavailable. Refresh first; if refresh cannot complete, an interim snapshot may be issued only with explicit source timestamp and prominent stale-data warning.

The three scheduled automations have been updated to carry these decisions. Build & Forecast V3 was re-enabled as the sole writer; Signal Validation V3 and Artifact QA V3 remain read-only. Their schedules remain :00 / :20 / :40 Africa/Johannesburg. Automation enablement is not evidence that a new build has completed or that a controlled workbook has passed QA.


## Execution escalation / no-loop protocol — 12 December 2026

The governing blocker-handling instructions are in `docs/master_omi/EXECUTION_BLOCKER_ESCALATION_PROTOCOL.md`. Do not repeat an unchanged audit or ask Nolan to resolve an issue that can be fixed from authorised sources/code. Before escalation, verify live inputs and attempt non-duplicative remediation; ask one evidence-backed user question only where a real user action/decision is necessary. Persist the response and move forward without re-asking. Each checkpoint records evidence, root cause, impact, completed remedy, next unique action and whether user action is required.

Final API decision: the former 500 cumulative allowance is superseded. Use only actual available provider-account capacity, with no more than 1,500 requests in any rolling 60 minutes (target 1,350 / reserve 150). The historical 317/500 and 183 remaining figures are provenance only. No provider calls until the shared numerical controller is independently certified.

Final workbook decision: dynamically protect each worksheet through its own actual last populated column; preserve all existing cells, formulas, metadata and order; append only after that sheet's protected boundary. A:ET is not the full canonical width.

Delivery decision: use the exact 4–16 Dec 2026 UTC / 50-league / 533-ID cohort. If a fresh source cannot safely be obtained, use the approved offline pinned snapshot and clearly label the output INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY, with source age and actuals timestamps. V1.6 absence and optional historical field gaps do not block analysis-only delivery; dependent forecasts/data remain explicitly unavailable. Never claim completion without independent QA of the new XLSX.


## Latest checkpoint — 12 December 2026, 06:38 SAST

Main is verified at `4e17f43449111bc7c225cc2c01bfd2d2f8935667`. PR #93 merged the interim stale snapshot disclosures and dynamic full-width Market Intelligence protection. PR #94 merged the updated exact actuals-source pin (`386ea9974a57ed525f2954366ae2ca2432690515`) and the 1,500-per-rolling-60-minute provider policy. Latest exact-ID CI for PR #94 passed; full-width and interim export CI for PR #93 passed. The pinned pre-match source remains from 4 Dec 22:31:22 UTC (stale). The latest post-match actuals snapshot was retrieved through 9 Dec 06:07:56 UTC and the official admission helper accepts 243 of 533 exact cohort IDs. No provider calls have been made and no new workbook artifact exists; 6 Dec remains latest artifact. The only immediate user action is one manual export dispatch with `reuse_locked_snapshot=true` and blank `coordinated_pipeline_run_id`; this path is offline and makes no provider calls. Link: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-master-omi-excel.yml. After it runs, inspect its artifact with independent QA. No other user decisions are outstanding. Follow the no-loop protocol; do not repeat unchanged scans.


## Latest continuation — 12 December 2026, 07:12 SAST

- A new offline interim workbook was created successfully: Run 48933419266, artifact OMI Report 12 Dec 2026 INTERIM STALE N1.
- Locked scope remains 4–16 Dec 2026 UTC inclusive, 50 leagues, 533 exact Fixture IDs. The pre-match source is stale; this is explicitly INTERIM / ANALYSIS ONLY.
- Market Intelligence CURRENT is 533 x 274 (A:JN), PPG/GF/M/GA/M are populated for all 533 rows, and the full 264-column protected Market Intelligence surface passed comparison.
- Independent QA found 51 past-unverified fixtures incorrectly labelled as future-not-completed, and 146,042 OMI REBUILD formula caches are empty (Excel full recalculation on open is enabled). Treat this workbook as a review candidate, not a fully certified release.
- PR #95 pins lifecycle classification to the report as-of timestamp and adds regression tests. CI runs 48934820020 and 48934820012 were queued at the checkpoint.
- All three governing automations are active: Build :00 (single writer), Signal :20 (read-only), Artifact QA :40 (read-only).
- Full evidence, exact Fixture IDs, hashes, blockers and next steps: docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md, Section 32.


## Reconciliation update — 12 December 2026, 07:15 SAST

The pinned 565-row actuals source has now been reconciled by exact Fixture ID against the locked 533-row cohort: 533 exact overlaps, zero missing current IDs, zero duplicate source IDs, and 32 explicit unique out-of-scope IDs. See handover Section 33 for the complete 32-ID list.


## Latest code state — 12 December 2026, 07:16 SAST

- PR #95 is merged as d56b20f56e9c8ccb9bb9e80f6ca648f1bf7f0823. The actuals lifecycle builder now consumes one report as-of timestamp from the export workflow.
- PR CI passed, including 13 actuals tests and 327 exact-ID tests. Main post-merge checks 48935022216, 48935022178 and 48935022170 were queued at the checkpoint.
- The 533-vs-565 reconciliation is complete: 533 exact overlaps, zero missing current IDs, zero duplicates and 32 unique out-of-scope IDs.
- The 12 Dec stale interim workbook still needs rebuilding; do not reuse it as a certified release. After main CI passes, one offline export UI dispatch is required.
- See handover Section 34 for precise gates, automation state and next action.


## Post-merge verification — 12 December 2026, 07:17 SAST

Main is now e5f179ad088b4f080d099147c7c3c946185269a6. PR #95 is merged, and all three post-merge main CI runs passed. The corrected lifecycle logic is live, but the workbook must be rebuilt once more from the pinned offline snapshot; the 12 Dec artifact is not the final certified workbook. See handover Section 35.


## Formula-cache remediation — 12 December 2026, 07:20 SAST

PR #96 adds exact-Fixture-ID OMI REBUILD formula-cache materialisation without changing formulas or protected source sheets. It is awaiting CI; the next offline export must be generated only after merge and independently QA'd. See handover Section 36.


## Final build gate update — 12 December 2026, 07:22 SAST

PR #96 is merged as c6dceaa0d33f979d74830f3a9ea5c99be578cbb5 and post-merge CI passed. The workflow now populates exact-ID OMI REBUILD formula caches, while PR #95 pins actuals lifecycle to the export timestamp. No workbook has yet been rebuilt from these fixes. One offline export UI dispatch is now the only user action; use reuse_locked_snapshot=true and leave coordinated_pipeline_run_id blank. See handover Section 37.


## Current released workbook — 12 December 2026, 08:50 SAST

**N3 is the current interim analysis workbook.** It was generated by run [48943385535](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48943385535), artifact ID `16604255712`, SHA-256 `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`.

- `Market Intelligence CURRENT`: 533 exact fixtures × 288 columns A:KB.
- Canonical `Market Intelligence` A:JD: full-width integrity comparison PASS.
- OMI REBUILD: 153,504 formulas, fully populated caches, zero cached errors.
- Actuals status: 243 verified, 56 past-but-unverified, 234 future; independent exact-ID lifecycle validation PASS with zero mismatches.
- Recovered Run 85 evidence-risk values restored; TFSI and 95 verified market-implied 1X2 triplets appended separately as research/market references.
- Release remains `INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY`. Source data is 176.28 hours old at export. Oracle V1.6 and betting certification remain unavailable.

Do not use earlier N1/N2 or failed export attempts as the latest workbook. Full N3 findings and remaining source gaps are recorded in handover Section 38 and `docs/master_omi/MI_CURRENT_UNAVAILABLE_REMEDIATION_2026-12-12.md`. No provider/API calls were made; do not run live provider jobs until the shared atomic rolling-hour budget controller is independently certified.


## Canonical continuation lock — 12 December 2026, 12:01 SAST

**Current review baseline: N3 is saved and locked.** Do not use older N1/N2 workbooks or the older handover instructions that asked Nolan to trigger another export; those are historical and superseded.

- Canonical file: `OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`.
- Permanent Library copy: `/Project Oracle/Reports/OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx` (8,695,912 bytes; Library file ID `file_00000000ed708211abcc7e243506ff6d`).
- SHA-256: `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`.
- Export: [Run #48943385535](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48943385535), artifact ID `16604255712`.
- Report scope: `OMI-2026-12-04_2026-12-16`, 4–16 Dec UTC inclusive, 50 leagues, 533 exact Fixture IDs.
- Current sheet: 533 × 288, A:KB. Existing A:JN retained, V2 is append-only JO:KB. Canonical `Market Intelligence` A:JD unchanged. OMI REBUILD has 153,504 formulas, zero empty caches/errors.
- Independently checked lifecycle: 243 settled, 56 past-unverified, 234 future; zero mismatches across ten fields × 533. Run 85 evidence risk and rationales are populated; TFSI 533/533; market no-vig 95 verified/438 explicit unavailable.
- Classification: `INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY`. Pre-match data dated 4 Dec 22:31:22 UTC, 176.28 hours old at export. Actuals retrieved through 9 Dec 06:06:12 UTC. V1.6 and betting certification remain unavailable.

**Nolan is reviewing the N3 file and will advise. User action required now: NONE.** Do not repeat the export from identical inputs, overwrite the Library copy or ask for prior approvals again. Apply his workbook feedback precisely with regression tests, preserving all protected content, then generate and independently QA a new version only where required.

Canonical lock and full gap register: `docs/master_omi/N3_RELEASE_LOCK_2026-12-12.md`. Full dated evidence: `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`, Section 40.

**Safety remains locked:** no provider requests until the shared atomic rolling-hour budget controller is implemented and independently certified; max 1,500 requests / 60 minutes, target 1,350, reserve 150. Historical 500/317/183 values are superseded provenance only. Use ONLY `dtnzv5by8c-ship-it/oracle-validation-learning`. Builder is the only writer; Signal and Artifact QA are read-only. Preserve canonical A:JD and existing CURRENT A:JN; append only beyond each sheet's live last populated column.

**Automation correction — verified after update at 12:01 SAST:** all three existing automations are now ENABLED / ACTIVE. Builder :00 (next 13:00), Signal :20 (next 12:20), Artifact QA :40 (next 12:40), Africa/Johannesburg. Builder's last stored run and QA's last stored run remain FAILED from their previous 07:00 / 07:40 runs; Signal's latest recorded run completed. Do not claim those historical runs passed. All three prompts now point to the N3 release lock. Builder must not re-export the same stale snapshot; it only creates a new workbook after Nolan's feedback or a genuinely changed upstream generation.


## 15 December 2026 — workflow run-readiness preflight

**DO NOT RUN THE ONE-CLICK PIPELINE YET.** The new period remains \`OMI-2026-12-11_2026-12-23\`, 11–23 December UTC inclusive, 50 leagues. The shared FootyStats ledger/client/reservation controller is still absent and the old coordinator still hardcodes a 500-attempt run ceiling. Its required ACTIVE guard manifest is not present.

Additional date-scope blocker: the current producer is upcoming-only and excludes kickoffs at or before generation time. Since 11–14 December are already past, it cannot by itself create the complete 11–23 December cohort. A validated exact-ID past-actuals lane and future pre-match lane are required; never use post-kickoff retrievals as pre-match captures.

Full evidence, owner actions and release criteria: \`docs/master_omi/reliability/FOOTYSTATS_BUDGET_AND_WINDOW_PREFLIGHT_2026-12-15.md\` and handover Section 42. User action currently NONE. All three existing Oracle automations remain paused.

## 15 December 2026 — latest live status

Live main HEAD: 8bb212aa2dfa324e15a301dc4ee5f23b4f7391ba. New reporting period remains OMI-2026-12-11_2026-12-23; 50 leagues; FootyStats only. Shared budget ledger file absent, budget NOT CERTIFIED, provider dispatch BLOCKED. The one-click coordinator still contains legacy 500 cap; producer remains upcoming-only and omits past kickoffs. All three scheduled tasks remain paused (Builder/QA latest stored runs failed 12 Dec, Signal completed 14 Dec). No provider calls or workflow runs were initiated.

Optional user input: offline FootyStats results export for 11–14 Dec with Fixture IDs, ordered Team IDs, league-season IDs, kickoff UTC, final status, scores and export/retrieval provenance. Actuals only; not pre-match features. Full next steps are in handover Section 43 and the 15 Dec preflight report.