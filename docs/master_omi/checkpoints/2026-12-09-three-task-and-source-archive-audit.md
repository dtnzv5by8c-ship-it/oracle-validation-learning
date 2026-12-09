# Project Oracle — 9 December 2026 Task Reconfiguration & Source Archive Audit

**Audit time:** 2026-12-09 10:23 SAST / 08:23 UTC  
**Reporting period:** `OMI-2026-12-04_2026-12-16` (4–16 December 2026 UTC inclusive)  
**Repository boundary:** `dtnzv5by8c-ship-it/oracle-validation-learning` only.  
**Disposition:** `RELEASE_BLOCKED`; no new provider calls or controlled XLSX export were made in this audit.

## 1. Live GitHub state

- Main HEAD: `0f774724d3516b6f4835a71674b475bb2f4da7c6`.
- PR #81 remains OPEN / DRAFT / UNMERGED.
- PR #81 branch: `research/omi-screenshot-field-remediation-20261205`.
- PR #81 head: `72a9c77d708c2d4885669d10821ec351890a362b`.
- PR #81 base: `20b45024532a165217b8747d06befb84f11f43dc`.
- GitHub reports `mergeable=false`; resolve the live branch/base conflict before any merge. Do not merge or close the PR as part of this audit.

## 2. Three task automations — successfully reconfigured

All three saved tasks were updated successfully, re-enabled, and assigned distinct non-overlapping roles. All schedules use `Africa/Johannesburg` and recur hourly.

| Task | Role | Schedule | Next scheduled run |
|---|---|---|---|
| Oracle OMI Build & Forecast V3 | Single-writer build/remediation; offline source recovery first; shared budget guard before provider access | :00 hourly | 11:00 SAST |
| Oracle Signal & Forecast Validation V3 | Independent read-only cohort/source/signal audit; no provider calls or writes | :20 hourly | 11:20 SAST |
| Oracle Master OMI Artifact QA V3 | Independent read-only XLSX artifact QA; no failure merely because no new export exists | :40 hourly | 11:40 SAST |

New prompts were saved. The build lane now prioritises the exact 533-ID cohort, cached/library/archive recovery, the seven required source artefacts, lifecycle reconciliation, a shared rate-limit guard, current-head tests, and only then the controlled workbook export. The two validators are strictly read-only and must not compete with the single writer.

Immediate `run_now` requests returned inline execution prompts. The corresponding checks were carried out in this conversation. The task registry's last scheduled-run history has not yet advanced; do not represent an inline prompt handoff as a newly completed scheduled run.

## 3. Exact cohort and freshness

The locked manifest remains:
- 50 governed leagues;
- 533 unique Fixture IDs;
- 39 league-seasons;
- period 4–16 December 2026 UTC;
- manifest generated 2026-12-04 22:31:22 UTC.

The latest freshness audit (GitHub run `48251094880`) reported:
- source age: 377,320.9 seconds / 104.81 hours;
- 249 past scheduled kickoffs;
- explicit refresh required;
- no provider workflow dispatched automatically.

The 249 past kickoffs must be classified by exact fixture lifecycle (completed, not started, postponed, suspended, etc.). A past scheduled kickoff alone is not proof of bad fixture identity.

Do not merge the old 565-fixture reconciliation, intelligence or actuals snapshot into the current 533-fixture cohort.

## 4. Source archive recovery test

The existing persisted archives were examined for whether they can supply the seven derivation artefacts without new provider calls.

### 4.1 Public recent-match cache

File: `database/current_matches.csv`  
SHA: `5e8e3dafebe723dbdd5eb06dc19fecadfcb33693`

- 2,585 rows;
- dates 2026-09-30 through 2026-12-06;
- 36 unique provider league/season IDs;
- 626 unique provider Team IDs.

This is useful exact-ID recent evidence, but it is only a short, partial window and does not establish complete 50-league rosters or complete two-year team scoreline histories. It cannot alone certify CP:CQ / CR:CU or FW:FX.

### 4.2 Recovered historical archive

