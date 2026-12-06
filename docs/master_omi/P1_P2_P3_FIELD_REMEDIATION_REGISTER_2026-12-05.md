# Master OMI Permanent Remediation Register — P1 / P2 / P3

**Date:** 5 December 2026  
**Repository:** dtnzv5by8c-ship-it/oracle-validation-learning only  
**Current report:** OMI-2026-12-04_2026-12-16  
**Baseline workbook:** OMI Report 05 Dec 2026 N4  
**Baseline export:** [Run 47539831933](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47539831933) — SUCCESS

## Executive position

The report export passed its structural and workbook integrity gates. This does not mean every requested field has usable data or that Oracle V1.6 is production-certified.

The downloaded N4 workbook was inspected directly:
- Market Intelligence CURRENT: 533 fixture rows × 274 columns.
- 533 unique exact provider Fixture IDs; 50 governed leagues; 39 provider league-season IDs.
- 90 columns are fully unavailable across the cohort; 36 have mixed availability; no genuinely blank data cells were found in the 533 × 274 current data block.
- The upstream FootyStats audit recorded 41,574 field instances: 38,376 direct provider values, 3,198 explicitly unavailable, zero unverified and zero denominator-unavailable.
- OMI REBUILD: 533 rows, 275 columns including its Fixture-ID key, 146,042 formulas. Its QA is row-accounting evidence, not proof that unavailable source values have been acquired.
- Protected A:ET direct comparison passed.
- The workbook remains ANALYSIS ONLY; production/betting certification is separate.

The purpose of this register is to settle each missing-data class by the correct source or calculation, rather than fill cells merely to make them nonblank.

## P1 — Restore an admissible Oracle V1.6 production output

### Verified current blocker

The public repository does not currently contain the original V1.6 production engine at the required public paths:
- scripts/oracle_four_model_live_predict.py
- scripts/oracle_all_markets_walk_forward_v1.py
- scripts/oracle_btts_cohort_gate_v1.py

The current prediction ledger has 164 rows and 164 unique Fixture IDs, but **zero IDs overlap** the current 533-fixture set. Its current statuses are 59 WATCH, 99 CONTROLLED and 6 NO_BET. It cannot be joined to this report as a production prediction source.

The release gate additionally requires same-generation:
- production certification;
- report-period ID and source-generation timestamp;
- current spine SHA-256 and sorted Fixture-ID-set SHA-256;
- exact current row count and exact Fixture-ID parity;
- prediction_timestamp, data_cutoff_date, feature_snapshot_id, source_manifest_hash, model_code_sha and calibration_id on every admitted prediction row;
- non-raw, validated calibration status.

No FootyStats rate, custom Excel formula, research index or stale prediction ledger may be substituted for V1.6 output.

### Remediation route

1. **Preferred: recover the original locked V1.6 implementation.** Recover its source code, configuration/weights, feature contract, calibration ID, thresholds and historical walk-forward/OOS evidence from an authorised archive. Store it in the approved public repository, add reproducible tests, then generate a fresh exact-533-ID ledger and same-generation certificate.
2. **If the original engine cannot be recovered:** create a separately named new model version (for example V1.7), with a new specification and independent chronological OOS backtest/calibration. Do not rename it V1.6 or quietly replace V1.6 logic.
3. Until either route passes, retain E:T, production eligibility and betting eligibility as blocked / not certified.

**Decision required from Nolan:** Is the original, frozen V1.6 source/configuration/calibration package available for recovery? Do not provide the prohibited private repository; provide an authorised archive, upload or approved public-source location.

## P2 — Column remediation matrix

The following is the default source policy. A proposed custom calculation is not approved merely because it is technically possible: formula semantics and placement must be confirmed before implementation.

