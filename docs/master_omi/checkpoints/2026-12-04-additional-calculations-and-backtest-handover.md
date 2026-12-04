# Project Oracle — Additional Calculations & Backtest Handover
**Checkpoint:** 4 December 2026 (SAST)  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning` only  
**Reporting cohort:** `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 inclusive UTC  
**Governed universe:** 50 leagues  
**Status:** In progress; fail-closed

## 1. Non-negotiable controls
- Do not use the private `oracle-football-data` repository.
- Oracle V1.6 production logic, probabilities, thresholds, calibration and betting eligibility are unchanged.
- Protected canonical historical `Market Intelligence` A:ET must remain cell-for-cell unchanged.
- Existing `Market Intelligence CURRENT` headings and positions through JH must remain stable; new forecast fields JI:JN are append-only.
- Never fabricate or zero-fill missing provider evidence. Preserve exact fixture identity, source provenance, strict pre-kickoff timestamps, generation hashes and justified unavailable reasons.
- No paid/provider refresh until the authorized exact-period API credit/quota ceiling is confirmed.

## 2. Required report calculations
### Last-3 form — IF:IQ
Retain all 12 HOME/AWAY fields: PPG, points, W/D/L, GF, GA and sample N. Each side is based on its three most recent completed matches strictly before kickoff. Validate source fixture IDs, chronology, 3/1/0 points arithmetic, PPG, goals and sample size.

### TFSI V1.0 — separate research worksheet
The main builder creates a separate current-generation `TFSI Research` worksheet with Home TFSI (0–100), Away TFSI (0–100), Home-minus-Away, status, evidence-weight coverage, as-of UTC, method/version, backtest status, Oracle V1.6 use=NO and betting eligibility=NO. Its inputs are Last-5 PPG, Last-3 PPG, Last-5 goal balance, side-specific venue PPG and exact same-league H2H points share where N>=3. The evidence weights are renormalised only for valid components; Last-3 and Last-5 core history are mandatory. This is descriptive research, not a win probability.
- Prior audit/register recorded 561 current-cohort home/away numeric scores, 74 full-evidence rows and 487 partial-evidence rows; coverage range 70–100, median 96. These values are not yet backtested.
- Required next step: run chronological, pre-match-only TFSI backtesting against verified match results. Report score-difference direction/association, sample coverage, per-league and pooled metrics, uncertainty and baseline comparisons. Do not claim probability calibration from a descriptive score.

### LTSS V1.1 — separate legacy contract
Legacy fields IR:JD retain LTSS_V1.1 on a league-relative 50–150 scale (100 centre). Do not put TFSI 0–100 into these fields. Historical documentation reports a 3,092-observation chronological OOS diagnostic, Brier 0.2320 and directional accuracy 61.4%, with historical 365-day features and calibrated result-direction weights. However, the current main builder still blocks these legacy fields because the locked exact implementation, inputs and league calibration-window mapping have not been recovered and independently verified for the current report. Keep explicit UNAVAILABLE/BLOCKED until recovered; do not infer the implementation from summary statistics.

### Six research forecast fields — JI:JN
- JI modal predicted total goals.
- JJ probability of the modal total.
- JK selected HOME/DRAW/AWAY outcome.
- JL probability of selected outcome.
- JM LOW (0–2) / HIGH (3+) scoring profile.
- JN probability of selected profile.
All outputs must be aggregated from one normalized scoreline distribution, have valid probability mass and exact same-generation fixture sidecar identity. Numeric forecasts require explicit research admission; otherwise every unsupported row is explicitly UNAVAILABLE/UNCALIBRATED. These fields are research-only and never affect V1.6 or betting eligibility.

