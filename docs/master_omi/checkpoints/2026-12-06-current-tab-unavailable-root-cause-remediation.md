# Master OMI CURRENT audit — permanent derivation-source remediation
Date: 6 December 2026
Repository: `dtnzv5by8c-ship-it/oracle-validation-learning`
PR: #81 — https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81
Branch: `research/omi-screenshot-field-remediation-20261205`
Last checked PR head: `dc579a62c5547e02cc33e592e485cb3922917065`

## Executive status

The uploaded file `OMI_Master_Report_06Dec2026_REVIEW_COPY_NUMERIC_TYPES_FIXED(1).xlsx` is the interim review copy based on an older N1 export. It is not a fresh controlled export. Its `Market Intelligence CURRENT` tab has 533 fixture rows and 274 columns.

A complete cell-level audit found the principal repeated missing-data root cause:
- CP:CQ and CR:CU (League Form Cohort, team count, home/away ranks and tiers) were unavailable on all 533 fixtures because the governed 50-league producer did not persist the complete point-in-time league roster and fixture-keyed match source artefacts expected by the builder.
- FW:FX (home/away Team O1.5 rates) were unavailable on all 533 fixtures because the provider season→league crosswalk and complete exact-Team-ID two-year scoreline source/manifests were not persisted.
- The builder had treated those seven missing source files as optional and defaulted to empty lists. It then wrote generic unavailable cells instead of blocking an invalid/incomplete release. This is the main systemic defect.

The approved calculations cannot be reconstructed from the workbook itself or from the shorter 2026-09-30–2026-12-06 current_matches archive. The archive is only 2,585 FootyStats match rows, 36 league identities and does not cover the required complete two-year league history with the governed exact Team IDs. Do not fill CP:CQ/CR:CU or FW:FX by guessing from visible fixtures, GF/M, overall match Over 1.5 or team names.

## Uploaded workbook audit — current tab

| Field group | Finding |
|---|---|
| CP:CQ, CR:CU | 533/533 unavailable: season→league crosswalk and full roster/match snapshots were not persisted |
| FW:FX | 533/533 unavailable: crosswalk and two-year exact-Team-ID scoreline history were not persisted |
| HA:HB | 533/533 direct provider team-season xG values populated |
| HC:HF | 533/533 correctly unavailable: no verified fixture-level/combined xG source; team-season xG is not fixture xG |
| GV:GX | 533/533 correctly unavailable: provider fixture-level Home/Draw/Away probability fields not supplied |
| GY:GZ | 533/533 correctly unavailable: provider prediction-risk units/direction not validated |
| JI:JN, BN:CB, DA:DH research outputs | 533/533 blocked/unavailable: no trusted same-generation joint scoreline forecast sidecar/current-cohort model |
| E:T / production markets | 533/533 correctly unavailable: certified V1.6 output for this exact generation is absent |
| IR:JD legacy LTSS fields | 533/533 correctly unavailable: locked LTSS V1.1 source, method and 50–150 scale implementation not recovered; do not insert TFSI 0–100 scores |
| TFSI Research metadata | Workbook's tab indicated BACKTESTED_RESEARCH_ONLY while the method note still said NOT BACKTESTED; source note corrected in PR and regression assertion added |
| League/table position fields | 22/533 unavailable because source values were invalid/missing (provider zero placeholders); retain unavailable rather than infer position |
| H2H | 116/533 unavailable because there are no matched same-league meetings; 417 have H2H evidence |
| CZ League Goal Environment | 515/533 populated; 18 unavailable because fewer than 10 eligible distinct league-season reference observations |
| Prior-year same-month baseline | 19/533 unavailable because no verified matches existed in the exact prior-year month; dependent comparison remains unavailable |
| Match-potential JE:JH | 487/533 values populated; 46 remain unavailable due 45 Match Details request failures and one fixture identity/kickoff mismatch; no retry/API request is authorised |
| Historical Accuracy / A+ Setup / Evidence Risk | correctly not graded/unavailable until exact immutable prediction+settlement joins, production gates and approved risk method exist |

Missingness is explicit rather than blank in the audited current tab. Some unavailable fields are expected by their governance/source rules; this remediation specifically fixes the missing upstream roster and scoreline source pipeline and corrects metadata inconsistency. It does not manufacture V1.6, scoreline forecasts, H2H, table position, provider probabilities, risk scores or LTSS values.

## Permanent upstream changes committed to PR #81

### 1. Persist the exact inputs the builder consumes

New `scripts/master_omi_derivation_source_builder.py` converts already-retrieved provider responses into the seven deterministic CSV artefacts:
- `data/league_form/current_roster.csv`
- `data/league_form/current_roster_manifest.csv`
- `data/league_form/current_fixture_match_history.csv`
- `data/league_form/current_fixture_match_manifest.csv`
- `data/team_o15/season_league_map.csv`
- `data/team_o15/two_year_scorelines.csv`
- `data/team_o15/two_year_history_manifest.csv`

Each has a stable header schema, exact provider IDs, source hashes, snapshot IDs, pagination/completeness status and pre-kickoff cutoff/retrieval provenance. Per-fixture manifests bind the exact fixture ID, season, provider league and target kickoff.

### 2. Fix the producer instead of patching the workbook

