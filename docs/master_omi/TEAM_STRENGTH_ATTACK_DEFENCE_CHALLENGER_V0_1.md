# Team Attack / Defence Strength Index Challenger — TADSI V0.1

**Status:** New experimental research candidate. Not historically backtested. Not production approved. Not betting eligible.  
**Introduced:** 5 December 2026  
**Scope:** Separate supporting worksheet for the current Master OMI cohort.  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning` only.

## 1. Purpose and separation

TADSI V0.1 is an independently named, transparent research challenger to help inspect team attack, defence and overall strength when the legacy LTSS V1.1 source package is unavailable.

It is not a reconstruction or replacement of LTSS V1.1. It is not TFSI V1.0. It is not a match outcome probability, bookmaker probability, Oracle V1.6 output or betting signal.

The existing Market Intelligence CURRENT IR:JD contract retains its locked LTSS V1.1 meaning and 50–150 scale. This implementation does not write to IR:JD, does not change any Market Intelligence CURRENT values/headings/comments, does not change A:ET and does not change Oracle V1.6 logic.

TADSI is written only to the separate `Team Strength Challenger` worksheet, with a separate `Team Strength Challenger QA` coverage sheet.

## 2. Approved current-source inputs

No FootyStats/API request is made. The calculation uses existing persisted current-cohort evidence:

- Exact current Fixture ID, home/away provider Team IDs and league-season ID.
- Overall Last-5 PPG, GF/M, GA/M, W/D/L form, five source Fixture IDs and side-specific Last-5 cutoff.
- Home-at-home / away-away Last-5 GF/M and GA/M, sample N, source Fixture IDs and venue cutoff.
- Same-league rolling two-year home-goals and away-goals baselines from the persisted FootyStats league-matches history.
- Baseline match IDs, two-year start/end and actual retrieval timestamp.

Source lineage must match the current fixture's exact fixture/team/season identity. Every Team State cutoff, history retrieval, venue cutoff, two-year baseline boundary and actual baseline retrieval must be timezone-aware and strictly pre-kickoff (the two-year window end is an exclusive boundary and may equal kickoff). The league history source must be the governed FootyStats exact provider league/team/match ID source.

## 3. Admission rules

A fixture-side calculation is admitted only when:

1. Fixture, intelligence and Team State rows have exact identical Fixture ID, home/away team names, provider home/away IDs and league-season ID.
2. The five Last-5 form tokens are valid W/D/L values; source Fixture IDs are five unique IDs; stored points equal recomputed 3/1/0 points; PPG equals points / 5.
3. Last-5 GF/M and GA/M are finite and non-negative. Last-5 and shared source cutoffs are strictly before kickoff.
4. Venue inputs are an optional enhancement. Include them only when venue sample N is between 3 and 5 inclusive, exactly N unique source Fixture IDs are present, venue GF/M and GA/M are finite/non-negative, and the venue cutoff is strictly before kickoff. If any of those checks fails, exclude the venue component and use the validated overall Last-5 GF/M and GA/M only. Record the original venue values, sample, IDs, cutoff, exclusion reason and zero venue weight in the research sheet.
5. Same-league two-year baseline has at least 30 unique match IDs, positive home and away goal averages, an exact governed source label, a valid two-year window ending no later than kickoff and actual retrieval before kickoff.

If a mandatory Last-5 or league-baseline input fails, the relevant score is explicitly unavailable with a reason. Failure of optional venue evidence reduces coverage and changes status to PARTIAL; it does not discard otherwise-valid Last-5 scoring. No value is zero-filled, name-matched fuzzily, borrowed from another league, or backfilled with post-kickoff data.

## 4. Formula — experimental V0.1

For each side:

`venue_weight = 0.40 × min(venue_sample_N / 5, 1)` only when the full venue admission checks pass; otherwise `venue_weight = 0`.

`blended_GF/M = (0.60 × overall_Last5_GF/M + venue_weight × venue_GF/M) / (0.60 + venue_weight)` (when venue weight is zero, this equals overall Last-5 GF/M).

`blended_GA/M = (0.60 × overall_Last5_GA/M + venue_weight × venue_GA/M) / (0.60 + venue_weight)` (when venue weight is zero, this equals overall Last-5 GA/M).

Attack and defence are measured against the corresponding league home/away scoring baseline:

- Home attack baseline = same-league two-year **home** goals per match.
- Away attack baseline = same-league two-year **away** goals per match.
- Home defence concession baseline = same-league two-year **away** goals per match.
- Away defence concession baseline = same-league two-year **home** goals per match.

`Attack Index = clip(50 × blended_GF/M / attack_baseline, 0, 100)`

`Defence Index = clip(50 × defence_concession_baseline / blended_GA/M, 0, 100)`

If validated blended GA/M is exactly zero, the defence score is capped at 100.

`Form Index = clip(100 × Last5_PPG / 3, 0, 100)`

`Overall Index = 0.40 × Attack Index + 0.40 × Defence Index + 0.20 × Form Index`

`Home minus Away = Home Overall Index − Away Overall Index`

Interpretation: 50 is the relevant league scoring baseline for attack/defence components. Higher defence index means lower goals conceded relative to the opponent-side league scoring baseline. Overall is a descriptive index on a 0–100 scale. The 60/40 blend and 40/40/20 composite are candidate research weights; they are not calibrated or statistically approved.

Input coverage is reported separately as `60 + 100 × venue_weight` for each side. It is 100% when the full 40% venue component is admitted, 60% when venue evidence is excluded, and between those values when an admitted venue sample is N=3 or N=4. This describes evidence-component availability; it is not statistical confidence or forecast confidence.

## 5. Output and QA

The research worksheet records Fixture ID, date, league, fixture, the raw Last-5 and venue PPG/GF/M/GA/M inputs, exact source Fixture-ID lists and cutoffs for both teams, the two-year league baseline values/sample/source IDs/window/retrieval timestamp, version, home/away attack, defence, form and overall indices, overall difference, input coverage, status, as-of timestamp, formula note, backtest status, Oracle V1.6 use and betting eligibility. The QA worksheet separately counts populated, explicitly unavailable and blank values for both calculated indices and each raw provenance field.

- `COMPLETE_RESEARCH_ONLY`: both sides pass and both venue samples are N=5.
- `PARTIAL_RESEARCH_ONLY`: both scores are calculable, but one or both venue components are partial or excluded.
- `BLOCKED_SOURCE_COVERAGE`: one or both sides or the league baseline fail admission.
- `BLOCKED_IDENTITY` / `BLOCKED_KICKOFF`: fixture identity or kickoff cannot be verified.

The QA worksheet reports numeric, unavailable, blank and coverage counts for each score field. It is not a predictive validation gate.

## 6. Validation still required

TADSI V0.1 has not been historically backtested. Before any version can be considered for a later research promotion, it needs a strictly chronological point-in-time historical replay with exact team/league lineage, no same-date leakage, a Last-5 PPG baseline comparison, pooled and per-league sample counts, uncertainty intervals, feature ablations and reproducible source hashes. Any version-selection or weighting change requires a new method version.

This historical validation is separate from the existing TFSI V1.0 backtest. TFSI has its own 0–100 formula and a completed descriptive directional backtest; it does not validate TADSI.

## 7. Governance

- TADSI V0.1: `NOT_BACKTESTED_RESEARCH_ONLY`.
- Oracle V1.6 use: `NO`.
- Betting eligibility: `NO`.
- No value is written into the legacy LTSS IR:JD columns.
- No changes to the protected Market Intelligence A:ET surface or CURRENT schema.
- No provider refresh or new API spend.