## 3. Backtest deliverables
Every report generation must include separate evidence tabs/artifacts for:
- Total goals: MAE, RMSE, bias, exact modal-total hit rate, within-one-goal rate and probabilistic scoring/calibration.
- 1X2: accuracy, balanced accuracy, per-class recall (especially draws), multiclass Brier, log loss and calibration.
- LOW/HIGH: accuracy, balanced accuracy, Brier, log loss and ECE/reliability.
- TFSI and LTSS: score-direction/strength diagnostics, calibration only if a probability mapping is separately proven, pooled and per-league sample sizes, coverage, confidence intervals and baseline comparisons.
- Feature ablations: recent form, venue features, H2H, and xG only where equivalent historical pre-kickoff xG snapshots exist.
- H2H incremental value: matched same-fixture/same-market chronological comparison with and without H2H. If immutable pre-match predictions and verified settled outcomes are not linkable, state NOT TESTABLE; do not infer lift from descriptive H2H rates.
- Actuals: keep issued forecasts immutable; compare with independently verified final results after completion; preserve model version, cutoff and hashes; recalibrate only on chronologically eligible completed data.

## 4. Six-field research execution state
Recovered historical source currently used by the six-field experiment: 11,128 clean unique matches across 30 league codes; validation through 31 March 2026; untouched holdout 1 April–20 September 2026. This is not 50-league historical validation.
- Earlier V0.4 run #47353649011 failed in the independent 1X2 classifier because the shared `MOD.num(row, key)` helper was passed a scalar.
- Fixed the odds parser in isolated research branch `research/omi-six-field-forecast-v0-1-20261203`, commit `44eb0324374b1529189e61a1cb7d346dfda7f395`, using numeric coercion that maps invalid/missing prices to NaN for existing validity checks.
- Follow-up workflow Run #27: [47417221040](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47417221040). At checkpoint creation it was in progress; current-field mapping tests passed; expanding walk-forward stage was running; later challenger/classifier/report-artifact stages were pending. Recheck the live run before claiming results.
- Previous split-preserving H2H challenger diagnostics showed zero predicted draws against 765 actual draws in the holdout. Draw handling/calibration remains a major acceptance check. No promotion or merge to main.

## 5. Current cohort / release blockers
- Last recorded current cohort: 565 fixtures, 50 governed leagues; fixture ID, Team State and FootyStats identity/provenance checks passed in the persisted source generation.
- That generation was generated 3 December and was already beyond the 90-minute freshness ceiling by the 4 December watchdog. It also contained 13 past-kickoff fixtures at the watchdog check. New export remains blocked until an authorized refresh path creates a fresh exact-period generation.
- Provider-side reconciliation: 629 provider records versus 565 governed fixtures; 565 exact matches and 64 additional provider-side records. The current unmatched-fixture classification workflow checked the wrong population and returned zero unmatched governed rows; the 64 provider-only rows remain unclassified.
- Seven independently verified actual results were reported in the latest 4 December actuals audit; the remaining cohort actuals require completion and verification.
- Latest green 50-league source validation Run #87 used 7–21 November 2026 and reported zero fixtures in that historical window. It is not evidence of current 4–16 December cohort validation.
- The main-branch workbook builder includes Last-3 mapping and the separate TFSI Research sheet, but the main builder at the time of this checkpoint does not yet include JI:JN. The isolated research branch has the six-field admission mapping and append contract; do not merge/promote until historical research passes and exact current-cohort sidecar admission is verified.

## 6. Automation instructions
The saved Oracle OMI Build & Forecast V3 and OMI 274-Column QA & Calibration V3 prompts have been updated to explicitly require Last-3 fields, TFSI, LTSS separation, JI:JN, all market backtest metrics, H2H matched-cohort testing, actuals/immutability and the 30-vs-50 league coverage distinction. Both tasks remain paused pending source freshness and safe workbook prerequisites. Oracle Signal & Forecast Validation V3 remains active at hourly :20.

