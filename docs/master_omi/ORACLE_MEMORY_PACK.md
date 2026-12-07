# PROJECT ORACLE — PERMANENT MEMORY PACK

## Identity

Project Oracle is Nolan's football market-intelligence and modelling program. The Master OMI (Oracle Market Intelligence) workbook is the central reporting artifact.

## Master OMI schema lock

Canonical workbook foundation:
`Oracle_Master_OMI_Report_FINAL_14Nov2026_FOOTYSTATS_APPENDED_ET_FIXED.xlsx`

Foundation SHA-256:
`84f557fdc297169a47a66458ba6ea9421ae94d003f71e7b55ccc96fbcd1761f1`

Protected Market Intelligence range:
**A:ET (150 columns)**

Append-only boundary:
**EU onward**

Checkpoint:
- 754 fixture rows
- 239 Market Intelligence columns
- 89 appended intelligence columns at the original checkpoint

## Market Intelligence heading-description standard

Every heading in the Master OMI **Market Intelligence** tab must have an Excel cell comment containing a concise operational description of what the field means and how it should be interpreted.

This description layer is **metadata only**:
- It must not alter formulas.
- It must not change heading names.
- It must not move columns.
- It must not alter A:ET.
- New headings must receive a description comment when introduced.
- The description should identify the metric's purpose, context and any important interpretation/governance caveat.

A description-complete template was created on 2026-11-15:
`Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_15Nov2026.xlsx`
SHA-256:
`781bfba120751e1a5995f762729639e1cc3b7317c4e44aa42dc5c77eae152c19`

The description-complete template is also stored in the GitHub template path:
`docs/master_omi/templates/Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_15Nov2026.xlsx`

Integrity verification on 2026-11-15 confirmed the protected A:ET range is cell-for-cell identical to the canonical foundation, with 239/239 Market Intelligence headings carrying descriptions.

## Formula protection

Nolan is building formulas against fixed cells in the Master OMI workbook.

Therefore:
- A:ET is immutable.
- Do not insert columns into A:ET.
- Do not delete, move, rename or reorder A:ET.
- Do not change existing headings in A:ET.
- Do not rebuild the workbook from a different template.
- New data fields must be appended after ET.
- Corrections should update values in existing columns where possible; if a genuinely new field/version is required, append it after ET.
- Heading comments are allowed because they are metadata and do not change cell references.

## FootyStats intelligence

The FootyStats layer is a major enrichment source for goal-market intelligence.

Important categories include:
- Last 5 Form
- Last 5 PPG
- Last 5 GF/M
- Last 5 GA/M
- Home/Away venue PPG
- Home/Away venue GF/M
- Home/Away venue GA/M
- League position
- BTTS
- Over/Under goal markets
- Clean Sheet
- Failed To Score
- Goal environment
- xG audit/provenance
- Goal Signal
- Signal Quality
- Historical goal consensus and supporting evidence

The exact fields and column positions in the canonical workbook take precedence over this summary.

## Market Intelligence enrichment operating state — 2026-11-16

The active development focus is the **Market Intelligence tab / EU+ append-only layer**. Oracle V1.6 and Master OMI A:ET are considered locked foundation and must not be redesigned or reopened merely to advance MI.

Current enrichment priorities:
1. Continue FootyStats PPG / PPG Home / PPG Away verification and coverage.
2. Enrich and vet goal intelligence, including GF/M, GA/M, BTTS, Over/Under, goal environment and related FootyStats evidence.
3. Strengthen provider identity, chronology, freshness, provenance, denominator/sample and missingness controls.
4. Keep provider statistics distinct from Oracle probabilities/signals.
5. Continue safe public-repository execution hardening in parallel, without disrupting the MI workstream.
6. Maintain readiness for the next updated Master OMI fixture report.

Latest verified MI state before this update:
- Public FootyStats MI Run #8 succeeded with 2,235 evidence rows across 385 Master OMI fixtures.
- 2,220 direct FootyStats PPG rows were verified.
- 14 provider-unavailable rows and 1 unresolved fixture-identity row remained.
- No denominator failures, duplicate Fixture ID/side/metric failures, or post/equal-kickoff timestamps were reported.
- A league-code/alias reconciliation repair was committed as `f4f6f93f3c8d3f9ad3262da357b11253bce94201`.
- Public MI Run #9 subsequently succeeded, but its upstream Master OMI artifact was not generated from the current `f4f6f93` HEAD; therefore current-HEAD reconciliation was **not** certified complete.
- Run #9 reported 258 direct FootyStats PPG evidence rows in its fresh artifact and 342 UNVERIFIED rows, so its coverage figures must not be interpreted as an improvement over Run #8 until the upstream artifact lag is reconciled.
- No private repository was used in these public MI runs.
- Oracle V1.6 and Master OMI A:ET remained unchanged.

## Master OMI source recovery — 2026-11-16

A source package previously created by the Oracle workflow was recovered from the **public GitHub Actions artifact**, eliminating the need for Nolan to recreate the missing fields manually.

Recovery source:
- Public repository: `dtnzv5by8c-ship-it/oracle-validation-learning`
- Workflow run: `43603279385`
- Artifact: `14116783992`
- Artifact name: `oracle-omi-source-data-43603279385`
- Artifact digest: `sha256:066e065a58fe8e986e5a033361171d2bcc7aeda3e962a84f8b9708e410a86624`
- Artifact created: 2026-11-14 14:09 UTC

Recovered files:
`recovery/master_omi_source/2026-11-14/`
- `current_team_state.csv` — 13,852 rows
- `fixtures.csv` — 385 governed fixtures, 2026-11-13 through 2026-11-24
- `matches.csv` — 11,304 historical matches, 2025-03-21 through 2026-09-20
- `omi_ledger.csv` — 385 rows, matching the 385-fixture OMI window
- `manifest.json`
- `SHA256SUMS`

The snapshot is explicitly classified:
**RECOVERED_SNAPSHOT_NOT_CURRENT**

It must not be silently treated as current production source. It is valid recovery evidence and can be used to reconstruct the missing OMI source spine, subject to fresh-source, chronology, identity and provenance gates.

The recovery workflow is now persisted publicly as:
`.github/workflows/oracle-master-omi-source-recovery.yml`

Recovery workflow run:
`43865145485` — **success**

This recovery action does **not** change Oracle V1.6, production probabilities, thresholds, calibration, betting eligibility or Master OMI A:ET.

Important distinction:
- The recovered OMI package is the exact source package we were looking for.
- The public recovery/current-state area also contains FootyStats current-data manifests and current match/team-state files from 2026-11-13, but these are separately timestamped evidence and must not be treated as a fresh 2026-11-16 snapshot without revalidation.
- The next task is therefore to use the recovered package to restore the public source spine, then establish a fresh current-data gate before re-enabling downstream Master OMI / Signal Validation automation.

## Scheduled maintenance automation governance — 2026-11-16

Three existing hourly public-repository automations were recalibrated:
- **Master OMI Accuracy — Public Repository** — hourly at :00.
- **Oracle Signal Validation — Public Repository** — hourly at :20.
- **Oracle Data Integrity — Public Repository** — hourly at :40.

Their operating rule is now:
- Do not treat a green workflow alone as 100% completion.
- Determine actual verified coverage and remaining exceptions from live public GitHub evidence.
- Continue MI/PPG work while material gaps remain.
- When a gate reaches **100% verified**, move to the next highest-value outstanding improvement: goal/BTTS/Over-Under intelligence, provenance/data-quality controls, report quality, or safe public-only execution hardening.
- If there is no meaningful outstanding work, **do not repeat redundant checks or waste resources**; report completion/no-action-required.
- Never weaken validation controls, fabricate/estimate provider values, silently substitute data, alter Oracle V1.6 production logic, or modify Master OMI A:ET.
- The private `oracle-football-data` repository is not to be used, dispatched, depended upon, or written to for ongoing execution.

## Data integrity

- Exact Fixture ID joins are required.
- Never join fixtures by row number when Fixture ID is available.
- Never fabricate unavailable provider values.
- Distinguish provider forecast/probability from empirical historical rates.
- Derived complements must be explicitly identified.
- xG cannot be used as a production predictive signal until point-in-time provenance is established.
- Research signals do not become production signals without chronological, leakage-safe, out-of-sample validation.

## Oracle production governance

- Oracle V1.6 production logic is unchanged.
- Do not alter production thresholds, probabilities, calibration, betting eligibility or governance without explicit authorization.
- Five-match Team State minimum remains protected.
- H2H is non-blocking when unavailable or below the required sample.
- Cross-league H2H must not be treated as same-league H2H.
- Production remains fail-closed where required evidence is missing.

## Research repository

Primary research/validation repository:
`dtnzv5by8c-ship-it/oracle-validation-learning`

Private production repository:
`dtnzv5by8c-ship-it/oracle-football-data`

Do not casually move production logic into the research repository. For ongoing autonomous public execution, the private repository is treated as unavailable/exhausted and must not be depended upon.

## Working principle

**LOCK THE FOUNDATION — BUILD OUTWARD.**

The GitHub memory pack is the durable project context. The canonical workbook is the durable spreadsheet schema. The workflows are the repeatable execution layer.


## Master OMI Last-3 PPG extension — 2026-11-18

The Market Intelligence append-only layer now includes a governed **Last-3 PPG** test layer.

- Locked template: \`Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_AND_LAST3_PPG_18Nov2026.xlsx\`
- Append-only boundary: after the existing Market Intelligence columns; **A:ET remains immutable**.
- New fields: HOME_LAST_3_PPG, HOME_LAST_3_POINTS, HOME_LAST_3_WDL, HOME_LAST_3_GF, HOME_LAST_3_GA, HOME_LAST_3_SAMPLE, plus the corresponding six AWAY fields.
- Definition: PPG is points divided by verified completed matches in the team's three most recent matches strictly before the target fixture kickoff.
- No same-time or post-kickoff match is eligible.
- Small/no samples are explicitly labelled; values are never fabricated.
- This layer is Market Intelligence / research evidence only and is **not** an Oracle V1.6 probability or production signal.
- Historical report generated for 13–17 Nov 2026 uses the governed 50-league fixture universe and includes verified FootyStats actuals where available.
- Template/report integrity was checked after save: A:ET unchanged and formula count preserved.

## Master OMI V2.1 Team Strength / LTSS_V1 — 2026-11-19

The Master OMI Market Intelligence layer now includes a locked research-only League-relative Team Strength Score (LTSS_V1) extension.

User-approved design:
- Score scale: 50–150.
- 100 = league-relative centre.
- League-relative rather than a cross-league absolute ranking.
- Three scores: Overall Team Score, Attack Score, Defence Score.
- Overall score is intended as a readable strength signal for likely winner context and as a supporting input to goal analysis; it is not a probability.
- Attack and Defence scores are intended to help interpret goal environments and matchup structure.

Historical validation:
- Source: recovered public OMI source artifact from workflow run 43603279385.
- Historical match spine: 11,304 matches, 2025-03-21 to 2026-09-20.
- Chronological, pre-match-only testing.
- Lookback windows tested: 60, 90, 120, 180, 270, 365, 540 days and all available history.
- League-specific window selection requires at least 80 eligible OOS matches.
- Selection objective combines home-result Brier score, goal-difference error and correlation between Team Score Difference and actual goal difference.
- Current global diagnostic: 365 days was the strongest global window on the combined research objective; global direction accuracy was approximately 60.0% in the recovered historical spine.
- These are research diagnostics only and must not be presented as Oracle V1.6 production accuracy or as a probability guarantee.

League-specific historical windows are stored in the Master OMI Team Strength Backtest tab and should be recalculated/reevaluated weekly as new historical matches accumulate.

Weekly operating rule:
1. Recalculate LTSS at least weekly.
2. Use only information strictly before each fixture kickoff.
3. Apply the league-specific validated window where the minimum OOS gate is met.
4. Use the governed fallback only when league-specific evidence is insufficient.
5. Record rating version, window, status and as-of date.
6. Preserve prior snapshots; do not overwrite historical rating evidence.
7. Append future intelligence after the current LTSS block.

Current appended Market Intelligence fields:
- TEAM_STRENGTH_VERSION
- TEAM_SCORE_WINDOW_DAYS
- HOME_TEAM_SCORE
- AWAY_TEAM_SCORE
- TEAM_SCORE_DIFFERENCE
- HOME_ATTACK_SCORE
- AWAY_ATTACK_SCORE
- HOME_DEFENCE_SCORE
- AWAY_DEFENCE_SCORE
- TEAM_SCORE_STATUS
- TEAM_SCORE_BACKTEST_NOTE
- TEAM_SCORE_AS_OF

Status taxonomy:
- BACKTESTED_LEAGUE_WINDOW
- STATE_FALLBACK_RESEARCH
- HISTORICAL_SPINE_INSUFFICIENT
- DATA_LIMITED

Governance:
- Oracle V1.6 production logic unchanged.
- Master OMI A:ET unchanged.
- LTSS_V1 is Market Intelligence / research only until separately promoted through chronological OOS validation.
- No fuzzy identity matching.
- No post-kickoff or future information.
- Future additions are append-only after the LTSS block.

Locked specification:
docs/master_omi/MASTER_OMI_V2_1_TEAM_STRENGTH_LOCK_2026-11-19.md
Commit: b80ccc6ce4ef87427773a690bcc0514a5944a7f4
## Master OMI V2.1.1 LTSS correction — 2026-11-19

Following workbook review, LTSS was corrected before template promotion:
- Removed invalid `9999` window sentinel.
- German Bundesliga and Austrian Bundesliga are now treated as separate competition identities.
- Turkish Super Lig is treated separately from other Turkish competitions.
- Current LTSS scores are recalculated from point-in-time FootyStats Last-5 PPG, GF/M and GA/M using historically calibrated result-direction weights.
- Scores are displayed as whole numbers on the 50–150 league-relative scale.
- JD is now `TEAM_SCORE_CONFIDENCE`.
- Last-3 PPG fields use verified point-in-time evidence only; otherwise they show `N/A` rather than stale or fabricated values.
- LTSS columns are formatted to prevent Excel `####` display.

Historical calibration diagnostic:
- 365-day rolling pre-match features.
- First 7,000 eligible observations used for coefficient fitting; later 3,092 used as chronological OOS diagnostic.
- OOS Brier: 0.2320.
- OOS directional accuracy: 61.4%.
- Coefficients: PPG 0.0904; goal difference 0.2928; GF/M 0.2084; GA/M -0.0844.

Corrected workbook:
`Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_CORRECTED.xlsx`
Market Intelligence ends at JD; future data must append after JD.
A:ET remains cell-for-cell unchanged.
Correction lock: `docs/master_omi/MASTER_OMI_V2_1_1_LTSS_CORRECTION_LOCK_2026-11-19.md`
Correction commit: `e64f99d8dccd3f66fe85c869b65f4ff6682a7d67`
## Master OMI V2.1.2 H2H + FootyStats interpretation lock — 2026-11-19

The Market Intelligence H2H block and FootyStats form interpretation are now permanently standardized.

H2H correction:
- Previously blank H2H summary fields are populated from the governed H2H Intelligence sheet where exact fixture identity exists.
- Two-year pre-kickoff window.
- Maximum five most recent qualifying H2H meetings.
- Exact team/fixture identity only; no fuzzy matching, no future results, no cross-league substitution.
- H2H Current Home Avg Goals = goals scored by the scheduled home team across qualifying prior H2H meetings, regardless of historical venue.
- H2H Current Away Avg Goals = goals scored by the scheduled away team across qualifying prior H2H meetings, regardless of historical venue.
- H2H Avg Total Goals = mean total goals across qualifying meetings.
- H2H Goal Trend: latest-three H2H total-goal average versus older qualifying meetings; >=0.50 = RISING, <=-0.50 = FALLING, otherwise STABLE; fewer than four = INSUFFICIENT_SAMPLE.

FootyStats form interpretation:
- Oracle reading convention is locked as OLDEST -> NEWEST, left-to-right.
- Example: LLLWL = Loss, Loss, Loss, Win, Loss; the final L is the most recent match.
- W = Win, D = Draw, L = Loss.
- Last-5 sample means the five most recent qualifying completed matches strictly before kickoff.
- FootyStats official help describes Last 5 Form as overall Home + Away form and PPG as points per game. Oracle's chronological reading convention is explicitly documented in the template.

Heading descriptions:
- Every non-empty Market Intelligence heading now has a unique Excel comment.
- 264 headings, 264 comments, 264 unique comment texts.
- Comments identify the specific field and explain what makes up the metric and how to interpret it.
- The previous repeated generic note has been removed.

FootyStats Definitions sheet now permanently records form order, W/D/L meanings, the LLLWL example, Last-5 cutoff, H2H methodology, H2H trend methodology, identity scope and refresh expectation.

Locked workbook:
Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx
SHA-256: 9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e

GitHub lock:
docs/master_omi/MASTER_OMI_V2_1_2_H2H_FOOTYSTATS_LOCK_2026-11-19.md
Commit: 4a9a1ffc237365f2e7e5c892515d1432c21dcd2d

Governance remains unchanged: Oracle V1.6 production logic unchanged; A:ET schema unchanged; future intelligence appended after the current LTSS block; no post-kickoff evidence; no fabricated provider values.
## Master OMI V2.1.3 FootyStats form source correction — 2026-11-19

Root cause: the prior form extraction mixed venue-form fields into the intended overall Last-5 fields. This is not acceptable for production reporting.

Permanent source of truth for Last-5 provider form:
`https://api.football-data-api.com/lastx?key=YOURKEY&team_id=TEAM_ID`

FootyStats documents this as the Team Last 5 / 6 / 10 Stats endpoint. The exact 5-match node is selected using `seasonMatchesPlayed_overall = 5`.

Required mapping:
- `formRun_overall` -> scheduled team's overall FootyStats Last-5 Form.
- `formRun_home` -> scheduled home team's Home Venue Last-5 Form.
- `formRun_away` -> scheduled away team's Away Venue Last-5 Form.
- `seasonPPG_overall/home/away` -> corresponding Last-5 PPG fields.
- `seasonScoredAVG_overall/home/away` -> corresponding Last-5 GF/M fields.
- `seasonConcededAVG_overall/home/away` -> corresponding Last-5 GA/M fields.
- `seasonAVG_overall/home/away` -> corresponding Last-5 total-goals averages.
- `seasonMatchesPlayed_overall/home/away` -> sample counts.

FootyStats help states that Last-5 Form uses the team's last five matches and can include matches from different leagues. This is why league-table `currentFormHome/currentFormAway` values must not be used as the overall Last-5 provider field.

Form order is permanently locked: **OLDEST -> NEWEST, left-to-right**. Example `LLLWL` means Loss, Loss, Loss, Win, Loss; final character is the most recent result.

QA requirements:
- form length must equal sample N;
- form-derived PPG must match provider PPG within rounding tolerance;
- overall field must come from `formRun_overall`, never `currentFormHome/currentFormAway`;
- venue fields must come from `formRun_home/formRun_away`;
- provider snapshot UTC must be recorded;
- if exact 5-match provider coverage is below 95% for unique teams, fail closed rather than publish partial provider form;
- no stale values from prior reports may survive a failed refresh.

New workflow:
`.github/workflows/oracle-footystats-form-rebuild.yml`
Script:
`scripts/oracle_footystats_form_rebuild.py`

Lock specification:
`docs/master_omi/MASTER_OMI_V2_1_3_FOOTYSTATS_FORM_SOURCE_LOCK_2026-11-19.md`
Commit: `c6ae7aadecf48e6ec0da61143d0e45dd9662f1f7`

Governance: Oracle V1.6 unchanged; A:ET unchanged; provider intelligence after ET may be corrected in place; future intelligence remains append-only.
## 14–24 Nov 2026 updated Master OMI report — 2026-11-19

Report: `Oracle_Master_OMI_Report_14-24_Nov_2026_UPDATED_50League.xlsx`
SHA-256: `19f6edfd751c442bab419c17c7a642cf270d9981605cbc8bddc1761eeed9355b`

Scope: 14–24 Nov 2026 inclusive, governed 50-League Universe.
Market Intelligence was enriched from the current Master OMI reporting structure and retained legacy intelligence fields.
Verified actuals: 36 fixtures, sourced from `recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv` / FootyStats Match Details API, snapshot 2026-11-19.
Only `VERIFIED_ACTUALS` are populated as scores; pending/unverified fixtures are never represented as 0–0.
Future fixtures from 20–24 Nov are intentionally left without actual scores.
Oracle V1.6 remains unchanged and production betting remains FAIL-CLOSED.
The dedicated FootyStats `/lastx` form-refresh workflow remains authoritative for re-certifying overall Last-5 versus venue Last-5 form; the updated report does not falsely claim that the older form block has been re-certified.

GitHub report checkpoint: `docs/master_omi/MASTER_OMI_14-24_NOV_2026_UPDATED_REPORT_2026-11-19.md`
Commit: `238624877212520018bd4844ff4a27fe56fa21fd`
Binary workbook stored in ChatGPT Library: `/Oracle Master OMI/`.
## Master OMI stale-derivative repair / canonical source rule — 2026-11-19

A user-uploaded workbook named `Oracle_Master_OMI_Report_14-24_Nov_2026_UPDATED_50League(1).xlsx` was audited on 2026-11-19. It was a stale 305-column derivative: the Market Intelligence EU:JD enrichment block contained large numbers of blanks even though the locked canonical V2.1.1 workbook contained the governed values for the same 14–24 Nov fixture window. The derivative also carried an older duplicate FootyStats block in JY:KS that is not part of the current canonical schema.

Permanent rule:
- For future Master OMI report generation, use the locked canonical workbook `Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx` as the Market Intelligence schema/data source of truth.
- Do not generate a new 305-column derivative or reintroduce the legacy JY:KS duplicate block.
- Current canonical Market Intelligence ends at JD (264 columns); future intelligence appends after JD.
- A:ET remains immutable.
- For the 14–24 Nov 2026 window, the canonical workbook contains 387 governed fixture rows and complete populated LTSS/form/FootyStats fields except for fields where verified provider/history evidence genuinely does not exist. Those exceptions are explicit missingness states, not blank cells to be silently filled.
- The remaining legitimate gaps in the 14–24 Nov canonical block are concentrated in H2H/league historical goal-context fields and two venue-form/source-ID cases; they must remain explicit unavailable states unless fresh verified evidence is acquired.
- Team Strength LTSS_V1.1 values are present and should be used as the current research-only team score block: 50–150 league-relative scale, Overall + Attack + Defence, with status/confidence/as-of metadata.
- Never use the stale uploaded derivative as the template for weekly reporting when it conflicts with the locked canonical workbook.

Canonical workbook SHA-256 verified 2026-11-19: `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`.


## Master OMI V2.1.1 — permanent weekly reporting contract — 2026-11-19

The validated canonical workbook is now the operational reporting baseline:
Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx
SHA-256: 9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e

Validated Market Intelligence structure:
- 755 rows x 264 columns.
- A:ET (150 columns) is immutable.
- EU:JD (151:264) is the current append-only intelligence contract.
- Future additions begin at JE; never insert into or reorder existing columns.
- Freeze pane is A2 and the Market Intelligence filter range is A1:EI755.

Canonical EU:JD metadata mapping:
- EU:EV: FootyStats overall Last-5 form and Last-5 PPG.
- EW:FB: FootyStats Last-5 GF/M, GA/M and total-goals averages.
- FC:FL: FootyStats venue Last-5 form, venue PPG, GF/M and GA/M.
- FM:FN: FootyStats league position.
- FO:GB: BTTS, over/under, clean-sheet, failed-to-score and sample-size metrics.
- GG:GJ: FootyStats source fixture IDs for overall and venue samples.
- GK:GV: empirical/derived pre-match goal and BTTS market-intelligence signals.
- GW:GZ: provider outcome probabilities and provider prediction-risk fields.
- HA:HF: xG provider values and xG audit fields.
- HG:HI: xG temporal provenance, predictive-use and betting-eligibility governance.
- HJ:HZ: league goal environment, historical goal consensus, evidence quality and goal-signal research fields.
- IA:IE: signal quality, evidence label, history cutoff, source/join status and data-quality status.
- IF:IQ: governed Last-3 PPG/points/WDL/GF/GA/sample fields.
- IR:JD: LTSS_V1.1 team-strength fields: version, window, Home/Away overall scores, difference, attack/defence scores, status, backtest note, as-of date and confidence.

