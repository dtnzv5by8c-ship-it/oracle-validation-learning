# Project Oracle — 6 Dec 2026 export Run #11 and actuals-ledger requalification

Repository: `dtnzv5by8c-ship-it/oracle-validation-learning` only  
Report period: `OMI-2026-12-04_2026-12-16`  
PR: #81 — https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81  
Branch: `research/omi-screenshot-field-remediation-20261205`

## Run #11 failure: confirmed root cause

The user dispatched **Oracle Master OMI — One-Click Public Pipeline #11** from `main` at commit `470e00a66434f5d2f4306c3691c431ffc2916023`.

- Coordinator run: `47668544560`
- Downstream Excel export run: `47668559002`
- Failed job: `export`, job `146142068329`
- Failed step: `Enforce fresh rolling or pinned historical 50-league spine`
- No workbook artifact was produced; all subsequent build/test/export steps were skipped.
- The locked validator stopped on `recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv`:
  - pinned expected Git blob: `9862b88fd43678ecd2ba1e1b33d0220955d9dff7`
  - current main Git blob: `6a304a0d4d4517191c0260a835b53383d91a5bc7`

The file is a **mutable post-match actuals ledger**, not an immutable pre-match feature snapshot. The scheduled/persisted actuals audit rewrites it as more fixtures finish and updates its retrieval timestamps. Pinning its whole-file Git blob incorrectly blocks a safe historical pre-match snapshot requalification. This is distinct from any fixture-ID or pre-kickoff feature mismatch.

## Existing PR #81 correction

The existing PR #81 branch already contains the correct architectural correction:

- `fixture_actuals_integrity.csv` has been removed from the immutable `PINNED_GIT_BLOBS` allow-list.
- `validate_post_match_actuals()` validates the mutable actuals ledger separately against the exact locked 533-fixture ID set, unique IDs, status and governance flags.
- The same strict actuals admission function validates exact Fixture ID/team/league/date, provider actual kickoff UTC date, provider complete status, provider chronology, result retrieval strictly after actual kickoff, score arithmetic and BTTS consistency.
- Same-UTC-date delayed kickoff handling is admitted only with exact identity and post-actual-kickoff retrieval. Cross-date mismatches remain blocked.
- The builder writes actuals only to actual-results columns; no result is fed into pre-match features or Oracle V1.6.

The change is in the pre-existing PR #81; do not create a duplicate remediation PR or loosen the source gate.

## Exact-cohort actuals ledger refreshed from already-persisted source data

The PR branch's actuals CSV and summary were refreshed from the latest persisted main-branch FootyStats actuals audit, filtered by the exact locked 533 fixture IDs. No provider/API call was made.

New commits:
- CSV: `76e9d895cd56b8eb9bcd5fea82df4222976571ea`
- Summary: `322d8d76c0ee3c60574ed9b755e23c87a3e926bf`

Preflight reconciliation on the exact locked 533-row spine:
- 533/533 unique exact Fixture IDs present in the post-match ledger.
- 117 `VERIFIED_ACTUALS`; 416 `NOT_COMPLETED`; zero `ACTUALS_MISSING`.
- 532 rows have `MATCH_DATE_CONFIRMED`; one not-completed row retains `DATE_DIFFERENCE_REQUIRES_REVIEW` and is not admitted as a result.
- All 117 verified current-cohort rows passed exact team/league/date identity, approved FootyStats Match Details source, provider-complete status, provider actual kickoff UTC date, post-actual-kickoff retrieval, total-goals arithmetic and BTTS consistency.
- The 72 previously documented verified fixture IDs remain present.
- Fixture `8558008` is the confirmed same-UTC-date 95-minute delayed kickoff; the PR admission rule allows it and records its alignment status.
- Latest persisted source retrieval timestamp in the copied ledger: `2026-12-06T09:28:28.790014+00:00`.