## 7. Next execution order
1. Obtain authorized exact-period source refresh and fresh 50-league cohort (no provider credit spend before the agreed cap).
2. Correct the provider-side 64 excess-record classification.
3. Complete six-field Run #27, inspect 1X2 draw recall/calibration and LOW/HIGH diagnostics, then continue research fixes in the isolated branch.
4. Implement and run a dedicated chronological TFSI backtest on recoverable pre-match historical records.
5. Recover and verify the exact LTSS V1.1 code/window calibration before any numeric legacy LTSS population.
6. Integrate JI:JN only after research gates; otherwise retain six explicit unavailable states in the report.
7. Build a fresh same-generation 274-column workbook with Last-3, TFSI Research and all backtest evidence tabs; run independent cell-level QA, exact Fixture-ID/hash parity, formula/output tests and A:ET immutability.
8. Publish only the verified artifact with run ID and checksum. Keep analysis-only and research-only outputs distinct from production certification.

**Release decision at this checkpoint: FAIL-CLOSED.** No current-period workbook is certified or betting-eligible.

## 8. Continuation checkpoint — 4 December 2026, 20:56 SAST

This section supersedes older status statements above where they conflict.

### 8.1 Main workbook builder now targets 274 CURRENT columns
- Canonical Market Intelligence schema remains 264 columns; its protected A:ET surface is unchanged.
- Market Intelligence CURRENT now targets 274 columns: the 264 canonical fields, original FootyStats potential fields JE:JH, and six research fields JI:JN.
- CURRENT_MI_APPEND_V1.json is now version CURRENT_MI_APPEND_V1.1; JE:JH order and definitions remain unchanged, and JI:JN are append-only.
- JI:JN are mapped via scripts/master_omi_research_forecast_fields.py. They are derived from one normalized joint scoreline probability matrix, not independently fabricated.
- Numeric admission requires: exact 50-league cohort period and hashes, the complete same-generation Fixture-ID set, approved result-source trust policy, explicit research admission, model/training cutoff metadata, matching fixture/team/season/kickoff identities, strict order training cutoff < feature cutoff <= forecast as-of < kickoff, valid normalized scoreline probability mass, and research-only status.
- If no sidecar or any admission check fails, all six fields carry explicit UNAVAILABLE reason text. No effect on Oracle V1.6 or betting eligibility.
- Builder now creates Research Forecast QA with per-field usable/unavailable/blank counts and a Backtest Evidence worksheet. The latter reads an audited snapshot from reports/master_omi/research_backtest_snapshot.json; until that file is added, the sheet explicitly records that backtest evidence is not attached.
- TFSI Research worksheet now reads its backtest status from that same evidence snapshot, rather than being permanently hard-coded as unbacktested.

### 8.2 Regression evidence
- [JI:JN append-only contract tests](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47423465467) — SUCCESS. Builder and mapper compile, scoreline consistency tests pass, canonical 264-column schema remains unchanged and the overlay validates at 274 columns.
- [Full locked snapshot alignment tests](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47423250392) — SUCCESS. Includes H2H, history, Last-X, rebuild, builder, market potential, team-strength and column-contract tests.
- The three earlier failures (Runs 47422926268, 47422956555 and 47423139436) were the old hard-coded JH endpoint assertion. That test has been updated to preserve JE:JH and assert the six new JI:JN additions. The subsequent full regression run passed.
- Main scripts/build_master_omi_current.py syntax compilation and all six new JI:JN tests passed in the contract-test workflow. Fresh full workbook export has not been run because source freshness is failed.

### 8.3 Provider reconciliation — 64 excess rows correctly classified
The original "64 additional records" were not missing governed fixtures:
- Governed fixtures: 565.
- Provider raw rows retrieved: 629.
- Unique provider Fixture IDs: 565.
- Exact governed matches: 565.
- Unmatched governed fixtures: 0.
- Aggregate provider excess: 64 rows.

The old workflow searched for unmatched governed fixtures, which were zero, and could invoke a paid provider league-list endpoint. It has been replaced with an offline-only persisted-evidence classifier, no API credential, no provider calls and no credit spend.

