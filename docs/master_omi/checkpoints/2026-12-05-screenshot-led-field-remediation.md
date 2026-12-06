# Master OMI Screenshot-Led Field Remediation — 5 December 2026

**Current cohort:** `OMI-2026-12-04_2026-12-16`  
**Fixture spine:** 533 exact IDs across the 50-governed-league universe  
**Repository boundary:** `dtnzv5by8c-ship-it/oracle-validation-learning` only  
**Implementation status:** Research branch / draft PR; not merged and not yet present in a rebuilt workbook  
**Provider usage:** No API requests; no new FootyStats credits/spend

## 1. User review scope

The latest screenshots highlight these current-sheet groups:
- `JI:JN` — six research scoreline fields
- `HU:IE` — historical goal consensus, spread, strength, potential range, evidence quality, goal/signal labels and source status
- `CZ:DH` — league goal environment and goal-research rates/lambdas/signal
- `BN:CB` — goal model/source/block reason, research rates/lambdas, historical accuracy, setup and evidence gate
- `GV:HI` — provider 1X2/risk, xG-for values, combined/fixture xG audits, temporal provenance, use and betting status

The headings were checked against `docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json`; the screenshot crops alone were not used as the source of column semantics.

## 2. Implemented source-backed historical-goal calculation

Root cause: `current_summary_fields()` already called `footystats_goal_context_fields()`, but the end of that mapper function reset the newly mapped consensus/spread/range/evidence fields to generic unavailable values. The fix removes those contradictory overrides while retaining explicit unavailable statuses for unapproved strength/signal scales. The builder now creates a separate fixture-keyed `Historical Goal Consensus QA` tab from the same exact source rows.

### Approved formula

For each fixture, admit each of the following baseline types independently:
1. Rolling two-year same-league average total goals per match.
2. Latest-season same-league average total goals per match.
3. Prior-year same-calendar-month same-league average total goals per match.

An input is admitted only when its numeric value is finite/non-negative, sample N is a positive integer, the exact match-ID list contains exactly N unique IDs, the source is the governed FootyStats league-matches source, the target fixture/team/season identity is validated by the builder, the history window is valid and not beyond kickoff, the provider max-time is strictly before kickoff, and actual retrieval is strictly before kickoff.

Outputs:
- Historical Goal Consensus = median of the admitted baseline-type averages. For two types, median is the arithmetic midpoint.
- Historical Consensus Spread = maximum admitted baseline minus minimum admitted baseline; requires at least two baseline types.
- Potential Total Goals Research Range = descriptive minimum-to-maximum baseline envelope; requires at least two baseline types. It is not a forecast interval or a prediction.
- Historical Goal Evidence Quality = text audit of admitted baseline count, each sample N, exact source-ID/PIT pass and observed ID overlap between baseline definitions. It is not a probability, numeric confidence or statistical confidence.
- Historical Consensus Strength remains `UNAVAILABLE: CONSENSUS_STRENGTH_SCALE_NOT_APPROVED`.
- Goal Signal remains unavailable pending an approved threshold; Signal Quality remains unavailable pending an approved scoring rule.

Distinct baseline definitions are not necessarily statistically independent. Their match-ID overlap is explicitly measured and disclosed in the evidence-quality label.

### Exact 533-row source audit (offline, no provider calls)

Source file: `oracle_upcoming_50/footystats_market_intelligence.csv`, blob SHA `8aef620b1a6b1f236d45c49eef11b7f4ffabcd95`.

| Baseline | Exact source-backed coverage | Sample N range | Median sample N |
|---|---:|---:|---:|
| Two-year league baseline | 533/533 | 322–1,117 | 606 |
| Latest-season league baseline | 533/533 | 30–531 | 129 |
| Prior-year same-month baseline | 514/533 | 1–72 | 27 |

Resulting cohort coverage: 514 fixtures with 3/3 baseline types; 19 fixtures with 2/3; no fixture had fewer than two valid baseline types. The 19 missing same-month observations remain unavailable and are not zero-filled or replaced with another month.