Form interpretation is permanently fixed:
- FootyStats form strings are read left-to-right from oldest qualifying match to newest qualifying match.
- Example LLLWL = Loss, Loss, Loss, Win, Loss; the final character is the most recent match.
- Venue form uses the same chronological convention but only qualifying home/away venue matches.
- Last-3/Last-5 features must be strictly pre-kickoff; no same-time or post-kickoff match may enter a feature window.

Weekly report generation must be seamless and automated at the data-contract level:
1. Start from the canonical workbook above; never start from a downloaded derivative.
2. Reconcile the governed fixture spine to FootyStats using exact identity first; no silent fuzzy matching.
3. Populate every applicable Market Intelligence field into its governed column.
4. Preserve provenance/source IDs, history cutoffs, status, confidence, sample size and quality metadata alongside the metric.
5. Run a completeness/column-alignment QA before delivering the workbook. A blank in a governed field is acceptable only when the source genuinely has no verified value and the corresponding status/missingness metadata explains why.
6. Run type/range sanity checks so percentages, PPG, GF/M, GA/M, scores and probabilities are stored as sensible human-readable numeric values; never expose workflow/run IDs as analytical values.
7. Run chronology checks for Last-3/Last-5 and venue form.
8. Run cross-field checks: form sample size vs form string length; PPG/points consistency; source fixture IDs vs stated sample; team score status/confidence/as-of alignment.
9. Run a final report QA comparing the generated workbook against the canonical schema before presenting it to Nolan.
10. Only then provide the report. If a field is genuinely unavailable, explicitly label it as unavailable/unverified rather than silently leaving a misleading blank.

Non-negotiable: Nolan should be able to request “Master OMI for the upcoming fixtures” without manually identifying missing columns or repairing the workbook. The technical reconciliation, extraction, validation and schema checks are Gem's responsibility.


## Master OMI 100% Completion / Public-Repository Continuation Control — 2026-11-28

This section is the current continuation checkpoint. It is binding project memory and exists to prevent restarting work from scratch.

### Current operating repository
- Active execution repository: `dtnzv5by8c-ship-it/oracle-validation-learning`.
- The public repository is the execution/source-of-truth for current-data, validation, reconciliation, QA and workflow logic.
- The private `oracle-football-data` repository is NOT to be used, dispatched, depended upon, or written to for ongoing execution.
- Do not revert to the private-repository checkout pattern merely to make a workflow green.

### Locked reporting period
- Reporting period: **2026-11-27 through 2026-12-02 inclusive**.
- Timezone: UTC.
- Period ID: `OMI-2026-11-27_2026-12-02`.
- Control file: `config/master_omi_reporting_period.json`.
- The locked period is the sole fixture-admission boundary; `LOOKAHEAD_DAYS` must not expand the report universe.
- Refreshes may update provider data inside the locked period but must never redefine the period.

### Current governed data state
- Current governed spine: **301 fixtures**.
- Governed league universe: **50 leagues**.
- Fixture-bearing seasons may be fewer than 50; this is not a defect.
- Prediction ledger: **301/301 exact Fixture-ID parity**.
- Team State: **301/301 exact Fixture-ID parity**.
- FootyStats Market Intelligence: **301/301 exact Fixture-ID parity**.
- Pre-match-only chronology controls: PASS.
- Exact Fixture-ID reconciliation: PASS.
- No fuzzy matching, row-number joins, historical fallback, estimates, zero-fill or post-kickoff evidence.
- Oracle V1.6 production logic: unchanged.
- Master OMI Market Intelligence: **264 columns**; A:ET is immutable.
- Current weekly row count is variable and must not be forced to the historical 754/755-row shape.

### Permanent fixes already implemented
- Locked reporting-period boundary and spillover prevention.
- Removal of obsolete fixed-row/fixed-season assertions.
- Exact Fixture-ID reconciliation with provider Fixture ID authoritative; duplicate provider IDs rejected.
- Current-surface builder made safe/non-destructive.
- Market Intelligence CURRENT validation.
- Derived eligibility outputs removed from mandatory-input gate.
- Authoritative Team State mappings for release-critical Last-5 fields.
- Prediction-ledger machine-readable evidence persisted into current-data artifacts.
- Intentional NO_BET rows classified rather than treated as missing mandatory predictions.
- FootyStats season-selection logic corrected so 50 governed leagues do not require 50 distinct fixture-bearing season IDs.
- Current public execution path hardened around the rolling 50-league governed spine.

### Current 100% blocker
The remaining blocker is **canonical XLSX binary materialisation inside the public execution workflow**.

The canonical workbook remains governed by:
`Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx`
SHA-256:
`9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`

The canonical binary MUST NOT be published into the public repository, including:
- the full XLSX;
- A:ET surface chunks;
- canonical surface JSON;
- encoded/base64 workbook blobs;
- any equivalent reconstruction that exposes the canonical workbook publicly.

The public workflow currently still contains a legacy/private-repository canonical-binary checkout gate. That dependency is inconsistent with the current public-only execution direction and must be removed/replaced before 100% certification.

### Required path to 100%
1. Keep the public repository as the execution source.
2. Keep the canonical workbook outside public Git history.
3. Establish a governance-compliant secure CI injection/materialisation mechanism for the canonical binary, or another approved controlled source accessible to the public workflow without publishing the binary.
4. Remove the private-repository checkout as a required canonical source.
5. Run the public current-data workflow against the locked 27-Nov–2-Dec period.
6. Run the Excel exporter/build workflow using the canonical SHA and 301-fixture governed spine.
7. Validate:
   - exact Fixture-ID parity;
   - 50-league universe;
   - locked reporting period;
   - 264 Market Intelligence columns;
   - A:ET cell-for-cell preservation;
   - native Excel types;
   - formulas;
   - workbook XML;
   - chronology/pre-match controls;
   - PIT validation;
   - no fuzzy/historical fallback/zero-fill;
   - variable row count;
   - Oracle V1.6 unchanged.
8. Complete the independent Master OMI 100% QA gate.
9. Publish the certified workbook only as an artifact/controlled deliverable, NOT as a public-repository binary.
10. Preserve the final run IDs, artifact digest, workbook SHA and QA evidence in this memory pack.

### User action required
Nolan does **not** need to restart the project or recreate data.

If the secure canonical-binary injection mechanism is already available to the GitHub workflow, Nolan should run the public exporter/current-data workflow and Gem should then inspect the run, repair any remaining failures, and complete QA.

If no secure injection mechanism is configured, simply rerunning the exporter will reproduce the same canonical-materialisation failure. In that case the next required action is to configure that controlled input mechanism; a public upload of the canonical workbook is NOT an acceptable workaround.

### Continuation rule
**Never restart. Continue from this checkpoint.**
The objective is not to redesign Oracle, rebuild the canonical workbook, or reopen A:ET. The objective is to close the final execution/materialisation control and then certify the already-validated 301-fixture current report to 100%.


## Master OMI 100% blocker correction — encrypted canonical CI payload — 2026-11-28

This section supersedes the earlier proposed Base64 repository-secret mechanism.

### Root cause confirmed
- The approved canonical workbook is 4,800,304 bytes.
- Its Base64 representation is approximately 6.4 MB.
- GitHub Actions secrets are limited to **48 KB**, so the secret name `MASTER_OMI_CANONICAL_XLSX_B64` cannot carry the canonical workbook.
- The previous PowerShell `Set-Clipboard` issue was only a Windows PowerShell compatibility problem; the larger architectural blocker is the GitHub secret-size limit.
- GitHub officially documents a GPG/AES256 workaround for secrets larger than 48 KB: commit only the encrypted file and store only the decryption passphrase as the GitHub Actions secret.

### New governed materialisation design
- Public execution repository remains: `dtnzv5by8c-ship-it/oracle-validation-learning`.
- Canonical workbook plaintext remains outside public Git history.
- The public repository may contain **only an encrypted GPG/AES256 canonical payload**, which does not expose or reconstruct the plaintext without the passphrase.
- Required encrypted path:
  `ci/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx.gpg`
- Required GitHub Actions secret:
  `MASTER_OMI_CANONICAL_PASSPHRASE`
- The workflow decrypts only at runtime, verifies the exact canonical SHA, copies the verified workbook into the build workspace, and removes the plaintext canonical runtime copy before completion.
- Plaintext XLSX, A:ET chunks, canonical surface JSON, Base64 workbook blobs, or equivalent plaintext reconstruction must never be committed to the public repository.
- Canonical SHA remains:
  `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`.

### Workflow implementation
Permanent workflow commit:
`f93a68a79a13c83349b63ecfc3fc6f72049fee0a`

The workflow now:
1. checks out the public repository;
2. requires `MASTER_OMI_CANONICAL_PASSPHRASE`;
3. requires the encrypted `.gpg` canonical payload;
4. decrypts at runtime;
5. verifies the canonical SHA-256;
6. continues through the existing 50-league, exact Fixture-ID, 264-column, A:ET immutability, chronology, build and certification gates;
7. removes the plaintext canonical runtime copy;
8. uploads only the certified current workbook as a workflow artifact.

### User action to close the blocker
Nolan needs to perform only these two controlled setup actions:
1. Encrypt the already-verified canonical XLSX locally with GPG/AES256.
2. Add the passphrase as `MASTER_OMI_CANONICAL_PASSPHRASE` and upload **only the resulting .gpg file** to the public repository at the governed path above.

Do not upload the plaintext XLSX.

### Continuation rule
The project is not restarting. All previously validated 301-fixture / 50-league current data, locked 27-Nov–2-Dec 2026 reporting period, Oracle V1.6 logic, canonical schema, A:ET immutability, exact Fixture-ID controls and permanent fixes remain in force.

The objective remains: **close the canonical runtime materialisation gate and certify Master OMI to 100%.**


## Scheduled-task non-regression control — 2026-11-28

- The only active Project Oracle scheduled gate is **Master OMI MI QA — 100% Gate (Read-Only)**, automation ID `6aff2ac2aacc819187a6fe78f8ff6d8f`, hourly at :55 Africa/Johannesburg.
- This gate is now explicitly READ-ONLY. It must not dispatch, rerun, cancel, edit, delete, overwrite, refresh, or otherwise interfere with an active current-data producer, FootyStats ingestion, Team-State build, Master OMI export, certification workflow, canonical payload, current artifact, branch, or secret.
- If a governed build is active, the QA task audits only and reports the active run. It must not create artificial freshness, repeat successful work, weaken controls, or change Oracle V1.6/A:ET/schema/PIT/exact-ID rules.
- Root-cause remediation, continuous build, Accuracy, and Signal Validation automations remain **paused** while the final certification path is being closed. They must not be re-enabled merely to create activity; any future reactivation must be coordinated around the governed build and must not introduce concurrent writes or duplicate workflow execution.
- This scheduling posture is intentional: **one independent read-only release gate, no competing writers** during final Master OMI certification.
- Current-data workflow `Oracle Public Current Data Execution #111` completed successfully on 2026-11-28 and is the authoritative fresh-data handoff for the next Master OMI export attempt.
- Continuation rule: never restart the project. Complete the current export/certification chain, then re-evaluate scheduled automation roles after the 100% gate is achieved.

## Master OMI 100% Gate Sequencing / Freshness Control — 2026-11-28

### Confirmed state
- Public current-data workflow **Oracle Public Current Data Execution #111** completed successfully on 2026-11-28.
- Its current-data processing chain passed and published the 301-fixture current-state bundle.
- The authoritative rolling-spine manifest currently reports **301 fixtures / 50 leagues** but generated_utc=2026-11-28T04:24:33.197931+00:00.
- The Master OMI exporter freshness gate is 90 minutes. Therefore the exporter must correctly fail closed while that spine remains stale, even though downstream current-data processing completed later.
- This is a sequencing/freshness issue, not a reason to weaken the 90-minute gate.

### Correct next sequence
1. Refresh the upstream rolling 50-league fixture/MI producer so that the governed spine and manifest are genuinely regenerated.
2. Confirm the fresh manifest, exact 50-league governance, current fixture set, unique Fixture IDs and no forbidden matching/fallback flags.
3. Allow the downstream current-data parity chain to consume that fresh spine.
4. Run/allow **Oracle Master OMI Excel Export** only after the fresh spine is available.
5. Certify 264 columns, variable current rows, exact Fixture-ID parity, A:ET immutability, Excel types/formulas/errors, PIT/provenance and final workbook SHA.

### Non-regression rule
- Do NOT relax the 90-minute freshness gate.
- Do NOT rerun Master OMI repeatedly against the same stale spine.
- Do NOT rewrite generated_utc or copy old artifacts to manufacture freshness.
- The read-only QA automation remains the only active Project Oracle automation during final certification; root-cause remediation, continuous build, Accuracy and Signal Validation automations remain paused.
- If a current-data consumer succeeds but the rolling-spine manifest remains stale, treat the upstream spine producer as the blocker.



## Master OMI live continuation checkpoint — 2026-11-28 07:21 UTC

- **Oracle 50-League Upcoming Fixture + MI Build #87** completed **SUCCESS**: run `46120731440`.
- The build published the fresh rolling-current evidence to `main`.
- Latest `main` commit after the successful build: `44d294f308df5eaaefd22b651dd182753fea4a75` — **Persist rolling 50-league current fixture and MI artifacts** — 2026-11-28 07:20:50 UTC.
- Build artifact: `oracle-50league-omi-rolling-current`, artifact ID `15253836790`, digest `sha256:ee95efaf772a57194b158047c678b6aec8fb6d29f34f1e4d6f82d43bfd68052a`.
- This means the previous stale-spine condition is now expected to be cleared on `main`; the downstream Master OMI Excel workflow must consume this latest `main` state.
- The Master OMI Excel workflow is configured to trigger on both the current-data workflow completion and the current-data artifact push. Its concurrency group is `master-omi-current-export`, so duplicate triggers must not be allowed to create competing writers.
- **Do not manually rerun Excel repeatedly.** First inspect the newest exporter run after current-data commit `44d294f...`; if it fails, diagnose that run rather than starting another overlapping run.
- Canonical materialisation remains governed by the encrypted public-repo payload plus `MASTER_OMI_CANONICAL_PASSPHRASE`. The canonical plaintext must remain outside public Git history.
- Canonical SHA remains: `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`.

### Scheduled-task safety posture — reaffirmed 2026-11-28
- Exactly **one** Project Oracle automation is active: **Master OMI MI QA — 100% Gate (Read-Only)**, ID `6aff2ac2aacc819187a6fe78f8ff6d8f`.
- Accuracy, Signal Validation, Data Integrity, root-cause remediation and other competing Project Oracle automations remain paused during final certification.
- The active QA task must never dispatch, rerun, cancel, edit, delete, overwrite, refresh, or race any producer/export/certification workflow.
- If a governed workflow is active, QA audits only and reports it.
- No timestamp rewriting, stale-artifact substitution, public canonical plaintext publication, fuzzy matching, historical fallback, or production-model/A:ET changes are permitted.
- This is the deliberate **single-writer / read-only-gate** posture for final certification.

## Master OMI Finalisation — Producer/Consumer Sequencing Fix — 2026-11-28

- Canonical encrypted payload restored at `ci/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx.gpg`.
- Exporter successfully decrypted and SHA-verified the canonical XLSX with SHA-256 `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`.
- Diagnosed a real producer/consumer race: the rolling 50-league producer refreshed the current fixture spine to 296 fixtures while the public prediction ledger was still the prior 301-fixture snapshot. The Excel exporter correctly failed closed rather than combining mismatched evidence.
- Permanent fix applied in `.github/workflows/oracle-public-current-data.yml`: removed the independent `:20` hourly schedule. Current Data is now a downstream consumer triggered by successful completion of the `:15` rolling-spine producer (plus manual/push control paths), preventing the scheduled consumer from racing the producer.
- Fix commit: `230fa69032b60331dd9c6c43807a7042b4366b27`.
- Current Data run `46121474832` succeeded after the fix.
- Current authoritative fixture spine, prediction ledger, Team State and FootyStats MI are now all exactly **296 fixtures**, with exact Fixture-ID parity.
- Latest prediction-ledger publication commit: `7876e510393805ed1fdf6d424d14325f91e74c9b`.
- Excel export remains fail-closed until it is manually/explicitly started against this now-consistent 296-fixture current state. Do not bypass the parity gate.
- Scheduled-workflow principle locked: producer first, dependent consumer second; no independent timer may race or overwrite a release-critical current-state input.
- Never restart the project or weaken the gates. Continue from this checkpoint.

## Finalisation checkpoint — A:ET hash methodology and five-hour coverage — 2026-11-28 08:xx UTC

### Current release evidence
- Rolling fixture spine/current prediction ledger/current Team State/FootyStats MI were last verified as 296 rows each with exact Fixture-ID parity and 50 governed leagues.
- Excel export run #91 (46126565266) failed inside the builder at `MASTER_OMI_BLOCKED_CANONICAL_A_ET_BASELINE_HASH_MISMATCH`.
- The diagnostic exposed a 755-row x 264-column canonical worksheet and a computed hash `235c0e8626a840a5905eb23583127014e66f924307974b6e2399b66f2d8`, which differs from the locked contract hash `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`.
- This proves the present implementation's hash serialization is incomplete/wrong for the governed definition, NOT that the canonical file is corrupt: whole-workbook SHA is still verified at materialisation.
- The governing A:ET specification is `docs/master_omi/MASTER_OMI_A_ET_IMMUTABLE_HASH_2026-11-20.md`: cell values, native types, number formats and comments are included. A simple (coordinate,value) JSON hash is not equivalent and must not be substituted.
- Existing QA history independently records A:ET semantic value differences = 0 but native-type differences = 1,269 in a prior candidate; do not normalize or alter A:ET. The canonical baseline remains authoritative.

### Builder / workflow defects already corrected
- Keep verified canonical runtime copy at builder input path as well as work/base path: commit `16f385775694cafe946fbff8e6a1ea51927026ff`.
- Apply `copy_style` to both alignment and protection assignments in builder overlay: commits `11986eba9dd83e40e5f0f00af8f514e24f29b330` and `8c4bb7ca7bbda63b5aced7e7da0032bb1103cbcd`.
- Builder now loads a separate untouched canonical workbook instance and computes a provisional A:ET hash; diagnostic failure now prints payload details: commits `49870beb10cbd64bd6aec749487a2e88d788bad2`, `570394854ac94df7e9357f840dc4a4ad9143c033`, `616049be003f7a28a2574dd7f16db3293ee49ed4`, `e00d1ef3946129f79bbd4f8bc4efbf8a553e03b2`.
- Exporter certification now compares build hash and runtime baseline hash: commit `a311902fb00d4892e9122e9d1f100649cca3cceb`. This is still pending validation because builder hash methodology must first match the governing full A:ET cell/value/type/number-format/comment algorithm.
- Failed/cancelled attempts in this debug sequence: #79 46125438478 (canonical path), #80 46125616032 (StyleProxy copy module misuse), #81 46125678342 (remaining StyleProxy), #82 46125736571 (A:ET output/base comparison), #83 46125805450 (A:ET output/base comparison), #84 46125945598 (attempt to seed separate baseline/expected hash), #86 46126118547 (syntax/initialisation typo), #87 46126179572 (computed A:ET hash differs), #89 46126284338, #90 46126364931 and #91 46126565266 (still hash mismatch). These are not certified releases; no artifact accepted.

### Scheduled coverage during Nolan's absence
- QA observer remains enabled hourly at :55 Africa/Johannesburg: `6aff2ac2aacc819187a6fe78f8ff6d8f`, read-only, no writes or workflow dispatch.
- Controlled remediation writer enabled for five hourly cycles starting 10:40 SAST: `6b030cbf6cf481918c2ff41286bbc524`, schedule COUNT=5. It must inspect active workflow runs first; if any producer/consumer/exporter is queued/running, it must do read-only observation and make no writes. It may implement only evidence-backed small workflow/builder fixes when all governed runs are complete, and must never dispatch manually, touch source data/API, weaken any gate, change A:ET, or modify Oracle V1.6.
- Other Accuracy, Signal Validation, Data Integrity, Continuous Build and broad legacy remediation automations remain paused. This is one controlled writer plus one read-only QA observer; not multiple competing writers.
- No scheduled automation provides continuous background execution: checks occur at scheduled hourly invocations. User should review latest run/notification after return.

### Immediate next technical action
- Reconstruct the exact canonical A:ET hash algorithm from the original QA/immutable hash implementation/evidence (including values, types, number formats, comments and any explicit empty-cell conventions), then implement one deterministic shared hash function used on the untouched baseline and candidate output.
- Do not change the expected SHA, compare only values, bypass the A:ET gate, or use whole-workbook SHA as a substitute for A:ET.
- Once algorithm is proven, run focused deterministic regression on canonical source; then allow one export attempt and inspect certification plus artifact. Continue from this checkpoint; do not restart.



## 2026-11-29 — Live readiness and automation reactivation

Current authoritative checkpoint: `docs/master_omi/checkpoints/2026-11-29-live-readiness-and-automation-reactivation.md`.

- The encrypted V2.1.2 canonical workbook is present at `ci/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx.gpg`; whole-workbook SHA-256 is `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`. Protected A:ET hash remains `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`; never modify or relax.
- Locked OMI period remains `OMI-2026-11-27_2026-12-02`. Monday 30 Nov refresh must use explicit dates 2026-11-27 through 2026-12-02, not rolling seven days. The sequential GitHub coordinator is workflow_dispatch-only and provider-backed.
- Three ChatGPT tasks are now enabled hourly in Africa/Johannesburg: Build :00 (single writer, no provider/API calls or spend), Signal Validation :20 (read-only), Accuracy QA :40 (read-only). Their IDs are in the checkpoint. Only Build may write.
- Last source generation: 164/164 exact Fixture IDs, 50 leagues; FootyStats MI 984 direct values / 4,592 unavailable. Generation timestamp 2026-11-29T05:56:37Z is stale for the 90-minute exporter freshness gate.
- Latest readiness audit found the public V1.6 production engine missing and current 164-row ledger without required strict provenance. Same-generation risk coverage remains blocked on V1.6; final gate remains 90%, fail-closed.
- Current A:ET serializer does not reproduce the locked hash. Historical Run 11 Library workbooks do not contain the exact current serializer implementation. Do not infer a substitute.
- Report label `OMI Report DD Mon YYYY N#` is implemented in the main exporter and is allocated only on successful certified export.
- Production/betting eligibility remains FALSE until V1.6 production evidence, A:ET hash proof, freshness, point-in-time provenance, and independent final workbook QA pass.


## 2026-11-29 — User reconfirmed public-repository-only execution

Nolan explicitly reconfirmed that all Project Oracle configuration and ongoing work must be carried out in the public repository, not the exhausted private repository.

- Authoritative ongoing execution repository: `dtnzv5by8c-ship-it/oracle-validation-learning`.
- Private repository `dtnzv5by8c-ship-it/oracle-football-data` is exhausted and prohibited for all ongoing execution.
- Do not access, search, fetch, clone, read, write, dispatch, or depend on the private repository.
- All code, workflow configuration, fixtures, current evidence, OMI reports, checkpoints, report registry and automation handovers must be stored/managed in the public repository.
- If a required production engine, prediction ledger, source snapshot, or serializer is not available in admissible public evidence, record the exact public-side dependency and remain fail-closed. Do not retrieve it from the private repository or create a substitute from unverified information.
- This boundary applies to all three scheduled lanes: Build is the only public-repository writer; Signal Validation and Accuracy QA are public-evidence-only read-only auditors.
- Preserve the locked OMI reporting dates supplied by Nolan, canonical encrypted workbook, A:ET hash, 264-column contract and Oracle V1.6 production logic.


## 2026-11-29 — Public final-gate export authorization fix

