# PROJECT ORACLE — MASTER OMI START HERE

**Purpose:** This is the first file to read whenever Project Oracle / Master OMI is resumed.

## Canonical Master OMI

- Canonical workbook foundation: `Oracle_Master_OMI_Report_FINAL_14Nov2026_FOOTYSTATS_APPENDED_ET_FIXED.xlsx`
- Foundation SHA-256: `84f557fdc297169a47a66458ba6ea9421ae94d003f71e7b55ccc96fbcd1761f1`
- Description-complete template: `Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_15Nov2026.xlsx`
- Description-complete template SHA-256: `781bfba120751e1a5995f762729639e1cc3b7317c4e44aa42dc5c77eae152c19`
- GitHub template path: `docs/master_omi/templates/Oracle_Master_OMI_Report_FINAL_14Nov2026_FOOTYSTATS_APPENDED_ET_FIXED.xlsx`

## Non-negotiable schema contract

1. Market Intelligence **A:ET is protected**.
2. Existing cell addresses and formulas are part of the contract.
3. Never insert, delete, rename or reorder columns inside A:ET.
4. New intelligence is append-only after ET, beginning at **EU**.
5. Never rebuild the workbook from scratch using a new layout.
6. Preserve all existing sheets, formulas, headings and cell positions unless Nolan explicitly authorizes a structural change.
7. FootyStats values must retain provenance and must never be fabricated.
8. xG is quarantined for predictive use until point-in-time provenance is proven.
9. Oracle V1.6 production logic remains unchanged.
10. Every non-empty Market Intelligence heading must have an Excel comment description.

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

---
## 5 December 2026 — Screenshot-led field remediation

Read first:
- `docs/master_omi/checkpoints/2026-12-05-screenshot-led-field-remediation.md`
- `docs/master_omi/ORACLE_MEMORY_PACK.md` latest screenshot-led section
- `docs/master_omi/P1_P2_P3_APPROVED_DECISIONS_2026-12-05.md`

Current branch `research/omi-screenshot-field-remediation-20261205` now:
- calls the historical-goal consensus mapper upstream and creates a current Fixture-ID keyed `Historical Goal Consensus QA` worksheet;
- computes HU/HV/HX/HY from verified 2Y/latest/prior-year-same-month baselines only;
- preserves HW/HZ/IA unavailable until their scale/threshold/rule is approved;
- calls exact source-key/PIT xG mapper for HA:HB; HC:HF stay unavailable as fixture-level xG is not supplied;
- keeps JI:JN, BN:BW and DA:DH blocked pending approved joint scoreline sidecar;
- keeps GV:GX unavailable as fixture-level provider win probabilities, and GY:GZ unavailable pending validated provider risk semantics.

Current source coverage: 533/533 2Y baselines; 533/533 latest-season; 514/533 prior-year same-month. Thus 514 rows have 3 baseline types and 19 have 2. Current xG-for and xG-against home/away all have 533/533 exact direct-source values. No provider/API calls or credit spend.

The three hourly tasks are active in Africa/Johannesburg timezone: Build V3 at :00, Signal Validation V3 at :20, and 274-Column QA V3 at :40. Build lane is the only writer; other two are read-only. These are scheduled runs, not a promise of continuous interactive work while Nolan is offline.

Do not merge or claim a repaired XLSX until CI passes and a controlled current-cohort export has been downloaded and inspected, including A:ET comparison, OMI REBUILD/QA, exact 533 Fixture IDs and Data Currency & Coverage. Oracle V1.6 and betting eligibility remain unchanged.

### Latest CI and handover — screenshot-led remediation PR #81 (5 Dec 2026)

- Current work branch: `research/omi-screenshot-field-remediation-20261205`
- Draft PR: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81
- Read `docs/master_omi/checkpoints/2026-12-05-screenshot-led-field-remediation.md` before continuing.
- Latest dedicated CI [47562455211](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47562455211) passed 5 consensus tests, 22 mapping tests and 6 goal-context tests plus compilation/integration.
- Broad snapshot and exact-ID tests remain blocked by the independent actuals mismatch `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008`. Do not modify or bypass actuals admission.
- PR #81 is draft/unmerged. The workbook has not yet been regenerated from this branch; do not represent screenshot fields as repaired in the published XLSX until the export artifact is inspected and A:ET/O MI REBUILD/field coverage gates pass.
- Three scheduled tasks are active hourly at 22:00/22:20/22:40 SAST initially, then :00/:20/:40 each hour: single-writer OMI Build, read-only QA, and read-only Signal Validation.