File: `recovery/master_omi_source/2026-11-14/matches.csv`  
SHA: `44bdf259104e366ca43c9a15c16152825733fc71`

- 11,304 rows;
- dates 2025-03-21 through 2026-09-20;
- 30 league codes;
- the file has team names but no provider Team-ID fields.

This archive is useful for the documented research/backtest window, but it cannot be used as exact provider Team-ID history for the 50-league current Team O1.5 derivation. Do not fuzzy-join it to current teams.

### 4.3 Required source files — still absent

The following paths were not present on public main; the latest read-only PR #81 audit also found them absent from the PR branch:

1. `data/league_form/current_roster.csv`
2. `data/league_form/current_roster_manifest.csv`
3. `data/league_form/current_fixture_match_history.csv`
4. `data/league_form/current_fixture_match_manifest.csv`
5. `data/team_o15/season_league_map.csv`
6. `data/team_o15/two_year_scorelines.csv`
7. `data/team_o15/two_year_history_manifest.csv`

These inputs remain release blockers for CP:CQ, CR:CU and FW:FX. Do not generate placeholder rows or mark these fields complete without the required exact-ID/source/cutoff evidence.

## 5. FootyStats budget governance — not yet repaired in GitHub code

Findings:
- `.github/workflows/footystats-global-budgeted-endpoint-preflight.yml` is explicitly retired as an API-calling workflow.
- `.github/workflows/footystats-request-budget-contract-tests.yml` contains per-run contract tests; it is not a shared rolling-hour limiter.
- `.github/workflows/oracle-50league-upcoming-mi-build.yml` counts actual attempts and retries against a per-run cap.
- `.github/workflows/oracle-public-current-cohort-pipeline.yml` still contains `APPROVED_MAX_API_REQUESTS=500`.
- Code search identifies multiple direct FootyStats callers (current fixture producer, reconciliation, actuals integrity, schedule diagnostic, current fixture intelligence, market intelligence, selected-50 gap/catalogue probes and form/match-potential helpers). A single per-run counter cannot govern aggregate traffic across them.

The user's current operating authorisation is a maximum of 1,500 HTTP attempts in any rolling 60 minutes, with at least 10% reserve (maximum operating target 1,350). However, the shared, race-safe cross-workflow guard has not been implemented or proven. Keep provider calls blocked until a single shared reservation/rolling ledger covers all direct callers, retries and pagination, and the live account allowance is checked. Do not increase the coordinator's hard-coded 500 setting before this guard is implemented and tested. This audit made zero FootyStats calls.

## 6. Workbook availability

The Library was checked for XLSX files modified after 6 December. The latest files remain 6 December N1 / interim review copies; the review-copy QA labels them stale and non-certified. No fresh controlled 4–16 December workbook has been found.

No artifact-level release QA can pass without a new actual XLSX generated from one fresh, same-generation source package. Preserve canonical A:ET byte-for-byte and do not change Oracle V1.6 production logic or betting eligibility.

## 7. Next execution order

1. Build and test the shared rolling-hour budget/serialization guard for all provider callers; preserve the 150-request reserve.
2. Recover source data from exact-ID persisted inputs where possible; do not treat the 2,585-row short-window cache or the 30-league name-only historical archive as complete sources.
3. After guard and account allowance verification, refresh/requalify the exact locked reporting period and lifecycle; then persist all seven derivation artefacts with hashes and strict pre-kickoff cutoffs.
4. Rebuild reconciliation, MI, recent form and H2H against one exact cohort manifest and matching hashes.
5. Requalify the authentic Oracle V1.6 engine and current provenance-complete ledger. If absent, fail closed; do not substitute a research model.
6. Export the controlled workbook and inspect the actual artifact: 50 leagues, exact Fixture-ID parity, 274 CURRENT columns, source lineage, numeric types, formulas/cached values, supporting tabs and A:ET immutability.
7. Only then issue a final release decision with filename, export run, commit and SHA-256.

**No release is claimed.** This checkpoint documents verified task changes and source recovery findings so future runs do not repeat discovery or mistake incomplete archives for the required source generation.