- [Offline provider duplicate reconciliation](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47422444329) — SUCCESS.
- Result: AGGREGATE_CLASSIFIED_RAW_LINEAGE_LIMITED; 565 exact matches, 64 excess provider rows, zero unmatched governed fixtures.
- Critical limitation: the raw 629-row provider response was not retained. The producer describes duplicate current rows as identical across identity-bearing fields, but the duplicate raw rows/IDs are not persisted. The 64 are therefore classified at aggregate count only; do not invent 64 individual fixture IDs or delete data based on guesses.

### 8.4 Six-field and TFSI research
- Successful earlier repaired 6-field workflow: [Run 47417221040](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47417221040). This confirmed the independent 1X2 odds parser no longer crashes; mapping tests passed and its research artifact was uploaded.
- That run's 1X2 challenger still predicted almost no draws (one draw on a 2,306-row odds-valid holdout) and had zero draw recall after probability-class selection; odds snapshots are not independently timestamp-certified and remain exploratory only.
- The V0.4 scoreline challenger improves several holdout metrics against a league-only baseline but is not admissible for JI:JN or V1.6; draw prediction/recall remains a material defect.
- The independent LOW/HIGH classifier did not improve on the joint scoreline PMF baseline in overall accuracy/Brier/log loss; retain the PMF approach as the stronger current research candidate, subject to full review.
- A separate chronological TFSI_V1.0 historical backtest was added to the research branch. It replays the locked 0–100 formula, uses same-league 730-day H2H, builds all same-date features before adding that date's results, reports holdout direction/association and compares against a Last-5 PPG baseline. It requires a unique immutable match_id for every historical row and fails closed on duplicate IDs/fixture keys.
- TFSI backtest script: research/six_field_forecasting/run_tfsi_v1_historical_backtest.py; tests: tests/test_tfsi_v1_backtest_contract.py.
- Latest full six-field/TFSI workflow: [Run 47423376846](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47423376846), research branch research/omi-six-field-forecast-v0-1-20261203, head b716c91be9e63c4bd57d26cc9186657af3f083cf. At checkpoint, it is pending/in progress; no TFSI metrics are claimed yet.
- Historical evidence remains 11,128 clean matches across 30 league codes; it is not 50-league historical validation.

### 8.5 Remaining hard release gates
1. Source cohort generated 3 December remains beyond the 90-minute freshness ceiling and includes past-kickoff fixtures. No current workbook export or report release is authorized until a new exact 4–16 December generation is refreshed and independently reconciled.
2. Provider API calls/credits remain unapproved; the user has not supplied an exact credit/quota ceiling. No provider calls have been made by the new duplicate reconciliation.
3. JI:JN can be structurally present, but numeric outputs remain unavailable until an approved sidecar satisfying the stricter admission checks exists.
4. TFSI historical backtest must finish and its audited summary must be committed to reports/master_omi/research_backtest_snapshot.json before the workbook can show numeric backtest evidence and update its status.
5. Legacy LTSS V1.1 IR:JD remains explicitly blocked until the exact historic attack/defence and league-window calculations are recovered and independently validated. TFSI 0–100 is not a substitute for LTSS 50–150.
6. Fresh export then requires full 274-column direct comparison, exact current Fixture-ID parity, source provenance and arithmetic QA, OMI REBUILD parity, immutable A:ET comparison, Research Forecast QA and Backtest Evidence certification.

**Release remains FAIL-CLOSED.** The 274-column contract and its regression tests are now implemented; the refreshed current data, numeric research admission, TFSI evidence attachment and final workbook certification remain outstanding.


## 9. TFSI V1.0 backtest completed — paired evidence and league breakdown (4 Dec 2026)

This section supersedes Section 8.4's statement that TFSI was pending.