### Latest continuation — 5 December 2026, PR #81
The latest CI recheck and exact source evidence for blocker Fixture ID 8558008 are recorded in `docs/master_omi/checkpoints/2026-12-05-screenshot-led-field-remediation.md`. Dedicated consensus CI passes; two broad suites remain blocked by a provider-vs-spine kickoff mismatch. Preserve fail-closed actuals admission. PR #81 remains draft/unmerged and source changes remain unexported; do not claim workbook repair until the source conflict is resolved, all required checks pass and the XLSX artifact is independently inspected.


### 5 December 2026 — same-date delayed actual kickoff now admitted safely

- PR #81 / branch `research/omi-screenshot-field-remediation-20261205` includes a narrowly scoped actuals chronology correction for Fixture ID 8558008.
- The scheduled 15:00 UTC kick-off was delayed to 16:35 UTC; Sky Sports and The Independent corroborate the 95-minute delay. The FootyStats verified actual is admitted only when exact fixture/team/league/date identity agrees, provider chronology status is `MATCH_DATE_CONFIRMED`, actual kickoff and declared UTC date match the fixture date, and result retrieval is after the provider actual kickoff.
- Cross-UTC-date actual kickoffs remain blocked. New tests cover delayed same-day admission, cross-day rejection and retrieval-before-actual-kickoff rejection.
- Current exact verified actuals in the 533-fixture cohort: 72. Test snapshot updated to 72 exact IDs.
- A separate `Actuals Kickoff Reconciliation QA` worksheet records scheduled vs actual provider kickoffs, offset, alignment status and result retrieval. This is not a production prediction or betting eligibility promotion.
- Do not mark complete until latest CI passes and a controlled XLSX export is inspected; A:ET and V1.6 remain unchanged.



### Latest validation and scheduled lanes — 5 December 2026

- PR #81 head `fb6f0220576668597aaeea0b9f9023f855d345da`: all required CI checks are green. The dedicated workflow includes 5 historical goal consensus, 11 delayed-kickoff actuals, 22 field mapping and 6 goal-context tests; snapshot-alignment and exact-ID workflows also passed.
- Fixture 8558008 was a valid same-date delay (scheduled 15:00 UTC, actual 16:35 UTC), corroborated independently. The result source is admitted only with exact fixture/team/league/date identity, explicit `MATCH_DATE_CONFIRMED` status, actual kickoff UTC date matching fixture date, and result retrieval after actual kickoff. Cross-date mismatch remains blocked.
- Exact verified actuals current cohort = 72. New `Actuals Kickoff Reconciliation QA` worksheet records scheduled/actual kickoff, offset, alignment and retrieval.
- Existing screenshot-remediation PR #81 remains draft and unmerged; no report workbook has been exported from this branch. Do not call the screenshot columns repaired in the published workbook until artifact inspection and A:ET comparison pass.
- Scheduled tasks active (hourly, SAST): Build & Forecast V3 :00 (next 23:00), Signal Validation V3 :20, 274-column QA V3 :40. The Build task's prior scheduled run was marked failed and paused automatically; it has been re-enabled with the same :00 cadence. It remains the single writer; other tasks read-only.


### Latest current-PR check — 5 December 2026 20:10 UTC

PR #81 current checked head `066599a34b973261072e2b87a230a86c447ece43`; latest check runs all passed:
- [47563805060 Historical Goal Consensus](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563805060)
- [47563805001 Snapshot Alignment](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563805001)
- [47563804984 Exact-ID Joins](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563804984)

Scheduled automation health confirmed:
- Build V3 :00 enabled; next 23:00 SAST (single writer).
- Signal Validation V3 :20 enabled (read-only).
- 274-Column QA V3 :40 enabled (read-only).

