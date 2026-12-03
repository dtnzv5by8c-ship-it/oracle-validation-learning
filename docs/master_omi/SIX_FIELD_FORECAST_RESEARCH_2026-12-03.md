# Six-field OMI research forecast — initial walk-forward checkpoint

**Date:** 2026-12-03  
**Status:** RESEARCH ONLY / NOT PROMOTED  
**Model:** `RESEARCH_SCORELINE_POISSON_V0.1`  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning`  
**Base HEAD:** `a3f0e784100e7309ed9f23d203a16645e6d0dd78`

## Objective

Research the proposed six append-only outputs for `Market Intelligence CURRENT`:

| Column | Field | Definition |
|---|---|---|
| JI | Research Predicted Total Goals | Modal exact total-goals value from a normalized scoreline matrix |
| JJ | Research Total Goals Probability % | Probability assigned to JI |
| JK | Research Predicted Match Outcome | HOME_WIN / DRAW / AWAY_WIN argmax |
| JL | Research Match Outcome Probability % | Probability assigned to JK |
| JM | Research Scoring Profile | LOW = 0–2 goals; HIGH = 3+ goals |
| JN | Research Scoring Profile Probability % | Probability assigned to JM |

The six values are research forecasts, not realized accuracy, not Oracle V1.6 output, and not betting eligibility.

## Historical data and controls

Source: `recovery/master_omi_source/2026-11-14/matches.csv` (blob SHA `44bdf259104e366ca43c9a15c16152825733fc71`).

- Source rows: 11,304
- Source date range: 2025-03-21 to 2026-09-20
- Valid unique matches after quality controls: 11,130
- Excluded: 116 invalid/unplausible score rows; 58 unreliable team-identity rows
- Historical league codes represented: 30
- Out-of-sample leagues with sufficient test coverage: 27
- Walk-forward test start: 2025-06-01
- Scored forecasts: 9,017
- Weekly folds: 63

Controls:
- Chronological expanding state; every forecast used only strictly earlier-dated match results.
- All fixtures on the same UTC date were forecast before any same-date result entered team/league/H2H state.
- Exact league/team string identity only after normalizing case, diacritics and kickoff prefixes. No fuzzy aliasing.
- The old archive's odds columns do not contain a separately verifiable point-in-time capture timestamp; bookmaker odds were excluded.
- Historical xG is not present in this archive and was excluded.
- No current/future result, post-kickoff statistic or outcome was used to form a historical feature.

The archive supports only 30 league codes, not the complete current 50-league universe. Do not represent this as 50-league historical validation.

## Initial candidate models

Transparent independent-Poisson scoreline candidates were compared:
1. `league_baseline`: rolling league home/away scoring rates.
2. `recent_form`: league rates adjusted by shrunk team last-five goals-for/goals-against rates.
3. `venue_form`: league rates adjusted by shrunk home-team home and away-team away scoring/conceding rates.
4. `venue_form_h2h`: venue/form model with a sample-shrunk H2H score component (maximum blend weight 25%).

The scoreline matrix generated mutually exclusive HOME/DRAW/AWAY probabilities, a total-goals distribution, and the LOW/HIGH partition. LOW/HIGH probabilities were derived from total-goal mass at 2.5, not calculated independently.

## Pooled out-of-sample results

All percentages are from the same 9,017 held-out forecasts. Accuracy is reported separately from predicted probability.

| Candidate | 1X2 accuracy | 1X2 balanced accuracy | 1X2 multiclass Brier | 1X2 log loss | Exact modal total hit | Expected-total MAE | Total distribution log loss | Total RPS | LOW/HIGH accuracy | LOW/HIGH Brier | LOW/HIGH log loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| League baseline | 43.06% | 33.30% | 0.65275 | 1.07813 | 23.60% | 1.30769 | 1.87227 | 0.04089 | 52.61% | 0.24792 | 0.68892 |
| Recent form | 45.18% | 39.15% | 0.63832 | 1.05846 | 23.30% | 1.30794 | 1.87738 | 0.04110 | 53.24% | 0.24947 | 0.69216 |
| Venue form | 45.33% | 37.57% | 0.63867 | 1.05911 | 23.30% | 1.30683 | 1.87541 | 0.04104 | 52.86% | 0.24945 | 0.69208 |
| Venue + H2H | **46.48%** | **39.61%** | **0.63365** | **1.05218** | 23.18% | 1.30684 | 1.87581 | 0.04104 | 52.80% | 0.24949 | 0.69220 |

### Interpretation

- Venue + H2H improves pooled 1X2 accuracy by about 3.42 percentage points versus the league baseline and improves the 1X2 Brier/log-loss scores.
- That does not establish statistical significance or robust improvement in every league/week; league and week dispersion still need deeper assessment.
- The same candidate does not improve exact modal-total hit rate, total distribution log loss or total RPS versus the league baseline.
- LOW/HIGH accuracy is only marginally higher under some variants, while LOW/HIGH Brier/log loss are worse than the baseline.
- Therefore no single candidate is approved as the final six-field model from this experiment.

## First development decision

Continue research; do not promote V0.1.

Next experiment:
1. Retain the venue/form goal-total intensity as a candidate.
2. Test H2H only as a directional home-vs-away allocation adjustment while holding expected total goals fixed. This tests whether H2H can improve 1X2 without contaminating total-goals calibration.
3. Add historical Last-3/5/10 PPG, goal difference, shots and shots-on-target from prior matches; test each feature family by ablation.
4. Test shrinkage strength and recent/venue blend using a validation period, then preserve a later untouched holdout.
5. Test Dixon-Coles low-score correction and compare against independent Poisson.
6. Calibrate only using earlier completed folds; retain calibration only when OOS Brier/log-loss/ECE improve.
7. Produce per-week and per-league confidence intervals, probability reliability, total-goals RPS, 1X2 multiclass Brier/log loss, LOW/HIGH Brier/log loss and explicit coverage.

## Workbook and production boundary

- Do not alter canonical `Market Intelligence` or any existing position through JH in `Market Intelligence CURRENT`.
- Do not insert, delete, rename, move or reorder A:ET or the existing 268 CURRENT columns.
- Append JI:JN only after model-selection and validation gates; use explicit UNCALIBRATED/UNAVAILABLE statuses when evidence is insufficient.
- The canonical A:ET comparison must pass.
- Keep all six fields `RESEARCH_ONLY`, `EXPERIMENTAL`, `PRODUCTION_CERTIFIED=NO`, `BETTING_ELIGIBLE=NO`.
- Do not modify Oracle V1.6 production logic, probabilities or risk/betting eligibility.

## Completion status

This checkpoint records the first empirical result and data limitations. It is not a final model, not a workbook release, and not a production certificate.