| Fields / columns | Current reason | Correct source or calculation | Recommendation |
|---|---|---|---|
| E:T, BZ:CB and forecast/production eligibility fields | No V1.6 production engine/certificate and zero current-ledger ID overlap | Original V1.6 production engine + exact-generation prediction ledger | **P1 dependency. No Excel substitute.** |
| AA:AC Attacking / Defensive / Total Index | Legacy index method and coefficients are not recoverable from current source | Recover original index method, or define a new transparent research-only index with versioned formula and separate provenance | Recover first. If unavailable, ask approval for a new research version; never relabel it as the legacy index. |
| AG:AH Home / Away Evidence Risk; AI:AJ rationale/coverage-related evidence | No approved numeric evidence-risk formula/threshold contract | A separate data-quality risk model from sample sufficiency, missingness, identity, chronology and source provenance | Propose 0–100 evidence risk (0 = complete/strong evidence; 100 = severe evidence deficiency), clearly not outcome probability. Weights and thresholds require approval. |
| CP:CQ league recent-goal average and sample; CR:CU form ranks and tiers | Upcoming fixture list is not the full league team cohort | Full point-in-time FootyStats league-team/table snapshot for every exact season, then compute all participating teams' form from completed pre-kickoff match records | Use full eligible league roster, never rank only the subset appearing in upcoming fixtures. Proposed rank basis: Last-5 PPG; deterministic tie-break by Last-5 goal difference then GF/M; quartile tiers. Confirm tie-break and tier rule. |
| CZ League Goal Environment | LOW/MEDIUM/HIGH thresholds not locked | Same-league point-in-time goal distribution and documented benchmark | Prefer league-relative historical quartiles rather than arbitrary universal goal bands. Confirm fixed absolute bands vs league-relative quartiles. |
| BO:BW / DA:DH research goal forecasts; BN/BX/BY model ID/source/block reason; JI:JN six research forecasts | Current scoreline-probability sidecar absent; sidecar admission/trust gate not met | Separately versioned scoreline-probability matrix model with exact current Fixture ID, team/season/kickoff identity, training cutoff, forecast timestamp, model version, source hashes, calibration/backtest and independent result-source trust | Build as **research-only** first. Derive all totals/outcome/profile outputs from one coherent joint scoreline distribution. No promotion into V1.6 or betting without independent OOS validation and approval. |
| EE:EI and HU:IA historical goal consensus, spread, strength, range, evidence quality; ET goal-context confidence | Research formula, confidence interpretation and thresholds not locked | Deterministic combination of validated two-year, latest-season and prior-year-same-month league/team evidence | Propose median of eligible independent baselines; spread = max minus min; evidence quality based on valid baseline count, sample size and provenance. Do not call it probability or confidence until its scale and thresholds are approved. |
| FW:FX Home / Away Team O1.5 % | Provider team-season response does not supply teamOver15Percentage | Derive from exact completed league-matches scorelines: percentage of qualifying matches in which that named team scored ≥2 goals | Recommended derived empirical value. Never substitute full-match O1.5 or infer from GF/M. Use exact team ID, season, match IDs, 2-year pre-kickoff window, sample N and denominator. |
| GV:GX FootyStats Home / Draw / Away Win % | Team-season W/D/L rates are not fixture probabilities; provider response has no fixture percentage field with these semantics | If pre-match decimal 1X2 odds are present, create separately named **Market-Implied 1X2 %** fields and normalise inverse odds to remove overround | Keep GV:GX unavailable unless their comments are explicitly amended/approved. Do not relabel market-implied values as FootyStats probabilities or Oracle probabilities. |
| GY:GZ FootyStats Home / Away Prediction Risk % | Current mapper excludes this field pending a direct validated value/scale | FootyStats team-season risk field may be available, but documentation describes a goal/concession-in-close-proximity or volatility measure, not evidence completeness risk and not necessarily a percentage | Keep separate from AG:AH. If used, validate its raw range, unit and direction, and append/relabel as a distinct provider volatility metric. Never write it into Evidence Risk. |
| HC-HF fixture/combined xG | Team-season xG-for/against is available; a direct fixture-level total/combined xG and fixture xG audit are not supplied by the current contract | New research-only expected-goals estimate could combine home team's home xG-for with away team's away xG-against, and vice versa, only after exact-ID/source/sample/cutoff validation | Keep provider fixture-xG fields unavailable. If approved, append explicit Research Home Lambda, Research Away Lambda, Research Total Lambda fields with method/version/sample, not a provider xG label. |
| IR:JD legacy LTSS V1.1 | Original formula, window and league calibration not recovered | Recover exact locked LTSS V1.1 method and source inputs | Do not insert TFSI V1.0 (0–100) into LTSS (50–150). If LTSS cannot be recovered, create a separately named new version after approval. |
| JE:JH FootyStats match potentials | 487/533 fixtures have all four direct values; 46 have explicit provider request/identity exceptions | Exact Match Details cache, exact match/team/season/kickoff IDs and pre-kickoff retrieval | Retry only failed cache records incrementally when a fresh request budget is authorised. Do not rerun the full producer. The prior 500-attempt ceiling is exhausted; no hidden reset or additional provider spend. |
| W, BG:BH, FM:FN league positions | 22/533 values per relevant side are invalid zero sentinels / absent ranks | Exact point-in-time league-tables or league-teams snapshot with appropriate table group/round and max_time before kickoff | Reconcile 0 sentinels to a real table rank only when the exact provider table is valid. Cup/group/multi-stage tables require explicit table-group resolution. |
| AD:AE, BJ:BL, DJ:DO H2H | 116/533 fixtures have no qualifying same-league H2H sample | Same-league exact team-ID completed match history | No cross-league or fuzzy substitute. No H2H is a valid unavailable condition. Keep separate from provider/data defects. |
| DT/DV/HP/DZ prior-year same-month context | 19 fixtures have no completed same-month historical sample | Same-league historical matches in the prior calendar-year same month, strictly before kickoff | Valid unavailable if no denominator exists. Do not carry forward an unrelated month or use zero. |
| BF / FF-FL venue-form exceptions | One team/venue has insufficient qualifying sample | Exact team-ID venue history before kickoff | Keep actual sample N and explicit insufficient-sample status until the sample threshold is met. |