The PR remains draft/unmerged. These checks validate code and tests only; no report XLSX has been exported from the PR branch, and no direct workbook inspection/A:ET comparison has yet been completed.


### Latest checks after handover update — 5 December 2026 20:11 UTC

Current PR #81 head `e14f7924b89f347ffa2cf017da92ea97684be7aa`: all required checks passed again:
- [47563954728 Historical Goal Consensus](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563954728)
- [47563954689 Snapshot Alignment](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563954689)
- [47563954733 Exact-ID Joins](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563954733)

All three hourly automations remain enabled: single-writer Build :00 (next 23:00 SAST), read-only Signal Validation :20, read-only 274-column QA :40. The 22:00 Build attempt remains failed/paused in history; schedule re-enabled. PR #81 remains draft/unmerged. No export from the branch has been produced or inspected.


## 6 December 2026 — Export SHA mismatch correction

The 6 Dec manual Excel export run 47616318739 failed because the locked pre-match blob allow-list included `fixture_actuals_integrity.csv`, which legitimately changes as matches finish. The source's actual Git blob was `875fb59da0ca7cfc6a7abc6682b9afa56270ad8f`, versus stale pinned `9862b88fd43678ecd2ba1e1b33d0220955d9dff7`. The 533 locked fixture IDs still had exactly one matching row, and all actual rows are revalidated against the exact identity / same-UTC-date kickoff / source / score arithmetic / retrieval-after-actual-kickoff gate.

Permanent fix in PR #81:
- Remove mutable post-match actuals CSV from immutable pre-match blob pins.
- Independently revalidate exact 533 current-cohort row coverage, uniqueness, flags and every verified result.
- Keep all pre-match snapshot blobs pinned.
- Add full `validate_locked_snapshot()` to snapshot-alignment CI.
- Make actuals tests append-only: retain the original 72 verified rows as a minimum baseline, allow more exact-ID valid results.
Latest PR #81 head is `1c69f182c5584144990f1ea6e3af83e87fdc1893`; confirm its current CI before asking for the next Excel export. Manual export workflow: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-master-omi-excel.yml (select PR branch and `reuse_locked_snapshot=true`; no provider refresh).


## 6 December 2026 — Latest numeric type / configuration continuation

Read next: `docs/master_omi/checkpoints/2026-12-06-numeric-type-and-config-hardening.md`.

The N1 workbook was directly inspected and exposed 533 `H2H N` cells stored as text. Four identifier fields (Fixture ID, Provider Season ID, Home Team ID, Away Team ID) are intentionally text and must remain text. A versioned numeric contract, native-cell builder enforcement, independent workbook validator, regression tests and workflow QA gate have been added to draft PR #81. The builder also regenerates `Report Configuration` from the exact manifest/schema/source hashes rather than retaining stale inherited workflow and column metadata.

**No newly exported workbook has yet been inspected from these changes.** Keep PR #81 draft/unmerged until CI, current-HEAD export, numeric type QA, formula recalculation, Report Configuration QA, OMI REBUILD pull-through and A:ET comparison all pass. The exact 4–16 Dec cohort is still a pinned historical snapshot; do not treat it as live-fresh or refresh provider data without the separate approved budget/workflow dispatch. Preserve A:ET and Oracle V1.6.


---

## 6 December 2026 — CURRENT-tab unavailable root cause and permanent fix

Read before any further OMI changes:
- `docs/master_omi/checkpoints/2026-12-06-current-tab-unavailable-root-cause-remediation.md`
- `docs/master_omi/ORACLE_MEMORY_PACK.md` latest 6 December section
- Draft PR #81: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81

The uploaded N1-derived interim review copy showed CP:CQ / CR:CU and FW:FX unavailable for all 533 fixtures. Root cause was upstream: the 50-league producer already retrieved catalogue, full-season team responses and paginated league-match results but did not persist the seven exact source artefacts required by the approved calculations; the workbook builder silently defaulted to empty lists.

