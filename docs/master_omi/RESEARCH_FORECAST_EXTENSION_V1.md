# Master OMI Research Forecast Extension V1

**Date:** 2026-12-03  
**Status:** RESEARCH-ONLY SPECIFICATION — NOT ORACLE V1.6 PRODUCTION  
**Target workbook:** Master OMI / \`Market Intelligence CURRENT\`  
**Current surface:** 268 columns, A:JH  
**New append-only surface:** JI:JN (six fields)

## 1. Objective and guardrails

Build a reproducible, statistically testable forecast layer for (a) total goals, (b) 1X2 match outcome, and (c) low/high scoring profile. The layer must be generated for each weekly Master OMI fixture cohort and independently evaluated against verified actual results.

This is a research/challenger extension only. It must not change Oracle V1.6, its production probabilities, thresholds, market definitions, eligibility, or any existing Market Intelligence value. Preserve the canonical 264-column Market Intelligence sheet and the current 268-column Market Intelligence CURRENT surface A:JH byte/cell-for-cell. Append only JI:JN. No private-repository access, no provider API calls or paid credits, no fabricated values, no fuzzy identity joins, no zero-fill, no use of post-kickoff evidence.

The six columns must be present in every new workbook. When an individual fixture lacks eligible evidence, write an explicit semantic status such as \`UNAVAILABLE: INSUFFICIENT_PREMATCH_HISTORY\` rather than inventing a prediction.

## 2. Exact six-column contract

| Column | Heading | Definition |
|---|---|---|
| JI | Research Predicted Total Goals | Integer modal total-goals count from the model's full predictive distribution |
| JJ | Research Total Goals Probability % | Probability that total goals equal the JI modal count, expressed as a numeric percentage from 0 to 100 |
| JK | Research Predicted Match Outcome | Highest-probability outcome: HOME, DRAW, or AWAY |
| JL | Research Match Outcome Probability % | Probability assigned to the selected HOME/DRAW/AWAY outcome, numeric 0–100 |
| JM | Research Scoring Profile | LOW = 0–2 total goals; HIGH = 3+ total goals |
| JN | Research Scoring Profile Probability % | Probability assigned to the selected LOW/HIGH class, numeric 0–100 |

**Threshold:** LOW 0–2 / HIGH 3+ is the default O/U 2.5 boundary.  
**Probability is not historical accuracy.** JJ, JL and JN are per-fixture model probabilities. Historical accuracy, calibration and error metrics must be reported in separate backtest evidence, never written into these probability fields. Numeric percentages should be stored consistently as 0–100, with clear header comments explaining their meaning and research-only status.

## 3. Feature analysis and candidate inputs

The current sheet contains several useful, overlapping feature families. The model must test them empirically rather than assign arbitrary weights:

- **Recent team form:** Last-3 and Last-5 PPG, points, W/D/L, GF and GA; existing overall and venue Last-5 form.
- **Attack/defence:** home and away GF/M and GA/M; home-at-home and away-away PPG, GF/M and GA/M; sample sizes.
- **Goal environment:** league home/away/total goals, recent league scoring context, empirical team O1.5/O2.5/O3.5, BTTS, clean-sheet and failed-to-score rates.
- **H2H:** exact same-league fixture history, date, venue, goals and sample count. Test no-H2H, overall H2H, same-venue H2H and recency-weighted H2H as separate challengers. Small samples must be shrunk or excluded; H2H is not assumed predictive.
- **Relative strength:** use only a separately validated and correctly scaled score. Do not consume LTSS fields marked unavailable or insert TFSI 0–100 values into LTSS 50–150 fields.
- **xG:** existing HA/HB are team-season xG snapshots and are currently labelled research-only. They may be assessed as a separate feature ablation only where the historical training data has equivalent timestamped pre-kickoff xG. Do not substitute team-season xG for fixture xG or mix unmatched definitions.

A first candidate should prioritise robust score-derived features: league scoring prior/home advantage; home attack against away defensive concession; away attack against home defensive concession; rolling Last-3/Last-5/Last-10 goals and PPG; venue form; and sample-aware shrinkage. Test xG and H2H as incremental challenger feature sets.

## 4. Candidate statistical engine

Compare, at minimum:

1. League-only home/away scoring-rate baseline.
2. Shrunk attack-versus-defence expected-goals model.
3. Independent Poisson scoreline model.
4. Negative Binomial or other over-dispersion-aware goal model where diagnostics support it.
5. Dixon-Coles/low-score dependence adjustment as a challenger.
6. Logistic / gradient-boosting outcome models as challengers.
7. Ensemble only when rolling out-of-sample results support it.

Estimate separate home and away goal intensities (\`lambda_home\`, \`lambda_away\`) from strictly pre-kickoff features. Produce a joint scoreline distribution, then aggregate it:

- Total-goals distribution: sum scoreline probabilities by total goals. JI is the modal total and JJ is the probability mass at that total.
- 1X2: sum scoreline probabilities where home goals exceed, equal, or trail away goals. JK is the maximum-probability class and JL is its probability.
- LOW/HIGH: sum scoreline probabilities for total goals 0–2 and 3+. JM is the higher-probability class and JN is its probability.

Use a score grid with explicit tail accounting so probability mass sums to 1. Do not renormalise by silently dropping high-score tail probability. Calibrate probabilities using earlier chronological data only; calibration data must never overlap the final test window.

## 5. Historical validation and weekly recalibration

Use persisted public result archives only. The public historical experiment previously reported 75,102 valid unique matches across 27 league codes (2018-07-20 to 2026-10-18), with multiple chronological holdouts. In the currently persisted recovery package, the available match file contains 11,304 rows from 2025-03-21 to 2026-09-20 across 30 leagues. Verify which exact historical source files/artifacts are currently recoverable before relying on the larger sample. The recovered 11,304-row snapshot is marked RECOVERED_SNAPSHOT_NOT_CURRENT and is research evidence only.

Previously documented rolling baselines (research only):
- Total goals: MAE 1.3349 versus 1.3793 mean baseline; exact rounded total about 24.93%.
- 1X2: best accuracy 47.89% versus 43.29% most-common baseline; rolling windows approximately 46.19%, 48.45%, 47.45%.
- Over 2.5: best accuracy 57.55%; rolling windows 55.08%, 54.50%, 57.66%. Best recent window Brier 0.242452 and log loss 0.677813.
- A separate 30-fixture formula lab is too small to select a final model; its best simple formula had MAE 1.458 and exact rounded count 30%.

These are historical research baselines, not production Oracle performance and not an accuracy guarantee.

Run date-ordered, walk-forward out-of-sample tests; all fixtures on the same date must be feature-built before that date's results are added to team histories. Keep a strict training cutoff before every test window. Compare a simple baseline with form-only, form-plus-H2H, venue-aware, xG-eligible and all-feature candidates. Never use random splits or future rows.

Minimum outputs:
- Goals: MAE, RMSE, bias, exact modal-count hit rate, within-one-goal rate, multiclass log loss/Brier or Ranked Probability Score.
- 1X2: accuracy, balanced accuracy, per-class recall, multiclass Brier, log loss and calibration.
- LOW/HIGH: accuracy, balanced accuracy, Brier, log loss, ECE/reliability.
- All targets: pooled and per-league sample sizes, coverage, confidence intervals, probability bands, baseline comparison, missingness and rejected-row counts.

Recalibrate weekly after verified actuals become available. Preserve the original pre-match forecast, its model version, training cutoff, data hashes and predicted probabilities. Do not overwrite an issued forecast with a retrospectively recalculated one. Create a new model version after each accepted recalibration and compare it against the prior version on a later untouched holdout.

## 6. Admission / release gates

A model must not populate numeric production-like probabilities merely because it fits. It must beat the relevant baseline on appropriate out-of-sample probability metrics over multiple chronological windows, maintain acceptable calibration, show no material deterioration by league, pass PIT/identity tests, and have adequate effective sample size. If evidence is inadequate, keep the six fields present but populate them with an explicit research-unavailable status; continue the backtest and do not claim calibration.

Do not use a fixed accuracy target such as 90% as an optimisation objective. Avoid overfitting and base-rate traps. A higher hit rate on a common event does not prove better probabilities or betting value. No production promotion or betting eligibility is granted by this specification.

## 7. Required audit evidence

For every generation record: model ID/version; code commit; report period; training data cutoff; source names and snapshot hashes; training/validation/test dates and counts; league coverage; feature list and per-fixture evidence coverage; exact Fixture-ID set/hash; team-side identity; PIT timestamps; calibration method; distribution probability-mass check; output coverage; metric tables; confidence intervals; exclusions; and explicit research-only status.

Independent Signal Validation and Column QA must inspect the actual exported workbook, not only sidecar CSVs. Verify exact Fixture-ID parity, the 274-column ordered surface, all six header comments, allowed categories, numeric probability bounds, no unexplained blanks/errors, same-generation hashes, and unchanged A:JH/A:ET.