### FootyStats endpoint/call design for league tables and complete team cohorts

For CP:CQ and CR:CU, the producer must retrieve the whole league-season roster, not only upcoming teams. The provider's League Teams endpoint exposes all teams for a season, with pagination and a historical max_time; the League Tables endpoint also supports max_time and table groups/specific tables for multi-round competitions. See the official provider API documentation:
- https://footystats.org/api/documentations/league-teams
- https://footystats.org/api/documentations/league-tables
- https://footystats.org/api/documentations/team

**Recommended economical, safe design:** one complete point-in-time table/team snapshot per exact provider league-season, taken before the earliest target kickoff in that season (conservative for the whole cohort), plus the already-gathered match history filtered individually before each fixture kickoff. Cache the snapshot by season ID, cutoff and provider generation. Do not issue a separate league-team request for every fixture or spreadsheet cell. A later per-fixture table snapshot is more current but increases calls and generation complexity; that is not the default.

For market-implied 1X2, official Match Details fields include odds_ft_1, odds_ft_x, odds_ft_2 when supplied:
- https://footystats.org/api/documentations/match-details

The normalised market-implied probability formula is:
p_i = (1 / decimal_odds_i) / Σ(1 / decimal_odds_j).
It must be labelled bookmaker/market-implied, carry quote timestamp/bookmaker/source and never be labelled an Oracle model forecast.

## P3 — Prevent historical tabs being mistaken for current data

**Implemented in public main and regression-tested; not yet materialised into a new workbook artifact.**

Every new export will add a Data Currency & Coverage worksheet that:
- scans workbook tabs for recognised Fixture-ID and date columns;
- compares exact distinct Fixture-ID sets against the current governed cohort;
- records row count, distinct Fixture IDs, current-ID matches, overlap %, date min/max and permitted use;
- explicitly classifies tabs as current authoritative input, current calculation mirror, current QA, research-only, historical/different fixture set, aggregate/reference or metadata;
- flags a partial or historical set so it cannot silently be mistaken for current-window data.

The map does not rewrite any existing tab, heading, formula or A:ET value. OMI REBUILD is explicitly marked as a formula mirror, not a missing-data acquisition tool. Historical sheets remain available as reference, but must not be read as current fixtures.

## Permanent correction already implemented: actual-results status

The N4 builder admitted seven verified results to actual-result columns but labelled the 526 not-completed / not-yet-verified fixture rows with a generic unavailable-pre-match reason. The actuals mapper now supplies explicit pending statuses instead. It does not use 0–0 as a placeholder and does not let actuals flow into pre-match feature columns.

## API budget and release constraints

