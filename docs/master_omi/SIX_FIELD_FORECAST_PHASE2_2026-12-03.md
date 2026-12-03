# Six-field OMI forecast — Phase 2 feature ablation

**Date:** 2026-12-03  
**Status:** RESEARCH ONLY / NOT PROMOTED  
**Research candidate:** `RESEARCH_SCORELINE_POISSON_V0.2-CHALLENGER`

## Purpose

Test whether recent total-goal environment and team PPG can improve the scoreline matrix, and whether a small sample-shrunk H2H adjustment improves 1X2 probabilities without distorting expected total goals.

## Data and test controls

Uses the same exact archive and same exclusions recorded in `SIX_FIELD_FORECAST_RESEARCH_2026-12-03.md`:
- 11,130 valid unique matches from 21 March 2025 to 20 September 2026.
- 116 invalid-score rows and 58 unreliable team-identity rows excluded.
- 9,017 chronological out-of-sample forecasts from 1 June 2025 across 63 weekly date folds and 27 leagues.
- Strict prior-date features; every fixture on a UTC date was forecast before same-day results updated the history.

Source trust remains **RESEARCH ONLY** under `docs/oracle-result-source-trust-policy-research-only-2026-10-21.md`. No independent, versioned result-source allowlist is yet approved, so these are exploratory archive experiments, not certified/verified historical Oracle accuracy.

## Feature definitions tested

- `VENUE_BASE`: venue-specific home/away attack and defence rates shrunk towards the league's rolling home/away scoring means.
- `TOTAL40`: blend 60% venue-based total intensity with 40% shrunk recent total-goal environment. Recent total environment combines each team's last-five overall and venue-specific total goals, shrunk to the league total.
- `PPG20`: adjust the home/away share of the scoreline matrix by blending 80% base venue-derived home share with 20% recent team PPG share. PPG uses a weighted last-3/last-5/last-10 form signal (50%/30%/20%) for this experiment.
- `H2H10`: add a small sample-shrunk H2H directional share adjustment, capped at 10%; preserve total expected goals. H2H is used only for exact same-league normalized team pairs, current-home perspective, and prior meetings.
- Shots-on-target (SOT) adjustment was also tested and rejected in this pass because it worsened goal-distribution and LOW/HIGH metrics.

The candidate scoreline model remains an independent-Poisson matrix. JI, JJ, JK, JL, JM and JN are all derived from the same coherent distribution, not separate standalone formulas.

## H2H sample availability

Among 9,017 out-of-sample fixtures:
- 6,104 (54.84%) had at least one prior exact-pair H2H in the available archive.
- 2,423 had at least two prior meetings.
- Mean prior H2H count where present: 1.57.

This is a low historical meeting count in this archive window; H2H must remain sample-aware and cannot dominate the model.

## Results

| Candidate | 1X2 accuracy | 1X2 Brier | 1X2 log loss | Exact total modal hit | Expected total MAE | Total log loss | Total RPS | LOW/HIGH accuracy | LOW/HIGH Brier | LOW/HIGH log loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Venue base | 45.33% | 0.63866 | 1.05910 | 23.31% | 1.30682 | 1.87541 | 0.04104 | 52.86% | 0.24945 | 0.69207 |
| Recent total 40% + PPG 10% | 45.53% | 0.63565 | 1.05483 | 23.31% | 1.30521 | 1.87338 | 0.04095 | 53.30% | 0.24864 | 0.69039 |
| Recent total 40% + PPG 20% | 45.55% | 0.63479 | 1.05351 | 23.31% | 1.30521 | 1.87338 | 0.04095 | 53.30% | 0.24864 | 0.69039 |
| Recent total 40% + PPG 30% | 45.78% | 0.63595 | 1.05498 | 23.31% | 1.30521 | 1.87338 | 0.04095 | 53.30% | 0.24864 | 0.69039 |
| Recent total 40% + PPG 20% + H2H 10% | **45.69%** | **0.63390** | **1.05228** | 23.31% | 1.30521 | 1.87338 | 0.04095 | 53.30% | 0.24864 | 0.69039 |
| Recent total 40% + SOT 10% + H2H/PPG | 45.39% | 0.63579 | 1.05510 | 23.20% | 1.30585 | 1.87846 | 0.04117 | 52.63% | 0.25056 | 0.69441 |

### Interpretation

- The recent-total environment blend modestly improved total-goal expected-value error, total distribution log loss/RPS, and LOW/HIGH probability metrics.
- The PPG share adjustment modestly improved 1X2 Brier/log loss; larger PPG weighting (30%) raised raw accuracy slightly but did not improve Brier/log loss versus 20%.
- The small H2H share modifier improved 1X2 Brier/log loss modestly on this sample while keeping total-goal probabilities unchanged. The effect is small and the H2H sample is thin.
- SOT adjustment worsened total-goal distribution and LOW/HIGH probability quality; do not include it in the next challenger without new evidence.
- No candidate has demonstrated a large lift, a stable per-league gain, or reliable accuracy high enough for production use.

## Decision

**No final weights selected. No JI:JN workbook release yet.**

The combined candidate is a provisional research challenger only. Since the weight grid was inspected on the same historical OOS period, these figures cannot be treated as an untouched final holdout. A true prospective holdout is required:
1. Generate and persist immutable forecasts with timestamps and source/feature hashes before kickoff.
2. Settle only against an independently approved, exact-identity result source.
3. Accumulate weekly samples and compare Brier/log loss/RPS and accuracy with the baseline.
4. Recalibrate using only earlier completed weeks.
5. Promote only after repeated OOS lift and independent validation.

## Data boundary / future source coverage

The repository's separate `database/current_matches.csv` includes 2,170 finished FootyStats rows dated 2026-09-30 to 2026-11-29 across 36 league names. Its source reconciliation currently labels independent agreement as UNVERIFIED, and its league/team identity bridge to the older `league_code` archive is not yet proven. Do not merge these rows into this backtest until raw snapshot provenance, an independent source allowlist, exact league/team/fixture reconciliation, duplicate/conflict checks and chronology pass.

A prior larger 75,102-match experiment is documented in the repository, but its original artifact is no longer available in the current repository. It is background evidence only; do not report it as re-run.

## Workbook governance

- Preserve canonical `Market Intelligence` (264 columns) and A:ET unchanged.
- Preserve every current-sheet position through JH.
- JI:JN may be appended only after a controlled research build; all six values must be derived from a single normalized distribution.
- Keep fields `RESEARCH_ONLY`, `EXPERIMENTAL`, `PRODUCTION_CERTIFIED=NO`, `BETTING_ELIGIBLE=NO`.
- Missing or unsupported team/league history must produce explicit `UNAVAILABLE/UNCALIBRATED`, never fabricated zero or guessed probabilities.
- Do not change Oracle V1.6 logic, probabilities, thresholds or eligibility.