PR #81 now:
- persists full point-in-time roster, current-season match, exact provider season→league crosswalk and two-year exact-Team-ID scoreline files/manifests;
- validates pagination, exact fixture/team/match IDs, source hashes, target kickoff chronology and full fixture-manifest parity;
- makes the workbook builder fail closed when required source files are missing or all rows are blocked;
- has regression tests for source artefact persistence, complete roster and Team O1.5 calculations, multiple per-date snapshots, legacy manifest compatibility, numeric types and TFSI note governance.

Latest checked head: `dc579a62c5547e02cc33e592e485cb3922917065`. All five required checks passed: Snapshot Alignment 47632119646, Historical Goal Consensus 47632119824, H2H Exact-ID 47632119616, Upcoming Spine Cutoff 47632119657, FootyStats Request Budget 47632119655. PR remains draft/unmerged.

Important: this is source-code/CI remediation, not yet a regenerated workbook. The uploaded workbook is an interim review copy, and the 4–16 Dec source generation is stale with its 500-request budget exhausted. Do not dispatch provider refresh or spend credits. A future budget-authorised current source generation must run the producer and export; then inspect its actual XLSX for 533 fixture-ID parity, 50 leagues, 274 columns, full field QA, formulas, OMI REBUILD/QA and protected A:ET comparison. Do not mark PR complete before that artifact inspection.

Other unavailable groups remain deliberately blocked for their documented reasons; do not fill them using proxy metrics or fabricated scores. The detailed per-group audit and release limitations are in the checkpoint above.


## Update — 6 December 2026, 12:58 SAST

### Latest PR / CI state

- Existing PR #81 remains OPEN, DRAFT and UNMERGED in `dtnzv5by8c-ship-it/oracle-validation-learning`.
- Latest PR head: `104a08d4099dbe90a56c0edd9a64a7d153afa6a8`.
- Five latest workflow checks all completed SUCCESS: Historical Goal Consensus `47641392159`; Locked Snapshot Alignment `47641392146`; H2H Exact-ID `47641392195`; Upcoming Spine Cutoff `47641392173`; FootyStats Request Budget `47641392179`.
- These checks validate source code and tests only. No new controlled Excel export has been produced or certified.

### GY:GZ provider risk semantics

- The FootyStats `risk` value must not be admitted as a percentage based only on a numeric value or an apparent 0–100 range.
- Until provider documentation/source proves unit, valid range and direction, both GY:GZ team prediction-risk outputs are explicitly blocked with `UNAVAILABLE: PROVIDER_RISK_UNIT_RANGE_AND_DIRECTION_NOT_VERIFIED`.
- Regression tests enforce that even exact-team, pre-kickoff values remain blocked. The workflow integration assertion now tests this at the field-mapper layer rather than expecting the labels to be hard-coded in the workbook builder.

### Remaining requested field groups / controls

- `JI:JN`, `BN:CB`, `DA:DH`: no admitted same-generation joint scoreline probability sidecar. Historical research/backtest code is research-only and is not a current-cohort sidecar. Do not populate numeric forecasts until exact cohort hashes, identity, chronology, source trust and research admission pass.
- `HC:HF`: team-season xG is not fixture-level xG. Keep provider fixture-xG fields unavailable; do not relabel a derived lambda as provider xG. Any new expected-goals estimate must be a separately versioned research field.
- `GV:GX`: no verified FootyStats fixture 1X2 probabilities. Approved route is a separate Market-Implied 1X2 worksheet using exact pre-kickoff odds; persisted source audit previously identified 95 eligible rows, not a full 533-row coverage. Do not relabel as FootyStats or Oracle probabilities.
- H2H: 116/533 fixtures have no qualifying same-league matched history; this is a valid no-history state, not a reason for fuzzy or cross-league joins.
- League positions: 22 values remain invalid/missing; only a valid exact point-in-time standings/table row can repair them.
- CZ: 18 rows lack the minimum 10 distinct eligible league-season references; do not weaken the approved threshold.
- LTSS V1.1: original 50–150 method/package is still required; TFSI 0–100 is not a substitute.
- JE:JH: 46 blocked records (45 source request failures and one identity/kickoff mismatch). Do not retry provider requests against the exhausted 500-attempt ceiling. Incremental requests require a separately approved budget; retain the identity mismatch as blocked.

### Scheduled task state at this checkpoint