The 500-attempt FootyStats ceiling used by the fresh build was exhausted in Run #7. Do not reset the counter, increase it silently or repeat the full producer. All formula/mapping repairs that can be performed from persisted sources must be done offline. Additional incremental provider refresh is a separate approval decision.

## User decisions still required

Record Nolan's choices here before implementing any new custom calculation or changing field semantics. Recommended defaults are shown in the decision list in the companion conversation; no custom research formula is promoted until its definition, placement, version, missingness and tests are approved.

- P1: original V1.6 package recovery vs new separately versioned model vs remain ANALYSIS ONLY.
- AA:AC: recover legacy index vs approve a new research-only index definition.
- AG:AH: approve a dedicated evidence-risk formula and weights.
- CP:CQ / CR:CU: approve full-cohort snapshots, Last-5 PPG rank, tie-break and quartile tier method.
- CZ: absolute vs league-relative goal-environment bands.
- FW:FX: approve 2-year team-scored-2+ empirical rate from exact match scorelines.
- GV:GX: approve new, separately labelled market-implied 1X2 fields from decimal odds.
- GY:GZ: decide whether raw FootyStats risk/volatility is useful in separate fields; never conflate it with evidence risk.
- HC-HF: approve separately labelled research xG/lambda estimates.
- EE:EI / HU:IA / JI:JN: approve research-only goal consensus/scoreline framework and validation process.
- IR:JD: recover LTSS V1.1 source/method or approve a new version separately.

No change to Oracle V1.6 production logic, thresholds, probabilities, betting eligibility or the canonical A:ET surface is authorised by this register.

## Nolan's approvals locked — 5 December 2026

All eight decisions were returned as A and are now recorded in the companion approval file:
docs/master_omi/P1_P2_P3_APPROVED_DECISIONS_2026-12-05.md.

The approved calculation contracts are:
- CP:CQ / CR:CU: complete league-season roster; Last-5 PPG descending; Last-5 goal difference then GF/M then provider Team ID as deterministic tie-breaks; Q1–Q4 full-cohort quartiles; CP full-roster mean Last-5 GF/M; CQ number of roster teams with valid Last-5.
- CZ: two-year league goals baseline across distinct league-seasons; Q1/Q3 reference distribution at an admissible common point-in-time; LOW <= Q1, MEDIUM > Q1 through Q3, HIGH > Q3.
- FW:FX: exact Team-ID rolling two-year team-scored-at-least-two / qualifying completed team matches, with full history completeness and provenance.
- GV:GX: separate Market-Implied 1X2 sheet using validated pre-match decimal odds and inverse-odds overround normalisation.
- Goal/xG: separate research scoreline engine and one coherent joint probability matrix; OOS admission required.

Recovery-only decisions:
- V1.6 original engine: recover original source/configuration/weights/feature contract/calibration; no new version is approved in place of it.
- AA:AC and AG:AJ: recover original formulae and approved risk thresholds; no new custom formula is approved.
- IR:JD: Nolan will supply the original LTSS V1.1 method/configuration/archive. Existing documentation is partial, so remain blocked.

Source limitations verified at approval:
- current prediction ledger 164 rows; zero overlap with active 533 Fixture IDs;
- no full league-teams roster snapshot is persisted;
- recovered 11,304-row historical archive has no provider Team IDs and cannot be used for exact-team current joins;
- current_matches.csv spans 2026-09-30 through 2026-12-06, so it is not a complete rolling two-year Team O1.5 history;
- strict odds audit found 95 eligible market-implied 1X2 observations from the current persisted snapshot; other fixtures retain explicit reasons.

## P2 recovery checkpoint — Run 85 legacy indices and evidence risk recovered — 5 December 2026

### Recovered source and original definition

The original workbook Oracle_Run85_Curated_Report_16-19_Oct_2026_CORRECTED.xlsx was located in Nolan's Library and its Definitions worksheet inspected. The original method states:

- Attacking Index = 50 × team Last-5 goals-for-per-match ÷ pre-fixture league average goals per team-match.
- Defensive Index = 50 × pre-fixture league average goals per team-match ÷ team Last-5 goals-against-per-match.
- Each index is clipped to 0–100. 50 is the league-average reference point.
- TOTAL Index = Attacking Index + Defensive Index, shown as home versus away. It is not a probability and is not clipped to 100.
- At least three qualifying prior matches are required for an index.