### Workbook implementation

`current_summary_fields()` already calls `footystats_goal_context_fields()`; the fix removes its contradictory final unavailable overrides and preserves the approved outputs. The builder generates a separate `Historical Goal Consensus QA` worksheet. That sheet records, per exact Fixture ID, all three baseline averages, sample Ns, source Fixture ID lists, admitted baseline types/count, consensus, spread, descriptive range, quality label, window start/end, provider max-time and actual retrieval. The sheet is classified as CURRENT RESEARCH QA in Data Currency & Coverage. The build status manifest also receives per-cohort coverage counts.

Regression tests: `tests/test_footystats_goal_consensus.py` covers full 3/3 coverage, partial 2/3 coverage, exact source-ID cardinality, duplicate/invalid source IDs, post-kickoff retrieval rejection and retention of provenance. No V1.6 or canonical A:ET write.

## 3. Other circled ranges — field policy and current action

| Range / headings | Action | Reason / gate |
|---|---|---|
| `JI:JN` | Remain explicit unavailable | Current exact-generation approved scoreline sidecar and independent result-source trust gate are absent. All six must derive from one normalized joint scoreline matrix; no values may be guessed or borrowed from old runs. |
| `HU/HV/HX/HY` | Source-backed values now implemented | Median, max-minus-min spread, descriptive baseline envelope and provenance/coverage label as specified in Section 2. |
| `HW` | Remain unavailable | No approved strength scale or thresholds; do not invent a score. |
| `HZ/IA` | Remain unavailable | Goal Signal threshold and Signal Quality rule are not approved. |
| `IB:IE` | Keep explicit source/provenance labels | Must describe exact FootyStats history identity, cutoff, join and data quality; no unsupported generic status or fabricated metrics. |
| `CZ` | Existing point-in-time quartile method remains | Current audit found 515/533 fixtures pass the minimum of 10 distinct eligible league-season baselines; 18 early-kickoff fixtures correctly remain unavailable because the eligible reference population is below 10. No artificial backfill. |
| `DA:DH` | Remain unavailable with a clear scoreline-model blocker | These research rates/lambdas/signal cannot be populated from empirical league percentages and mislabeled as forecast output. No admitted joint scoreline sidecar. |
| `BN` / `BX` / `BY` | Model ID/source remain unavailable; block reason is now explicit | No approved current-cohort scoreline model/sidecar. BY now propagates the concrete JI:JN admission reason instead of the old generic “no locked reason”. |
| `BO:BW` | Remain unavailable | Forecast probabilities, lambdas and research sample references need the same coherent, admitted current-cohort model output. |
| `BZ` / `CA` / `CB` | Remain not graded / blocked | No certified exact-cohort V1.6 prediction ledger and settlement validation. Research data does not establish historical accuracy or A+ eligibility. |
| `GV:GX` | Remain unavailable under provider Win/Draw/Away labels | Team-season W/D/L rates are not fixture probabilities. Eligible odds are handled separately on the Market-Implied 1X2 worksheet; never copy those values into provider probability labels. |
| `GY:GZ` | Remain unavailable | Provider prediction-risk field units, direction and meaning are not independently verified. Never substitute AG:AH evidence-risk values. |
| `HA:HB` | Map direct provider team-season xG-for averages | Exact `xg_for_avg_overall` source key, home/away provider Team ID, metric status, non-negative value and strict pre-kickoff timestamps are enforced. The mapper also validates xG-against direct fields as a provenance quality check. |
| `HC:HF` | Remain unavailable | No verified fixture-level combined xG source. Team-season xG-for/against is not match-level xG. No fixture lambda or combined xG may be manufactured from averages. |
| `HG` / `HH` / `HI` | Preserve provenance / restricted-use statuses | Team-season xG may be temporally verified while remaining research-only and betting-ineligible. |

### xG source audit

The same 533-row source blob has 533/533 direct numeric values on each of:
- Home xG For AVG
- Away xG For AVG
- Home xG Against AVG
- Away xG Against AVG

