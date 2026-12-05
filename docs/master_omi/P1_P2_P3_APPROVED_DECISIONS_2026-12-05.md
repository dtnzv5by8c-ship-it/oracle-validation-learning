# Project Oracle — Approved P1 / P2 / P3 Decisions

**Approval date:** 5 December 2026  
**Approver:** Nolan  
**Repository:** dtnzv5by8c-ship-it/oracle-validation-learning  
**Reporting cohort held:** OMI-2026-12-04_2026-12-16 (533 fixtures; 50 governed leagues)  
**Decision status:** APPROVED BY USER; implementation, source recovery and release remain independently gated.

## Decision register

| No. | Decision | Approved direction | Implementation boundary |
|---|---|---|---|
| 1 | P1 Oracle V1.6 | **A — Recover original V1.6 engine** | Recover original source, configuration, weights, feature contract, calibration and validation archive. Do not create a new V1.6. No production probabilities or eligibility until exact-cohort production certification passes. |
| 2 | AA:AC and AG:AJ indices / evidence risk | **A — Recover original formulas first** | Recover the legacy attacking, defensive, total-index and evidence-risk source/method/thresholds. No new formula or substitute is approved. Keep each field blocked until its exact original definition is recovered and tested. |
| 3 | CP:CQ and CR:CU league cohort / ranks | **A — Full league cohort; Last-5 PPG ranking; quartile tiers** | Obtain the complete exact provider team roster for each target league-season. Calculate each team's Last-5 PPG from five completed, exact-ID, same-league matches strictly before the target cutoff. Sort by PPG descending, then Last-5 goal difference, then GF/M; final deterministic tie-break is numeric provider Team ID ascending. Assign Q1–Q4 by rank quartile across the full verified roster. CP is the full-roster mean Last-5 GF/M; CQ is the number of roster teams with a fully verified five-match sample. Do not rank only upcoming teams. |
| 4 | CZ League Goal Environment | **A — League-relative historical quartiles** | Use a common-cutoff, point-in-time, two-year league goal baseline for the governed league-season cohort. Calculate quartile thresholds from distinct league-season baselines, not duplicate fixture rows. LOW = at/below Q1; MEDIUM = above Q1 through Q3; HIGH = above Q3. Every source cutoff/retrieval used for the reference distribution must be eligible before the target fixture; otherwise leave CZ blocked. |
| 5 | FW:FX Home/Away Team O1.5 | **A — Derive from exact match scorelines over rolling two years** | For each exact provider Team ID, numerator = completed qualifying matches in which that team's own score is >=2; denominator = all qualifying completed matches for that team in the rolling two-year window. Use source match IDs, same governed competition lineage, and strict pre-kickoff eligibility. Store sample N and provenance separately. Do not use full-match O1.5, GF/M inference or the provider's absent teamOver15 field as a substitute. |
| 6 | GV:GX 1X2 market context | **A — Add separately labelled market-implied fields** | Create a separate Market-Implied 1X2 worksheet using validated pre-match decimal 1/X/2 odds. Remove overround by normalising inverse odds. Do not overwrite or relabel existing FootyStats-probability headings and do not treat market-implied probabilities as Oracle V1.6 outputs. Preserve the quote/source timestamp and exact fixture identity. |
| 7 | Goal / xG research | **A — Develop separate research-only scoreline model** | Implement as a separately versioned research/challenger model. Derive total goals, 1X2 and LOW/HIGH probabilities from one coherent joint scoreline probability matrix. Chronological walk-forward OOS validation, baseline comparison, probability calibration and exact source/fixture lineage are mandatory. Keep JI:JN and other research fields blocked until the independent admission gate passes. No V1.6 or betting promotion. |
| 8 | IR:JD LTSS V1.1 | **A — Nolan will provide original LTSS method/package** | Await Nolan's original method/configuration or approved archived workbook/source. Existing V2.1.1 notes are partial and do not fully reconstruct all three raw score transformations and league percentile conversion. Do not infer missing coefficients, substitute TFSI, or populate the 50–150 contract until the supplied package is validated. |

## Implementation / release constraints

1. The public repository oracle-validation-learning is the only repository for ongoing work. The prohibited private repository is not used.
2. Current exact cohort remains 533 Fixture IDs, 50 leagues, period 4–16 December 2026 inclusive UTC. Do not replace it with a rolling or upcoming-only set.
3. The prior 500-attempt FootyStats request ceiling must not be reset or exceeded. Existing persisted sources may be used offline. Further provider retrieval requires an explicit, budgeted action and a source capture that meets the report's pre-kickoff rules.
4. Market Intelligence A:ET is immutable. Do not insert, delete, reorder or rename existing CURRENT headings. New separately labelled intelligence belongs on a supporting worksheet or approved append-only extension.
5. Oracle V1.6 code, probabilities, thresholds, calibration and eligibility remain unchanged until the original engine is recovered and the independent exact-cohort gate passes.
6. Every formula must carry an exact definition, input keys, data type/unit, sample/denominator, source/cutoff/retrieval provenance, missingness rule and regression tests.
7. No value is admitted by row position, team display-name fuzzy match, cross-league substitution, post-kickoff data, stale generation or zero-fill.
8. A successful source workflow does not by itself certify the workbook. The final artifact must pass exact Fixture-ID reconciliation, per-field tests, OMI REBUILD/QA, worksheet-currency audit and direct A:ET comparison.

## Immediate source findings at approval time

- Original V1.6 engine files are not present at the required public paths. The persisted current prediction ledger has 164 rows and zero overlap with the active 533 fixture IDs.
- Existing AA:AC / AG:AJ code and data dictionary do not contain the full original definitions and approved thresholds.
- The full league roster/table snapshot is not currently persisted. Current Team State covers only teams appearing in the upcoming fixture cohort; it cannot be used as the complete league population.
- The recovered 11,304-row historical match archive contains league codes and display names, but no provider Team IDs. It is not admissible for exact-provider-team two-year Team O1.5 calculations or current provider ID joins.
- database/current_matches.csv contains 2,585 rows dated 2026-09-30 through 2026-12-06. It is not a complete rolling two-year team scoreline history.
- Market odds source database/current_matches.csv is eligible for a subset of current fixtures only. A strict exact-ID/team/season/kickoff/retrieval/odds audit found 95 eligible 1X2 rows; all others must remain explicitly unavailable with a reason.
- RESEARCH_FORECAST_EXTENSION_V1.md is the governing research-only scoreline specification. Its current admitted scoreline sidecar is absent; no research forecast is to be released until an independently validated model/sidecar is generated.
- LTSS V2.1.1 documents some weights and backtest context, but not the complete raw attack/defence/overall transformations and league percentile implementation. Await Nolan's package.

## Recovery update — 5 December 2026

Decision 2 (recover original definitions first) has a material recovery result. The original Run 85 report workbook was located in the user's Library and its Definitions sheet inspected. This recovered the original AA:AC attack/defence/total index method and AG:AJ evidence-risk rules. The public builder and separate Evidence Risk QA worksheet now implement those recovered rules with strict source/identity/cutoff gates; full CI run 47549613634 passed. Details and source coverage are recorded in docs/master_omi/P2_RUN85_INDEX_RISK_RECOVERY_2026-12-05.md.

This does not close decision 8 / IR:JD LTSS V1.1. LTSS is a distinct 50–150 rating contract; its full source transformations and league percentile conversion remain incomplete in available public documentation. Await Nolan's original LTSS package. Run 85's descriptive index and TFSI 0–100 must never be substituted into LTSS.