### Standalone historical backtest
- Workflow [Run 47424527490 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424527490).
- Research branch: research/omi-six-field-forecast-v0-1-20261203.
- Commit: 54c3b98928acab76d9dc40f6262d0e00cd3cd664.
- Artifact: [TFSI-V1.0-Chronological-Historical-Backtest](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424527490/artifacts/15890003831).
- Historical source: 11,304 raw rows; 11,128 clean unique matches; 11,128 unique immutable match IDs; 30 league codes; 21 Mar 2025–20 Sep 2026.
- Validation: 1 Jun 2025–31 Mar 2026; untouched holdout: 1 Apr–20 Sep 2026.
- Strict chronological same-date feature batching; 0 duplicate match IDs; 0 invalid/missing match IDs; 116 invalid score rows and 60 invalid team-name rows excluded.
- The backtest replays the locked TFSI V1.0 weighting and reliability convention. Historical team histories are grouped by league code and mechanically normalized team labels; this archive does not contain the provider team-ID lineage used in current-generation input. This is a known identity limitation, despite unique historical match IDs and no fuzzy alias matching.

### Untouched holdout result
- 2,854 holdout fixtures; both-team numeric TFSI available for 2,531 (88.68% coverage).
- 1,857 decisive fixtures were used for directional accuracy; 674 draws in the scored cohort are excluded from this direction metric. TFSI does not predict draws.
- TFSI directional accuracy: **60.90%**.
- Last-5 PPG directional baseline: **58.54%**.
- Paired lift: **+2.37 percentage points**.
- Paired-bootstrap 95% CI: **+0.86 to +3.82 pp**.
- Exact McNemar p-value: **0.00228**.
- TFSI-only correct: 122; Last-5-only correct: 78 (on the same 1,857 decisive fixtures).
- Holdout home-win AUC 0.6186; away-win AUC 0.6260; score-difference vs actual goal-difference Pearson 0.2506 / Spearman 0.2457.

**Interpretation:** This is evidence that the TFSI descriptive strength difference adds directional discrimination over Last-5 PPG alone on this specific untouched historical holdout. It is not a calibrated HOME/DRAW/AWAY probability, does not measure draw prediction, does not establish betting value, and does not authorize production promotion. Current TFSI remains research-only.

### Per-league and strength-band results
The artifact contains:
- 23 league scorecards with at least 30 holdout fixtures, including numeric coverage, decisive sample N, directional accuracy, 95% CI, Last-5 PPG baseline, paired directional lift and correlation diagnostics.
- Eight home-minus-away TFSI difference bands with observed home/draw/away frequencies and mean goal difference.
- League performance is heterogeneous. Examples of negative directional lift versus Last-5 PPG include AUT (-4.69 pp), B1 (-1.03 pp), E2 (-1.00 pp), F2 (-4.41 pp), SWZ (-1.37 pp) and T1 (-4.94 pp). Do not deploy one global interpretation as though every league benefits.

### Report integration
- The main snapshot reports/master_omi/research_backtest_snapshot.json now stores the TFSI pooled metrics, paired significance, all 23 league holdout rows, all eight strength bands, source commit/run and artifact ID.
- Snapshot commit: d735b71b73bdcc1eee116bbef90735782e6cee85.
- The main builder has two additional dedicated tabs: TFSI League Backtest and TFSI Strength Bands. Existing Backtest Evidence remains the pooled metric ledger.
- Main builder commit: 4d763fe11a3cb3b9b626521191cf8a5abee3d683.
- Added regression checks to confirm the builder includes those tabs and the snapshot includes the 23 league rows, eight bands and paired comparison. Current test run [47424824989](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424824989) is queued/running at this checkpoint.

### Governance status
- TFSI V1.0: **BACKTESTED_RESEARCH_ONLY** (not calibrated, not production, not betting eligible).
- Legacy LTSS V1.1 IR:JD remains separate, 50–150, and blocked until the exact locked calculation and league-window methodology are recovered and verified. Do not substitute TFSI.
- The recovered historical archive has 30 league codes, not 50. Never describe this as 50-league historical backtesting.
- The current 50-league reporting cohort remains stale; no current workbook export is authorized.