All four fields have `DIRECT_PROVIDER` status, exact matching provider Team ID, expected key (`xg_for_avg_overall` or `xg_against_avg_overall`), non-negative numeric value, cutoff before kickoff and actual retrieval before kickoff. The builder now calls the provider xG mapper and the mapper enforces the exact source keys. Only HA/HB populate from xG-for; HC:HF remain explicitly quarantined as not fixture-level xG.

## 4. Upstream / downstream controls

- Existing CURRENT schema/column positions remain unchanged; no insert/delete/rename/reorder.
- Protected canonical `Market Intelligence` worksheet A:ET remains byte/surface guarded by existing workflow.
- Current report cohort remains exact 533 IDs / 50 governed leagues.
- OMI REBUILD / QA and Data Currency & Coverage remain part of export.
- No new API requests, paid calls, provider refresh or request-budget reset.
- Oracle V1.6 code, probabilities, thresholds, certification and betting eligibility unchanged.
- Historical empirical goal context is not an outcome probability, bet selection, or V1.6 prediction.

## 5. Validation / release status

The work is on branch `research/omi-screenshot-field-remediation-20261205` from main `20b45024532a165217b8747d06befb84f11f43dc`. Draft PR #81 is open (https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81); it remains unmerged pending controlled workbook export and direct artifact QA. The isolated workflow `.github/workflows/master-omi-historical-goal-consensus-tests.yml` compiles the mapper/builder/data-currency modules and runs the new consensus tests plus existing field-mapping and goal-context regressions.

Do not merge or claim the screenshot fixes are in the report artifact until:
1. the isolated tests pass;
2. the existing broad regression state is recorded (the known unrelated actuals mismatch is `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008`; do not weaken actuals controls to silence it);
3. a controlled exact-cohort export is run;
4. the exported XLSX is inspected directly for 533 rows, the new QA tab, HU/HV/HX/HY values, explicit remaining unavailable fields, xG HA/HB and HC:HF semantics, Data Currency, OMI REBUILD pull-through and direct A:ET comparison.

No workbook export has yet been generated from this branch.


## CI recheck — PR #81 head d36f3c1 — 5 December 2026, 19:54 UTC

PR #81 is open, draft, unmerged, and still targets `main`. Its latest observed head is `d36f3c145fbb69b07a8e4997f0cf7a561d90c34a`; the generated PR merge ref is `ec0d916fe3ea6caf6d65c4f1357b198beb345720`.

Observed workflow results for this PR head:
- **Master OMI Historical Goal Consensus Tests — SUCCESS** (run 47562213506). The isolated job compiled the mapper/builder/data-currency modules, passed the new consensus tests, existing mapping and goal-context regressions, and builder/sheet integration assertions.
- **H2H Exact-ID Join Tests — FAILURE** (run 47562213427). The 313-test suite's only reported error is `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008` in verified actuals admission.
- **Oracle Locked Snapshot Alignment Tests — FAILURE** (run 47562213424). The earlier exact-ID H2H, goal-context, Last-X chronology and locked-cohort/orchestration groups pass; the combined 70-test group fails on the same actuals kickoff mismatch for Fixture ID 8558008. Later stages are skipped as a consequence.

This reproduces the already-known blocker. Do **not** relax actuals identity/kickoff admission or change the source to make these suites green. Isolate and reconcile the conflicting provider kickoff evidence in the actuals source/test fixture, with provenance, before changing any admission rule. The isolated consensus workflow is green, but PR-wide release checks are not green.

No export workflow was run from this branch in this check, and no rebuilt XLSX was inspected. Therefore the fixes remain source-level only; the 533-row/274-column workbook, all required worksheet outputs, exact fixture parity, comments, zero unexplained blanks and direct A:ET comparison are not yet certified. Keep PR #81 draft and unmerged. No provider/API requests, credits, V1.6 changes, canonical workbook writes or CURRENT schema changes were made.


