# P2 Recovery — Run 85 Legacy Indices and Evidence Risk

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