## 10. Live refresh audit and request-budget guard — 4 December 2026 late update

This section supersedes any earlier 90-minute freshness wording and any earlier request-budget assumptions.

### Exact-period source audit
- Locked reporting period remains `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 UTC inclusive; governed league universe remains 50.
- Current manifest `data/fixtures/governed_50league_current_manifest.json`: 565 fixture rows, 565 unique provider fixture IDs, 39 league/season IDs currently represented in the upcoming fixture rows, 36,330 historical season-match rows, generated at `2026-12-03T15:59:44.722528Z`.
- At the live audit time `2026-12-04T21:27:00Z`, the fixture spine was 29.45 hours old and 32 fixtures had already passed kickoff. The 50 league universe is still the selected control universe; only 39 league labels currently have fixtures in this particular period/snapshot.
- The current main-branch watchdog enforces a 60-minute maximum age (not 90 minutes), plus unique Fixture IDs, 50-league manifest identity, and no past kickoffs. The stale snapshot fails this gate.
- No current workbook export or report release may be made from this generation.

### Hard API request-budget protection
- The manual workflow `.github/workflows/oracle-50league-upcoming-mi-build.yml` now requires `max_api_requests` as an explicit numeric dispatch input (integer 1–5000; no default).
- The budget counts every outbound HTTP attempt, including retry attempts after HTTP 429; the workflow checks the ceiling before `urlopen`, stops fail-closed before any over-budget request, logs each request count and records `api_requests_used` plus `api_request_ceiling` in the refreshed manifest.
- A static contract test, `tests/test_footystats_request_budget_contract.py`, is executed before provider access. It passed on latest tested main commit `2aac036db30e905a920f48da488e02cf1fd139fb`: [Run 47429416991 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47429416991).
- Current fixture snapshot implies 13 date queries and 207 league-season/date team snapshots, plus league catalogue and paginated history retrieval. The provider's public API plan describes hourly request limits rather than a transparent per-call credit cost; do not equate requests with a proprietary credit balance without checking the account dashboard.
- The user has indicated that credits are plentiful, but an exact numeric maximum for this one dispatch has not yet been supplied. No paid provider call was initiated as part of this checkpoint. The workflow remains manual-dispatch only and must receive the exact locked dates and numeric request ceiling.
- On dispatch, use only 2026-12-04 through 2026-12-16. Do not use rolling dates or other repository.

### Release controls unchanged
- Keep the 274-column CURRENT schema, protected Market Intelligence A:ET, TFSI research-only status, JI:JN admission gates and LTSS separation unchanged.
- After a fresh generation, validate source/Team State/FootyStats exact Fixture-ID parity and hashes, all pre-kickoff timestamps, arithmetic, 274 headings/comments, REBUILD formulas/QA, backtest tabs, and direct A:ET cell comparison before releasing the XLSX.
- A fresh cohort refresh is the remaining operational blocker; no claim of a completed/current workbook is valid until the complete builder and artifact QA run succeeds.



### Operator approval — FootyStats refresh request ceiling confirmed
- User explicitly approved a maximum of **500 total HTTP request attempts** for the exact `OMI-2026-12-04_2026-12-16` refresh. Retries count toward the same 500 ceiling. If reached, the workflow must stop before the next request; do not auto-increase the ceiling.
- This approval supersedes the earlier outstanding numeric-cap question. A larger cap requires a new explicit user approval.
- The GitHub Actions integration available in this session exposes repository/file and run-inspection actions but no workflow-dispatch action. Therefore the manual workflow cannot be launched from this session; it must be started in GitHub Actions UI with `report_start_date=2026-12-04`, `report_end_date=2026-12-16`, and `max_api_requests=500`. This is an execution-interface limitation, not a request for further authorization.