## Automation continuation — 5 December 2026, 19:59 UTC

Rechecked the approved decisions, field remediation register, research forecast contract, branch and PR #81. No provider/API requests, paid refresh, workbook export, merge or V1.6 change was made.

### Latest CI evidence on PR head d36f3c1

- Isolated **Master OMI Historical Goal Consensus Tests** run **47562213506**: SUCCESS. Compilation, five consensus tests, existing field mapping and goal-context regressions, and builder/sheet integration all passed.
- **H2H Exact-ID Join Tests** run **47562213427**: FAILED in the broad 313-test suite on the single known verified-actuals exception below.
- **Oracle Locked Snapshot Alignment Tests** run **47562213424**: earlier exact-ID H2H, goal-context, Last-X chronology and locked-cohort groups passed; the 70-test field/actuals group failed on the same exception. Later dependent stages were skipped.

### Exact blocker evidence

Fixture ID `8558008` is in the current spine as Manchester United v Coventry City, date 2026-12-05, kickoff `2026-12-05T15:00:00+00:00`, provider status `incomplete`. The separate verified-actuals integrity source marks the same ID complete/verified but reports provider kickoff Unix `1796488500`. The actuals admission code correctly rejects the conflict with `OMI_ACTUALS_BLOCKED_PROVIDER_KICKOFF_MISMATCH:8558008`.

This is a source/identity reconciliation conflict, not a consensus or screenshot-field regression. Do not change the admission tolerance, force either kickoff, or count the result as settled until the authoritative fixture kickoff is independently reconciled with provenance. The broad suite's expected-seven result set currently encounters this conflicting eighth row; repair the source/test fixture only after authoritative evidence is established, not by weakening the guard.

### Release position / next action

PR #81 remains draft and unmerged. The source-level historical-goal and xG changes remain unexported. The dedicated workflow is green, but the broad required regression checks are not green and no controlled workbook artifact has been generated or inspected from this branch. Therefore no screenshot repair is certified in the workbook.

Next safe action: reconcile fixture 8558008's authoritative kickoff/source lineage, update the corresponding source fixture and regression expectation with explicit evidence, then rerun the broad suites. After all blocking checks pass, run the controlled pinned-snapshot export only if its freshness/data gates permit, inspect the actual XLSX for exact 533-ID parity, expected 274-column CURRENT, QA tabs/coverage, HU/HV/HX/HY and HA/HB mapping, explicit unavailable fields, OMI REBUILD pull-through, and direct A:ET immutability. No paid provider refresh is authorised by this continuation.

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


## Latest validation — 5 December 2026 20:06 UTC

All required checks for PR #81 head `fb6f0220576668597aaeea0b9f9023f855d345da` passed:
- Dedicated historical-goal workflow: 5 consensus + 11 actuals kickoff + 22 field mapping + 6 goal-context tests; Python compilation and builder/data-currency integration gates passed.
- Snapshot alignment passed (workflow run 47563403007).
- Exact-ID joins passed (workflow run 47563403016).

The same-date kickoff reconciliation is now part of the code and its QA worksheet. Exact source snapshot contains 72 verified actual results within the 533 fixture spine. Only one actual kickoff differed from its scheduled kickoff: Fixture 8558008 by +95 minutes on the same UTC date, independently corroborated by Sky Sports and The Independent; result retrieval post-dated actual kickoff. New tests reject a cross-date kickoff and a result retrieved between scheduled and actual kickoff.

Three hourly schedules are active at :00 (single-writer build), :20 (read-only signal validation) and :40 (read-only QA), Africa/Johannesburg. Build V3's earlier run was recorded failed and auto-paused; it was re-enabled and its next run is 23:00 SAST.

**Still not a published report:** no current XLSX artifact has been generated from this PR branch. Require controlled export and direct workbook inspection for all circled headings, exact 533 fixture IDs, 274 CURRENT columns, OMI REBUILD/QA, Data Currency, A:ET immutability and formula preservation. PR #81 remains draft/unmerged.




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