- Root cause: the public cohort coordinator previously launched Excel export when the final-gate workflow completed successfully, without inspecting the audit's actual fail-closed decision. The audit could also report `completion_percent=100` and `production_ready=true` before workbook assembly and final certification had occurred.
- Permanent fix merged to public `main` in PR #77, merge commit `e790713aa62bbdbaf88493eb654b6e28eaa9f025`.
- The coordinator now downloads the exact same-run final-gate artifact and only launches Excel export for `READY_FOR_EXPORT`, `PRE_EXPORT`, `pre_export_gate_pass=true`, `export_allowed=true`, no blockers, and an exact report-period match. The GitHub token is not forwarded to the signed artifact host.
- The final audit is now explicitly pre-export; overall completion stays capped at 90%, and production readiness/final-release certification remain false until workbook assembly and independent QA pass.
- Final PR-head CI passed: Snapshot Alignment Tests run `46273981443`; H2H Exact-ID Join Tests run `46273981411`.
- Full details: `docs/master_omi/checkpoints/2026-11-29-public-final-gate-export-control.md`.
- No provider request, private-repository access, Oracle V1.6 change, canonical workbook/A:ET change or schema change was made.
- Remaining blockers are unchanged: public V1.6 engine and strict-provenance current ledger missing; original A:ET serializer unavailable; current 164-fixture source stale for the 90-minute freshness gate. Production/betting eligibility remains FALSE.

## 2026-11-29 — Nolan updated the next Master OMI reporting window

- New next-report window: **2026-12-04 through 2026-12-08 inclusive, UTC**.
- Period ID: `OMI-2026-12-04_2026-12-08`.
- Authoritative control: `config/master_omi_reporting_period.json`.
- This supersedes the 2026-11-27 through 2026-12-02 window for the next report only; earlier report records remain unchanged.
- Include every fixture in the governed 50-league universe for the inclusive dates; no hand-selection, rolling lookahead, or reuse of the earlier 164-fixture generation.
- The sequential GitHub coordinator `.github/workflows/oracle-public-current-cohort-pipeline.yml` must be manually dispatched with `report_start_date=2026-12-04` and `report_end_date=2026-12-08`.
- The coordinator is provider-backed. No provider call or GitHub workflow was started while recording this change.
- Preserve canonical workbook/A:ET hashes, the 264-column contract, and Oracle V1.6 logic. Production certification remains fail-closed until the V1.6 strict-provenance ledger and original A:ET serializer gates pass.
- Detailed handover: `docs/master_omi/checkpoints/2026-11-29-reporting-window-update-2026-12-04-to-2026-12-08.md`.

## 2026-11-29 — Permanent Market Intelligence column-contract clarification

- Current Master OMI schema is **264 columns**, with immutable **A:ET (150 columns)** and append-only **EU:JD (114 columns)**.
- The Library workbook named `Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_15Nov2026.xlsx` is a **legacy 239-column review template** ending at IE. It is historical evidence only and must not be used as the current weekly template.
- The current schema source of truth is `docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json`; the encrypted canonical workbook remains the binary source of truth.
- IF:JD is the later Last-3 + Team Score block and must remain part of the 264-column contract.
- New validator: `scripts/validate_master_omi_column_contract.py`. It directly compares candidate A:ET against the supplied canonical binary and validates the full 264-column header/comment contract and current Fixture-ID parity. It does **not** replace or infer the governed A:ET serializer hash.
- The Excel exporter now runs this direct comparison as an additional deterministic gate before report publication.
- Detailed audit: `docs/master_omi/MASTER_OMI_COLUMN_CONTRACT_AUDIT_2026-11-29.md`.



## 2026-12-01 — Nolan approved direct A:ET comparison and export automation alignment

This section is the newest authority where earlier notes in this file conflict.

### Governance decision
- Nolan approved the direct A:ET comparison route on 2026-12-01.
- Active integrity gate: verify canonical whole-workbook SHA-256 `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`, then compare the candidate locked `Market Intelligence` A:ET cell-by-cell against the exact canonical workbook by coordinate, including cell value, native Excel type, number format and comment.
- Historical Run 11 serializer hash `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564` is retained unchanged as a historical reference only. Do not recalculate it, invent a replacement serializer, or treat failure to reproduce it as an active export blocker.
- The canonical 264-column contract is positional. Repeated labels are preserved at their exact positions: H2H Avg Total Goals (31,64), Historical Accuracy Status (32,78), A+ Setup Status (37,79). Never require heading-name uniqueness, collapse positions into a dictionary, rename or delete columns.
- A:ET remains immutable. The variable current fixture surface remains separate as `Market Intelligence CURRENT`; EU:JD stays append-only.

### Public implementation commits
- Builder switched to canonical whole-workbook SHA verification and historical serializer metadata, with direct comparison as the active gate: `0aede756f22ae35454d0eba81df79ca7c364472d`.
- Formal governance decision recorded: `a7ddb497c15d779008d845b8b609a7b4de35feec`.
- Direct validator now allows duplicate labels positionally and reports their positions: `9153b371a72d183f55d535245ee2240177f0ffd8`.
- Regression test now asserts the exact three duplicate-heading position pairs: `5cd5add9c63b6963af9d28f97c673fbc987a5429`.
- Export workflow now runs on relevant governed main-branch changes, executes the positional 264-column regression test, and no longer labels an analysis-only artifact as a certified report: `84938c7650b5f097bd9ac0a63d40f2128bf16f1d`.

### Current locked report period and source generation
- Live authoritative period control: `config/master_omi_reporting_period.json`.
- Current period: **2026-12-04 through 2026-12-16 inclusive UTC**, period ID `OMI-2026-12-04_2026-12-16`. This supersedes earlier stale notes for the next report window only.
- Latest persisted source summary at 2026-12-01 18:15:15 UTC: 50 governed leagues, 561 fixtures, 561 unique provider Fixture IDs, 39 season IDs, 561 Last-5 fully verified, 0 final-cutoff-excluded fixtures, pre-match-only=true, private repo=false, fuzzy matching=false, historical fallback=false. Read live manifests on every run; fixture count and hashes are variable, not hardcoded.
- Same-generation source state previously audited: FootyStats MI 561 rows × 834 columns and Team State 561 rows, exact 561/561 Fixture-ID parity. Recheck the live state before claiming it remains current.
- V1.6 production remains separate and blocked until an authoritative same-generation production engine/ledger and strict provenance are supplied. Do not promote the 164-row RAW_ONLY_UNVALIDATED ledger or research outputs. If other workbook gates pass, the report must be labelled/positioned as analysis-only, not production/betting certified.

### Three scheduled ChatGPT task automations
All are enabled, use Africa/Johannesburg, run hourly and are staggered 20 minutes apart:
- Oracle OMI Build V2 — :00, sole writer.
- Oracle Signal Validation V2 — :20, read-only.
- OMI Market Intelligence Column QA — :40, read-only.
Their saved prompts have been refreshed to follow the 2026-12-01 direct-comparison decision, use live variable fixture counts, preserve the 50-league scope and separate production certification from analysis-only export.

### Current export execution
- Export workflow `.github/workflows/oracle-master-omi-excel.yml` was changed to trigger on relevant main-branch updates and now includes `tests/test_master_omi_column_contract.py`.
- Its push-triggered Run #106 is `46724218677`, launched from commit `84938c7650b5f097bd9ac0a63d40f2128bf16f1d`. Initial canonical materialisation, report naming, 50-league freshness, source parity and variable-row contract steps passed; exact matching, overlay, and positional column-contract tests passed; builder execution was in progress at the latest inspection. Do not claim export success until the full job concludes and the report artifact is confirmed.
- The exporter assigns `OMI Report DD Mon YYYY N#` using prior successful completed exporter runs on the same Africa/Johannesburg date. A separate `reports/omi_report_registry.csv` was not found; do not claim it exists or block the export on it. Record successful workflow run ID, artifact name and checksum as durable report evidence.
- For a new date range later specified by Nolan, public coordinator `.github/workflows/oracle-public-current-cohort-pipeline.yml` accepts explicit `report_start_date` and `report_end_date` inputs and runs provider-backed production stages. Do not call provider APIs, spend credits or dispatch that coordinator without Nolan's explicit authorization for that run. Never silently reuse the current period for a different requested range.

### Next action
- Complete and inspect Export Run #106. Confirm build status, direct A:ET comparison, 264-column comments/header/ID/error checks, and artifact availability.
- Run independent read-only Column QA against the actual candidate workbook after it exists, then Signal Validation on the same generation.
- Fix only evidence-backed failures; never alter A:ET or V1.6 production logic.

## 2026-12-01 — Current analysis-only workbook export, metadata refresh and manual coordinator control

### Latest successful Master OMI artifact
- Export workflow Run #110: `46726718697`, conclusion SUCCESS, commit `ce57631159abff56d0dda07a4339d3d338ec0b8f`.
- Artifact: `OMI Report 01 Dec 2026 N4`, Artifact ID `15527893833`, ZIP digest `sha256:b06a4bfe7277a484ff75167695bae21c76ed4bdcd8cfe8ec03a45370824380c7`.
- Workbook SHA-256: `70455d2b66d243d6e8209da8b9a2dacfd12ffc304b17756d9f162b96683d4f83`.
- Run #110 passed every export step: canonical workbook materialisation/SHA, current 50-league freshness and identity, source parity, variable 264-column contract, exact-match/overlay/positional heading tests, build, workbook certification, direct A:ET comparison, daily naming and artifact upload.
- Current sheet dimensions: `Market Intelligence CURRENT` A1:JD562 = 561 data rows × 264 positions, exactly matching the current governed fixture count. The sheet has no blank cells, no formula cells and no Excel error cells. This is a value-based analysis workbook; the absence of formulas is not a claim that a historical formula-count contract has been certified.
- The locked `Market Intelligence` sheet remains the 755-row canonical reference and is byte/cell protected by the approved SHA + direct A:ET gate. The variable current cohort is on the adjacent `Market Intelligence CURRENT` sheet.
- `Report Metadata` and `Market Data Coverage` are now refreshed for the exact current period/generation. The Report Metadata tab explicitly states that other inherited supporting tabs (including historical 50-League Coverage and prior audit sheets) are canonical historical snapshots, not current-window analytics. Do not present those legacy sheets as current data.