- Oracle OMI Build & Forecast V3: DISABLED (:00 SAST).
- Oracle Signal & Forecast Validation V3: ENABLED (:20 SAST).
- OMI 274-Column QA & Calibration V3: DISABLED (:40 SAST).
- Keep build and QA paused until the corrected source branch is integrated and a current, authorized source generation/export can be controlled. Do not allow a scheduled job to reset or exceed the prior provider request budget.

### Release gate remains closed

The current 4–16 Dec source generation is stale and the prior 500-attempt FootyStats request ceiling is exhausted. No provider calls were made during this remediation. The interim uploaded workbook is not a new export from this PR. A future authorised source generation and controlled XLSX export must be checked for exact cohort parity, all required source artefacts, cell/formula/type integrity, REBUILD/QA, data currency/provenance and protected A:ET comparison before PR #81 can leave draft or be merged.


## Latest continuation — 6 December 2026: live CI and FootyStats request budget

Read `docs/master_omi/checkpoints/2026-12-06-live-build-continuation.md` and the latest section of `docs/master_omi/ORACLE_MEMORY_PACK.md`.

PR #81 code head `c2231df234833075f1a6011057ef4cd7f10d3d97` passed all five latest PR checks (47641542962, 47641543000, 47641542909, 47641542919, 47641542905). PR remains draft/unmerged. This is not workbook release certification. The last exported N1 workbook is an older review artifact and not a corrected-branch build.

Nolan now authorises FootyStats API use up to 1,500 request attempts per rolling 60 minutes, with a 10% safety reserve (operating target <=1,350/hour). Count every page and retry. Respect lower provider/account quotas; no extra spend or plan upgrade. The existing source workflow only counts per-run requests and the coordinator retains a 500-attempt per-run cap; neither proves rolling-hour compliance. The old manifest's 317/500 is historic, not current quota or hour usage. Do not call the provider until a shared rolling-hour guard/accounting and current provider allowance are verified.

Three V3 automations remain enabled at :00 (single writer build), :20 (read-only signal validation), and :40 (read-only 274-column QA), Africa/Johannesburg. GitHub workflow-dispatch is not exposed by the connected tool; use GitHub Actions manually when the source/quota gates are met, and select the corrected PR branch rather than main for a corrected export. Preserve A:ET and Oracle V1.6.

 
### FootyStats 1,500/hour limit — pipeline audit update (6 Dec 2026)

Do not start the provider pipeline yet. The source producer counts attempts against a per-run limit, but the downstream fixture reconciliation workflow calls FootyStats endpoints without an explicit request cap, and the match-potential enrichment workflow calls Match Details with retry logic but no visible aggregate budget. They share a concurrency group, but that does not enforce a shared rolling 60-minute quota across sequential stages/runs. Add a common rolling-hour budget mechanism across every provider caller and verify account quota before API calls. Apply the 10% reserve: no more than 1,350 requests in any rolling 60-minute window.


## Latest continuation — 6 Dec 2026 (after One-Click Run #11)

Read first: `docs/master_omi/checkpoints/2026-12-06-export-run-11-and-actuals-ledger-requalification.md` and the matching 6-Dec entry at the end of `docs/master_omi/ORACLE_MEMORY_PACK.md`.

Current working PR remains #81, draft/unmerged, branch `research/omi-screenshot-field-remediation-20261205`. Latest branch head after actuals-ledger and checkpoint/memory updates: `05793608e69c815d6b9116b103e0dc5d7fc16dd3`.

The 6-Dec One-Click run #11 failed before workbook creation because the mutable post-match actuals CSV was incorrectly treated as an immutable pre-match blob pin on main. PR #81 has the correct separate actuals-ledger validation and now carries a refreshed exact 533-fixture ledger: 117 verified actuals, 416 not completed, zero missing; 117 passed exact identity/result chronology preflight. The seven League Form / Team O1.5 source artefacts remain absent; do not export until they are generated and validated. Provider calls remain blocked until aggregate rolling-hour quota controls and live account allowance are verified. Preserve 50 leagues, 533 IDs, 274 CURRENT columns, A:ET and Oracle V1.6.
