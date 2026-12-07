# Project Oracle — Library and Live-Source Recovery Audit
Date: 7 December 2026
Repository: dtnzv5by8c-ship-it/oracle-validation-learning
Working branch: research/omi-screenshot-field-remediation-20261205
PR: #81 (OPEN / DRAFT / UNMERGED)
PR head inspected: 460cde5e8a7ae931ee0810b0e670123a848f9b04
Main HEAD inspected: 0e1e4a185c1ae0eda7e5f0f46d5c5eca236ff283

## Scope and preservation
This audit used the public validation repository and Library items only. The prohibited private repository was not accessed. No FootyStats requests were made, no credits were consumed, no workflow was dispatched, no workbook was changed, no merge was performed, and Oracle V1.6 / production probabilities / canonical Market Intelligence A:ET were left untouched.

## Current locked fixture generation
The main-branch governed_50league_current.csv, footystats_market_intelligence.csv, and governed_50league_current_manifest.json were inspected.

- Period: OMI-2026-12-04_2026-12-16 (UTC inclusive)
- Universe: 50 governed leagues
- Current spine: 533 rows / 533 unique Fixture IDs
- Current FootyStats MI: 533 rows / 533 unique Fixture IDs
- Exact Fixture-ID parity between those two files: 533/533; zero missing and zero extra IDs
- The manifest records 39 fixture-bearing season IDs; this does not reduce the configured 50-league universe.
- Manifest generation: 2026-12-04T22:31:22.951470Z
- Manifest request count: 317 of its historical 500 per-run ceiling

The generation is stale against the current 60-minute freshness gate. Its exact ID parity is useful lineage evidence, but it does not authorize a new live workbook export.

The persisted recovery/fixtures/current reconciliation and intelligence files are a different legacy generation: 565 fixtures, source generated 2026-12-03T15:59:44.722528Z. The scheduled duplicate-reconciliation workflow correctly failed with BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH. Do not combine, trim, or relabel those 565-row files as the locked 533-row generation.

## Library dataset recovery
Recovered the Library asset OMI_Market_Intelligence_2026-12-04_to_2026-12-16_Run100.csv (11,890,942 bytes). Its full local CSV parse contains 561 fixtures and 834 columns. It contains historical league goal context, recent form, venue form, H2H, PPG, GF/M, GA/M, and team-season xG fields.

Important admission limits:
- It is a separate 561-fixture generation and must not be appended to the locked 533-row cohort without exact Fixture-ID, ordered team-ID, season and kickoff reconciliation.
- In this Run100 dataset, Last-3 and Last-5 statuses are VERIFIED_PRE_KICKOFF on all 561 rows; venue Last-5 is verified for 560 and has one insufficient-sample row; xG is explicitly team-season snapshot data, not fixture xG.
- Direct provider overall PPG, GF/M and GA/M fields are available on all 561 rows.
- fs_home_team_over15_pct and fs_away_team_over15_pct are explicitly PROVIDER_FIELD_MISSING on all 561 rows. The separate fs_home_over15_pct / fs_away_over15_pct keys map to seasonOver15Percentage_overall and are full-match Over 1.5 indicators, not team-scoring Over 1.5. They are not valid substitutes for Team O1.5.
- The older N5 and 6-Dec interim review workbooks have Team O1.5 Derivation QA and League Form Cohort QA tabs, but their rows are blocked by the missing exact provider league-season crosswalk. They are interim/review artifacts, not a fresh pipeline export.

The Oracle_Selected50_FootyStats_API_Mapping_Audit_v1.xlsx contains roster names but explicitly marks historical team-ID mapping as required, and leaves API League ID / historical API season IDs unverified for the majority of its mapping table. Names-only rosters are not sufficient for exact-key source reconstruction.

The Library search did recover the 20-Mar-2025–20-Sep-2026 historical coverage matrix and Selected-50 archive coverage/audit workbooks. These are coverage summaries, not the raw 59,049-match provider archive. The raw archive is not present as a usable public-repository dataset in this audit; the prohibited private repository was not accessed.

