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