The latest PR head after these ledger commits is `322d8d76c0ee3c60574ed9b755e23c87a3e926bf`. Earlier five PR checks passed at prior head `9f40da7384ddf36ee301e13b1e236c8af65d9f0d`; the latest data-only commits have not yet been through a new PR CI run. Do not describe the refreshed ledger as CI-certified until the tests run.

## Remaining source blocker for CURRENT-tab remediation

The seven exact derivation source artefacts required for League Form (CP:CQ / CR:CU) and Team O1.5 (FW:FX) remain **absent** from this PR branch:
- `data/league_form/current_roster.csv`
- `data/league_form/current_roster_manifest.csv`
- `data/league_form/current_fixture_match_history.csv`
- `data/league_form/current_fixture_match_manifest.csv`
- `data/team_o15/season_league_map.csv`
- `data/team_o15/two_year_scorelines.csv`
- `data/team_o15/two_year_history_manifest.csv`

PR #81 contains the producer persistence code and builder validation for these files. The successful 4-Dec producer artifact (run `47438460464`) contained only the build summary, FootyStats MI CSV and governed fixture CSV; it did not contain the seven derivation artefacts. The later failed producer retry (`47538947681`) exhausted its 183/183 per-run attempt allowance at `league-teams`, before persisting or uploading the derivation artefacts. There is no captured response package from that failed run to reconstruct them offline.

Because the PR builder correctly fails closed when these required inputs are absent, **do not run the Excel export yet**. Doing so would only fail later and would not repair the source gap. Do not fabricate fields or relax this fail-closed requirement.

## Provider-call safety and next build step

Nolan's 6-Dec authorisation is an absolute 1,500 request-attempt limit in any rolling 60-minute window, with at least a 10% reserve (operating ceiling 1,350). This is not authority to exceed a lower provider/account plan limit or spend additional money.

The repository's producer counts retries and pagination within a per-run ceiling, but the whole provider pipeline does not yet have one verified shared rolling-hour ledger across all provider callers. The reconciliation and current FootyStats intelligence workflows are additional direct FootyStats callers; the scheduled actuals workflow is another caller. The One-Click coordinator's current 500 limit applies only to its producer dispatch and is not a shared aggregate rate guard.

The public FootyStats API pricing page lists the 50-league Hobby package at 1,800 requests/hour, but the user's exact account tier and live remaining usage are not visible to this session. Do not treat public plan documentation as proof of account-specific remaining quota.

Therefore:
1. Keep the corrected PR #81 branch as the working build branch.
2. Before any new provider run, implement or operationally enforce a shared rolling-hour request budget across all FootyStats callers, count retries and pagination, reserve at least 10%, and verify the actual account allowance. Do not allow the hourly actuals audit to run concurrently against the same quota without accounting.
3. Generate the seven missing source artefacts from the controlled exact 4–16 Dec period, verifying that the resulting fixture-ID set remains exactly the locked 533 IDs. If identity/cohort differs, stop and reconcile; do not substitute another cohort.
4. After all seven source artefacts and manifests pass, requalify the locked pre-match source pins (keeping mutable actuals in the separate actuals validation lane), then run the Excel export from this PR branch.
5. Inspect the actual XLSX: exact 533 IDs, 50 leagues, 274 CURRENT columns, all field status/coverage, formulas and numeric types, OMI REBUILD and QA sheets, actuals-only chronology, and exact A:ET preservation. Do not certify from CI alone.
6. Do not merge PR #81, alter Oracle V1.6, change production/betting eligibility, or modify the canonical workbook's protected A:ET range without the appropriate approval.

## Current outcome

- Run #11 was correctly blocked by a mutable-actuals blob being treated as a pinned pre-match source.
- PR #81 already contains the safe validator correction; the branch actuals ledger is now current to the latest persisted audit and exact 533 cohort.
- The final workbook remains **not built** because the seven required League Form / Team O1.5 source artefacts are still absent and the provider budget controls must be made safe before refreshing them.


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