Original evidence-risk definitions:
- HIGH: fewer than three qualifying prior matches or no derived index.
- MODERATE: fewer than five qualifying prior matches or standings unavailable.
- LOW: at least five qualifying prior matches, a valid index and verified standings.
- The six-check fixture Risk Profile % is 100 × failed/incomplete checks / 6. Checks: (1) fixture identity/date, (2) home Last-5, (3) away Last-5, (4) both league positions, (5) both indices, (6) at least one verified H2H meeting.
- Evidence risk and Risk Profile % describe evidence quality/completeness, not outcome probability, team strength probability or betting safety.

### Source admission audit for the locked 4–16 December cohort

The current source generation was inspected by exact Fixture ID:
- Current spine: 533 fixtures, 50 governed leagues.
- Team State: 533/533, with verified home and away Last-5 samples, each exactly 5/5.
- Source scope: FootyStats league-matches exact team IDs.
- Each side's sample IDs are complete/unique and its cutoff and retrieval are strictly before fixture kickoff.
- League baseline: 533/533 verified. pre_fixture_league_goal_avg agrees with latest_season_league_total_avg; sample N and exact source Fixture IDs reconcile; max-time and retrieval are pre-kickoff.
- The stored baseline is average total goals per fixture; it is divided by two to obtain average goals per team-match.
- Valid league position: 511/533 per side. 22 invalid/missing values per side remain unavailable; they are not converted to ranks or zero.
- Verified H2H: 417/533; 116 fixtures have no qualifying verified H2H.

Derived classifications:
- Home side: 511 LOW / 22 MODERATE / 0 HIGH.
- Away side: 511 LOW / 22 MODERATE / 0 HIGH.
- Fixture Risk Profile: 395 fixtures at 0.0%, 138 at 16.7%; cohort mean 4.32%.

These are source/evidence coverage diagnostics, not model performance or outcome predictions.

### Implementation and validation

- Method module: scripts/master_omi_legacy_evidence_metrics.py.
- Builder integration: scripts/build_master_omi_current.py maps Run 85 results into the existing Market Intelligence CURRENT AA:AC and AG:AJ fields after exact identity, Team IDs, sample, source scope, timestamps, league denominator and standings checks.
- Separate worksheet: Evidence Risk QA, with one row per Fixture ID and source/denominator/risk checks.
- The Data Currency & Coverage sheet classifies the QA worksheet by exact current Fixture IDs.
- No heading/order/comment, canonical historical sheet, A:ET, Oracle V1.6 logic, production probability or betting eligibility was changed.
- Missing inputs remain explicit; no TFSI substitution, stale value, zero-fill or team-name join.

Commits:
- Method module: 676a77278fac48cbd3d78eaf2277b24005399998.
- Tests: 83206dab51e11fe720e08e71cc60ff4c03b5daae.
- Builder integration: b42b03a1cf51206726cfff245ff6b7a9295be36e.
- CI coverage: e9294094a47ae842110df3e8c9261fe7117481af.
- Test precision correction: 315791ead29490d0de8ae598210735796a59e993.

Independent regression result: Snapshot Alignment run 47549613634 SUCCESS on commit 315791ead29490d0de8ae598210735796a59e993. Stage 8 passed 69 tests with one workbook-dependent skip; all seven Run 85 tests passed; remaining workflow stages 9–12 also passed.

### Materialisation status

The Run 85 calculations are committed and regression-tested, but are not yet materialised in the previous N4 workbook artifact. Produce a new controlled Excel export from current public main and inspect it before claiming the workbook columns are fixed. Use the dates-only One-Click workflow for 2026-12-04 through 2026-12-16; the coordinator should select the pinned snapshot path and perform no provider refresh. Verify AA:AC, AG:AJ, 533-row Evidence Risk QA, Data Currency & Coverage, OMI REBUILD, zero unexplained blanks and direct A:ET comparison.

## Screenshot-led field remediation — 5 December 2026

**Branch:** `research/omi-screenshot-field-remediation-20261205`  
**Checkpoint:** `docs/master_omi/checkpoints/2026-12-05-screenshot-led-field-remediation.md`

