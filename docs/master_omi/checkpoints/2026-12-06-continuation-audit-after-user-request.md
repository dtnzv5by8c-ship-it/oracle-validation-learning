# Project Oracle — continuation audit after user request
Date: 6 December 2026
Repository: `dtnzv5by8c-ship-it/oracle-validation-learning` only
Reporting period: `OMI-2026-12-04_2026-12-16` (UTC inclusive)
Governed universe: 50 leagues
Locked current cohort: 533 unique Fixture IDs / 39 league-season IDs
PR: #81 — https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81
Branch: `research/omi-screenshot-field-remediation-20261205`
Verified PR HEAD: `091dc40b1a6b3e29cf6f18982ab7df3f64772bf5`
Verified main HEAD: `470e00a66434f5d2f4306c3691c431ffc2916023`

## Executive status

**NOT COMPLETE / NO CORRECTED EXPORT CERTIFIED.**

The latest source-code PR head has five successful CI checks, but the required generated data artefacts are absent. The latest available workbook artifact remains an older N1 review snapshot built from commit `0216be7d183aabdc676eefaeef5d1257b618108a`, not the current PR HEAD. No later controlled Excel export on the corrected HEAD was found in the inspected workflow run history.

## Verified PR checks

All five checks below completed successfully against PR HEAD `091dc40b1a6b3e29cf6f18982ab7df3f64772bf5`:
- Locked Snapshot Alignment: run 47643644480
- FootyStats Request Budget Contract: run 47643644491
- Historical Goal Consensus: run 47643644492
- Upcoming Spine Cutoff: run 47643644483
- H2H Exact-ID Joins: run 47643644484

PR #81 remains open, draft, unmerged and mergeable. Do not merge before the new export and workbook QA are complete.

## Required generated source artefacts — 0 of 7 present

A recursive Git tree audit of PR HEAD `091dc40b1a6b3e29cf6f18982ab7df3f64772bf5` confirmed all seven builder-required source artefacts are missing:
1. `data/league_form/current_roster.csv`
2. `data/league_form/current_roster_manifest.csv`
3. `data/league_form/current_fixture_match_history.csv`
4. `data/league_form/current_fixture_match_manifest.csv`
5. `data/team_o15/season_league_map.csv`
6. `data/team_o15/two_year_scorelines.csv`
7. `data/team_o15/two_year_history_manifest.csv`

The PR contains code to build/persist these files from provider responses and makes the downstream workbook builder fail closed when they are missing. The files themselves are not currently present in the branch. The old workbook and saved Library files do not provide an admissible substitute:
- N5 workbook `OMI_Report_05_Dec_2026_N5.xlsx` has 533 current fixtures, but its `League Form Cohort QA` rows show `PROVIDER_LEAGUE_SEASON_CROSSWALK_NOT_PERSISTED`, no roster/match snapshot IDs and no source hashes.
- Its `Team O1.5 Derivation QA` rows show `EXACT_PROVIDER_LEAGUE_SEASON_CROSSWALK_NOT_PERSISTED`, with no source fixture ID histories.
- Its `Team Form Evidence` tab is a different, earlier November cohort (1,508 rows); it is not complete two-year exact-Team-ID history for the December 4–16 target cohort.
- Search of Library for the exact source artefacts/history found prior workbooks and unrelated historical packages, but no raw complete source files.
Do not fabricate the crosswalk, full league roster, or two-year scoreline history from workbook summaries, display names, limited recent-form records, GF/M, or full-match O1.5.

## Latest available workbook artifact — inspection result

Run: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47617088257
Artifact: 15974150965 — `OMI Report 06 Dec 2026 N1.xlsx`
Source commit: `0216be7d183aabdc676eefaeef5d1257b618108a`
Workbook SHA-256: `a89c4af04c276a19f55813dbcf5bada62a8756e229c538ad44e8c394808bdc3b`
ZIP artifact SHA-256: `a6576e5577365bf94ca93ccf56eab2b78ccf4875dadaf29c19a9b9fdace5bebe`