### Latest source cohort
- Period: `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 UTC inclusive.
- Governed universe: 50 leagues; 561 fixtures; 561 exact provider Fixture IDs; 39 season IDs.
- Spine SHA-256: `e0ee32ece30bb8aac0b8a48826e9450c6b6ca80ca69e67cecf3988cec5b6aa4d`.
- Fixture-ID set SHA-256: `9e10975078a8944dc505d9933875401f276d308bae9053fad52959ae77ae0ba9`.
- FootyStats intelligence summary: 43,758 metric instances; 40,392 direct provider values; 3,366 explicitly unavailable; 0 unverified; 0 denominator-unavailable. Exact 561/561, no ambiguous/unmatched, no fuzzy matching or historical fallback.
- Team State manifest: PASS, 561 rows, exact current spine hash and Fixture-ID set hash, strict pre-kickoff.
- This does not establish V1.6 production prediction provenance: same-generation authoritative V1.6 production engine/certificate and prediction ledger are still absent. Risk remains blocked. N4 is an analysis-only artifact and must not be called production/betting certified.

### Root-cause corrections now in live public main
- Builder cell styles are copied independently using `copy_style(src._style)` to prevent writing date values in the current surface from mutating canonical A:ET number formats. Regression test added.
- Canonical positional duplicate labels are explicitly allowed at positions (31,64), (32,78), and (37,79), not collapsed by heading text.
- Builder verifies the canonical whole-workbook SHA and retains the historical Run 11 serializer hash only as reference.
- Builder refreshes Report Metadata and Market Data Coverage from the exact current generation; validates the FootyStats summary generation and hash lineage before writing.
- Latest builder commit: `61f742566dfd2be5c608520ae1738a93e776129c`; metadata/coverage regression test: `ce57631159abff56d0dda07a4339d3d338ec0b8f`.
- Export workflow commit `074f046e7f4de33527d6c2d9128f49b39d784240` restores `workflow_dispatch` only. Export must remain manual/coordinator-dispatched, never push-triggered. The public current-cohort coordinator is the only path that can sequence exact-date producer refresh through reconciliation, intelligence, integration, risk/final gate and export. The exporter must only be invoked after the coordinator confirms same-run final-gate evidence.
- A push-trigger experiment caused locked orchestration tests #57/#58 to fail because the repo explicitly requires manual/coordinator-only export. The push trigger has now been removed. The test failure was caused by that temporary trigger, not by the build/data/direct-comparison path. Confirm the next controlled test suite run passes against HEAD after the revert.

### Future date-range operation
- Nolan's exact future fixture start and end dates remain to be supplied. Do not silently use the current 4–16 Dec period for a different request.
- Public producer workflow requires explicit `report_start_date` and `report_end_date`; use the public coordinator with those exact dates once Nolan specifies them and authorizes provider-backed refresh for that range.
- Keep the three ChatGPT tasks enabled hourly in Africa/Johannesburg at :00 Build (single writer), :20 Signal Validation (read-only), and :40 Column QA (read-only). Their prompts must preserve manual coordinator export, direct A:ET comparison, exact dates, 50 leagues, and analysis-only vs V1.6 production separation.

### Immediate next checks
1. Confirm the first controlled orchestration test run after restoring workflow_dispatch-only behavior.
2. Let :20 Signal Validation and :40 Column QA inspect the latest current HEAD and N4 artifact; their older result reports must not be reused as current.
3. When Nolan provides fixture dates, validate date range and source coverage, then execute the public coordinator sequence with same-generation evidence.


## Master OMI current workbook audit and column-by-column rebuild — 2026-12-02

The uploaded `Oracle_Master_OMI_Report_02Dec2026_N2_6NewFields(1).xlsx` was inspected directly. SHA-256: `adee39156b87ee92b5bc1cc4ccb89815cc68db112027ef508ec9537f9b2c1de7`.

Verified structure:
- `Market Intelligence`: 755 rows x 264 columns (A:JD), 754 fixture rows, 264 header comments. Keep as locked historical/canonical reference.
- `Market Intelligence CURRENT`: 562 rows x 268 columns (A:JH), 561 current fixtures, 268 header comments. First 264 headings exactly match the historical sheet; JE:JH are the four FootyStats Match Potential fields.
- `Market Data Coverage` is the refreshed current-window summary. Other supporting tabs in this workbook are inherited historical snapshots and are not automatically current-window evidence.
- No `OMI REBUILD` sheet exists yet. No Excel formulas exist anywhere in this uploaded workbook.
- Current reporting window is `OMI-2026-12-04_2026-12-16`, exact inclusive UTC dates 4–16 Dec 2026; 50 governed leagues, 561 fixtures, 39 league seasons with fixtures, 561 exact FootyStats identities, 1,122 verified Last-3 PPG side values, 561 strict pre-kickoff source fixtures, zero verified actual results.

Current field status:
- Each of JE:JH has 517 numeric values and 44 unavailable values. The 44 are `PROVIDER_MATCH_NOT_VERIFIED_AS_UPCOMING_HOME_AWAY_FIXTURE`; never estimate or zero-fill.
- Current IT/IU/IV contain TFSI_V1.0 0–100 descriptive scores, with 74 full-evidence and 487 partial-evidence rows. However copied comments in CURRENT and the historical sheet describe legacy LTSS 50–150. This is a real semantic conflict: do not treat TFSI and LTSS as the same field or scale. Keep TFSI research-only and append explicit TFSI versioned columns after JH if retained; preserve legacy LTSS semantics and values.
- Oracle V1.6 has no admitted same-generation production prediction ledger/certificate in this export. Status remains ANALYSIS ONLY; no production/betting certification.
- The first current fixture row has TEAM_SCORE_AS_OF `2026-12-02T06:24:29.535889+00:00`; this is not proof every source field shares that retrieval time.

User-approved rebuild architecture:
1. Preserve historical `Market Intelligence` unchanged.
2. Use `Market Intelligence CURRENT` as the current-generation source input.
3. Create a new independent `OMI REBUILD` formula/calculation layer (not yet in the uploaded file).
4. Rebuild every field one at a time using its row-1 comment, exact upstream source field, Fixture ID/team/season/report-period joins, point-in-time cutoff, sample rule, data type, missingness reason and independent validation.
5. Standardise visible missing numeric values as `N/A`, preserve real zero, use `PENDING` only while retrieval is active, and retain reason/status in a separate field.
6. No row-number joins, fuzzy matching, cross-league substitution, historical fallback, estimation, zero-fill or post-kickoff data. All source fields must be current for the respective fixture.

The detailed audit and complete column-by-column work sequence are recorded in:
- `docs/master_omi/checkpoints/2026-12-02-current-workbook-audit-and-rebuild-handover.md`
- `docs/master_omi/MI_COLUMN_REBUILD_PLAN_2026-12-02.md`

Latest known public export checkpoint: workflow run `46866149420`, artifact `15596955288`, name `OMI Report 02 Dec 2026 N2`, export head `1bfaf5dd265ca9e670932043491a6ce8d31efbf7`.

Three active hourly automations remain in place; do not duplicate:
- OMI Market Intelligence Column QA — `Automation_c7f6bb8beef88191a3b6fb2f7ad3efc4` at :40.
- Oracle Signal Validation V2 — `Automation_a28a323f81f0819184d0c1facf5474c5` at :20.
- Oracle OMI Build V2 — `Automation_6aa2d1acda8c819189ebefc3238db39f` at :00.

Editing note: the spreadsheet editing service returned a broken-pipe/transport error in this chat. No edits were saved to the uploaded workbook. Resume from the public GitHub state, recheck live `main` HEAD, and follow the new column rebuild plan. Only public repository `dtnzv5by8c-ship-it/oracle-validation-learning` is authorised; `oracle-football-data` is prohibited.


## 2 December 2026 — live source reconciliation and first pull-through repairs

New field register: `docs/master_omi/MI_COLUMN_REBUILD_REGISTER_2026-12-02.md`.

Live current-source verification:
- The governed fixture spine, FootyStats Intelligence and current Team State each contain 561 unique Fixture IDs with exact 561/561 parity.
- Fixture date, kickoff, home/away names, league season and provider home/away IDs reconcile exactly between spine and both current sources.
- Team State cutoff/retrieval fields (state PIT cutoff, state max_time, history retrieval, home/away Last-5 cutoff and home/away venue cutoff) are all present and strictly pre-kickoff for 561/561 fixtures.
- Both home/away Last-3 and Last-5 samples are complete for all 561 fixtures. Total side values = 1,122 for each window; PPG = points/N and W/D/L points arithmetic reconcile for every side.
- Home/away Last-5 and venue form, PPG, GF/M, GA/M match exactly between FootyStats current intelligence and Team State for 561/561 rows.
- H2H is verified for 438/561 fixtures; 123 have zero qualifying H2H sample.
- Four match-potential fields each have 517/561 numeric values and 44 source failures marked `UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED`.
- There are 21 zero home league positions and 21 zero away league positions in source. Zero must be N/A with an invalid-position reason, never a rank.

Merged repair PRs:
- PR #78 `b9b517971468cd50704b85c45fc42bdcec1ccf88`: added compact `H2H Last-5` output, positive-integer league position validation, and source match-details failure reason preservation. Exact-ID and snapshot-alignment CI passed.
- PR #79 `60a452afa1df93abca2b5bebd59047d1e6285f04`: made duplicate FootyStats Home/Away League Position fields use the validated core rank fields. Both CI suites passed.
- The broad exact-ID workflow now installs the missing openpyxl test dependency; the A:ET hash-contract test was aligned to the current implementation, which retains the historical serializer hash and independently compares the canonical A:ET cell signatures.

Outstanding:
- These code fixes are merged but not yet reflected in a new Excel export; the workbook must be rebuilt and all 561 rows checked before declaring them delivered.
- The user-approved `OMI REBUILD` sheet still needs to be created as a separate formula layer. It was not present in the uploaded workbook.
- The local artifact_tool spreadsheet editing service has returned RPC BrokenPipe/TransportError even for a blank workbook; no local workbook changes were saved.
- D:T forecast outputs remain blocked because the 164-row current ledger has zero Fixture ID overlap with the current 561 fixtures and there is no same-generation production certificate.
- AA:AC locked LTSS source indices are absent; do not invent coefficients.
- IR:JD contains a semantic clash: current TFSI_V1.0 (0–100) values are under legacy LTSS 50–150 headings/comments. Do not promote as LTSS; keep TFSI research-only and separate.


## OMI REBUILD implementation — 2026-12-02

A permanent Fixture-ID keyed rebuild layer has now been implemented in the public repository.

- Builder: `scripts/build_omi_rebuild.py`
- Regression test: `tests/test_omi_rebuild.py`
- Operating specification: `docs/master_omi/OMI_REBUILD_SPEC_2026-12-02.md`
- The export workflow now runs the rebuild immediately after `build_master_omi_current.py` and certifies the rebuild before publishing the workbook.
- `OMI REBUILD` contains one row per current Fixture ID and formula-pulls every field from `Market Intelligence CURRENT` by exact Fixture ID; no row-number joins are used.
- `OMI REBUILD QA` records each source column, heading comment, populated count, explicit unavailable count, blank count, coverage and READY/REVIEW status.
- The workflow blocks if the rebuild dimensions, formula count or QA status fail.
- The export workflow remains manual/coordinated-only under the single-writer governance; the rebuild itself is automatically included whenever the governed export is run.
- Current N2 workbook was independently tested locally: 561 fixture rows, 268 current Market Intelligence source columns, 269 OMI REBUILD columns, 268 source-field formula columns per fixture, and all 268 QA fields READY on the captured current surface.
- This is a calculation/reconciliation layer only. Oracle V1.6 production logic remains unchanged.


## 2 December 2026 — continuation checkpoint 15:30 SAST

### Current live public state
- Authorised repository only: `dtnzv5by8c-ship-it/oracle-validation-learning`.
- Latest verified public main HEAD: `8fe4b251d3ca03c9c722492c02b587c4794765a8` — `Record permanent OMI rebuild validation and release status`.
- Private repository `dtnzv5by8c-ship-it/oracle-football-data` remains prohibited.
- The permanent OMI REBUILD code, specification, regression test and memory-pack record are now committed to public main.

### What is now permanent
- `scripts/build_omi_rebuild.py` creates `OMI REBUILD` from `Market Intelligence CURRENT`.
- Exact `Fixture ID` is the only join key; no row-number joins.
- `OMI REBUILD QA` provides field-level populated/unavailable/blank/coverage status.
- The export workflow contains the rebuild build, regression gate and pull-through certification.
- The weekly operating sequence is locked as: fresh 50-league spine → same-generation Team State/FootyStats → Market Intelligence CURRENT → OMI REBUILD → QA → final OMI artifact.
- A:ET and Oracle V1.6 remain protected.

### Captured 2 Dec validation
- CURRENT: 561 fixture rows × 268 source fields.
- OMI REBUILD: 561 fixture rows × 269 columns including Fixture ID.
- Expected formula count: 561 × 268 = 150,408.
- All 268 QA fields were READY in the captured N2 validation.
- JE:JH each had 517 direct numeric FootyStats potentials and 44 explicit unavailable rows.
- The captured A:ET comparison showed no value/type/number-format/comment mismatch.

### Important execution status
- Export Run `46866149420` / artifact `OMI Report 02 Dec 2026 N2` succeeded before the final rebuild commits were on HEAD; therefore that artifact must NOT be treated as proof that the newly committed OMI REBUILD sheets were materialised in the published workbook.
- The rebuild implementation was committed after that export. A new controlled public export must run against the current HEAD `8fe4b251...` and must show the explicit `Build permanent OMI REBUILD layer`, `Run OMI REBUILD regression gate` and `Certify OMI REBUILD pull-through` steps passing before the rebuild is considered operationally released.
- Do not rerun an older export as a substitute for the current-HEAD certification.
- Do not bypass freshness gates, A:ET protection, exact-ID matching or production-status gates.

### Weekly user-facing outcome
Once the current-HEAD controlled export passes, future weekly extraction should require only the exact UTC reporting dates and the governed source refresh. The workbook builder will rebuild the current surface and OMI REBUILD automatically; QA will expose unavailable fields instead of silently filling them. Production/betting status remains separately governed by Oracle V1.6 certification.

## 2 December 2026 — column-by-column CURRENT rebuild protocol

- Nolan's approved working approach is to repair `Market Intelligence CURRENT` field by field in logical batches of about 10 columns, with source-related fields reviewed together.
- Existing row-1 headings, comments, order and positions are immutable. Do not insert/delete/rename/reorder columns or modify the historical `Market Intelligence` A:ET surface. Update only data cells under the existing CURRENT headings; put audit/provenance detail in QA/register sheets or a separately approved append-only extension.
- New execution protocol: `docs/master_omi/MI_COLUMN_REBUILD_EXECUTION_PROTOCOL_2026-12-02.md`.
- The `OMI REBUILD` sheet is a formula-driven mirror of values already in `Market Intelligence CURRENT`; it does not fetch provider values or fix missing CURRENT cells. A `READY` mirror status is not by itself proof that the underlying provider field is accurate.
- Per-field acceptance statuses: VALIDATED_SOURCE, VALIDATED_DERIVED, UNAVAILABLE_VALID, BLOCKED, RESEARCH_ONLY, NOT_YET_AUDITED. Completion means every fixture row is reconciled to a valid value or a justified unavailable/block reason; it does not mean all rows must contain numeric values.
- Recommended order: (0) identity A:C + AM:AR; (1) summary form U:Z; (2–3) home/away form and venue AS:BF; (4) positions BG:BI; (5) H2H AD:AE + BJ:BL; (6) Last-3 PPG IF:IQ; (7) FootyStats team/league intelligence EU:IE in endpoint-based batches; (8) documented goal-context calculations CZ:ET; (9) separate LTSS/TFSI semantic resolution IR:JD. Treat D:T, AA:AC, AF:AL, BM:BY, BZ:CE and CF:CO as restricted/conditional fields per the protocol, not blanks to force-fill.
- Each batch must validate exact Fixture ID and applicable provider team/season/competition IDs, source endpoint/key, source retrieval and cutoff timestamps strictly before kickoff, sample/denominator, native types, calculations and explicit missingness reasons. Compare upstream source → CURRENT → OMI REBUILD for the same generation.
- Existing merged PRs #78/#79 (H2H and league-position fixes) still require a new controlled export and row-level confirmation before sign-off.
- Do not claim the pipeline is 100% configured until same-generation source manifests, hashes and fixture sets are proven equal across upstream spine, FootyStats, Team State, CURRENT and downstream rebuild; all field audits pass; formula/OOXML and A:ET gates pass; and the export artifact is published with run ID and checksum.


## 2 December 2026 — user-requested “value in every field” implementation checkpoint

Nolan's requirement is interpreted as **zero unexplained blanks**, with the highest possible verified usable coverage. It does not authorise fabricated numbers or proxy predictions. Every current fixture/field must resolve to a verified provider value, a documented deterministic calculation, a legitimate categorical state, or an explicit unavailable/block reason. Unavailable values are not counted as usable metrics.

### Code changes now committed
- `scripts/build_omi_rebuild.py` now reports usable values, unavailable/blocked, pending, blank, usable coverage and row-accounting separately. Statuses are `COMPLETE`, `COMPLETE_WITH_EXCEPTIONS`, `ALL_UNAVAILABLE`, `PENDING_RETRIEVAL`, and `INCOMPLETE`. The generic `READY` label is removed.
- The OMI export workflow requires zero unexplained blanks, 100% row accounting and zero pending retrieval; it prints each field status count and still distinguishes all-unavailable fields for remediation.
- `tests/test_omi_rebuild.py` tests the five QA outcomes, including valid numeric zero and genuine `NO_BET` status handling.
- `scripts/master_omi_field_mapping.py` now computes CV Home Form PPG and CW Away Form PPG from five exact sample Fixture IDs, recomputed W/D/L points, matching stored PPG and strict pre-kickoff source cutoffs. CX is home-minus-away PPG. CY is a descriptive sign label only.
- This PPG derivation fails closed when sample count/IDs/chronology or arithmetic do not reconcile. The unit tests cover successful calculation, post-kickoff rejection and stored-PPG mismatch.
- `scripts/build_master_omi_current.py` now writes explicit non-predictive review states to AF:AL and actual-results statuses to CF:CO; its match-analysis text is descriptive form comparison only. Forecasts and actual scores remain withheld until their respective authoritative gates pass.
- The current export workflow now runs `tests/test_master_omi_field_mapping.py` before rebuilding the workbook.

### Remaining field-level boundaries
- A:C, AM:AR, U:Z, AS:BF, IF:IQ, H2H and FootyStats fields must still be rechecked at the next current-generation export; prior 561-row coverage alone is not proof of the new run.
- CP:CQ and CR:CU stay explicitly unavailable until the full eligible league/season team cohort and a tie-break/tier methodology are available. Do not call ranks over only upcoming-fixture participants official league ranks.
- D:T remain blocked until same-generation V1.6 output and release certification match the exact fixture set. Provider potentials/research outputs are not substitutes.
- AA:AC remain unavailable until the authoritative index source/formula is recovered.
- IR:JD has a documented TFSI 0–100 versus legacy LTSS 50–150 semantic conflict. Do not present TFSI as LTSS or use it in V1.6. This needs a controlled schema/method resolution before sign-off.
- xG stays research-only/unverified without point-in-time capture provenance.
- CF:CO numeric actuals are naturally unavailable before the fixtures finish; the new status fields state that actuals are not yet due or await verified final results.

### Release status
The mapping, QA and workflow code is committed, but no new export run has yet been verified against the latest code changes in this checkpoint. Do not claim all fields or the workbook are certified. The next controlled export must run on current public HEAD, pass unit tests, materialise the rebuild sheets, show field coverage/status counts, preserve the exact CURRENT headings/order and pass A:ET direct comparison. Repository scope remains public-only; private repository use remains prohibited; Oracle V1.6 is unchanged.


## 2 December 2026 — Field-level FootyStats mapping remediation

### Corrected point-in-time rule
A provider field carries two separate timestamps: the API/source retrieval UTC and the maximum historical cutoff requested (max_time). Each must be timezone-aware and strictly earlier than the target fixture kickoff. The retrieval timestamp is allowed to be earlier than the max_time cutoff because the cutoff is a query boundary, not a claim that the provider snapshot was fetched at that time. The old requirement `retrieved_utc >= max_time_utc` was incorrect and rejected admissible data. This has been removed from `scripts/master_omi_field_mapping.py`.

### Field-by-field provider mapping
The current builder now uses `footystats_team_intelligence_fields` for team BTTS, O1.5/O2.5/O3.5/U4.5, clean sheet and failed-to-score metrics. Each field passes its own DIRECT_PROVIDER status, source key, exact expected home/away team ID, source retrieval and max-time timestamps and native numeric bounds. Missing provider fields retain the documented missingness reason. It no longer raw-copies these numeric fields just because a source cell contains a number.

- Direct source audit (current CSV SHA `df8e6677207083b7751cd2d50da580478270361a`, 561 fixtures): team-side PPG, GF/M, GA/M, average goals, BTTS, O0.5–O4.5, U0.5–U4.5, clean-sheet, failed-to-score, and team-season xG-for/xG-against all had 561/561 valid direct values on each side where the source field is supplied.
- Home/away league position: 540/561 valid positive integer ranks each side; 21 zero sentinel values each side are rejected.
- Home/away Team O1.5: 0/561 numeric data; provider status is PROVIDER_FIELD_MISSING with reason DOCUMENTED_PROVIDER_FIELD_NOT_PRESENT_IN_CURRENT_RESPONSE. Do not substitute match O1.5.
- The empirical summary averages verified home/away team-season metrics; the U1.5/U2.5 summary fields are 100 minus verified O1.5/O2.5 means. These are descriptive rates, not V1.6 predictions.
- Team-season xG-for may populate HA/HB when direct source checks pass; this is research-only. Combined/fixture-level xG columns and archived pre-match fixture xG audit columns remain unavailable. xG prediction-use status stays research-only and betting eligibility NO.
- GV:GX comments specify fixture-level pre-match home/draw/away probabilities. Team-season win/draw/loss rates must not be substituted. GY:GZ remain unavailable without provider risk fields or an approved risk method.

### Current code and tests
- `scripts/master_omi_field_mapping.py`: corrected per-field PIT validation; expanded empirical O0.5/O3.5/O4.5/U3.5 mappings; added `footystats_team_intelligence_fields`; league-position rank is independently field-validated.
- `scripts/build_master_omi_current.py`: uses the per-field provider mapper instead of unvalidated raw-copy for team percentages.
- `tests/test_master_omi_field_mapping.py`: tests retrieval-before-future-max-time acceptance, post-kickoff rejection, side identity mismatch, percentage/rank range checks, documented missingness and xG research-only status.
- Three existing hourly automations (Build :00, Signal :20, Column QA :40) have been updated with these rules; do not duplicate them.

### Status caution
The direct source audit and code commits do not establish that a new workbook has been exported. The current-head controlled export, its new mapping tests, OMI REBUILD/QA output, zero unexplained blank gate, per-column usable coverage and direct A:ET certification must all pass against the exact artifact before declaring the workbook complete. Oracle V1.6 remains unchanged and production/betting certification remains separate.


## 2 December 2026 — OMI TFSI / LTSS semantic correction and regression checkpoint

- Latest builder correction separates the experimental TFSI_V1.0 0–100 index from the existing LTSS_V1.1 50–150 contract. Do not write TFSI to the legacy IR:JD positions.
- The current builder stores TFSI scores in a separate current-generation TFSI Research worksheet, including Fixture ID, home/away scores, differential, score status, evidence-weight coverage, as-of timestamp, method/version note, backtest status and explicit Oracle V1.6 / betting NO states.
- Legacy IR:JD columns now contain explicit unavailable/semantic-conflict statuses until the authoritative LTSS_V1.1 formula, point-in-time inputs and applicable league calibration window are verified. No rescaling/conversion of TFSI to imitate LTSS is permitted.
- No Market Intelligence CURRENT heading/comment/order changed: that surface remains 268 columns (A:JD plus JE:JH). The canonical Market Intelligence A:ET remains protected and unchanged.
- Snapshot Alignment tests are explicitly wired to execute tests/test_master_omi_field_mapping.py and tests/test_omi_rebuild.py. Run 46902905080 on commit 6dad5ff... passed all steps after correcting the league-position _field_direct_value argument order. Run 46903581204 on commit 88437b7... passed; Run 46903637293 on commit 624bcd4... added direct tests asserting TFSI remains separate from legacy LTSS. Its live status must be rechecked after later code/docs commits.
- The source date range remains OMI-2026-12-04_2026-12-16, 50 leagues, 561 fixtures; latest verified public manifest generation 2026-12-02T06:24:30Z, hashes unchanged (spine 25e882d1eef98770794029a3ef7dde3c635c6d15098a159420bd14268ccf560e; ID set 9e10975078a8944dc505d9933875401f276d308bae9053fad52959ae77ae0ba9).
- Successful final gate run 46824773020 and artifact 15576323017 remain same-generation PRE_EXPORT / ANALYSIS_ONLY, export_allowed=true, blockers empty, but no workbook assembly/A:ET/final QA had yet been performed at gate time. Resume export workflow .github/workflows/oracle-public-omi-export-resume.yml with final_gate_run_id=46824773020 is the safe route if exact current hashes remain unchanged and no other writer is active.
- GitHub integration available in the assistant runtime is GET-only for Actions; cannot dispatch the manual resume workflow directly. User must start the resume workflow manually at Actions if no dispatch connector is available. Never bypass the gate or run the provider-backed pipeline absent explicit authorization.
- Production V1.6/risk/betting remain BLOCKED; resulting workbook must be ANALYSIS_ONLY. Do not call it fully production-certified. Do not claim fresh workbook output until export artifact from the latest HEAD is independently inspected.


## 2 December 2026 — OMI REBUILD key and final CI checkpoint

- scripts/build_omi_rebuild.py previously created the OMI REBUILD column A Fixture ID using a formula whose MATCH criterion referred to the same A cell, making the key formula circular. Fixed in commit 59483076a97163e99860acbdffbd535a11be53d7: column A now stores the verified source Fixture ID as a value; columns B onward remain formula-driven INDEX/MATCH pulls by exact Fixture ID.
- tests/test_omi_rebuild.py now asserts the key values in A are the matching source Fixture IDs and are not formulas; it also asserts B remains an exact-ID formula.
- Snapshot Alignment run 46904336687 on commit 59483076... passed the full workflow suite after the rebuild key correction. Run 46904380515 on commit bf9ddc28... also passed after adding the static assertions for non-circular Fixture ID keys. These results validate the current field mapping, QA classification, TFSI/LTSS separation and OMI REBUILD key logic.
- The TFSI research sheet and legacy LTSS protection are implemented in scripts/build_master_omi_current.py (commit 88437b7...), documented in docs/master_omi/TFSI_V1_METHOD.md (commit 3812144...), the column rebuild register and memory pack. Market Intelligence CURRENT remains 268 columns; no heading/order/comment edits. A:ET remains protected.
- Freshness blocker: the 50-league manifest generated 2026-12-02T06:24:30Z; the freshness watchdog run 46903879988 found it stale at the one-hour watchdog threshold (age ~8.1h) and tried to dispatch the 50-league producer without the required report_start_date/report_end_date inputs; GitHub returned HTTP 422. No replacement provider generation was created. Do not assume the watchdog refreshed the source.
- The 12-hour gated export-only path remains valid only while same-generation hashes and final-gate artifact match and source age stays within the resume workflow's 12-hour guard. Final-gate run 46824773020 / artifact 15576323017 is for OMI-2026-12-04_2026-12-16, 561 fixtures, 50 leagues, spine SHA 25e882d1... and ID-set SHA 9e109750.... It authorises an ANALYSIS_ONLY export (not production release), with blockers empty at PRE_EXPORT.
- The current assistant GitHub connection has GET-only workflow-run access and no workflow_dispatch action. The user must manually run .github/workflows/oracle-public-omi-export-resume.yml from Actions and supply final_gate_run_id=46824773020, but only if the latest source hashes remain identical, no coordinator/resume/export writer is queued or running, and age remains within 12 hours. This resumes only Excel export and does not repeat providers. If source freshness exceeds 12 hours, stop and request explicit authorization for exact 4–16 December refresh before any provider call.
- No current-head Excel artifact has yet been produced after commits 88437b7... / 59483076... / bf9ddc28.... Do not claim OMI REBUILD workbook final completion until the resume export publishes, the actual artifact is downloaded and inspected, zero blanks/zero pending/100% row accounting and all field coverages are confirmed, and direct A:ET and current schema integrity pass.


## 2 December 2026 — freshness watchdog converted to read-only monitor

- The previous watchdog implementation attempted to dispatch the provider-backed rolling producer with no required date inputs. It failed HTTP 422 and did not refresh the source.
- The watchdog is now read-only: actions permission is read-only, it inspects exact 50-league source age / past kickoff / active producer state and, when stale, reports EXPLICIT_REFRESH_REQUIRED with locked manifest dates. It never dispatches a provider-backed workflow. It does not fail just because the source is stale; it records the necessary manual approval and dates in the GitHub Actions run summary.
- Latest successful watchdog run 46904987737 on commit 67e493b...: stale source detected, 561 unique Fixture IDs, 0 past kickoff rows, locked period 2026-12-04 to 2026-12-16, no provider dispatch.
- A regression test in tests/test_omi_pipeline_orchestration.py asserts actions:read, no actions:write, no gh workflow run command, and explicit report dates / manual authorization.
- Snapshot Alignment run 46905110932 on commit ce69dc6... passed every step, including the read-only watchdog orchestration test, field-mapping / truthful OMI REBUILD QA tests, builder contract, OOXML resolver, export-only resume contract and FootyStats Match Potential / TFSI tests.
- Stale source has not been refreshed. No provider calls/credits have been spent by this watchdog. A fresh 4–16 December provider-backed build still requires explicit authorization from Nolan. The same-generation, analysis-only export-resume path remains subject to its 12-hour age limit and exact fixture/spine hash checks.


## 2 December 2026 — Export run 46905763128 outcome and rebuild test correction

- Nolan manually launched the export-only recovery workflow Run 46905763128 (head 76691bbee09204d02208a30875f4a589ed5cd241) using final gate 46824773020. Recovery verifier passed: correct OMI-2026-12-04_2026-12-16 period, 50 leagues, 561 fixtures, unchanged spine SHA 25e882d1eef98770794029a3ef7dde3c635c6d15098a159420bd14268ccf560e and fixture-ID-set SHA 9e10975078a8944dc505d9933875401f276d308bae9053fad52959ae77ae0ba9; source age 29,900 seconds; no provider refresh.
- Child Excel export Run 46905813526 reached and passed the source/identity checks, all mapping and schema regression gates, and built CURRENT successfully: 561 rows x 268 columns; workbook SHA at initial build d47168495fa2e9fd5cac7d8f79637bf623e042c5908e7d8b9e678a476d244386.
- OMI REBUILD creation also passed: 561 rows, 268 source columns, 269 rebuild columns. QA column status counts: 141 COMPLETE, 99 ALL_UNAVAILABLE, 28 COMPLETE_WITH_EXCEPTIONS. This establishes status accounting but not 100% usable numeric coverage. Explicit ALL_UNAVAILABLE is not a fabricated value and must remain visible.
- Export was blocked at tests/test_omi_rebuild.py because test_rebuild_is_fixture_id_keyed_for_workflow_workbook compared OMI REBUILD A2 (primary key Fixture ID=8764013) to Market Intelligence CURRENT A2 (Fixture Date=2026-12-04). The test incorrectly assumed Fixture ID was column A in source. Builder correctly locates Fixture ID by heading and writes it as the first rebuild key column.
- Fix committed as 34cb273dd13a398ddf8aa24192388b7ad9634152: update regression test to discover the Fixture ID source column by heading before comparison. Full Snapshot Alignment run 46906344820 on this commit completed SUCCESS.
- Recovery parent run 46905763128 and child export 46905813526 both completed FAILURE because of the test failure; no OMI workbook artifact was published. Original N2/N1 artifacts remain prior releases only.
- Reuse of final gate 46824773020 now requires one additional live check: its original gate artifact 15576323017 exists and source generation hashes/blob identities remain unchanged, but the current main is now ahead of gate head 8a42709 due to test-only fix. Confirm that the gated resume workflow deliberately permits this exact case and confirm no active writer; never bypass its in-workflow artifact/hash/freshness validation. If the gate refuses due code head, ask for a new read-only final-gate audit on current persisted data, not a provider refresh.
- GitHub connector has read access to Actions and write access to repository contents but no workflow_dispatch action. Nolan may need to manually run .github/workflows/oracle-public-omi-export-resume.yml with final_gate_run_id=46824773020 only while it remains valid; otherwise run a new public read-only final gate and then use the resume workflow with that new run ID. Do not trigger the provider-backed coordinator or spend credits.
- Production V1.6 / risk / betting remain BLOCKED. Any resulting workbook is ANALYSIS_ONLY. Need artifact-level verification after successful export: OMI REBUILD formulas/pull-through, QA row accounting, zero unexplained blanks/pending, direct coordinate-by-coordinate A:ET comparison, and exact artifact name/hash. The TFSI research sheet is separate; legacy LTSS IR:JD remains unpopulated/blocked pending verified LTSS source/method.


## 2 December 2026 — Rebuild regression fixed; export retry checkpoint

- The OMI REBUILD integration test failure from child export run 46905813526 was a test-side source-column assumption, not a builder error. Source CURRENT places Fixture Date in column A and Fixture ID at its governed position; REBUILD intentionally places the exact Fixture ID value in its first column. The test now finds `Fixture ID` from the source header row before comparing.
- Fix commit: `34cb273dd13a398ddf8aa24192388b7ad9634152` (`Fix OMI REBUILD test to compare actual Fixture ID source column`). Full snapshot-alignment run `46906344820` on that exact commit passed all stages, including mapping/rebuild QA, builder contracts, OOXML, export-resume and FootyStats/TFSI tests.
- Failed export runs `46905763128` (resume parent) and `46905813526` (child Excel export) remain failed; no artifact was published. Do not rerun failed jobs in place; the child failed because its commit does not contain the corrected test.
- Existing final-gate run `46824773020` remains completed SUCCESS, artifact `15576323017` still exists, source window `OMI-2026-12-04_2026-12-16`, 50 leagues / 561 fixtures. Persisted manifest generated `2026-12-02T06:24:30.000298Z`; at the 16:47 SAST check it was age ~8h23m, so it remained inside the resume workflow's 12h limit. Spine SHA and ID-set SHA were the same hashes rechecked by resume Run 46905763128. No source files changed after that gate; only test and memory-pack documentation commits followed.
- Last checked active writer list: none queued or in progress. Before next retry, recheck again; the Build :00 automation is the single writer and Signal/Column QA remain read-only. Do not dispatch provider-backed coordinator; no new provider refresh was authorised.
- Safe next action: manually run `.github/workflows/oracle-public-omi-export-resume.yml` with `final_gate_run_id=46824773020`, provided its own in-workflow verifier passes. The retry will check the same current manifest and hashes, fresh age <=12h and no competing writers, then dispatch only Excel export. If it fails on the previous-gate head binding or becomes stale, do not bypass; run the public read-only final gate audit against the unchanged persisted generation and use its new successful run ID in the resume workflow, provided it emits `READY_FOR_EXPORT`, `export_allowed=true`, no blockers and analysis-only status.
- Export child must pass: OMI REBUILD regression, exact Fixture ID pull-through (561 rows; 268 CURRENT source columns plus key = 269 REBUILD columns), QA row accounting at 100%, zero pending / unexplained blanks, current workbook sheet/heading/comment checks, direct A:ET comparison, and then publish its daily report artifact. On the prior attempt the build produced 141 COMPLETE, 99 ALL_UNAVAILABLE, 28 COMPLETE_WITH_EXCEPTIONS field statuses; the new artifact must be freshly audited because the failed attempt's workbook was not published.
- The current GitHub connection exposes repository contents writes and Actions read, but no workflow_dispatch capability. Nolan needs to launch the manual resume workflow from the GitHub Actions UI. Use only public repository `dtnzv5by8c-ship-it/oracle-validation-learning`. No provider API, credits, or private repository use.
- Production V1.6, risk and betting certification remain BLOCKED. The report remains ANALYSIS_ONLY. TFSI 0–100 remains separate research-only; legacy LTSS IR:JD remains blocked pending validated LTSS source/method. No formula, threshold, probability or production logic changes.


## 2 December 2026 — successful N3 Master OMI export and artifact certification

### Workflow execution
- Nolan launched the safe export-only resume workflow: `46907024826` — SUCCESS. Its child Excel export run: `46907071679` — SUCCESS. Both used current public `main` HEAD `3405be5362c6b792ddc9a188a7d3f1bca2581275` in `dtnzv5by8c-ship-it/oracle-validation-learning`.
- The recovery verifier reconfirmed the locked report window `OMI-2026-12-04_2026-12-16`, 50 governed leagues, 561 fixtures, 39 seasons with fixtures, source generation `2026-12-02T06:24:30.000298Z`, spine SHA `25e882d1eef98770794029a3ef7dde3c635c6d15098a159420bd14268ccf560e`, ID-set SHA `9e10975078a8944dc505d9933875401f276d308bae9053fad52959ae77ae0ba9`. `ledger_exact_set=false`, so export is ANALYSIS_ONLY. No provider refresh was repeated.
- All export stages passed: canonical workbook materialisation; rolling 50-league spine checks; current-source parity; locked 264-column variable-row contract; exact-match, field mapping, Last-X/PIT, overlay, schema, OOXML, Market Potential and TFSI regression suites; CURRENT build; REBUILD build and regression; rebuild pull-through; current workbook/canonical A:ET integrity; deterministic Master OMI column/direct A:ET comparison; artifact publication.

### Released workbook
- Artifact name: `OMI Report 02 Dec 2026 N3`
- Artifact ID: `15618593843`
- Artifact ZIP SHA-256: `1d942f444fb360b9e48b27fba9bd2bee110c7f8f78175f9070099484df6485c6`
- Artifact URL: `https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/46907071679/artifacts/15618593843`
- Run URL: `https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/46907071679`
- Downloaded workbook: `OMI Report 02 Dec 2026 N3.xlsx`; extracted workbook SHA-256 `b50590dd90cd43c0ad8cd93e67885781361f09aa8df286c42cfdbb1d4fba49c3`; workbook size 6,954,144 bytes. (The CI pre-REBUILD CURRENT builder-stage SHA was `514443ab65169ec286eb1b98073396362b73729cad3040b58c3d06f93d99ef12`; it is not the final XLSX SHA.)
- 34 sheets; `Market Intelligence CURRENT` 561 fixture rows x 268 columns; locked `Market Intelligence` canonical reference 264 columns; `TFSI Research` 561 rows; `OMI REBUILD` 561 rows x 269 columns; `OMI REBUILD QA` 268 field rows.
- REBUILD contains 150,348 INDEX/MATCH formulas (268 source columns x 561 rows), exact Fixture ID values as the primary key (no circular A-column formula). Workbook calc mode is automatic with full recalculation on open.
- The final logs confirm A:ET locked surface unchanged, canonical hash comparison and exact cell-by-cell A:ET comparison passed. Output workbook QA showed zero stored formula error cells in XML. Header-comment/definition audit: 0 missing comments across all 268 CURRENT fields.

### Field-level QA from the downloaded artifact
- 268 CURRENT fields accounted across the full 561 fixtures.
- QA status counts: 141 `COMPLETE`, 28 `COMPLETE_WITH_EXCEPTIONS`, 99 `ALL_UNAVAILABLE`.
- Total unexplained blank cells: 0; pending cells: 0; every field had 100% row accounting. `ALL_UNAVAILABLE` is an explicit status (not numeric coverage) and must not be described as fully populated with usable measurements.
- Four newly appended FootyStats match potentials JE:JH each had 517/561 numeric values (92.16%) and 44 explicit `UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED` exceptions. Provider values are potential indicators, not Oracle probabilities.
- Other verified exceptions: league-position fields 540/561 valid positive ranks (21 zero sentinels rejected); H2H fields 438/561 (78.07%) with 123 documented unavailable; selected away-venue form/PPG/GF/M/GA/M fields 560/561 with one explicit unavailable. All row-accounting remained 100%.
- `TFSI Research`: 561/561 home scores, away scores, differences and evidence coverage values; statuses 74 `CALCULATED_FULL_EVIDENCE`, 487 `CALCULATED_PARTIAL_EVIDENCE`; evidence-weight coverage min/median/max 70/96/100. TFSI is experimental, 0–100 and not backtested; it remains separate from legacy LTSS fields and cannot be used by V1.6/betting.
- Legacy LTSS IR:JD fields remain explicitly unavailable because authoritative LTSS_V1.1 method/source/calibration has not been recovered. Do not scale TFSI to fill these fields.
- Current-generation prediction ledger parity: 164/561 only; no exact ledger ID set. All current report predictions/risks/market probabilities must remain unavailable/not certified; metadata explicitly says ANALYSIS ONLY. Oracle V1.6 production and betting certification remain BLOCKED.
- `Actual Results` metadata: 0 current report result rows populated and 0 verified at export time, as all 561 fixtures are future dates (2026-12-04 through 2026-12-16 UTC). Do not present inherited historical support tabs or the canonical `Oracle V1.6 Output` snapshot as current-period predictions/results; Report Metadata warns inherited supporting tabs remain historical snapshots except current-generated tabs.

### Residual work for next cycle
- Preserve N3 as the first verified post-rebuild current-head export; do not overwrite or silently call prior N1/N2 artifacts current.
- Keep the append-only CURRENT schema at 268 columns (A:JD plus JE:JH); keep locked Market Intelligence A:ET untouched.
- Remaining data completeness work is field/source-specific: recover/approve authoritative LTSS_V1.1 method/calibration and inputs; resolve 44 match-details failures for JE:JH; rebuild/validate the prediction ledger so exact Fixture ID parity reaches 561/561 before any V1.6 production claim; continue H2H and league-position exceptions; populate Actual Results only after fixtures have been played and results verified.
- Do not call provider APIs or consume paid credits without Nolan's explicit approval for the exact period. Never fake-fill any ALL_UNAVAILABLE or provider-failure exception. V1.6 logic/thresholds/probabilities remain unchanged.


## Project Oracle continuation — 4 December 2026 late update (supersedes older current-schema/status notes)

### Current schema and report tabs
- The canonical Market Intelligence base remains 264 columns with A:ET immutable.
- Market Intelligence CURRENT now targets 274 columns: 264 canonical fields + four existing FootyStats potential fields JE:JH + six research-only forecast fields JI:JN.
- CURRENT_MI_APPEND_V1.json is now CURRENT_MI_APPEND_V1.1; JE:JH definitions/order remain unchanged.
- Main builder includes admission-gated JI:JN derived from a single joint scoreline probability matrix. The six numeric fields remain unavailable unless a same-generation, hash-matched research sidecar passes independent result-source trust approval, exact Fixture/team/season/kickoff identity, strict chronology and probability-mass checks.
- Main builder generates TFSI Research, Research Forecast QA, Backtest Evidence, TFSI League Backtest and TFSI Strength Bands tabs in addition to current source/REBUILD tabs.
- Legacy LTSS V1.1 IR:JD is still 50–150 and blocked pending recovery/verification of its exact locked method and league calibration. TFSI is 0–100; never mix scales.

### Verified CI
- JI:JN contract tests passed: [Run 47424824989](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424824989). This includes main builder/mapper schema, evidence tab and snapshot tests.
- Full locked snapshot alignment suite passed: [Run 47424669214](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424669214).
- These are source/test gates only; they do not certify a fresh workbook export because the current fixture source is stale.

### TFSI V1.0 chronological backtest — complete, research-only
- Workflow [Run 47424527490 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424527490), artifact ID 15890003831.
- 11,304 raw historical rows; 11,128 clean unique matches and unique match IDs; 30 league codes; 2025-03-21 to 2026-09-20.
- Validation 2025-06-01 to 2026-03-31; untouched holdout 2026-04-01 to 2026-09-20.
- Holdout: 2,854 fixtures, both-team numeric scores 2,531 (88.68%); direction metrics use 1,857 decisive fixtures and exclude 674 draws.
- TFSI directional accuracy 60.9047%; Last-5 PPG baseline 58.5353%; paired lift +2.3694 percentage points; paired-bootstrap 95% CI +0.8616 to +3.8234 pp; exact McNemar p=0.002279. Paired TFSI-only correct=122; baseline-only correct=78.
- Interpretation: evidence of incremental directional discrimination over Last-5 PPG on this one untouched historical holdout; not a calibrated 1X2 probability, no draw prediction, no betting value or production approval. TFSI remains BACKTESTED_RESEARCH_ONLY.
- Per-league scorecard: 23 leagues with at least 30 holdout fixtures; eight strength-difference bands. League performance heterogeneous, including negative lift in several leagues. Full rows are stored in reports/master_omi/research_backtest_snapshot.json and displayed in separate report tabs.
- Historical match archive has unique immutable match IDs but no provider Team ID lineage. The backtest groups by exact normalized team labels within league code (case/diacritics/punctuation normalization, no fuzzy alias matching). This identity limitation must remain explicit.
- The TFSI metrics/snapshot are committed at d735b71b73bdcc1eee116bbef90735782e6cee85. Snapshot records the source run, commit and artifact.

### Six-field research status
- Earlier completed six-field experiment Run 47417221040 remains available for V0.4 and independent 1X2/LOW-HIGH diagnostics.
- V0.4 joint scoreline model has zero holdout draw recall (765 draws in holdout, zero predicted draws); no numeric JI:JN admission.
- Independent LOW/HIGH classifier trails the scoreline-PMF baseline on accuracy/Brier/log loss (though it has lower ECE).
- Independent 1X2/odds experiment has near-zero/zero draw recall and odds snapshots lack independent pre-kickoff timestamp proof. Odds features remain excluded from numeric research admission.
- The ongoing newest walk-forward run at this checkpoint is [47424527376](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47424527376); recheck live status before continuing. Current historical six-field dataset is 30 league codes, not 50.

### Provider excess records
- The former "64 extra fixtures" issue is clarified: 629 provider raw rows, 565 unique provider Fixture IDs, 565 exact governed matches, zero unmatched governed fixtures, 64 aggregate duplicate/excess rows.
- Offline-only persisted-evidence reconciliation passed in Run 47422444329; no API calls/credits. Raw 629-row payload was not retained, so duplicate row IDs are unavailable; do not invent record-level lineage.

### Hard release blockers remain
- Current 4–16 Dec fixture / Team State / FootyStats generation is far older than the 90-minute limit and includes past-kickoff rows. No workbook export or report release is authorized until a new exact-period generation is refreshed and reconciled.
- Provider credits have not been approved; do not call paid provider endpoints without Nolan's exact numerical quota/cost limit.
- Numeric JI:JN remains blocked pending result-source trust-policy approval and exact-generation sidecar.
- Current Oracle V1.6 prediction ledger does not match all current fixtures; output remains ANALYSIS ONLY and not betting eligible.
- Do not modify Oracle V1.6 logic or A:ET.

## Project Oracle live execution guard — 4 December 2026 late

- Current exact cohort is `OMI-2026-12-04_2026-12-16`, 50 governed leagues.
- Current main fixture source manifest has 565 upcoming records / 565 unique provider fixture IDs; generated `2026-12-03T15:59:44.722528Z`. At audit timestamp `2026-12-04T21:27:00Z`, source age was 29.45 hours and 32 kickoffs had elapsed. 39 league/season IDs appear among fixtures; this is not a reduction of the controlled universe of 50.
- Current watchdog source code sets maximum age to 60 minutes, in addition to no-past-kickoff and identity checks. The source fails freshness/temporal admission.
- Manual producer workflow `.github/workflows/oracle-50league-upcoming-mi-build.yml` now requires `max_api_requests` (integer 1–5000, no default). Each actual HTTP request attempt, including 429 retries, increments the counter before the provider call. The producer halts before any request above the limit and stores request usage/ceiling in the current fixture manifest.
- Static gate `tests/test_footystats_request_budget_contract.py` must pass before provider access. Verified passing on commit `2aac036db30e905a920f48da488e02cf1fd139fb`: [Run 47429416991 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47429416991).
- Exact-date API work has not been dispatched. User says credits are plentiful, but numeric cap not yet given; don't infer an unlimited quota or credit authorization. The API's public plans state requests/hour, not a universal per-request credit price. Check account-specific quota and set a run ceiling.
- Remaining critical path: fresh exact-date 4–16 Dec source and team-state generation; 274-column CURRENT build; exact source identity/provenance; A:ET direct comparison; formula/REBUILD and research tabs QA; final artifact certification. Until those pass, no workbook release.



### Operator approval — FootyStats refresh request ceiling confirmed
- User explicitly approved a maximum of **500 total HTTP request attempts** for the exact `OMI-2026-12-04_2026-12-16` refresh. Retries count toward the same 500 ceiling. If reached, the workflow must stop before the next request; do not auto-increase the ceiling.
- This approval supersedes the earlier outstanding numeric-cap question. A larger cap requires a new explicit user approval.
- The GitHub Actions integration available in this session exposes repository/file and run-inspection actions but no workflow-dispatch action. Therefore the manual workflow cannot be launched from this session; it must be started in GitHub Actions UI with `report_start_date=2026-12-04`, `report_end_date=2026-12-16`, and `max_api_requests=500`. This is an execution-interface limitation, not a request for further authorization.


## Master OMI completion checkpoint — 5 December 2026

This checkpoint supersedes the 4 December stale-source / pending-export notes above.

### Exact reporting generation
- Reporting period: `OMI-2026-12-04_2026-12-16`, exact inclusive UTC dates 4–16 December 2026.
- Governed universe: 50 leagues; fixture count: 533; unique provider Fixture IDs: 533; 39 season IDs with fixtures.
- Current fixture spine SHA-256: `d9cfe1301bcf9bce7afc4a83f4eea2e377322cc8dde9f4d4e0c45103ccb511cf`.
- Fixture-ID set SHA-256: `bd97d8b605b599f9b0779b0b36c56310c6366055b46c22f735e1ca541d61c27b`.
- FootyStats producer run: [47438460464 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47438460464).
- API usage: 317 / 500 request attempts; 183 remain under the approved ceiling. No additional FootyStats requests were made during workbook export or offline audit. Do not spend the remainder without an approved, complete request plan.
- Exact 533-fixture ID parity; no past-kickoff fixture exclusions; 533 Last-5 histories verified.

### Final workbook and certification
- Final export run: [47442952664 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47442952664).
- Artifact: [OMI Report 05 Dec 2026 N1](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47442952664/artifacts/15897957903), artifact ID `15897957903`, ZIP SHA-256 `ce1adeff8c3379b279f819bd6f29ef199111eeca1866cc6e7854de22c6708cea`, expires 3 January 2027.
- Final downloaded XLSX SHA-256: `abc04e091789ee027e299d415cab260baaaa2c8773615b244859358b4e895009`. The builder-stage pre-REBUILD workbook checksum was `1336a5a2b754d98c30dc26ac54dcfd0f1bb2ff5f0cff25a6ec9e5100484b5989`; permanent REBUILD assembly subsequently amended the final workbook package.
- `Market Intelligence CURRENT`: 533 fixture rows x 274 columns (A:JN). Canonical `Market Intelligence`: 264 columns, original 755-row historical reference retained. Current-generation content sits on separate CURRENT sheet.
- `OMI REBUILD`: 533 fixture rows, 275 columns, 146,042 formulas. REBUILD QA: 141 fields COMPLETE, 24 COMPLETE_WITH_EXCEPTIONS, 109 ALL_UNAVAILABLE; no INCOMPLETE/PENDING states, no unexplained blanks, 100% row accounting.
- `OMI REBUILD` regression and pull-through certification: PASS.
- Current workbook certification: PASS.
- Direct deterministic canonical A:ET comparison: PASS. Protected A:ET surface SHA-256: `56d19235c0e8626a840a5905eb23583127014e66f924307974b6e2399b66f2d8`. Canonical A:ET remained unchanged.
- Independent JE:JN contract validator was corrected from the retired 4-column JE:JH expectation to the approved 10-column JE:JN contract. Regression: [47442928258 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47442928258).
- Structured evidence serializer now converts arrays/objects to deterministic JSON text before writing Excel cells. This fixed the TFSI paired-lift confidence interval list serialization failure. Regression tests passed in [47442202419 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47442202419).
- The final artifact was downloaded and ZIP/XML package integrity checked; 38 worksheets present.

### Material limitations — do not misstate workbook completeness
- **ANALYSIS ONLY, not production/betting certified.** Current prediction ledger has 164 rows against 533 current fixtures; exact ledger fixture-set parity is false. Oracle V1.6 predictions are not admitted for this cohort. No change to Oracle V1.6 model logic.
- Offline FootyStats audit against the exact generation: 533 fixtures x 2 teams x 39 metrics = 41,574 field checks; 38,376 direct provider values, 3,198 explicit unavailable, zero unverified, zero ambiguous/unmatched identities. This is 92.3% direct field coverage across the audited metric cells; missingness remains explicit.
- Legacy-style last-5 and last-3 PPG/GF/M/GA/M data is present on the CURRENT sheet; venue rows show a small explicit gap (532/533 for Away Venue PPG/GF/M/GA/M).
- Four JE:JH match-potential fields are explicit unavailable across the current 533 rows because the persisted match-potential enrichment does not have verified exact-generation identity. Do not reuse the old 565-fixture enrichment. A full 533-match details refresh does not fit within the remaining 183 approved request attempts, so do not launch it under the existing cap.
- Six JI:JN numeric research forecast fields remain explicit unavailable because the current exact-generation scoreline sidecar is absent and the source-trust policy is not independently approved. Do not derive/guess numeric values or treat them as production output.
- TFSI V1.0 remains a separate research-only 0–100 diagnostic; it is not the locked LTSS V1.1 50–150 field. Existing historical supporting tabs retain historical snapshots and must not be represented as current-window fixture evidence.

### Permanent code fixes committed on public main
- FootyStats request-budget parser accepts whole-number `500` and GitHub's `500.0` representation while rejecting fractions/booleans; cap remains operator-controlled.
- `scripts/master_omi_excel_values.py` added deterministic Excel-safe serialization for structured research evidence.
- `scripts/build_current_footystats_intelligence_summary.py` added offline generation-bound FootyStats audit reconstruction; no provider calls.
- `scripts/validate_master_omi_column_contract.py` now validates the exact 10-field JE:JN contract.
- Repo boundary remains ONLY `dtnzv5by8c-ship-it/oracle-validation-learning`; private repository remains prohibited.
- Never modify the 264-column canonical schema or A:ET source. Keep append-only current intelligence at JE:JN. Re-run same-generation QA before each release.


### Post-release freshness and scheduled-monitoring note — 5 December 2026
- The certified report above is an as-of snapshot built from source generated `2026-12-04T22:31:22.951470Z` (05 Dec 00:31 SAST), artifact uploaded at `2026-12-04T23:02:01Z` (05 Dec 01:02 SAST). It is not a continuously refreshed workbook.
- Freshness watchdog [Run 47453773245](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47453773245) at `2026-12-05T00:21:36Z` reported source age 6,613.9 seconds, 533 rows, 533 unique IDs, one past kickoff, `stale=true`, `temporally_invalid=true`; action `EXPLICIT_REFRESH_REQUIRED`. It made no provider request because dispatch is not automatic.
- Live source validation [Run 47463249556](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47463249556) completed with 50/50 leagues DATA_GATED, 0 source errors, 0 fixtures in its own live validation window. This is a separate monitor and does not replace or update the locked 533-row OMI snapshot.
- Provider duplicate reconciliation [Run 47477948685](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47477948685) failed with `BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH`; it is reading an older 565-row reconciliation input against the 533-row active spine. Do not interpret this as a failed final workbook A:ET/fixture parity gate; treat it as a separate stale-input diagnostic requiring repair before it is used for future release evidence.
- Schedule difference diagnostic [Run 47478921225](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47478921225) found 0 difference rows and 0 rows with available timestamp fields; `all_rows_promotion_allowed=false`. A zero-row output is not timestamp certification.
- V1.6 readiness [Run 47477662755](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47477662755) remains `BLOCKED_MISSING_OR_INADMISSIBLE_PUBLIC_EVIDENCE`: no public V1.6 production engine/current generation ledger accepted. Keep all reports ANALYSIS ONLY.
- Budget governance: manifest confirms 317/500 FootyStats attempts for the completed extraction. The remaining 183 were not consumed. A fresh full 533-fixture rebuild cannot be promised under that balance; do not start a second full refresh with a reset 500 ceiling (that would exceed the single approved 500-attempt cap). Require a fresh explicit budget approval for a complete new provider retrieval plan, or a defensible lower-call refresh plan.
- The temporary one-shot dispatch bridge was removed after its successful final dispatch. No automatic retrigger should remain from that helper file.


## Section-by-section workbook remediation — JE:JN, 5 December 2026

This section supersedes the earlier statement above that the JE:JH values must not be reused from the older 565-fixture generation. The older cohort-wide generation hash must not be copied into the current cohort, but the original provider response for an individual fixture may be reused after strict per-fixture identity and chronology revalidation.

### User's standing operating instruction

Review the Master OMI workbook section by section. When any defect is found, remediate the complete path **upstream and downstream**, not by changing the exported workbook alone. Preserve the canonical schema, A:ET, formulas, existing cell addresses and the Oracle V1.6 production logic. Add a regression test and QA gate for every permanent correction. Keep an ordered remediation register as the workbook review continues.

### First defect: Market Intelligence CURRENT, JE:JN

- **JE** FootyStats BTTS Potential %
- **JF** FootyStats Over 1.5 Potential %
- **JG** FootyStats Over 2.5 Potential %
- **JH** FootyStats Under 4.5 Potential %
- **JI:JN** six research forecast fields: predicted total goals, total-goals probability, predicted match outcome, match-outcome probability, scoring profile and scoring-profile probability.

The 5 December report initially showed explicit unavailable values across all 533 fixtures. Root cause for JE:JH: enrichment reuse required the old 565-fixture cohort's complete spine hash and Fixture-ID set hash to equal the new 533-fixture cohort. A legitimate subset of exact fixture captures was therefore rejected even though the individual provider response could still be revalidated.

### JE:JH evidence audit and permitted recovery

- Historical provider source: public repo commit `f8700d520c00d75dcc60ddad6dd9422dd4fcdbb6`, file `oracle_upcoming_50/footystats_market_intelligence.csv`, source blob `59e5a254337d350056c8134c67c3f66398f86b10`.
- Original source generation: 565 fixtures; source spine SHA-256 `8b9326807628da726c1cde6a78451973518c03431aea0b6f6d83c9a715392e63`; source Fixture-ID set SHA-256 `2cd84fc1e02508c30f119af42fec946b46780433df5ee73eceb2a3ce90ff9ee3`.
- Persistent, immutable source cache: `recovery/fixtures/current/intelligence/footystats_match_potential_cache.csv`; 565 source records, 565 unique fixture IDs; cache Git blob SHA `c50c20a28aecc8201e70014d818279fa277c929c`.
- Cache provenance manifest: `recovery/fixtures/current/intelligence/footystats_match_potential_cache_manifest.json`; records the pinned source commit/blob, source-generation hashes, provider counts and current-cohort subset audit.
- Exact per-fixture comparison to the current 533-fixture spine: 533 found in cache; 532 retain exact Fixture ID, home/away provider IDs, season, kickoff and team names; 533 captures are pre-kickoff; 487 fixtures have all four direct numeric provider values with valid provider source keys and exact identity; 45 original provider request failures remain unavailable; 1 fixture has a changed kickoff and must not inherit the old response. **Do not infer or fill the remaining 46.**
- No additional FootyStats API calls were made during this remediation. Existing approved request ceiling remains 500 total attempts for this period; previous usage was 317/500, with 183 remaining. No reset or budget increase is authorized.

### Permanent changes committed to public main

- `scripts/footystats_match_potential_enrichment.py`: now uses a persistent cache keyed by Fixture ID, home provider ID, away provider ID, season ID and kickoff. Retains multiple source generations; only reuses records with registered original lineage, exact individual fixture identity, incomplete provider match status, home/away distinction and strict pre-kickoff capture. Current-generation revalidation hashes/status are separate from the original source hashes. Cache is persisted after each enrichment run.
- `scripts/build_master_omi_current.py`: verifies the persistent cache Git blob and source-generation registry; revalidates against the current spine before mapping JE:JH; preserves original source hashes; separately records current spine / Fixture-ID set / period revalidation; audits row and direct-field coverage. It does not write fabricated values.
- `scripts/master_omi_field_mapping.py`: accepts a prior-generation source only after the builder's current per-fixture revalidation; explicitly blocks kickoff or identity changes and preserves the provider's original unavailable reason.
- `tests/test_master_omi_market_potential_and_team_strength.py`: tests cross-cohort acceptance after exact revalidation and rejection after kickoff changes.
- `tests/test_footystats_match_potential_cache.py`: tests cross-cohort reuse, changed kickoff rejection, changed team ID rejection, post-kickoff rejection, provider failure handling and preservation of multiple source generations.
- `.github/workflows/footystats-match-potential-cache-regression.yml`: automated compilation, unit-test, cache-Git-blob, generation registry and chronology regression gate.
- `.github/workflows/oracle-public-current-footystats-fixture-intelligence.yml`: audit now checks immutable trusted source generation plus separate current-cohort per-fixture revalidation rather than demanding whole-cohort hash identity.

**Latest cache regression:** [Run 47517310529 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47517310529). Python compilation passed; 9 exact-ID / mapping / team-strength tests passed; 7 persistent-cache tests passed; cache provenance and Git blob checks passed. The builder additionally filters cached records by exact current home and away team labels. [Locked snapshot alignment Run 47517305240 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47517305240) and [Research Forecast Contract Run 47517305221 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47517305221). No live provider enrichment or final workbook export was run as part of this code remediation.

### JI:JN remains a separate research admission blocker

The completed historical research artifact is not an approved current-cohort prediction sidecar. It reports `RESEARCH_ONLY_NOT_PROMOTED`; its source-trust policy is draft, and it explicitly does not admit current numeric fields until independent source approval and a current exact-cohort sidecar exist. Therefore JI:JN must remain explicitly unavailable. Do not substitute TFSI, legacy LTSS, V1.6 values or any unrelated historical forecast. The research contract tests passing confirms schema/mapping behavior, not approval of forecast values.

### Workbook release status after this remediation

- The existing 5 December XLSX remains an as-of snapshot and is stale under the 60-minute freshness watchdog. It has **not** been re-exported with the new cache recovery code.
- The current source generation needs to be refreshed or explicitly requalified before a new export. Any attempt to refresh remaining FootyStats rows must respect the original 500-attempt ceiling; do not spend or reset the 183 remaining attempts without a defensible, approved request plan.
- JE:JH source logic and QA are now repaired in the repository. The workbook fields become populated for the 487 eligible fixture rows when the next admissible current builder/export runs. The other 46 stay explicit unavailable unless valid new provider evidence is captured.
- JI:JN remain unavailable until the independent research admission gates pass.
- The user is reviewing the workbook sequentially. Add every newly identified defect to this section-by-section remediation register, with cause, upstream correction, downstream mapping/formula impact, automated test, workflow result and release limitation.


### N2 workbook review and permanent JE:JH export gate — 5 December 2026

- Uploaded \`OMI Report 05 Dec 2026 N2.xlsx\` is byte-identical to the prior N1 artifact: SHA-256 \`abc04e091789ee027e299d415cab260baaaa2c8773615b244859358b4e895009\`. It is not a post-remediation export.
- \`Market Intelligence CURRENT\`: 533 unique Fixture IDs x 274 columns A:JN, zero physically blank data cells/columns; 38 worksheets. Many fields are explicit UNAVAILABLE/BLOCKED, so no-blank QA alone does not mean usable field coverage.
- Metadata: 50 governed leagues; 39 league-season IDs; 533/533 exact FootyStats identities and strict pre-kickoff source fixtures; 1,066 Last-3 PPG side values; 41,574 field instances audited, 38,376 direct provider values and 3,198 explicit unavailable (92.3% direct).
- JE:JH are still unavailable on every row in this workbook, despite the updated persistent cache audit for the same 533-fixture cohort showing 487 all-four direct numeric fixture records, 45 provider failures and one changed-kickoff fixture. The code fix was committed but this binary was not rebuilt.
- Permanent release guard added:
  - \`scripts/validate_master_omi_footystats_potential.py\` performs offline per-fixture source-to-workbook checks for JE:JH.
  - \`tests/test_master_omi_footystats_potential_release_gate.py\` validates exact identity, registered source lineage, pre-kickoff chronology, provider status, value range/source key and explicit unavailable handling.
  - \`.github/workflows/oracle-master-omi-excel.yml\` now runs the regression and fails the export if eligible JE:JH cache values do not pull through exactly.
  - \`.github/workflows/footystats-match-potential-cache-regression.yml\` adds the test to push-triggered regression CI.
- Commits: validator \`1a3f4e1e0d1127ef06ae8f80d18ab2fbd4bdd91e\`; tests \`cdf1b222792a9278d745eddca269ca9ed3675e92\`; export gate \`ee9032e9223041ba9757dd7f7812049bbacf1ff2\`; cache regression workflow \`476b1ec3d70c70138d6812448b02290dd41a1076\`.
- These updates do not alter Oracle V1.6, the canonical 264-column schema, A:ET, or workbook formulas, and make no provider API calls. FootyStats usage remains 317/500 with 183 remaining; no reset or increase.
- Other blocked groups remain governed: D:T/CB no exact-cohort V1.6 prediction ledger; JI:JN no approved scoreline sidecar; AA:AC no source index; AG:AH no approved risk formula; LTSS IR:JD source/method not recovered (do not substitute TFSI 0–100); provider markets/risk/team O1.5/xG fields absent or not fixture-linked; H2H has 116 no-match rows; 22 table positions invalid/missing; current actuals not admitted.
- Detailed ordered findings and release procedure: \`reports/master_omi/market-intelligence-current-audit-2026-12-05-n2.md\`.
- Required next action: after the push-triggered regression CI passes, manually dispatch the existing \`Oracle Master OMI Excel Export\` workflow from current public main. The export must pass the new JE:JH gate, OMI REBUILD QA, exact fixture-ID parity, A:ET immutability and freshness before release. Do not call the N2/N1 artifact repaired.



## Follow-up release and request-budget safeguards — 5 December 2026, 15:52 SAST

- The uploaded N2/N1 workbook has not been superseded by a new workbook export. The corrections below are committed source/workflow controls; they do not modify the existing binary.
- FootyStats JE:JH pull-through regression and cache provenance checks passed in [run 47525479964](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47525479964). The initial regression run [47525371197](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47525371197) failed because the new validator imported openpyxl at module load; import is now deferred to the workbook-validation function so unit tests can run without Excel libraries.
- The FootyStats request-budget contract initially failed because the test expectations still required the previous default-500 behavior. The tests were corrected to require explicit caps and verify that the one-click coordinator passes that cap through. Latest run [47527314596](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47527314596) passed.
- Permanent safeguards: provider producer workflow has no default 500 ceiling and fails if \`max_api_requests\` is omitted; one-click coordinator requires a numeric \`max_api_requests\` and forwards it into the producer dispatch; regression tests cover mandatory explicit cap, retry counting, fail-closed behavior and coordinator propagation. Commits: producer \`b627ae0b696295dc8080b5a8cff137f1cf607451\`; coordinator \`d23b9dc6b2c212715acf93ce969c03f6208471eb\`; regression test correction \`5a9104ba3b33de7f0f6c888176ccd917f584f250\`.
- Do not dispatch a repeat producer using a fresh/default 500. The previously approved overall cap is still 500 total attempts, with 317 used and 183 remaining. Any refresh of this reporting period must explicitly pass only the remaining approved amount unless Nolan separately authorizes a higher total. A 183-attempt refresh may be insufficient and could fail closed; do not claim completeness in advance.
- Latest public main HEAD at this note: \`5a9104ba3b33de7f0f6c888176ccd917f584f250\`.
- No workflow dispatch was executed from this assistant session; the connected GitHub capability is GET/read plus file writes and reruns, not Actions workflow dispatch. The corrected OMI Excel export has therefore not yet run. The N2/N1 workbook remains the only delivered workbook and remains stale.
- Next release: operator must dispatch the current-cohort pipeline in GitHub Actions with exact period \`2026-12-04\` to \`2026-12-16\` and \`max_api_requests=183\` only if proceeding within the remaining approved cap; then check producer success, current-spine freshness, final pre-export gate, and the new JE:JH row-level export gate. If the producer cannot refresh the full period within 183 attempts, stop and request a new explicit aggregate budget approval rather than resetting the counter.



### Critical period-preservation note — 5 December 2026

- Do NOT dispatch the normal live upcoming-fixture producer for 2026-12-04 to 2026-12-16 and assume it recreates the locked 533-fixture cohort. Its source code deliberately excludes any fixture where kickoff_ts <= now. On 5 December, this will omit all already-started fixtures from 4 December and any earlier 5 December fixtures.
- The requested OMI cohort remains the locked 533 exact Fixture IDs. The replacement build must preserve those 533 IDs, reuse each already-started fixture's original strictly pre-kickoff Team State / FootyStats snapshot (including the verified per-fixture match-potential cache), and obtain actual results separately by exact Fixture ID when available. Future fixtures may be refreshed, but must be merged onto the locked cohort without dropping past fixtures.
- Do not silently change the report window to 5–16 December, substitute a rolling window, or rebuild from a smaller upcoming-only spine.
- Freshness should be assessed as source freshness at the time each fixture's pre-kickoff snapshot was captured, with the historical capture timestamps and cutoff checked against that fixture's kickoff. A historical snapshot must not be mislabeled live-fresh; retain its snapshot generation and source timestamps explicitly.
- The current normal producer is not yet proven to implement this locked-cohort historical/future merge. Therefore the corrected N2 export has not been triggered; first implement and test the locked-period merge path, then run the exact 533-ID parity, JE:JH cache pull-through, OMI REBUILD, A:ET immutability, actual-results provenance and freshness-at-capture gates.


## Final OMI N3 release — 5 December 2026

**N3 is the first QA-passed workbook that supersedes the uploaded N2/N1 snapshot.** It was generated from the locked historical pre-kickoff snapshot, preserving the exact 4–16 December 2026 report window and all 533 original fixture IDs.

- Report: `OMI Report 05 Dec 2026 N3.xlsx`
- GitHub Actions run [47529464041 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47529464041), run number 124; all 31 job steps completed successfully.
- Artifact ID: `15937150035`; artifact name: `OMI Report 05 Dec 2026 N3`.
- Downloaded workbook SHA-256: `1b9592318ab95af84d8ad30c7a81a572aaf05b2d311ab0f50752d6648ae78e5f`.
- Current public main HEAD after release cleanup/status recording: `7902575eb66e3378bcf5eb2e09cafa33cffb624d`.
- Current sheet: 533 fixture rows × 274 columns A:JN; 533 unique exact Fixture IDs, 50 governed leagues and 39 league-season IDs.
- The locked canonical `Market Intelligence` remains 264 columns; the direct cell-by-cell A:ET comparison passed. No Oracle V1.6 production logic was changed.
- JE:JH each contain 487 numeric FootyStats pre-match potential values, 46 explicitly unavailable values and zero blanks. The 487 rows have all four values; 45 provider match-details requests failed and one cache record had a changed kickoff identity. Do not carry a stale cached value into that changed fixture. The cache/source release validator passed offline.
- Seven current-cohort final results were admitted only into actual-result fields, each after exact Fixture ID, date, league, home/away identity, provider kickoff and post-kickoff retrieval checks. Exact IDs and scores: `8581489` Guaraní 1–1 Sportivo Trinidense; `8759778` Universitario 3–1 Sport Huancayo; `8553306` JEF United 3–2 Kashima Antlers; `8553277` Tokyo Verdy 1–0 Kyoto Sanga; `8553111` Urawa Reds 0–0 Nagoya Grampus; `8553317` Cerezo Osaka 1–1 Mito Hollyhock; `8553207` V-Varen Nagasaki 2–2 Shimizu S-Pulse. No pre-match feature or forecast was backfilled from these results.
- The actuals source file is now pinned in `scripts/validate_master_omi_locked_snapshot.py` by Git blob `9862b88fd43678ecd2ba1e1b33d0220955d9dff7`. The new `scripts/master_omi_actuals.py` performs exact-ID, team/league/date/kickoff matching, provider-complete / verified-final-result checks, result retrieval chronology, goal-total and BTTS consistency checks. Tests include the exact expected seven current-cohort IDs.
- OMI REBUILD: 533 rows, 275 columns (Fixture ID plus all 274 CURRENT columns), 146,042 exact Fixture-ID lookup formulas. QA summary: 141 columns COMPLETE, 36 COMPLETE_WITH_EXCEPTIONS, 97 ALL_UNAVAILABLE, zero INCOMPLETE/PENDING_RETRIEVAL columns, zero unexplained blanks, 100% row accounting. This is row-accounting QA, not 100% usable data coverage.
- Source intelligence audit: 41,574 field instances; 38,376 direct provider values; 3,198 explicit unavailable; zero unverified and zero denominator-unavailable values (92.3% direct provider field coverage).
- FootyStats API request usage did not increase: 317/500 used, 183 remaining. This N3 export made zero provider API calls; it reused only pinned, per-fixture pre-kickoff sources.
- Report remains **ANALYSIS ONLY**. Oracle V1.6 production prediction admission is not certified because the exact-cohort prediction ledger/certificate is not available. D:T/CB remain unavailable for prediction probabilities; JI:JN remain unavailable pending an approved same-generation scoreline sidecar/source trust; AA:AC lack a recovered approved index; AG:AH lack an approved evidence-risk method; LTSS IR:JD require the locked 50–150 LTSS V1.1 source/method. H2H no-match rows and invalid table-position rows remain explicit. Provider fields absent from the approved source must not be inferred.
- One-off `push` trigger was removed from `.github/workflows/oracle-master-omi-excel.yml` after N3 publication. The historical snapshot mode remains available only through the manual boolean input and the pinned snapshot validator. The request marker `ops/requests/omi-locked-snapshot-export.json` records completed run/artifact/hash and expected actuals admission.
- Key new commits: actuals mapper `4bae6bcb46a7cfb7a93233a9c485e1476be34501`; actuals tests `92130d14ad9a65e8f734f2b31ced64efbdb1c802`; builder integration `2315ce1032b4bb64d8ce75a9175cd5c081b32e54`; seven-row integration test `1533eaecbeb98d64dded95bc397061ca3823cdc7`; actuals source pin `a1f8752a0d529f037f243e33fffcdb19cbf3791a`; workflow actuals test `f0fd90fec48ec36b865cfb0d4b3809568d959d2d`; release run trigger request `3ab34885429ff9b23450d660eb5eafad8f4da3ed`; push-trigger cleanup `689ad9513b24a6d24d6de81e0b9c2f149cbac1b7`; publication marker `7902575eb66e3378bcf5eb2e09cafa33cffb624d`.

**Operational rule going forward:** keep the 4–16 December cohort frozen for this workbook generation. Do not rerun the upcoming-only producer against past fixtures, do not reset the FootyStats budget, do not change canonical A:ET, and do not force-fill the 97 ALL_UNAVAILABLE columns without their approved upstream source or methodology. Refresh actual results separately by exact Fixture ID as matches complete, and create a new versioned report rather than silently mutating this N3 artifact.

## CURRENT-tab column repair continuation — 2026-12-05 (append-only)

The user has reiterated that Market Intelligence CURRENT must have real, correctly defined data under every existing heading, not merely nonblank status placeholders. Continue repairing the current 274-column surface field by field; do not treat 100% row accounting as full data completion. Read the exact CURRENT heading comment and the LLM Data Dictionary together; where they conflict, surface the conflict for Nolan rather than silently choosing a different meaning.

### Two additional source-to-CURRENT mapping defects identified and corrected in main

1. DP:DS legacy two-year league-goal aliases were populated as UNAVAILABLE despite their exact source values already existing in the same fixture record and in the parallel HJ:HM FootyStats fields. The field mapper now maps DP/DQ/DR/DS from league_2y_home_avg, league_2y_away_avg, league_2y_total_avg, and league_2y_sample_n. Commit: f973c497cf5b1bd2dabc8a624d06bef550964c50. Regression test compares all four alias columns to the matching source-backed HJ:HM fields. Test commit: 2b0604d6c4b95ffdbda4ea6fbe811203e24c8040.

2. CE History Source Fixture IDs was written unavailable although the current Team State contains both exact 5-match side-specific ID lists for every fixture. Historical canonical examples confirm CE is the concatenation of Goal Intelligence's home_last5_source_fixture_ids followed by away_last5_source_fixture_ids, semicolon-separated (five home IDs then five away IDs). The mapper now populates CE from these IDs only when both sides pass the same five-match, unique-ID, strict pre-kickoff Last-5 gate already used for Home/Away Form PPG. Otherwise CE remains an explicit unavailable reason. Mapper commit: 7991079b687b507515ad9a866f9cd8576633b51e; regression test commit: 24084d07721f04d1c827299c2166c24b9e085f00.

These source mappings are committed but their current workbook export / test run has not yet been executed. The manual export workflow .github/workflows/oracle-master-omi-excel.yml runs tests/test_master_omi_field_mapping.py and the full workbook gates. Use reuse_locked_snapshot=true to requalify and reuse the exact pinned 4–16 Dec 2026 cohort without making a paid provider refresh. Do not say the workbook has incorporated these commits until a new artifact from a successful run is actually inspected.

### Conflicts and genuine method/source blockers requiring explicit resolution

- D BTTS Yes: CURRENT heading comment defines an empirical percentage of qualifying historical matches in which both teams scored; the LLM Data Dictionary labels the field as an Oracle V1.6 output/probability. These are materially different meanings. Do not overwrite one with the other until Nolan confirms which contract applies to CURRENT D.
- AA:AC: data dictionary gives attack/defence index concepts using GF/M, GA/M and a league goals-per-team baseline, but the exact baseline/window used in historical scores cannot be recovered from the current builder/source package. Do not substitute a current/2Y baseline without approval because historical example values do not reconcile to it.
- AG:AJ: comments require sample quality, missingness and source confidence, but no numeric risk formula/threshold contract exists in the current source or builder. TFSI Evidence Weight Coverage is not itself an approved risk value.
- CZ League Goal Environment: category is present in historical canonical data, but the thresholds/definition needed to reproduce LOW/MEDIUM/HIGH from current league context have not been recovered. Do not invent category thresholds.
- CE is resolved by the exact historical mapping noted above.
- FW:FX Team O1.5: provider Team O1.5 fields are explicitly absent from the current FootyStats response. Last-5 mean GF/M alone cannot determine the number of matches with at least two goals by that team. Requires per-match source scorelines / approved alternate source.
- D:T / BZ:CB production prediction and eligibility fields still require the exact same-generation V1.6 production certification and exact 533-fixture prediction ledger. Do not substitute empirical provider rates or research scores.
- JI:JN and BN:BY / DA:DH research forecast groups require a same-generation admitted scoreline PMF sidecar with model/backtest provenance; previous historical research workbook rows do not match this 533-fixture cohort.
- IR:JD retain the locked LTSS_V1.1 50–150 contract. The separate TFSI 0–100 research sheet must not be rescaled or copied into these legacy fields.

API cap remains 500 total attempts, with 317 used and 183 remaining. No cap reset or unapproved paid retrieval is allowed. The exact 533-fixture report period and canonical A:ET protection remain unchanged.

## CURRENT column D — empirical BTTS resolution — 2026-12-05

Nolan confirmed that **Market Intelligence CURRENT column D (BTTS Yes)** must follow its D1 heading comment and represent verified FootyStats empirical historical BTTS data, not an Oracle V1.6 outcome probability. The actual N3 workbook D1 comment says: percentage of qualifying historical matches in which both teams scored; empirical evidence, not a guaranteed outcome probability.

### Locked calculation and source contract

Use a denominator-weighted pooled rate across the two exact fixture teams:

`D = (Home_BTTS_% × Home_matches_played + Away_BTTS_% × Away_matches_played) / (Home_matches_played + Away_matches_played)`.

Required direct FootyStats fields for each side: `fs_{side}_btts_pct` with exact source key `seasonBTTSPercentage_overall`, and `fs_{side}_matches_played` with exact source key `seasonMatchesPlayed_overall`. Each side's values must have `DIRECT_PROVIDER` status, exact fixture Home/Away provider Team ID, percentage within 0–100, positive integer matches played, and both source max-time cutoff and actual retrieval timestamp strictly before fixture kickoff. The parent fixture/intelligence/team-state identity is validated by exact fixture ID, home/away team IDs and provider season before mapping. If any side fails, D stays an explicit unavailable reason; no average fallback, V1.6 probability, last-five substitution or zero-fill.

### Verified coverage for locked period

- Source file: `oracle_upcoming_50/footystats_market_intelligence.csv`, Git blob `8aef620b1a6b1f236d45c49eef11b7f4ffabcd95`, 533 fixture rows.
- Home BTTS direct/identity/time/range: 533/533.
- Away BTTS direct/identity/time/range: 533/533.
- Home matches-played direct/identity/time/positive-integer: 533/533.
- Away matches-played direct/identity/time/positive-integer: 533/533.
- All four required source observations pass jointly for 533/533 fixtures. The empirical pooled outputs range from 29.96296% to 88.88889%; cohort mean 55.19410% (descriptive aggregate only, not prediction accuracy). Example Fixture IDs: 8581489 → 56.0000%; 8759778 → 64.5000%; 8553306 → 60.7576%; 8553277 → 57.6667%; 8553111 → 62.0000%. No new API calls or credit spend.

### Permanent builder changes

- `scripts/master_omi_field_mapping.py` now exposes `verified_empirical_btts_rate()` and maps its result to `BTTS Yes` from `current_summary_fields`.
- `scripts/build_master_omi_current.py` no longer treats `BTTS Yes` as a member of `forecast_headers`, does not map `BTTS_raw` into it, and does not apply NO_BET/production forecast handling to D. D is retained as a native numeric percentage when source checks pass.
- The builder writes a separate `Market Intelligence CURRENT` / column 4 `BTTS Yes` row into `LLM Data Dictionary` explaining the empirical weighted formula. The historical canonical `Market Intelligence` D dictionary entry is preserved unchanged.
- `FootyStats Pre-Match BTTS % (Empirical)` (GL) remains the existing unweighted mean of the home and away team-season BTTS percentages; it is a different summary measure. D is deliberately the sample-size-weighted pooled rate to match its heading comment's percentage-of-qualifying-matches meaning.

### Regression evidence

- Mapper commit: `d2bb70950c98b6d19218f23ee64cc9c420268ca3`.
- Builder forecast-lane correction: `5884af28af66e066b8def132ce200469857869a1`.
- Dictionary entry change: `ea9bc6ebfb0ceb0b1824914c66a64b1ec1a21dbf`.
- Test additions and follow-up fixes: `64e0e69d826254e7144f72568a5ca64a2de27053`, `1c3283ad425b9a5f8e0d6257c837f6438f06141f`, `e200fed5a9a3394cb1718fea54da7580248d79ff`.
- Final builder/doc checkpoint commit: `0b9c337261674e2abe465d46dd7580d3bb762509`.
- [Oracle Locked Snapshot Alignment Tests run 47534823451](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47534823451) — SUCCESS. Field-mapping suite: 23 tests passed (one skipped because the workflow workbook is not in source checkout), including weighted calculation, invalid denominator source-key rejection and empirical-vs-V1.6 builder contract. Remaining builder, exact-ID, overlay, OOXML and export-resume contract checks passed.
- [FootyStats Match Potential Cache Regression run 47534823462](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47534823462) — SUCCESS.

### Workbook release status — do not conflate with CI

These commits and their regression suites are green, but no new Master OMI workbook export has been generated from the final D commits in this session. The uploaded `OMI_Report_05_Dec_2026_N3_QA_PASSED.xlsx` still contains the old D blocked statuses and has not been modified. To materialise the fix, run `.github/workflows/oracle-master-omi-excel.yml` with `reuse_locked_snapshot=true`; this requalifies the pinned 4–16 Dec 2026 exact 533-ID snapshot and does not spend provider credits. Sign off D in the workbook only after checking the new artifact has 533 native numeric D values, exact Fixture ID parity and downstream OMI REBUILD pull-through.


## Permanent P1 / P2 / P3 remediation checkpoint — 5 December 2026

Nolan has instructed that reporting must become seamless, that all learnings and operating rules be durable, and that the remaining P1/P2/P3 gaps be resolved by correct source/formula decisions rather than repeated one-off workbook repair. The permanent field-level decision register is:
docs/master_omi/P1_P2_P3_FIELD_REMEDIATION_REGISTER_2026-12-05.md.
This is the current authority for unresolved field definitions and source/method options.

### Confirmed N4 baseline

- N4 export: Run 47539831933, SUCCESS; parent One-Click Run 47539823113, SUCCESS.
- Workbook: OMI Report 05 Dec 2026 N4.xlsx; Market Intelligence CURRENT has 533 rows × 274 columns; 50 leagues, 39 provider season IDs.
- Exact current Fixture IDs: 533/533; unmatched/ambiguous: 0.
- Exact artifact inspection: 90 entirely unavailable columns, 36 partially available columns, zero genuinely blank cells in the current 533 × 274 data block. Do not use an older QA count in place of this artifact-level audit.
- Upstream FootyStats evidence: 41,574 field instances; 38,376 direct provider values; 3,198 explicitly unavailable; 0 unverified and 0 denominator-unavailable.
- OMI REBUILD: 533 rows, 275 columns including key, 146,042 exact-ID formulas. QA row-accounting is not equivalent to full usable source coverage.
- Canonical Market Intelligence sheet and protected A:ET direct-comparison gate passed.
- Report remains ANALYSIS ONLY; no V1.6 production or betting certification.

### P1 — V1.6 production blocker

The public repository still lacks the original V1.6 production engine files (oracle_four_model_live_predict.py, oracle_all_markets_walk_forward_v1.py, oracle_btts_cohort_gate_v1.py). The current 164-row prediction ledger has 0 Fixture-ID overlap with the current 533-fixture cohort (statuses: WATCH 59, CONTROLLED 99, NO_BET 6). Production forecasts require the exact same-generation certification, current spine/hash/ID parity and all row-level prediction provenance. Never substitute FootyStats empirical rates, research scores or stale ledger rows.
Preferred route: recover the original locked V1.6 code/configuration/weights/calibration/backtest package from an authorised archive and implement in the approved public repository. If unavailable, propose a separately versioned new model such as V1.7 with independent chronological OOS backtest/calibration; never relabel it V1.6. Until approval and gates pass, keep production outputs and betting eligibility blocked.

### P2 — remediation categories

- AA:AC: legacy attack/defence/total index formula/coefficients not recovered. Recover the legacy formula or approve a new versioned research-only index; do not guess.
- AG:AH / AI:AJ: no approved Evidence Risk numeric formula or thresholds. Keep distinct from FootyStats risk/volatility; propose a separately approved 0–100 evidence completeness/risk score.
- CP:CQ / CR:CU: require a complete team cohort by exact league-season, not just teams appearing in upcoming fixtures. Proposed source: full FootyStats League Teams / League Tables snapshot with a pre-kickoff max_time; calculate average recent goals, Last-5 PPG ranks and quartile tiers only after all roster/team IDs are accounted for. Cache one complete season snapshot per exact season and conservative pre-kickoff cutoff to reduce calls.
- CZ: current low/medium/high league-goal-environment thresholds not defined. Prefer league-relative historical quartiles; require approval.
- BO:BW / DA:DH / BN/BX/BY / JI:JN and other goal research outputs: no approved same-generation research scoreline matrix sidecar. Build a separate research-only model and derive outputs consistently from a joint scoreline probability matrix; no V1.6/betting promotion without OOS validation.
- EE:EI / HU:IA: proposed deterministic goal consensus from verified same-league two-year/latest-season/prior-year baselines; formula and evidence thresholds need approval.
- FW:FX: direct provider team O1.5 field is absent. Derive from exact team scorelines: team scored at least two goals / qualifying completed matches, with sample N and source Fixture IDs; proposed rolling 2-year same-league window.
- GV:GX: team-season win/draw/loss rates are not fixture win probabilities. Proposed separate Market-Implied 1X2 fields from pre-match decimal odds (odds_ft_1, odds_ft_x, odds_ft_2), with overround removed; preserve old provider-probability semantics unless heading comments are explicitly approved to change.
- GY:GZ: FootyStats risk is a goal/concession close-proximity/volatility-style feature, not an evidence-completeness risk and not documented here as a % field. Keep separate; validate scale before use.
- HC:HF: team-season xG-for/against can be descriptive research inputs; the current source contract does not provide verified combined fixture xG or fixture xG audit fields. Any lambda estimate must be newly labelled research, exact-ID and pre-kickoff.
- IR:JD: legacy LTSS V1.1 remains a 50–150 contract. TFSI V1.0 is a different 0–100 research score and must never be copied/rescaled into LTSS.
- JE:JH: 487/533 rows have all four match potentials; 46 have explicit failure/identity reasons. Retry only failed cache IDs incrementally after a new provider budget is approved. The prior overall 500 request ceiling was exhausted; no reset/extra call is permitted.
- H2H 116 no-sample and prior-year same-month 19 no-sample rows are valid unavailable conditions; do not fill by fuzzy/cross-league/stale substitution.
- Positions: 22 zero position sentinels per side were rejected. Reconcile via exact point-in-time provider league-table rows/groups; zero is never a table rank.
- Actuals: seven current-fixture results are verified; 526 rows are not complete/unverified and must be PENDING, never numeric zero.

### P3 — current vs historical tabs

New script scripts/master_omi_data_currency.py adds a Data Currency & Coverage worksheet to future exports. It performs exact Fixture-ID set comparison for every tab and reports row count, distinct IDs, exact overlap %, min/max dates and permitted use; it classifies tabs as CURRENT, historical, research, aggregate and metadata. It does not alter any existing tab or canonical A:ET. OMI REBUILD is explicitly a current formula mirror, not a source acquisition engine.

### Implemented actuals-status correction

- scripts/master_omi_actuals.py now includes pending_actuals_fields().
- scripts/build_master_omi_current.py writes explicit PENDING: FIXTURE_NOT_COMPLETED for future fixtures and PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED for past fixtures without a verified final score.
- This replaces the previous generic UNAVAILABLE: NO_AUTHORITATIVE_PREMATCH_EVIDENCE in actual-result columns. Verified actual results remain exact Fixture-ID-only and never alter pre-match features.

### CI / permanent regression evidence

- Code commits: actuals helper 0089ade7904e3c90298f956876bdd0d070d71864; builder pending fix 956bfd758db1e54397cd15ec36cf764ff5d4379a; actuals tests 32c430423e0f3f448d2cdbfc1029435bbc79fdf5; currency map builder 71d322ce3aa5529bdd00f9e858952993e646eaa4; data map test 6f5f77fa1f8db9a6b3024e1325f1c58de0704203; export builder integration f352af2e3a3b29380aa53e7a8f0235898f0b89a3; CI wiring b1968ebd321fbc25071bbc81ee11d10b37c476ad; test expectation correction 2c6949da3d9e1bb030f3ff834455de322535653e.
- Final Snapshot Alignment CI Run 47543432644 — SUCCESS on head 2c6949da3d9e1bb030f3ff834455de322535653e. It passed H2H, two-year goal context, pre-match Last-X, orchestration, field mapping, actuals, data-currency-map, OMI REBUILD, builder contract, OOXML, export-resume and FootyStats potential/TFSI tests. Step 8: 33 tests passed, one skipped because the workflow workbook is not in source checkout.
- These code changes are committed and CI-tested. They have NOT yet been materialised into a new Excel artifact. Do not claim the N4 workbook already has the new pending statuses or Data Currency & Coverage sheet. Materialise them via a new dates-only One-Click run for the same pinned 4–16 December period; it auto-selects offline pinned snapshot requalification and makes no provider refresh.

## Nolan's explicit P1/P2/P3 approvals — 5 December 2026

Approval source: docs/master_omi/P1_P2_P3_APPROVED_DECISIONS_2026-12-05.md. All eight user choices were A.

1. **P1 V1.6 — Recover original V1.6 engine.** No replacement or V1.7 work is authorised in this decision. The existing public repository does not currently contain the required original engine files; request the authorised original source/configuration/calibration package. Keep production/market outputs blocked until exact current-generation certification.
2. **AA:AC and AG:AJ — Recover original formulas first.** No new attack/defence index or evidence-risk formula has been authorised. Keep these fields blocked until original source/method/thresholds are recovered.
3. **CP:CQ / CR:CU — Full league cohort, Last-5 PPG, quartiles.** A complete provider roster for each exact league-season is mandatory. Rank by Last-5 PPG descending, tie-break by Last-5 goal difference, then GF/M, then numeric provider Team ID ascending. Assign Q1–Q4 based on ranks across the full verified roster. CP = full-roster mean Last-5 GF/M; CQ = number of roster teams with a fully verified Last-5 sample. No upcoming-fixture-only ranking.
4. **CZ — League-relative historical quartiles.** Use distinct league-season two-year goal baselines and common point-in-time reference cutoffs; LOW <= Q1, MEDIUM >Q1 through Q3, HIGH >Q3. If every reference baseline is not eligible before the target kickoff, CZ stays blocked.
5. **FW:FX — Rolling two-year exact scoreline Team O1.5.** Numerator is matches where the exact provider Team ID scored at least two goals; denominator is all qualifying completed matches for that team in the governed two-year window. Require full history coverage, competition lineage, match IDs and strict pre-kickoff source provenance.
6. **GV:GX — Separate market-implied 1X2 outputs.** Use pre-match decimal odds, normalise inverse odds to remove overround and write to the separate Market-Implied 1X2 worksheet. Do not overwrite the existing FootyStats probability fields or present these as Oracle output.
7. **Goal/xG research — Build a separate research-only scoreline model.** Use one coherent scoreline matrix for total-goals, 1X2 and LOW/HIGH. Chronological OOS validation and admission gates are mandatory; current research outputs remain blocked until the model is independently validated.
8. **IR:JD LTSS V1.1 — Nolan will provide the original LTSS package.** Existing lock documents are partial; no reconstructed formula or TFSI substitution is authorised. Await the original method/configuration/archive from Nolan.

**Approved does not mean automatically source-available or released.** Keep unapproved/unverifiable fields explicitly blocked. The original engine (P1), legacy index/risk methods (P2), and LTSS V1.1 package (P8) are recovery dependencies, not permission to guess. No FootyStats budget reset or extra provider spend is permitted. Do not modify Oracle V1.6 or A:ET.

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


## OMI REBUILD QA semantic correction — expected post-match pending — 5 December 2026

### Failure diagnosis

- The dates-only parent workflow [47552492156](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47552492156) failed while waiting for the Excel exporter.
- Child exporter [47552509949](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47552509949) failed at step 24, `Certify OMI REBUILD pull-through and immutable A:ET surface`.
- Prior workbook construction and the OMI REBUILD builder/test stages passed: 533 current fixture rows x 274 columns; OMI REBUILD 533 x 275; REBUILD QA row accounting and QA status gate was the first failure.
- The observed QA counts (148 COMPLETE, 87 ALL_UNAVAILABLE, 29 COMPLETE_WITH_EXCEPTIONS, 10 PENDING_RETRIEVAL) refer to 274 source columns, not fixture rows.
- Root cause: generic OMI QA treated every cell beginning `PENDING` as provider retrieval debt, even when it was one of the expected post-match actual-result lifecycle statuses generated by `pending_actuals_fields()`. Actual results must remain pending until the fixture has completed and an exact, verified final result is admitted.

### Permanent fix committed to public main

- `scripts/build_omi_rebuild.py` now identifies the expected post-match status only on the ten approved actual-result/source/review fields and only for the five exact lifecycle reasons emitted by `scripts/master_omi_actuals.py`.
- These values are shown separately in appended OMI REBUILD QA column M, **Expected Post-Match Pending**. They contribute to row accounting, but not usable coverage.
- Generic or unknown `PENDING` values remain `PENDING_RETRIEVAL` and still block export. Unknown values on actual-result fields are not accepted. Unexplained blanks remain `INCOMPLETE` and block export.
- The exporter certification step retains both blocking categories and now reports the count of expected post-match pending values plus names of any true pending-retrieval columns.
- No CURRENT source values, formulas, A:ET headings/cells, V1.6 production logic, provider budget, or research forecast values were changed.

### Commits and regression

- Builder: `f21246fe342c86ffa225a1509cf3a6798b474510`.
- Unit tests: `ef14532f6294b3cfd9cc7d379c22b76044e52315`.
- Exporter QA summary: `fea11b6a0c5380d696dcbd25a571db8dcbb23893`.
- Documentation checkpoint: `3afc4e30713d4d3b102e63f80123ea5664d8d1a2`.
- Dates-only runbook: `2def5a0d719e5a6a266f3dfca474a833a91a4107`.
- Snapshot Alignment [Run 47553050342](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47553050342) passed all 11 CI stages on the unit-test commit. It verified expected actuals lifecycle statuses remain separately counted with 0% usable coverage when all rows are pending and 100% row accounting, while a generic provider retrieval pending remains a blocker.
- The workbook-dependent end-to-end test was skipped because the generated Excel workbook was not present in the source checkout. CI success is not workbook certification.

### Next execution and governance

Re-run the dates-only One-Click workflow from the latest public `main` for exactly 4–16 December 2026. The pinned-snapshot branch must select the approved generation and run only offline requalification/export; it must make no provider refresh/API request. Verify 533 exact Fixture IDs, current workbook QA, OMI REBUILD QA column M and all remaining true retrieval blockers, Evidence Risk QA, Data Currency & Coverage, direct A:ET integrity and final artifact publication. Do not suppress any real `PENDING_RETRIEVAL` or `INCOMPLETE` condition. Do not call the report certified until the newly published Excel artifact has been independently inspected. Oracle V1.6 production/betting certification remains a separate gate.

---
## 5 December 2026 — Screenshot-led field remediation (HU:IE, JI:JN, CZ:DH, BN:CB, GV:HI)

Read the controlling checkpoint: `docs/master_omi/checkpoints/2026-12-05-screenshot-led-field-remediation.md`.

Root cause repaired on the research branch: `current_summary_fields()` already called `footystats_goal_context_fields()`, but the mapper's legacy final overrides reset the approved consensus/spread/range/evidence values to generic unavailable strings. Those contradictory overrides are removed. The builder now writes a separate exact-fixture `Historical Goal Consensus QA` tab from the same validated source rows, classifies it as current research QA in Data Currency & Coverage, and records the fixture/baseline coverage summary in build status JSON.

Approved descriptive summary:
- Consensus = median of the admitted distinct baseline-type averages (2Y, latest season, prior-year same month); for two baselines, arithmetic midpoint.
- Spread = max minus min, at least two baselines required.
- Potential total-goals range = descriptive min-to-max baseline envelope, not a prediction interval.
- Evidence quality describes valid baseline count, sample N, exact source ID/PIT status and actual source ID overlap. It is not statistical confidence.
- Strength, goal signal and signal-quality scores remain unavailable until their scale/threshold/rule is approved.

Offline audit of source blob `8aef620b1a6b1f236d45c49eef11b7f4ffabcd95`: 2Y baseline 533/533; latest-season 533/533; prior-year same-month 514/533. 514 fixtures have 3/3 baseline types; 19 have 2/3. No provider request or budget was used. All admitted sources have exact source Fixture IDs, sample N matching unique ID count, source max-time before kickoff and actual retrieval before kickoff. Baseline windows can overlap and the QA label counts overlapping source match IDs.

xG repair: `current_summary_fields()` already calls `footystats_provider_xg_fields`; the mapper now enforces exact expected keys `xg_for_avg_overall` and `xg_against_avg_overall`, exact provider Team ID and field-level cutoff/retrieval. Offline source audit is 533/533 valid for each home/away xG-for and xG-against field. Only HA:HB are mapped to the team-season xG-for headings. HC:HF remain unavailable because team-season xG is not fixture-level combined xG.

The remaining screenshot fields intentionally stay unavailable:
- JI:JN and BN:BW / DA:DH: no approved same-generation joint scoreline sidecar, trust policy and calibration; do not use empirical rates as forecasts.
- HW strength / HZ goal signal / IA signal quality: no approved scales/thresholds.
- CZ: 515/533 verified under the minimum 10 distinct eligible league-season references; 18 earlier-kickoff rows correctly remain blocked for insufficient eligible references.
- GV:GX fixture-level provider win/draw/away probabilities do not exist in the current response; keep separately labelled Market-Implied 1X2 data on its own worksheet.
- GY:GZ provider prediction risk scale/direction not validated; do not substitute evidence-risk.
- BZ/CA/CB remain not graded / blocked because no current exact-cohort V1.6 ledger/certificate and settlement gate passed.

Latest branch: `research/omi-screenshot-field-remediation-20261205`. No merge or exported XLSX from this branch is complete. Run dedicated PR tests, inspect the resulting artifact after a controlled exact-cohort build, confirm A:ET/OMI REBUILD/Data Currency parity, and only then release. Existing unrelated actuals test mismatch `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008` remains separate; do not change its admission rules.

### Latest PR/CI checkpoint — screenshot-led field remediation (5 December 2026)

- Draft PR #81: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81
- Branch: `research/omi-screenshot-field-remediation-20261205`
- Latest PR head at check: `a0f994998dd8cbc6e81c47476482b22bf0c7b635`.
- Dedicated historical-goal consensus CI run [47562455211](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47562455211) PASSED: 5 new consensus tests, 22 existing field-mapping tests, 6 existing goal-context tests, compilation and integration assertions.
- Broad snapshot-alignment run [47562455215](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47562455215) and exact-ID run [47562455301](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47562455301) remain failed by the known unrelated `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008`; no actuals/settlement code was changed.
- This validation is source-code/test validation only. No new current XLSX artifact has been created from PR #81 and no artifact QA / A:ET comparison has yet been performed on these changes. PR remains draft and must not be merged before the artifact gates pass.
- Scheduled tasks remain active, hourly, in Africa/Johannesburg: OMI Build V3 at :00, independent Signal Validation V3 at :20, read-only 274-column QA V3 at :40.


### Automation continuation — 5 December 2026 (PR #81 CI / 8558008)
The latest screenshot-led checkpoint was extended after rechecking PR #81 head d36f3c1. Dedicated historical-goal consensus workflow 47562213506 passed. Broad H2H Exact-ID workflow 47562213427 and Snapshot Alignment workflow 47562213424 remain blocked by the same fail-closed actuals mismatch: Fixture ID 8558008 is Manchester United v Coventry City, spine kickoff 15:00 UTC/provider status incomplete, while the verified actuals integrity row reports complete/verified and provider kickoff Unix 1796488500. Do not relax the actuals gate or settle this fixture until authoritative kickoff lineage is reconciled. PR #81 remains draft/unmerged; no export, workbook certification, provider call, spend or V1.6 change. Full run evidence and next steps are in docs/master_omi/checkpoints/2026-12-05-screenshot-led-field-remediation.md.

---

## 5 December 2026 — Actual-kickoff reconciliation correction (Fixture 8558008)

The former exact timestamp equality between the scheduled spine kickoff and provider actual kickoff was too strict for verified matches delayed on the same UTC match date.

**Source evidence for the single mismatch:**
- Fixture ID: `8558008`, Manchester United vs Coventry City.
- Canonical scheduled kickoff: `2026-12-05T15:00:00Z`.
- FootyStats actual kickoff: `2026-12-05T16:35:00Z`.
- Difference: +95 minutes.
- Provider chronology status: `MATCH_DATE_CONFIRMED`.
- Exact Fixture ID, competition/league, home team, away team, UTC date and source identity all agree.
- Actual result retrieval: `2026-12-05T18:54:10.606977Z`, strictly after the actual kickoff.
- Result: Manchester United 3–1 Coventry City.

Independent match reporting confirms the 15:00 scheduled kick-off was delayed to 16:35 UTC after Manchester United's team bus was prevented from reaching Old Trafford:
- Sky Sports report: https://www.skysports.com/football/news/13619615/man-utd-3-1-coventry-mauricio-pochettino-earns-first-win-after-fan-protests-delay-kick-off-at-old-trafford
- Sky Sports match report: https://www.skysports.com/football/manchester-united-vs-coventry-city/report/559580
- The Independent report: https://www.independent.co.uk/sport/football/man-utd-coventry-tv-channel-why-b3097343.html

### Narrow admission rule now implemented
- Require exact Fixture ID, date, league, home team and away team identity.
- Require provider status COMPLETE, `actuals_status=VERIFIED_ACTUALS`, approved FootyStats Match Details source and `kickoff_chronology_status=MATCH_DATE_CONFIRMED`.
- Require the provider actual kickoff timestamp and declared provider UTC date to equal the fixture's UTC calendar date. A different UTC date still blocks.
- Validate result retrieval strictly after the provider's actual kickoff and no later than current time. This is stronger than comparing only against the original scheduled kickoff.
- Record scheduled and provider actual kickoff, offset seconds, alignment status and retrieval in the verified-actuals internal record.
- Add `Actuals Kickoff Reconciliation QA` worksheet to record each verified current actual and any nonzero offset. Cross-date mismatches remain blocked.
- No score/result was inferred from the news articles; the actual result is admitted from the existing exact-ID FootyStats source only. The articles are corroboration of the kickoff delay.

### Current source cohort test
The current source files now contain **72** verified completed fixture results within the 533-row spine. The remaining cohort rows are not admitted as actuals. The lock test now enumerates the exact 72 IDs and asserts the single same-date delayed kickoff is explicitly classified. Added negative tests prove:
- a provider kickoff on another UTC date is rejected;
- a result retrieved after the scheduled time but before the delayed actual kickoff is rejected;
- the same-day delayed kickoff case is admitted only after actual kickoff.

This resolves the prior test failure `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008` without relaxing fixture identity or result chronology. Re-run the full suite; any remaining failure must be diagnosed separately.


### Latest green validation and overnight schedule — 5 December 2026

- Draft PR #81: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81
- Latest PR head: `fb6f0220576668597aaeea0b9f9023f855d345da`; all three required PR checks are SUCCESS:
  - Historical Goal Consensus tests [47563403091](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563403091)
  - Snapshot Alignment tests [47563403007](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563403007)
  - Exact-ID tests [47563403016](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563403016)
- Dedicated workflow executed: 5 historical-goal consensus tests; 11 actuals identity/delayed-kickoff tests; 22 mapping tests; 6 goal-context tests; builder/mapper/data-currency Python compile and integration assertions — all passed.
- Snapshot alignment and exact-ID suites passed in full; workbook-dependent tests are skipped only when a generated workbook is not present in the source checkout.
- The prior actuals blocker is resolved correctly: provider actual kickoff for Fixture 8558008 was 16:35 UTC, 95 minutes after scheduled 15:00 UTC. Exact fixture/team/league/UTC-date identity and `MATCH_DATE_CONFIRMED` provenance pass; result retrieval is after the actual kickoff. Sky Sports / The Independent independently corroborate the delay. Cross-UTC-date actual kickoff mismatch remains blocked.
- Current actuals source cohort: 72 verified actual results, all admitted on exact IDs/date/team/league and post-actual-kickoff retrieval. One same-date delayed kickoff is labelled `SAME_UTC_DATE_DELAYED_KICKOFF_CONFIRMED`; 71 match scheduled kickoff exactly. The workbook builder creates `Actuals Kickoff Reconciliation QA` to preserve scheduled vs actual kickoff, offset and result retrieval.
- Historical-goal source coverage remains 2Y 533/533, latest-season 533/533, prior-year same-month 514/533 (514 fixtures with 3/3 baseline types, 19 with 2/3). xG-for and xG-against home/away remain 533/533 each, with HA/HB team-season xG-for only; HC:HF fixture xG unavailable.
- No provider/API calls or credits spent. Canonical A:ET and Oracle V1.6 remain unchanged. No production/betting promotion.
- Three existing scheduled lanes are all enabled hourly in Africa/Johannesburg:
  - Oracle OMI Build & Forecast V3 (single writer) at :00; next 23:00 SAST after the prior scheduled attempt was recorded failed and paused, then re-enabled.
  - Oracle Signal & Forecast Validation V3 (read-only) at :20.
  - OMI 274-Column QA & Calibration V3 (read-only) at :40.
  Each prompt now includes PR #81 and the same-date delayed-kickoff rule.
- PR #81 remains draft/unmerged. The new XLSX has not been exported or inspected from this branch. Green CI is necessary but not sufficient; still require controlled export, exact 533 fixture ID parity, 274 CURRENT columns, OMI REBUILD/QA and Data Currency checks, and direct canonical A:ET comparison before release.


### Latest PR-head rerun — 5 December 2026 20:10 UTC

The latest PR head at the time of verification was `066599a34b973261072e2b87a230a86c447ece43`. All three required checks passed again:
- Historical Goal Consensus [47563805060](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563805060): 5 consensus, 11 actuals kickoff, 22 mapping and 6 goal-context tests; compile and integration PASS.
- Snapshot Alignment [47563805001](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563805001): all steps passed (workbook-dependent source-checkout tests skipped only because no generated workbook is in the checkout).
- Exact-ID Joins [47563804984](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563804984): 316 tests passed, one workbook-dependent skip.
PR #81 remains draft/unmerged. This is code/CI validation, not current workbook export QA.

Schedules were re-peeked at this checkpoint and all are enabled in `Africa/Johannesburg`:
- Build V3 single writer: hourly :00, next 23:00 SAST.
- Signal Validation V3 read-only: hourly :20.
- 274-Column QA V3 read-only: hourly :40.
Build V3's 22:00 run had been auto-paused after its prior failed run; the automation was re-enabled with same cadence and the updated PR #81/actuals same-date-delay rule.
No new workbook export has been performed; direct A:ET comparison and artifact inspection remain mandatory.


### Latest PR-head verification — 5 December 2026 20:11 UTC

Current PR #81 head: `e14f7924b89f347ffa2cf017da92ea97684be7aa`. All three required GitHub Actions checks passed again on this head:
- Historical Goal Consensus [47563954728](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563954728): 5 consensus, 11 actuals kickoff, 22 field mapping and 6 goal-context tests, compilation and integration PASS.
- Snapshot Alignment [47563954689](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563954689): PASS.
- Exact-ID Joins [47563954733](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47563954733): PASS.
All three automations rechecked enabled with hourly cadence in Africa/Johannesburg: Build :00 next 23:00 SAST (single writer), Signal Validation :20 (read-only), 274-column QA :40 (read-only). The 22:00 Build execution remains recorded as failed/paused; schedule has been re-enabled for the 23:00 slot. PR remains draft/unmerged and there is still no XLSX export/inspection from this branch.


## 6 December 2026 — Locked export retry: mutable post-match actuals SHA defect

**Failed operator export:** [Run 47616318739](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47616318739), branch `research/omi-screenshot-field-remediation-20261205`, head `5a744db03a46e53c236985e4f378e4860c1f4ab0`.

### Root cause

`scripts/validate_master_omi_locked_snapshot.py` included `recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv` in `PINNED_GIT_BLOBS` with expected Git blob SHA `9862b88fd43678ecd2ba1e1b33d0220955d9dff7`. That file is a **mutable post-match actuals audit**, not a pre-match feature snapshot. It is legitimately updated as completed fixtures accrue and provider retrieval timestamps refresh.

At the failed workflow checkout, that same PR-branch actuals file had Git blob SHA `875fb59da0ca7cfc6a7abc6682b9afa56270ad8f`. The source still had 565 unique fixture rows, all 533 locked-cohort Fixture IDs exactly once, no duplicates; 72 current-cohort actuals passed the strict result gate. Main's later actuals audit had 109 verified current-cohort results and 424 not-completed rows. The mismatch was a legitimate mutable post-match evolution, not a change to the pre-match snapshot.

The failed step was:
`LOCKED_SNAPSHOT_BLOCKED_SOURCE_BLOB_CHANGED:recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv`.

### Permanent correction

- Removed the actuals CSV from the immutable pre-match `PINNED_GIT_BLOBS` allow-list. The pin still covers the locked reporting period, 533-row/50-league fixture spine, exact Team State, FootyStats pre-match intelligence, and four-field match-potential cache.
- Added `validate_post_match_actuals()` to the snapshot validator. This now separately requires exactly one actuals-integrity row for each of the 533 locked Fixture IDs, with no missing or duplicate cohort IDs; checks production and A:ET mutation flags remain FALSE; admits only the governed actuals lifecycle statuses; and reuses `verified_actuals_by_fixture()` to enforce exact fixture/team/league/date identity, provider-complete + verified result, confirmed same-UTC-date kickoff, valid score/total/BTTS arithmetic and retrieval strictly after the provider's actual kickoff.
- The validator reports verified and not-completed counts separately. New post-match rows may be added only if they pass that existing strict admission gate. Actual results remain downstream-only; they never change pre-match PPG/features or Oracle V1.6.
- Added regression tests showing the actuals source may receive a later retrieval timestamp without invalidating the immutable pre-match snapshot; duplicate/missing current-cohort IDs still fail closed; the original 72 verified actuals remain a minimum baseline while later valid exact-ID results may be added.
- Added a full `validate_locked_snapshot()` invocation to the Oracle Locked Snapshot Alignment CI workflow so PR validation executes the same whole-snapshot requalification path as the Excel export.

### CI result on latest test-only head

Head `6f17ff5e97fd65a1355670e9612c1e24e769ee19`:
- Snapshot alignment run `47616630804`: SUCCESS.
- H2H exact-ID run `47616630810`: SUCCESS (319 tests).
- Historical-goal consensus run `47616630814`: SUCCESS.

Head `1c69f182c5584144990f1ea6e3af83e87fdc1893` adds the full live snapshot-requalification command to CI; its three runs are queued/running as of this note and must be checked before declaring the full validator verified.

### Release status and operator action

The failed export did not produce a workbook artifact. Do not rerun old run `47616318739` because it checks out the old commit `5a744db...`. Once the current three CI runs on head `1c69f182...` pass, rerun the workflow manually from the latest PR branch with `reuse_locked_snapshot=true` and no provider refresh. Verify the final artifact, all 533 Fixture IDs, 274 CURRENT columns, OMI REBUILD/QA and protected A:ET. Keep PR #81 draft/unmerged until the export artifact is inspected. No FootyStats API calls or credits were used.


## 6 December 2026 — Numeric type and configuration hardening continuation

Resume from `docs/master_omi/checkpoints/2026-12-06-numeric-type-and-config-hardening.md`.

- Direct N1 XLSX inspection confirmed 533 `H2H N` sample-count values stored as text. The four fixture/provider/team ID keys must remain text; do not coerce identifiers.
- New `MASTER_OMI_NUMERIC_TYPE_CONTRACT_V1.json` governs 180 numeric headings, 32 integer headings and four text identifier headings.
- Builder now reads that contract, writes native numeric cells, preserves status classifications and IDs, rejects unexplained text and fractional count values, and avoids the Text number format for numeric cells.
- Independent validator: `scripts/validate_master_omi_numeric_types.py`. Unit tests: `tests/test_master_omi_numeric_types.py`. Export workflow runs numeric QA after build; PR CI runs the unit tests.
- Builder regenerates `Report Configuration` from the locked reporting-period manifest, schema, extension and current-generation file hashes; the old inherited Selected-50 workflow/column-boundary values must not reappear.
- PR #81 remains draft/unmerged. No workbook from the new code has been exported or certified yet.
- Preserve the canonical `Market Intelligence` sheet/A:ET exactly, keep JE:JN append-only, do not change Oracle V1.6 or production/betting logic, and do not call provider APIs for this remediation.
- The 4–16 Dec 2026 snapshot is a pinned source generation, not live-fresh as at 6 Dec; freshness remains a separately enforced release gate.


### 6 December 2026 — Interim N1 numeric-corrected review copy

- Local review artifact: `OMI_Master_Report_06Dec2026_REVIEW_COPY_NUMERIC_TYPES_FIXED.xlsx`.
- SHA-256: `5063e4d495f1511b77ff798b27a287436e4334cee81b27ab4917c4b522602e92`.
- Derived from existing N1 export run 47617088257 (source commit 0216be7d183aabdc676eefaeef5d1257b618108a), not from latest PR exporter code.
- Native numeric type QA: 180 numeric headings / 32 integer headings; 63,759 native numeric cells and 32,714 accepted status cells; zero remaining numeric/identifier type issues.
- Four fixture/provider/team identifier fields remain text, all 533 rows.
- All 146,042 formula expressions preserved; formula calculation is not independently recalculated, but full recalculation on Excel open is enabled.
- Protected canonical `Market Intelligence` worksheet XML (including A:ET) is byte-identical to source N1.
- Report Configuration regenerated for this review copy with correct lineage and explicit stale-source/review-only status.
- Source snapshot generated 2026-12-04 22:31:22 UTC is stale against the 60-minute live-report gate; no provider refresh/API calls were made.
- This is an interim review copy only, not a fresh controlled export or production/betting-certified report. Next release still requires latest-PR exporter dispatch, artifact inspection, formula calculation QA, source freshness/lifecycle reconciliation and all governed release gates.


## 6 December 2026 — CURRENT tab unavailable root-cause remediation

Read first:
- `docs/master_omi/checkpoints/2026-12-06-current-tab-unavailable-root-cause-remediation.md`
- `docs/master_omi/checkpoints/2026-12-06-numeric-type-and-config-hardening.md`
- Draft PR #81: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81

Nolan uploaded `OMI_Master_Report_06Dec2026_REVIEW_COPY_NUMERIC_TYPES_FIXED(1).xlsx`, an interim copy from the older N1 export. Direct read-only OOXML audit of its `Market Intelligence CURRENT` sheet: 533 fixture rows, 274 columns. Main systemic issue: CP:CQ / CR:CU and FW:FX all 533 unavailable because the governed producer had not persisted complete point-in-time roster, current-season match, provider-season crosswalk and two-year exact Team-ID scoreline input files. Builder silently treated those seven files as optional empty lists. This is now corrected upstream in PR #81.

Permanent PR changes:
- New `scripts/master_omi_derivation_source_builder.py` plus stable seven CSV source schemas.
- Producer workflow now captures exact provider league IDs from catalogue, paginates `league-teams`, selects historical seasons by exact provider league ID, validates complete exact Match-ID history and persists 7 fixture/source-hash/provenance artefacts from the already retrieved provider responses.
- Producer charges all API pagination through the existing explicit request ceiling and persists all seven files with the locked current cohort; no provider call/credit used during this remediation.
- Builder no longer accepts missing required derivation files as optional; exact one-per-Fixture-ID manifest parity, full season crosswalk, pre-kickoff provenance and nonzero verified source coverage required before export.
- League Form calculation supports fixture-keyed roster manifests for multiple dates within a season while retaining legacy season-keyed compatibility.
- Team O1.5 accepts a complete paginated two-year source snapshot captured earlier than kickoff-minus-one-second; individual matches remain limited to the exact rolling two-year window strictly before kickoff.
- TFSI Research method note corrected to BACKTESTED RESEARCH ONLY; legacy LTSS remains separate/unavailable.

PR latest checked head `dc579a62c5547e02cc33e592e485cb3922917065`; PR #81 remains draft/unmerged. Latest checks all pass:
- Snapshot Alignment 47632119646
- Historical Goal Consensus 47632119824
- H2H Exact-ID 47632119616 (336 tests)
- Upcoming Spine Cutoff 47632119657
- FootyStats Request Budget 47632119655
Dedicated suite reports 9 numeric type, 6 derivation source, 9 league ranking, 7 Team O1.5, and 9 market-potential/TFSI tests passing; mapping, goal context and actuals chronology tests pass.

Other uploaded-tab unavailable groups are classified in the checkpoint. Do not invent values: V1.6 outputs need certified exact-generation predictions; JI:JN / BN:CB / DA:DH need trusted same-generation joint scoreline sidecar; provider GV:GX fixture win probabilities and GY:GZ provider risk semantics are not verified; HC:HF fixture xG is not supplied; H2H 116 rows have no same-league meetings; 22 league positions have invalid/missing provider values; 18 CZ quartiles lack 10 eligible distinct references; 19 prior-year same-month rows have no source matches; IR:JD LTSS V1.1 source/method not recovered; 46 JE:JH match-potential values remain blocked by request failures or identity mismatch. These are not the CP:CQ/FW:FX source-persistence defect.

Release status remains NOT CERTIFIED:
- User's upload is not a fresh controlled export.
- Current locked 4–16 Dec source generation is stale and its 500-request budget is exhausted; do not refresh or call providers without separate explicit approval.
- No workbook from the corrected branch has been exported or inspected yet.
- PR remains draft; do not merge until authorised current-source generation, controlled export, exact 533/50/274 workbook QA, formulas, OMI REBUILD/QA and protected A:ET comparison pass.
- If GitHub integration still has no workflow-dispatch action, operator must manually dispatch the governed source and export workflows when a fresh budget-authorised generation is available.

Continue permanent root-cause rule: trace source→pagination→exact IDs→mapper→builder→workbook→independent QA→schedule; add regression and builder integration assertion; update checkpoint/memory/start-here. Never patch only an XLSX or substitute another metric.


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


## Authoritative update — 6 December 2026, live build continuation

Read `docs/master_omi/checkpoints/2026-12-06-live-build-continuation.md` before the next run. This update supersedes older statements that all provider access is categorically prohibited, but does not authorise calls without verifying current account quota and a shared rolling-hour ledger.

- User authorises FootyStats API use up to 1,500 HTTP attempts in any rolling 60-minute window, with a 10% safety reserve (operating target <=1,350/rolling hour). Count pagination and retries individually. Respect any lower provider/account limit; no extra cost, plan upgrade or spending-limit increase.
- The locked 533-fixture manifest is dated 2026-12-04T22:31:22.951470Z and shows 317/500 attempts for that historic run only. It is not current rolling-hour usage or account quota evidence.
- The source workflow enforces a per-run request ceiling but does not currently enforce a shared rolling 60-minute quota across repeated runs. The one-click coordinator still sets a 500-attempt per-run ceiling. Do not interpret either control as a rolling-hour guarantee.
- Do not call FootyStats until account quota/remaining allowance and shared rolling-hour accounting are verified. Prefer existing cached responses and stop before any unverified quota or spend.
- Current PR #81 code head `c2231df234833075f1a6011057ef4cd7f10d3d97` passed all five latest PR workflows: 47641542962, 47641543000, 47641542909, 47641542919, 47641542905. PR remains open/draft/unmerged. These are code tests, not XLSX certification.
- Last inspected export remains the older N1 review artifact (run 47617088257 / artifact 15974150965; SHA-256 a89c4af04c276a19f55813dbcf5bada62a8756e229c538ad44e8c394808bdc3b). It does not include the corrected source-persistence results. No corrected-branch XLSX has yet been inspected.
- Three V3 tasks remain enabled: Build at :00 (single-writer), Signal Validation at :20 (read-only), 274-Column QA at :40 (read-only), Africa/Johannesburg.
- The GitHub tool integration in this session lacks workflow_dispatch. Do not simulate it. Manual Actions workflow selection is required; ensure the selected ref is the corrected PR branch, not main, when exporting from PR #81.
- Preserve the 50-league / exact 533-fixture / 274-column report contract, protected Market Intelligence A:ET and Oracle V1.6. Keep JI:JN, BN:CB and DA:DH unavailable until same-generation trusted scoreline evidence is admitted; HC:HF, GV:GX and GY:GZ remain blocked under their current source/semantics rules.

 
### Additional FootyStats request-budget audit — 6 Dec 2026

A follow-on source scan identified two additional direct provider callers not covered by the source producer's per-run counter:
- `.github/workflows/oracle-public-fixture-reconciliation.yml` calls FootyStats `todays-matches`, `league-list` and paginated `league-matches` with retries but no explicit max request count or rolling-hour ledger.
- `.github/workflows/oracle-public-current-footystats-fixture-intelligence.yml` invokes `scripts/footystats_match_potential_enrichment.py`, which calls FootyStats Match Details and retries up to four attempts per fixture without a visible explicit max request count/rolling-hour ledger.

They share the producer's workflow concurrency group, but serialization is not a shared rolling-hour quota. The coordinator's 500 per-run cap applies only to the first producer stage. Do not dispatch any provider-calling stage or full pipeline until all callers are governed by one shared rolling-60-minute budget (target <=1,350 including retries/pagination) and live provider/account quota is verified. This finding supplements and narrows the 6 Dec authorization: permission exists, but the execution path is not yet safe to guarantee the ceiling.


## 6 December 2026 — Export Run #11 / Mutable Actuals Requalification

Latest checkpoint: `docs/master_omi/checkpoints/2026-12-06-export-run-11-and-actuals-ledger-requalification.md`.

One-Click Public Pipeline #11 failed at the pinned snapshot source-integrity gate, downstream export run `47668559002`. The validator expected Git blob `9862b88fd43678ecd2ba1e1b33d0220955d9dff7` for `fixture_actuals_integrity.csv`, but main contained `6a304a0d4d4517191c0260a835b53383d91a5bc7`. Root cause: a mutable post-match actuals ledger was included in immutable pre-match blob pins. Existing PR #81 removes it from the immutable pin list and independently validates the mutable ledger by exact cohort Fixture IDs, result identity, actual kickoff date and post-kickoff retrieval. Do not create a duplicate fix or merely replace the pinned hash.

PR #81 branch actuals ledger has been refreshed from the latest already-persisted audit and filtered to the exact 533-fixture cohort (no API calls): 533/533 IDs; 117 verified actual results; 416 not completed; zero actuals missing; 532 kickoff dates confirmed and one not-completed row retained for date review. All 117 verified rows passed exact identity, provider source, actual-kickoff chronology, post-kickoff retrieval, score arithmetic and BTTS checks. The 72 prior baseline verified IDs remain present. Same-day delayed fixture 8558008 (95 minutes) is admitted only under the PR's exact same-UTC-date rule. Ledger commits: `76e9d895cd56b8eb9bcd5fea82df4222976571ea` and `322d8d76c0ee3c60574ed9b755e23c87a3e926bf`.

Seven required League Form / Team O1.5 source artefacts remain absent from the PR branch (current roster + manifest, per-fixture match history + manifest, season→league map, two-year scorelines + manifest). The builder correctly fails closed until these are produced. The successful 4-Dec artifact did not contain them; failed producer retry 47538947681 exhausted 183/183 attempts before persistence/upload, with no response archive to reconstruct offline. Do not run the workbook export yet or fabricate those fields.

Nolan's 1,500-request/rolling-hour permission remains subject to 10% reserve (max operating target 1,350), provider/account plan and aggregate workflow usage. The repo still lacks a proven shared rolling-hour ledger across all FootyStats callers; the producer's per-run counter alone is not sufficient. No provider calls, export, merge or Oracle V1.6/A:ET changes were made in this continuation. Continue from the checkpoint above.


## 7 December 2026 — Latest persisted actuals refresh (no provider calls)

The main-branch actuals audit advanced to generated UTC `2026-12-07T00:38:27.025309+00:00`. Its 565-row source ledger was filtered to the exact locked 533-fixture spine on the PR branch. New PR branch commits:
- CSV: `2aac6fd404daee05aeeea255fae8e26f1ae381d1`
- Summary: `05c301ce700c81e21d28dc8a9e54cbc4d17b4698`

Current exact-cohort counts: 533/533 unique IDs; 205 `VERIFIED_ACTUALS`; 328 `NOT_COMPLETED`; zero `ACTUALS_MISSING`. Chronology: 532 `MATCH_DATE_CONFIRMED`; one `DATE_DIFFERENCE_REQUIRES_REVIEW` (not completed, therefore not admitted as an actual result). All 205 verified actuals passed exact fixture/team/league/date identity, approved provider source, provider complete status, provider actual kickoff UTC date, post-kickoff retrieval, total-goals arithmetic and BTTS consistency. Latest row retrieval timestamp: `2026-12-07T00:38:27.020365+00:00`. No API calls were made; the update reused already persisted main-branch data.

This actuals update does not resolve the seven missing League Form / Team O1.5 derivation artefacts. Those seven files remain absent; workbook export remains blocked until they are produced under safe aggregate provider budget controls. PR #81 remains draft/unmerged. Recheck live PR head and CI after these data-only commits; prior PR CI results do not certify these newer commits or an XLSX.


## 7 December 2026 — 06:23 SAST live status

### Latest actuals ledger
The persisted main audit is generated at `2026-12-07T00:38:27.025309Z`. PR branch exact 533-ID ledger has been refreshed from that already persisted data (no provider calls): commits `2aac6fd404daee05aeeea255fae8e26f1ae381d1` and `05c301ce700c81e21d28dc8a9e54cbc4d17b4698`. It now has 205 verified actuals, 328 not completed, zero missing; 532 match-date-confirmed and one date-review row (not completed). All 205 verified actuals passed exact identity and result chronology/arithmetic preflight. Latest retrieval: `2026-12-07T00:38:27.020365Z`.

### Latest scheduled workflow failure
Main commit `b2843a4d03bc772efa08eb47279a771157565d4f` ran scheduled workflow `Oracle Public Provider Duplicate Reconciliation` (run `47742262461`) and it failed at `Classify provider duplicate excess from persisted evidence` with `BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH`. This is a correct fail-closed stop: persisted reconciliation CSV/summary and provider-intelligence summary still describe the legacy 565-fixture generation from source generated `2026-12-03T15:59:44.722528Z`, while the canonical locked spine and manifest describe 533 fixtures generated `2026-12-04T22:31:22.951470Z`. Do not filter/rename this legacy evidence and pretend it is current. A new exact-generation reconciliation source is required, subject to provider budget controls.

The same scheduled cycle's `Oracle Public V1.6 Integration Readiness` workflow run `47742088188` succeeded. This is readiness evidence only, not workbook certification.

### Current release blockers
- PR #81 remains open, draft and unmerged; latest branch head after the 7-Dec actuals and checkpoint updates: `9b7c83e23d689c82d56e9f3a18779a852fdec909`. No PR CI runs/statuses are recorded for this latest data/checkpoint head; earlier CI results must not be applied to it.
- The seven League Form / Team O1.5 source artefacts remain absent from PR branch; do not export until present and validated.
- The 565-row persisted reconciliation / provider MI artefacts are stale-generation evidence and cannot be silently requalified against the 533 locked spine.
- Provider refresh remains blocked until all direct FootyStats callers have a shared rolling-hour budget and live account quota is verified; user cap 1,500/hour, operational ceiling 1,350/hour, lower plan quota takes precedence.
- No new workbook has been exported. No changes to A:ET or Oracle V1.6.

### Automation status correction
At 06:23 SAST, the three intended tasks were checked. Build & Forecast V3 and Artifact QA V3 were found paused despite the prior status message; both were resumed successfully. Signal & Forecast Validation V3 was already active. All three now report active, spaced hourly at :00 / :20 / :40 Africa/Johannesburg. The Build task's recorded last run remains 3-Dec and QA's 16-Nov; activation does not mean either has already executed a fresh run. Next scheduled times observed: QA 06:40, Build 07:00, Validation 07:20 SAST.


## 7 December 2026 — Library and live-source recovery audit

Detailed checkpoint: `docs/master_omi/checkpoints/2026-12-07-library-and-live-source-recovery-audit.md`.

Key verified outcomes:
- Public main current fixture spine and FootyStats MI each contain 533 unique records and exact 533/533 Fixture-ID parity for OMI-2026-12-04_2026-12-16. Their source generation is 2026-12-04T22:31:22.951470Z and is stale against the 60-minute export freshness gate.
- The 565-row reconciliation / MI artefacts are a separate legacy generation and must not be reconciled into the locked 533 cohort.
- Library asset OMI_Market_Intelligence_2026-12-04_to_2026-12-16_Run100.csv is a separate 561-row, 834-column data snapshot. It offers verified Last-3/Last-5 form, overall PPG, GF/M, GA/M and team-season xG for its own rows, but must not be merged into the 533 cohort without exact Fixture-ID, ordered team IDs, season and kickoff parity.
- Run100's exact team O1.5 provider fields are PROVIDER_FIELD_MISSING on all 561 rows. Its separate seasonOver15Percentage_overall field is a full-match Over 1.5 indicator and is not a valid substitute for Team O1.5.
- PR #81 still lacks all seven required League Form / Team O1.5 source artifacts. The roster-name mapping workbook does not provide verified exact Team-ID or provider League-ID crosswalks.
- Locked 533-fixture actuals ledger: 205 verified, 328 not completed, zero missing; 532 dates confirmed and one review row not admitted.
- Independent Signal Validation identified V0.4 challenger identity defects: no canonical Provider Fixture ID merge key, no explicit cross-variant source-hash equality test, and no provider Fixture-ID provenance in its output. Keep V0.4 experimental and block JI:JN admission.
- No current controlled XLSX artifact exists for independent artifact certification. V1.6 readiness success is not workbook release.
- The 1,500-request rolling-hour user ceiling remains, with a 1,350/hour operating maximum. A shared guard across all direct FootyStats callers and live account allowance are not yet verified. The available GitHub integration has no workflow-dispatch action. No provider requests or credits were used during this audit.
- Current automation observations: Build V3 enabled at :00 SAST; Signal Validation V3 enabled at :20; Artifact QA V3 disabled at :40 after a read-only no-artifact check. Do not mark a build or QA lane complete without a new controlled XLSX.

Continue from the linked checkpoint. Preserve the 50-league universe, exact 533 fixture cohort, PR #81 draft/unmerged state, canonical workbook, protected A:ET, Oracle V1.6, and fail-closed rules.