Updated `.github/workflows/oracle-50league-upcoming-mi-build.yml` to:
- retain the exact provider league ID for each provider season from the FootyStats catalogue (not a display-name-derived guess);
- paginate the `league-teams` responses and record expected/observed roster counts and completeness;
- choose previous/current seasons by exact provider league ID, not similar league display names;
- verify historical match pagination, unique exact Match IDs, team IDs, kickoff, status and completed score pairs;
- build and persist the seven source artefacts from responses already fetched through the budget-counted API wrapper;
- record the seven artefact hashes and coverage in the locked current manifest/build summary;
- enforce one manifest row per exact current Fixture ID, full season crosswalk coverage and source row identity;
- commit the seven CSV artefacts alongside the current governed cohort, and include them in the producer evidence artifact.

Any extra pagination request is charged against the workflow's explicit `max_api_requests` guard. No provider calls or credits were made during this code remediation. The 4–16 Dec source generation remains stale and its 500-request budget is exhausted; do not dispatch this provider workflow now.

### 3. Make the workbook builder fail closed

Updated `scripts/build_master_omi_current.py` so the seven source files are no longer optional. If any artefact is missing or empty, the builder stops with `MASTER_OMI_BLOCKED_REQUIRED_DERIVATION_SOURCE_ARTIFACTS_MISSING`.

It now also requires:
- exact one-row-per-Fixture-ID parity for roster, current match and two-year history manifests;
- exact provider season→league mappings with source hash and pre-kickoff catalogue retrieval;
- at least some independently verified input coverage for League Form and Team O1.5 before export (all-blocked current cohorts cannot silently pass);
- all partial genuine source exceptions to remain field-specific and explicit.

### 4. Tighten calculation compatibility and chronology

- Updated `scripts/master_omi_league_team_ranking.py` to support fixture-keyed roster snapshots for multiple target dates in the same season while retaining the legacy season-keyed form. A regression exposed a legacy lookup issue after exact crosswalk resolution; that compatibility bug was fixed by reselecting the season-keyed manifest after resolving the exact league ID.
- Updated `scripts/master_omi_team_o15.py` to accept a complete paginated batch snapshot that was retrieved earlier than kickoff-minus-one-second. The archive itself and each match are still filtered strictly to the exact two-year window before the target kickoff; max-time/retrieval at or after kickoff remain rejected.
- Corrected the TFSI Research method note so it reads BACKTESTED RESEARCH ONLY consistently with the existing audited backtest status; legacy LTSS fields remain separate and unavailable.

## Regression coverage and CI

New `tests/test_master_omi_derivation_source_builder.py` covers complete exact-ID roster/match output, provider-season crosswalk, two-year scorelines, incomplete roster fail-closed behaviour and builder integration gates.

Other tests added/extended:
- `tests/test_master_omi_league_team_ranking.py`: fixture-specific snapshots, multiple dates in a season, exact season crosswalk and legacy compatibility.
- `tests/test_master_omi_team_o15.py`: complete earlier batch snapshot, exact scorelines, post-kickoff rejection, incomplete pagination, missing exact crosswalk.
- `tests/test_master_omi_market_potential_and_team_strength.py`: TFSI method note agrees with backtested research status.
- Source producer workflow and PR test workflow run these tests and builder/source integration assertions.

Final checked PR-head checks on `dc579a62c5547e02cc33e592e485cb3922917065`:
- [Snapshot Alignment 47632119646](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47632119646) — SUCCESS
- [Historical Goal Consensus 47632119824](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47632119824) — SUCCESS
- [H2H Exact-ID Joins 47632119616](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47632119616) — SUCCESS (336 tests)
- [Oracle Upcoming Spine Cutoff 47632119657](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47632119657) — SUCCESS
- [FootyStats Request Budget Contract 47632119655](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47632119655) — SUCCESS

The dedicated workflow log additionally confirms 9 numeric-contract tests, 6 derivation-source builder tests, 9 League Form tests, 7 Team O1.5 tests, and 9 market-potential/TFSI tests all pass; mapping/goal-context and delayed-actual tests also pass. A previous CI attempt found the legacy manifest compatibility regression; it was fixed and all five latest checks now pass.

## Release boundary / what is still not done

- PR #81 is still draft/open/unmerged.
- No fresh/current OMI workbook has yet been exported from this PR branch.
- The uploaded N1-derived workbook is an interim review copy, not proof that the new source persistence has reached an exported report.
- The exact 4–16 Dec source generation is stale and the request budget is exhausted. No provider refresh/API call was made or approved here.
- A future authorised fresh 50-league source generation must run the producer, persist the seven artefacts and matching hashes, then run the Master OMI builder. The Excel export must be manually dispatched if the GitHub integration still lacks workflow-dispatch capability.
- After that, inspect the actual exported XLSX and certify exact 533 IDs / 50 leagues / period, 274 CURRENT columns, native numeric contract, formula preservation/calculation, all seven source artefacts and field coverage, OMI REBUILD and OMI REBUILD QA, data currency/provenance, and exact protected canonical `Market Intelligence` A:ET comparison.
- Keep PR #81 draft until a current artifact has passed those checks. Do not alter A:ET, CURRENT column positions, Oracle V1.6, production probabilities, thresholds, or betting eligibility.

## Permanent handling rule

For every future user-reported blank/unavailable/mis-map/incorrect value, trace the first failing layer from source and pagination → exact IDs → mapping → builder → workbook cell/formula/type → independent QA → scheduled workflow. Patch the earliest cause, add a regression test and builder-to-workbook assertion, and update this checkpoint, ORACLE_MEMORY_PACK and START_HERE. Never patch only the XLSX or substitute a different metric. Explicitly justified unavailable values remain unavailable until approved evidence or method exists.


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