### Implemented in source (not yet exported)
- HU/HV/HX/HY: `current_summary_fields()` already invoked the historical-goal mapper; its legacy final overrides that wiped the computed values were removed. The builder adds a fixture-keyed `Historical Goal Consensus QA` worksheet and includes it in Data Currency & Coverage.
- Exact source coverage: 2Y 533/533; latest-season 533/533; prior-year same-month 514/533. 514 fixtures have 3/3 baselines; 19 have 2/3. No API requests.
- HA/HB: `current_summary_fields()` already called the provider xG mapper; exact source-key validation for `xg_for_avg_overall`, exact team identity and pre-kickoff capture is now enforced. Current source audit 533/533 direct values for home/away xG-for and xG-against. HC:HF remain unavailable because there is no fixture-level combined xG.
- BN:CB and DA:DH: model ID/source/block reason improved, and forecast values/lambdas remain blocked by the exact current scoreline-sidecar admission reason. BZ/CA/CB remain not graded/blocked pending V1.6 production and settlement certification.
- GV:GX and GY:GZ: explicit reasons are written; team W/D/L is not relabelled fixture win probability, provider risk is not conflated with evidence-risk.
- JI:JN: remain blocked until a same-generation, trusted and validated joint scoreline distribution is admitted.
- CZ: 515/533 pass existing approved point-in-time league quartile cohort; 18 remain correctly unavailable due <10 eligible distinct league-season reference baselines.
- HW/HZ/IA stay unavailable until strength/signal/signal-quality scales are approved.

This is not yet a completed workbook release. CI and direct artifact inspection are mandatory. A:ET, Oracle V1.6, current schema and betting eligibility remain unchanged.

## Current PR/validation state — 5 December 2026

- Screenshot-led remediation is in draft PR #81: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81
- Dedicated historical-goal consensus workflow [47562455211](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47562455211) passed: 5 new consensus tests, 22 existing mapping tests, 6 goal-context tests, compilation and builder integration assertions.
- Broader alignment and exact-ID checks remain failed only on `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008`. This is an existing settlement-admission issue; keep its fail-closed semantics.
- No new workbook has been exported from this branch, no direct artifact QA has been performed, and no merge is authorised by the current evidence.


## Actuals kickoff reconciliation — 5 December 2026

Fixture 8558008 is a confirmed same-UTC-date 95-minute delayed start, not a different fixture. Sky Sports / The Independent corroborate 15:00 scheduled vs 16:35 actual kickoff. The exact-ID FootyStats row has `MATCH_DATE_CONFIRMED`, same date/team/league IDs and retrieval after actual kickoff. Code now admits same-date delay with exact identity and actual-kickoff retrieval chronology; cross-date mismatches remain blocked. Current source test enumerates 72 verified actuals in this 533-fixture cohort. A separate `Actuals Kickoff Reconciliation QA` worksheet records kickoff offset and timestamps. Re-run CI before release.

## Latest all-green PR validation and actuals correction — 5 December 2026

- PR #81 code branch is CI-green: historical-goal consensus [47563403091](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563403091), snapshot alignment [47563403007](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563403007), exact-ID joins [47563403016](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563403016).
- Dedicated test totals: 5 consensus, 11 delayed-kickoff actuals, 22 field mapping and 6 goal-context tests all passed; compile/integration assertions passed. Broad snapshot and exact-ID suites passed (one workbook-dependent skip each).
- Actuals source contains 72 verified results in the exact 533-fixture cohort. The 8558008 same-day delayed start is admitted only on exact ID/team/league/date identity, explicit MATCH_DATE_CONFIRMED, provider UTC date matching fixture date and retrieval after actual kickoff. Cross-date mismatch and pre-actual-kickoff retrieval are explicitly rejected.
- New supporting workbook sheet: `Actuals Kickoff Reconciliation QA`; Data Currency & Coverage classifies this as current verified-actuals QA.
- Three hourly tasks are enabled at :00 build, :20 signal validation and :40 QA, Africa/Johannesburg. Build V3 was re-enabled after the prior scheduled attempt auto-paused on the old blocker; next run 23:00 SAST.
- No API calls or additional credits. PR remains draft/unmerged and the report has not yet been exported/inspected from this branch. Controlled workbook export and direct A:ET comparison remain mandatory.
