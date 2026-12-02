# Team Form Strength Index (TFSI) V1.0

**Status:** Experimental descriptive indicator; not yet historically backtested or calibrated.  
**Introduced:** 2 December 2026  
**Scope:** Market Intelligence CURRENT only. This is not Oracle V1.6 production logic.

## Purpose

Provide a compact, fixture-specific comparison of the home and away teams' recent performance on a common 0–100 scale. A higher score means the available pre-kickoff evidence is stronger under this defined scoring convention. The score is not a probability of winning, a bookmaker price, or an assurance the higher-scoring team will win.

## Formula

For each team, calculate the following components:

| Component | Nominal weight | Normalisation |
|---|---:|---|
| Last-5 points per game | 30% | PPG / 3 × 100 |
| Last-3 points per game | 20% | PPG / 3 × 100 |
| Last-5 goal balance | 20% | 50 + 25 × clip(GF/M − GA/M, −2, +2) |
| Side-specific venue PPG | 20% | PPG / 3 × 100 |
| Same-league H2H points share | 10% | (team wins + 0.5 × draws) / verified meetings × 100; only when N ≥ 3 |

The home team's venue component uses home-at-home performance. The away team's venue component uses away-away performance. H2H wins/draws are oriented to the current fixture's home and away team IDs and are admitted only for exact same-league provider fixture IDs, with a strictly pre-kickoff history cut-off. The H2H history source is limited to the two-year window supplied by the governed H2H layer.

The Last-3 component is deliberately a recent-momentum overlay on the Last-5 component, and the goal-balance component reuses Last-5 evidence. These inputs overlap and must not be interpreted as statistically independent evidence.

## Missing evidence and coverage

A component is included only when its sample, exact source Fixture IDs, provider/team identity and cutoff are valid and strictly before the target kickoff. H2H is excluded when fewer than three verified meetings exist. Venue evidence is excluded if fewer than three exact venue matches are present. Invalid or post-kickoff evidence is never used.

Available component weights are renormalised to produce the 0–100 score. The existing TEAM_SCORE_CONFIDENCE field represents the nominal evidence-weight coverage available (0–100), not statistical confidence, a probability or calibration quality. The score status is FULL only when 100% of nominal evidence weight is represented; otherwise it is PARTIAL. If either side lacks verified Last-3 or Last-5 core form, both-team comparison status is fail-closed.

Difference = Home Team Score − Away Team Score. Positive means the home team has the stronger TFSI score; negative means the away team has the stronger TFSI score.

## Workbook placement — corrected 2 December 2026

TFSI_V1.0 is written to a separate `TFSI Research` worksheet in the current report export. Its fields are:
- Fixture ID, date, league and fixture identity
- Home TFSI (0–100), Away TFSI (0–100), and Home minus Away
- Score status, evidence-weight coverage and as-of timestamp
- Method/version note, backtest status, Oracle V1.6 use and betting eligibility

The worksheet is generated for the current fixture set and is explicitly research-only. It does not alter any Market Intelligence CURRENT headings, comments, order or positions.

**Important legacy-field boundary:** IR:JD retain the existing locked LTSS_V1.1 semantics on a 50–150 league-relative scale. TFSI_V1.0 is 0–100 and has a different formula, calibration status and interpretation. It is therefore not written into IR:JD. Those legacy LTSS cells remain explicitly unavailable/blocked until the authoritative LTSS_V1.1 source, league calibration-window mapping and approved calculation are recovered and verified. Do not convert or rescale TFSI values to make them appear as LTSS.

The four FootyStats Match Details potential fields remain a separate append-only block at JE:JH. They remain provider potential indicators, not Oracle probabilities.

## Governance and validation

- TFSI does not alter Oracle V1.6 probabilities, thresholds, eligibility, calibration or production decisions.
- TFSI must not populate production/betting market columns or turn a NO BET / unavailable row into an eligible prediction.
- TFSI V1.0 is exploratory until historical backtesting tests whether score differences discriminate match outcomes and whether calibration or league-specific scaling is required.
- Any later methodology change requires a new version, documented backtest and approval. Do not silently change weights during a production report run.