Independent workbook inspection found:
- 46 worksheets.
- `Market Intelligence CURRENT`: 533 fixture rows × 274 columns; 533/533 unique exact Fixture IDs; 39 league labels in the current data slice while 50 remains the governed universe.
- `OMI REBUILD`: 533 rows × 275 columns, 146,042 formulas.
- `OMI REBUILD QA`: 274 field rows, 156 COMPLETE, 39 COMPLETE_WITH_EXCEPTIONS, 79 ALL_UNAVAILABLE; no unexplained blank data cells in CURRENT.
- First 264 CURRENT headings match the canonical historical 264-column sheet; protected A:ET integrity gate passed in that export.
- This is a previous-source-generation review artifact, not a corrected latest-head export, not live-fresh, and not a production/betting-certified report.

The workbook review confirms:
- CP:CQ and CR:CU: unavailable across all 533 fixtures.
- FW:FX: unavailable across all 533 fixtures.
- JE:JH: 487/533 direct values; 46 unavailable.
- JI:JN and BN:CB / DA:DH forecast fields: unavailable pending trusted exact-generation joint scoreline research sidecar.
- HC:HF: fixture xG unavailable; HA:HB are team-season xG only.
- GV:GX and GY:GZ: provider 1X2 and provider risk not semantically validated.
- E:T: no exact-cohort V1.6 production outputs/certificate; do not substitute.
These are N1 artifact statuses, not a claim about a later corrected export.

## Provider API guard — hard stop remains

The user has authorised up to 1,500 HTTP request attempts in a rolling 60-minute window, counting every pagination request and retry; operating target <=1,350 to preserve 10% reserve. This permission does not override provider/account quota, spend or lower plan limits.

The inspected workflow paths still do not demonstrate a common durable rolling-hour request ledger:
- Main producer has a per-run counter.
- Fixture reconciliation calls FootyStats endpoints with no common aggregate rolling-hour guard.
- Match Details enrichment retries up to four times without a shared aggregate budget.
- A workflow concurrency group serialises jobs but is not itself an aggregate request counter.
No live account quota evidence or live aggregate request ledger was verified. Do not make provider requests or start the full provider pipeline until all direct provider callers are guarded by one shared rolling-window budget and the provider/account limit is verified. No paid upgrade or spend increase is authorised.

## Automation registry — latest live status

- Oracle OMI Build & Forecast V3 (`Automation_6aa2d1acda8c819189ebefc3238db39f`): **disabled**; latest recorded run failed.
- OMI 274-Column QA & Calibration V3 (`Automation_c7f6bb8beef88191a3b6fb2f7ad3efc4`): **disabled**; latest recorded run failed.
- Oracle Signal & Forecast Validation V3 (`Automation_a28a323f81f0819184d0c1facf5474c5`): **enabled**, read-only; latest run completed, but its last result still reports older PR head/data-artefact state.
Do not enable or trigger a writer/provider lane without explicit approval and quota controls. Do not rely on the previous checkpoint's claim that all three tasks were enabled; the live task registry supersedes it.

## Execution constraints and next safe gates

1. Keep current branch, PR, 50-league/533-fixture scope, protected A:ET and V1.6 unchanged.
2. Implement and regression-test a shared rolling-60-minute FootyStats request ledger across all direct callers; do not treat the current per-run counter as adequate.
3. Verify live FootyStats account quota/allowance before any provider call; stay <=1,350 attempts per rolling hour and respect any lower provider limit.
4. Generate/persist all seven required source artefacts from exact provider IDs, with provenance, cutoff/retrieval chronology, completeness status and source hashes.
5. Confirm exact current Fixture-ID parity and complete cohort/season mapping; the builder must fail closed on missing artefacts.
6. Export only from corrected PR branch once sources are admissible, then inspect the newly published XLSX directly.
7. Verify numeric-type contract, source coverage, configuration lineage, current formulas, OMI REBUILD and QA, expected post-match pending handling, exact A:ET cell comparison, exact 533 IDs, schema 274 columns and freshness.
8. Keep all genuinely unavailable forecast/xG/provider-probability values explicitly unavailable; production/betting remains separate.
9. Keep PR #81 draft/unmerged until corrected workbook QA and user review pass.

## What was not done in this continuation

- No FootyStats/provider API requests.
- No paid credits consumed.
- No repository code/workbook data modified.
- No PR merged.
- No scheduled automation enabled/disabled or manually triggered.
- Existing N1 artifact was downloaded and inspected only; it was not altered.

This checkpoint is the latest continuation point. It supersedes earlier assumptions where they conflict with these directly rechecked live repository, artifact and automation states.