## Required PR #81 source artifacts
All seven were checked individually on the live PR #81 branch and were absent:
1. data/league_form/current_roster.csv
2. data/league_form/current_roster_manifest.csv
3. data/league_form/current_fixture_match_history.csv
4. data/league_form/current_fixture_match_manifest.csv
5. data/team_o15/season_league_map.csv
6. data/team_o15/two_year_scorelines.csv
7. data/team_o15/two_year_history_manifest.csv

These are required for CP:CQ / CR:CU League Form and FW:FX Team O1.5. The producer and builder code in PR #81 has persistence and fail-closed validation for these files, but the provider source responses have not been persisted to the branch. The source builder cannot reconstruct complete league rosters, full season match histories or full two-year same-league scorelines from target fixture rows or Last-5 summary fields alone. Do not synthesize those artifacts from fixture participants or names-only tables.

## Actuals and independent validation
The locked 533-fixture PR actuals ledger is 533/533 exact IDs:
- 205 verified actuals
- 328 not completed
- zero missing
- 532 match dates confirmed
- one date-review row, not admitted as a verified result

The independent read-only Signal Validation V3 run completed at 2026-12-07T17:16Z and confirmed the 533 cohort, no current workbook release, and a separate identity/provenance defect in the experimental V0.4 sidecar. V0.4 currently merges on date/league/team names/scores rather than canonical provider Fixture ID, lacks explicit cross-variant source-hash equality, and does not carry independent provider Fixture-ID provenance. Keep V0.4 experimental and do not use its outputs in JI:JN.

The latest V1.6 readiness workflow succeeded, but this is readiness evidence only. The latest public duplicate-reconciliation workflow failed on the stale 565-vs-533 generation mismatch. No current controlled XLSX artifact was returned for the latest export attempts; workbook-level QA remains blocked.

## Provider request governance
The user's authorization is an absolute 1,500 HTTP attempts per rolling 60 minutes; preserve a 10% reserve, so operational target is at most 1,350/hour. Retries and pagination count as requests; lower provider/account plan limits take precedence; no paid upgrade or extra spend is authorized.

The repository still does not prove one shared rolling-hour guard across every direct FootyStats caller, and live account allowance was not verifiable from the available integration. A per-workflow request ceiling is not an aggregate rolling-hour guard. The GitHub integration exposed repository/file and run-inspection operations but no workflow-dispatch operation. Consequently, no safe provider refresh was attempted.

## Automation observations
- Oracle OMI Build & Forecast V3: enabled hourly at :00 SAST; latest inspected run was a failed/blocked check and did not initiate a provider refresh.
- Oracle Signal & Forecast Validation V3: enabled hourly at :20 SAST; latest inspected run completed read-only.
- Oracle Master OMI Artifact QA V3: currently disabled; latest inspected run was read-only and correctly reported no controlled XLSX artifact to certify.

## Required sequence to resume
1. Establish and test a genuinely shared rolling-60-minute FootyStats guard across all active direct callers, with the 1,350/hour operational ceiling and lower provider-plan limits enforced.
2. Verify current account/API allowance before any provider request.
3. Run the existing PR #81 source producer on the exact locked 4–16 Dec period from the corrected branch, respecting the current source-freshness contract and the approved hourly budget.
4. Persist and independently validate all seven source artifacts and their per-fixture source hashes, exact team/season/fixture identities, pagination completeness, cutoff and retrieval chronology.
5. Reconcile current spine, Team State, FootyStats MI and new derivation sources against the exact 533 Fixture-ID set and generation hashes.
6. Only then run the existing Master OMI export from the corrected branch. The integration in this session cannot dispatch GitHub Actions; the manual workflow entry is https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-50league-upcoming-mi-build.yml.
7. Independently inspect the produced XLSX: exact 533 IDs / 50-league scope, 274 CURRENT columns, field-level population/unavailable accounting, native types, formulas and cached values, OMI REBUILD and QA, JI:JN admission rules, and exact protected A:ET comparison.

Release remains BLOCKED until the actual controlled XLSX passes independent artifact QA. Keep PR #81 draft/unmerged until then. Preserve all existing governance; never fill a missing field with a proxy metric or fabricated value.
