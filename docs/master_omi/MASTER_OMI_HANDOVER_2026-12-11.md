# CURRENT ADDENDUM — 15 DECEMBER 2026, HOBBY ACCOUNT EVIDENCE REVIEWED

**Reporting window:** `OMI-2026-12-11_2026-12-23`, 11–23 December 2026 UTC inclusive; governed 50-league universe.  
**Provider:** FootyStats only. OpenFoot is retired.

A redacted FootyStats API Settings screenshot supplied by Nolan on 15 December 2026 confirms:
- Active package: **Hobby**.
- Account request allowance: **1,800 requests/hour**.
- League selection: **48 of 50 selected**; two selections remain.
- The active API key is redacted and was not collected.

The screenshot does **not** display request usage over the preceding rolling 60 minutes. The provider-side usage baseline remains unknown and unverified.

The dedicated shared-ledger branch `budget/footystats-global-ledger` has been updated to record the verified 1,800/hour account limit and the observed 48/50 league-selection state. The ledger remains **NOT_CERTIFIED** because the rolling-hour usage baseline is missing. Its zero internal events do not establish zero provider-side usage. Ledger update commit: `e4727794b767bb44d9111e9ccb830d69105cf4c5`.

**Quota policy remains unchanged:** Oracle hard ceiling 1,500 actual HTTP attempts in any rolling 60 minutes; operating target 1,350; protected reserve 150. The higher Hobby limit does not increase Oracle's approved cap.

The main-branch request-budget contract and repository-wide caller audit passed in run [49542342664](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/49542342664). This is offline CI evidence, not proof of current provider usage.

**Release remains BLOCKED:** `provider_dispatch_allowed=false`; provider guard remains off; Builder V3, Signal V3 and Artifact QA V3 remain paused. No FootyStats calls or provider workflow dispatches were made during this screenshot reconciliation.

FootyStats documents API response metadata fields `request_limit`, `request_remaining` and `request_reset_message` in its sample responses ([API response example](https://footystats.org/api/documentations/try-all-endpoints)). This may help capture provider-side quota state on a future explicitly authorised, budgeted probe. The documentation example does not establish that the field represents an exact rolling-60-minute historical count, so it must not be treated as such without verification.

**Next actions:**
1. Reconcile the user's 48 selected leagues against the governed 50 and select the two missing governed leagues. Do not choose arbitrary competitions.
2. Obtain a timestamped preceding-60-minute usage baseline if the account provides one. If it does not, design a separate, strictly metered quota-bootstrap procedure and obtain explicit approval before its first provider request.
3. Keep all provider calls blocked until the controller's remaining activation evidence is independently certified.
4. After certification, use only the one-click public pipeline for the locked 11–23 December dates, then independently QA the workbook before restoring schedules.

Full evidence and operating details: `docs/master_omi/reliability/FOOTYSTATS_HOBBY_SUBSCRIPTION_RECALIBRATION_2026-12-15.md`.

---

# Project Oracle / Master OMI — Continuation Handover
**Checkpoint date:** 15 December 2026 — superseding operational checkpoint at top; older dated sections retained as history  
**Last live verification:** 15 December 2026 — main HEAD `04c3a050c7f68903c96bacedd3e216e6eecfe6b8`; see controlling update below  
**Status:** BLOCKED — current 11–23 December cohort not generated; live provider budget ledger NOT_CERTIFIED  
**Authoritative repository:** \`dtnzv5by8c-ship-it/oracle-validation-learning\`

> This checkpoint supersedes older conversational status summaries where they conflict with the live repository and evidence listed here. Start by rechecking live GitHub state; do not assume any recorded SHA remains current.

## CURRENT CONTROLLING CHECKPOINT — 15 DECEMBER 2026 (POST-MERGE)

**Live main:** `04c3a050c7f68903c96bacedd3e216e6eecfe6b8` in `dtnzv5by8c-ship-it/oracle-validation-learning`. Recheck live HEAD before any future execution.

**Delivery target:** `OMI-2026-12-11_2026-12-23`, exact inclusive UTC dates 11–23 December 2026, governed 50-league universe. `config/master_omi_reporting_period.json` remains LOCKED. The new exact fixture cohort is `NOT_GENERATED_FOR_THIS_WINDOW`; `provider_dispatch_allowed=false`. Do not reuse the old 533-row 4–16 December cohort or 565-row reconciliation generation.

**Merged code safeguards:**
- PR #100 — native numeric/integer `H2H N`, safe OOXML worksheet protection after canonical XML restore, all-sheet export protection gate, and explicit export-only dispatch (no stale automatic export on push).
- PR #101/#102 — shared durable rolling-hour quota ledger, atomic parent/child reservations, common FootyStats HTTP client, attempt logging, settlement and crash leases, with offline CI.
- PR #104 — exact-ID reporting cohort split into historical actuals-only and future pre-match lanes; exact chronology/identity checks; actuals-integrity stage after reconciliation and before downstream consumers.
- PR #105 — preserve the actual provider account limit even when above Oracle's cap (e.g. 1,800/hour); effective Oracle hard cap remains 1,500, target 1,350, reserve 150.
- PR #106 — automated repository-wide FootyStats caller/secret-reference bypass audit; scanner and request-budget contract tests pass.

**Current certification position:** The Hobby account limit of 1,800 requests/hour is now confirmed from Nolan's redacted FootyStats account screenshot and recorded in the shared ledger. The account currently has 48 of 50 leagues selected. The preceding rolling-60-minute provider usage baseline remains missing/unverified, so the ledger is still `NOT_CERTIFIED`. Its zero internal events/reservations are not evidence that provider-side usage is zero. Keep the provider guard OFF.

**Merged safeguards:** PR #101/#102 — shared durable quota controller and CI validation; PR #104 — exact-ID historical actuals/future pre-match lanes; PR #105 — account allowance above Oracle's cap; PR #106 — repository-wide caller/secret bypass audit. Latest request-budget CI run #49542342664 passed offline tests. No live provider call was made.

**Workbook state:** The latest N3 file is a historical stale-source, analysis-only reference. No new workbook for 11–23 December has been generated or independently QA-certified.

**Automations:** Builder V3, Signal V3 and Artifact QA V3 remain paused until current cohort generation, workbook build and independent release QA pass.

**Next actions:** (1) Complete the account's 50-league selection by reconciling the two missing selections against the governed universe; (2) obtain a timestamped actual rolling-60-minute usage baseline, or design and obtain approval for a separate strictly metered quota-bootstrap request if FootyStats does not expose this value; (3) complete independent controller activation sign-off; (4) only then authorise the single one-click pipeline for the locked 11–23 December period; (5) inspect and independently QA the XLSX; (6) restore schedules only after release.

**Required operator evidence:** The Hobby package and 1,800 requests/hour allowance have already been evidenced by the supplied screenshot. The remaining account item is two missing league selections; the remaining quota item is actual provider usage in the preceding rolling 60 minutes (or an approved alternative bootstrap method). Never share the API key or token.

Historical sections below are retained as audit records. Their older report windows, SHAs, automation states, request caps, counts and pre-merge statuses are not current operating instructions unless explicitly labelled historical.

---

## 1. Objective and immutable governance

Complete the controlled Master OMI report for:

- **Report ID:** \`OMI-2026-12-04_2026-12-16\`
- **Exact reporting window:** 4 December 2026 through 16 December 2026 inclusive, UTC.
- **Governed universe:** 50 leagues.
- **Locked original fixture cohort:** 533 unique exact provider Fixture IDs.

Use only the public repository \`dtnzv5by8c-ship-it/oracle-validation-learning\`. The private repository \`dtnzv5by8c-ship-it/oracle-football-data\` is prohibited and must not be accessed, used, dispatched, or referenced as a data dependency.

Canonical workbook foundation:
\`Oracle_Master_OMI_Report_FINAL_14Nov2026_FOOTYSTATS_APPENDED_ET_FIXED.xlsx\`

Documented foundation SHA-256:
\`84f557fdc297169a47a66458ba6ea9421ae94d003f71e7b55ccc96fbcd1761f1\`

Hard controls:
1. The original Market Intelligence **A:ET** range is immutable. No insert, delete, rename, reorder, formula rewrite, or value rewrite in this range.
2. Preserve all existing worksheets, formulas, positions, headings, named ranges and cell references. The current output contract has a 274-column \`Market Intelligence CURRENT\` sheet; maintain its established positions and schema. Existing JE:JH fields and JI:JN research fields must not move. Any future new fields must be appended beyond the currently contracted columns.
3. No change to Oracle V1.6 production logic, probabilities, calibration, thresholds, or betting eligibility.
4. No fabricated values, fuzzy fixture/team joins, historical fallback for current fixtures, or post-kickoff feature leakage.
5. Keep current pre-match features, post-match actuals, historical archives and experimental research data in clearly separate lanes.
6. No paid upgrade, spend increase or quota-limit increase.

## 2. Current repository checkpoint

- **Main HEAD:** \`bbda35c17259563a4636b70fbe8d64e4d85bd89c\`
- Latest main commit: 9 December 2026 — “Record merged Project Oracle safety gates and post-merge verification”.
- The repository had newer branch activity on 11 December, but main did not advance in the latest commit query. A branch push is not an integrated production baseline.

### Open pull requests

| PR | Current live state at checkpoint | Required handling |
|---|---|---|
| [#81 — historical goal and xG remediation](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81) | Open, draft, **dirty / not mergeable**; head \`c2ca07e9e67dd247c68dec2e1439025ff04f45f8\`; 42 files, 5,508 additions, 787 deletions | Do not merge or force-push. Resolve conflicts against current main, inspect every affected source/build file, run focused regression tests, then revalidate the full report contract. |
| [#83 — archived 533-fixture pre-match MI reconciliation](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/83) | Open, draft, clean / mergeable; head \`13747a05253c82c8816df3a573c30ee364d03fac\`; six files, 1,319 additions | Evidence-only audit package. It is useful for reconciliation and exclusion evidence, but it is not a current provider refresh or controlled XLSX. Review before any merge; do not misrepresent it as production data. |
| [#31 — selected-50 dynamic identity resolver](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/31) | Open, draft, **dirty**; 2,639 commits / 1,011 files; research branch updated 11 December | Treat as a large stale research branch, not the current production build. Do not merge as a shortcut. |

No PR was merged as part of this handover.

## 3. Locked cohort and source freshness — current hard block

Current source files:
- \`data/fixtures/governed_50league_current.csv\`
- \`data/fixtures/governed_50league_current_manifest.json\`

Manifest blob SHA:
\`9d7018fadc78bfb97483e8b8bc8c8bf209d6478a\`

Manifest facts:
- Report period is locked to 4–16 December 2026 UTC.
- 50 governed leagues.
- 533 rows / 533 unique provider Fixture IDs.
- 39 league-season IDs with fixtures.
- Generated \`2026-12-04T22:31:22.951470Z\`.
- Initial generation used 317 API requests under a per-run ceiling of 500.
- It is a historical pre-match snapshot, not fresh current source.

At the 11 December 2026 03:59:38 UTC watchdog run, the snapshot was approximately 149.47 hours old and 270 scheduled kickoffs had passed. At the time of this checkpoint it is approximately 161.85 hours old. The configured source freshness gate is 60 minutes.

Latest relevant workflows:
- [Freshness watchdog Run 48709871448](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48709871448): source stale, 270 past kickoffs at audit time, \`EXPLICIT_REFRESH_REQUIRED\`; no provider refresh was launched.
- [50-League live fixture validation Run 48751288072](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48751288072): technically completed, but its workflow has hard-coded \`WINDOW_START=2026-11-07\` and \`WINDOW_END=2026-11-21\`, not the locked December window. It reported 50 data-gated leagues and zero fixtures. This run is not December source evidence and must not be treated as a refresh.

A refresh must not blindly discard past-kickoff IDs. Requalify the full 533-ID cohort and classify completed, not-started, postponed, suspended and exceptional fixtures using exact provider Fixture IDs, team IDs, season IDs and UTC chronology. Preserve out-of-scope and quarantined exceptions separately.

## 4. Latest 11 December evidence artifacts

### 4.1 Provider duplicate reconciliation

[Run 48808057589](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48808057589) — technical conclusion success, but its actual JSON decision is **BLOCKED**.

Artifact summary:
- Block code: \`BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH\`.
- Locked spine: 533 IDs.
- Reconciliation source: 565 rows.
- 32 reconciliation IDs are outside the locked spine; no locked spine IDs are missing.
- Older reconciliation/MI source generated \`2026-12-03T15:59:44.722528Z\`.
- Generated from persisted evidence only; zero provider API calls.
- No fuzzy matching or historical fallback used.
- Duplicate row lineage was not classified because the source cohort is mismatched.

Next action: rebuild reconciliation and dependent MI from the exact locked 533-ID generation (or formally approve a new governed cohort if lifecycle evidence proves it necessary). Do not silently subset 565 to 533 and do not invent duplicate identities.

### 4.2 V1.6 integration readiness

[Run 48807825986](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48807825986) — technical conclusion success, but actual artifact status is **BLOCKED_MISSING_OR_INADMISSIBLE_PUBLIC_EVIDENCE**.

Key facts:
- \`public_v1_6_engine_present=false\`.
- \`v1_6_ledger_source=true\`, but strict pre-match provenance is false.
- Exact fixture rows and governed rows are both reported as 565, not the locked 533 cohort.
- Production evidence is not admissible.
- No Oracle V1.6 production logic change and no A:ET change.

Next action: locate and validate the authentic, approved V1.6 production engine and a current ledger generated by that engine with complete source-manifest, model-code, calibration, prediction timestamp, cutoff, and exact fixture provenance. If the authentic production engine/ledger cannot be recovered, remain fail-closed. Do not invent a substitute V1.6 engine or use research forecasts as production.

### 4.3 Historical cache reconciliation in PR #83

The PR #83 offline audit reports:
- 533/533 target IDs found in the old FootyStats fixture-intelligence cache.
- 532/533 exact fixture + home/away Team IDs + season + kickoff matches; one kickoff mismatch.
- For the 532 exact records, cached 39 metric slots exist; 36 are direct provider metrics and three Team O1.5 metric values are explicitly unavailable.
- The cache is stale (generated 3 December) and is not admissible as a new current snapshot.
- Actuals source contains 565 rows; 533 target IDs found, 32 out-of-scope rows excluded, 243 verified actuals, 290 not completed, and five kickoff-date exceptions quarantined.
- The actuals source lacks provider Team IDs and season IDs; do not claim complete team/season identity parity.

Use this evidence for diagnosis and exact exception management only. Do not present it as a live refresh.

## 5. Missing source evidence

The following seven files are absent from current main and required to populate the relevant League Form / Team O1.5 fields:
1. \`data/league_form/current_roster.csv\`
2. \`data/league_form/current_roster_manifest.csv\`
3. \`data/league_form/current_fixture_match_history.csv\`
4. \`data/league_form/current_fixture_match_manifest.csv\`
5. \`data/team_o15/season_league_map.csv\`
6. \`data/team_o15/two_year_scorelines.csv\`
7. \`data/team_o15/two_year_history_manifest.csv\`

They support the missing derivations for CP:CQ, CR:CU and FW:FX. The builders require exact provider Team IDs, season identities, exact fixture IDs, complete roster/history coverage, strict pre-kickoff chronology, manifests and source hashes. Do not substitute names, approximate GF/M, or synthetic scorelines.

Two provider season archives remain missing from the available combined raw archive:
- \`16708\` — Uruguay Primera División.
- \`17326\` — Australia A-League.

The previously audited archive set covered 37 of the 39 target fixture-bearing seasons. Recover these two exact season payloads from an authorized archive or Library dataset. If unavailable, retain explicit source-unavailable reason codes and show coverage gaps.

## 6. FootyStats quota guard — do not dispatch provider calls yet

User-approved operating constraint:
- Absolute maximum: **1,500 HTTP attempts in any rolling 60-minute window**.
- Normal operating target: **1,350**.
- Protected reserve: **150**.
- Count every request attempt, pagination call, retry and concurrent workflow across every caller. Respect any lower live provider allowance. No additional paid spend or upgrades.

Current main does **not** contain:
\`config/footystats_shared_rolling_budget.json\`

The repository variable \`FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE\` is a build gate. The single FootyStats producer workflow \`.github/workflows/oracle-50league-upcoming-mi-build.yml\` only runs when that variable is true, and its workflow inputs require the exact report start/end dates and an explicit numeric \`max_api_requests\`. A per-run counter or a passing unit test is not a shared cross-workflow rolling-hour ledger.

The \`FootyStats Request Budget Contract\` workflow is test-only; it does not prove that a race-safe shared ledger protects every provider caller. The old \`footystats-global-budgeted-endpoint-preflight.yml\` is explicitly retired and must not be used as a live API caller.

Required remediation before provider access:
1. Implement one atomic/race-safe shared rolling 60-minute ledger and reservation lock used by every direct FootyStats caller, child workflow, pagination and retry.
2. Track every actual HTTP attempt and persist timestamped accounting.
3. Enforce 1,500 hard cap, 1,350 operational ceiling and 150 reserve. Refuse provider execution if usage or remaining safe capacity cannot be proved.
4. Add concurrency/race, retry, pagination, failure and 429 contract tests.
5. Verify all provider-calling workflows are guarded. Only after this, set \`FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE=true\` and publish a valid ACTIVE guard manifest based on real ledger data. Never set the variable merely to bypass a failed gate.
6. Repair the one-click orchestrator's budget preflight: it currently hardcodes a 500-attempt run ceiling but only checks `safe_attempts_remaining >= 0`. Before any provider child dispatch, acquire an atomic full-run reservation of 500 (or a lower explicit run ceiling) through the shared ledger while preserving the 150-attempt reserve; propagate the reservation ID to children and settle it against actual HTTP attempts. Fail closed if that reservation is unavailable.

## 7. Workbook export prerequisites

No new controlled Master OMI XLSX is available for release QA. The latest controlled workbook export previously identified was the 6 December artifact, based on stale source data. Older review files are not release-ready.

The previous review copy showed serious defects:
- 5,760 protected A:ET cell-value differences.
- 528 Excel data-type differences.
- Approximately 146,042 OMI REBUILD formulas without verified cached values.
- Missing or incomplete required source fields.
These findings make the interim workbook unsafe to release; do not repeat deep QA on an unchanged file.

Important unresolved canonical payload mismatch:
- Memory pack foundation SHA-256: \`84f557fdc297169a47a66458ba6ea9421ae94d003f71e7b55ccc96fbcd1761f1\`.
- Excel export workflow expects the decrypted encrypted CI workbook SHA-256: \`9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e\`.
- The export requires repository secret \`MASTER_OMI_CANONICAL_PASSPHRASE\` and encrypted payload \`ci/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx.gpg\`.

Reconcile the two workbook hashes and prove the decrypted binary's protected A:ET identity and sheet contract before export. Never expose or write the secret value into GitHub, chat, logs or this file. Confirm only that the secret exists.

Final export QA must inspect the downloaded XLSX itself:
- Exact report period, 50 leagues, exact fixture ID count/set/hash and source generation.
- 274-column CURRENT sheet and expected worksheets/heading comments.
- Direct A:ET cell-by-cell comparison to the approved canonical foundation, including values, formulas and relevant metadata.
- Existing JE:JH and JI:JN positions and reason codes.
- CP:CQ / CR:CU / FW:FX source lineage and coverage.
- Formula count, Excel cached values/recalculation, native numeric types, text identifiers, errors and unexplained blanks.
- OMI REBUILD, QA, TFSI, historical backtest and data coverage evidence.
- Pre-match/post-match separation and no future leakage.
- Filename, export run ID, commit SHA, exact exceptions and SHA-256.
- Release decision must remain blocked unless every required gate passes.

The Excel export workflow is \`.github/workflows/oracle-master-omi-excel.yml\`; it is not a safe workaround for missing upstream sources. The export-resume workflow requires a successful final-gate run and matching live artifact. Neither should be dispatched now.

## 8. Explicit operator instruction — should a workflow be run now?

**No. Do not manually dispatch a provider refresh, the one-click pipeline, an individual child producer, the final gate, or the Excel export at this point.**

Why:
- The source snapshot is stale by more than six days.
- The duplicate audit still has a 533-versus-565 cohort mismatch.
- The shared rolling-hour request ledger/config is absent.
- The 50-league validation workflow currently tests a November date range and returned zero fixtures.
- V1.6 production engine and admissible ledger evidence are missing.
- Seven derivation files and two season archives are absent.
- The canonical workbook binary hash still needs reconciliation.

The intended single operator entry point after all preconditions pass is:
**Oracle Master OMI — One-Click Public Pipeline**  
Workflow file: \`.github/workflows/oracle-public-current-cohort-pipeline.yml\`

When, and only when, the shared budget guard and all upstream prerequisites have been independently verified, dispatch that one orchestrator with:
- \`report_start_date = 2026-12-04\`
- \`report_end_date = 2026-12-16\`

Do not dispatch child workflows individually and do not replace the exact date window with rolling dates. The orchestrator is designed to preflight the shared budget guard and stop before child workflows when it is absent. The current pipeline has a fixed per-run request ceiling of 500, but its current preflight only checks `safe_attempts_remaining >= 0` rather than reserving the full 500. This must be repaired as described in Section 6 before provider dispatch; require atomic full-run reservation and preserve the 150-attempt reserve.

Safe but limited diagnostic:
- \`FootyStats Request Budget Contract\` is a unit-test workflow and makes no provider calls. It may be used to run the unit tests after the shared-ledger implementation changes, but a green result alone does not certify the global guard.
- V1.6 readiness and duplicate reconciliation are read-only diagnostics, but they currently report the blockers above. Re-running them without changing the underlying source artifacts will not resolve those blockers.

## 9. ChatGPT task automations

The three existing ChatGPT automations had been paused/disabled. They were re-enabled on 11 December 2026 and verified enabled:

| Task | Schedule, Africa/Johannesburg | Role |
|---|---|---|
| Oracle OMI Build & Forecast V3 | Hourly at :00; next 19:00 SAST | Single-writer build/remediation; must remain offline until shared budget guard is certified |
| Oracle Signal & Forecast Validation V3 | Hourly at :20; next 19:20 SAST | Independent, read-only validation |
| Oracle Master OMI Artifact QA V3 | Hourly at :40; next 18:40 SAST | Independent, read-only workbook/artifact QA |

Re-enabling the tasks does not itself dispatch a FootyStats provider workflow. Their status and latest outputs must be rechecked in the next chat; a scheduled task may still fail or return BLOCKED. Never equate task completion or a green GitHub workflow with report certification.

## 10. What the user can do to expedite

1. In GitHub repository Settings → Secrets and variables → Actions, confirm that \`FOOTYSTATS_API_KEY\` and \`MASTER_OMI_CANONICAL_PASSPHRASE\` exist. Do not paste their values into chat.
2. Check whether authorized raw source archives for provider seasons \`16708\` (Uruguay) and \`17326\` (Australia A-League) are available in the user's Library or local archive.
3. Check whether the authentic Oracle V1.6 production engine and a matching provenance-complete production ledger are available outside the prohibited private repository. Do not share keys or credentials.
4. If those datasets/engine files exist, upload them to the current chat or Library so the exact evidence can be inspected. Do not resend an old workbook unless it has been updated after the documented source repairs.

No user-side workflow dispatch is needed now.

## 11. Ordered completion plan for the next chat

Work in this order. Do not restart the project or redesign Oracle.

1. Recheck live main, all relevant PR heads, latest Actions runs/artifacts, scheduled workflows, current manifest hashes and the three automation states.
2. Recover source evidence from public repo artifacts and authorized Library data. Validate exact IDs, Team IDs, season IDs, cutoff timestamps and source hashes.
3. Reconcile the locked 533 IDs with the 565-row legacy source. Keep all 32 out-of-scope IDs excluded and quarantine the documented kickoff exceptions. Requalify fixture lifecycle without silently dropping completed/past IDs.
4. Repair the November hard-coded validation dates so validation uses explicit date inputs and the exact December reporting window. Prove the test's output reflects the 4–16 December cohort.
5. Resolve PR #81 conflicts safely and run focused regression tests. Review PR #83 as evidence-only material. Do not merge the large dirty PR #31.
6. Build and test the single race-safe shared rolling-hour FootyStats ledger. Verify every caller, retries, pagination and concurrency before enabling the producer.
7. Recover the seven missing derivation artefacts and the two absent season archives, or expose genuine missingness with traceable reason codes. No synthetic substitutes.
8. Recover and verify authentic V1.6 engine/ledger provenance; if unavailable, keep production certification blocked and clearly separate analysis-only reporting.
9. Reconcile the encrypted canonical workbook hash against the approved workbook foundation; confirm the export secret exists without disclosing its value.
10. After all gates pass, dispatch only the one-click public pipeline using exact start/end dates. Let it run the governed sequence; do not dispatch individual provider children.
11. Inspect the actual generated XLSX and independently certify every workbook/schema/provenance/formula gate. Publish final SHA-256 and evidence only after real inspection.
12. Update this checkpoint with each resolved blocker and its permanent root-cause prevention. Final status must be PASS only when a fresh, controlled XLSX passes independent QA.

## 12. Key links

- [Public repository](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning)
- [Current main history](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/commits/main)
- [PR #81 — source remediation](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81)
- [PR #83 — 533-fixture archived evidence](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/83)
- [Latest duplicate reconciliation — Run 48808057589](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48808057589)
- [Latest V1.6 readiness — Run 48807825986](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48807825986)
- [50-league source validation — Run 48751288072](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48751288072)
- [Freshness watchdog — Run 48709871448](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48709871448)
- [One-click public pipeline workflow](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-public-current-cohort-pipeline.yml)
- [FootyStats request budget contract workflow](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/footystats-request-budget-contract-tests.yml)
- [Master OMI Excel export workflow](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-master-omi-excel.yml)

---

# Ready-to-paste next-chat prompt

You are continuing Project Oracle / Master OMI. Read and follow the latest checkpoint first:

\`docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md\`

Use only \`dtnzv5by8c-ship-it/oracle-validation-learning\`. The private \`oracle-football-data\` repository is prohibited.

Your objective is to complete and independently certify \`OMI-2026-12-04_2026-12-16\`, for the exact UTC window 4–16 December 2026 inclusive and the 50-league universe. The locked cohort has 533 exact Fixture IDs. Do not replace the report window with rolling dates or silently change the cohort.

Start by rechecking live main, PR #81/#83/#31, workflow runs and artifacts, the source manifest, the three scheduled ChatGPT task states, and the current checkpoint. Do not assume any old SHA or status remains current.

The latest known blockers are: stale 533-row source manifest; 565-row old reconciliation/MI source with 32 IDs outside the locked cohort; PR #81 dirty/conflicted; seven missing League Form/Team O1.5 source files; missing provider season archives 16708 (Uruguay) and 17326 (Australia); missing shared race-safe 1,500-per-rolling-hour FootyStats budget ledger/config (1,350 normal target + 150 reserve); authentic public V1.6 engine absent and strict pre-match ledger provenance unproven; no fresh controlled XLSX; and a discrepancy between the documented workbook foundation hash 84f557... and the decrypted CI workbook hash expected by the export workflow, 9a02da....

Do not dispatch any provider workflow, the one-click pipeline, final gate or Excel export yet. The latest 11 December duplicate artifact is actually BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH, and the latest V1.6 readiness artifact is BLOCKED_MISSING_OR_INADMISSIBLE_PUBLIC_EVIDENCE. The scheduled source-validation workflow tests 7–21 November instead of the target December dates and returned zero fixtures; fix that date-window defect before relying on it.

Make concrete, non-duplicative, evidence-backed progress in the current turn. Recover exact source packages from permitted public artifacts and authorized Library files first; resolve PR #81 conflicts; rebuild exact 533-ID cohort reconciliation; implement/test a shared atomic rolling-hour budget ledger across every FootyStats caller; recover the seven derivation datasets and the two missing seasons; recover authentic V1.6 evidence; reconcile the canonical workbook binary; then run the one-click pipeline only after every preflight passes. If any exact evidence cannot be recovered, keep the field explicitly unavailable and preserve fail-closed status.

Never fabricate data, use fuzzy matching, historical fallback, post-kickoff leakage, exceed the 1,500 request limit, spend additional money, change Oracle V1.6 logic/probabilities/thresholds/eligibility, or modify protected Market Intelligence A:ET. Preserve the 274-column CURRENT schema and all established JE:JH/JI:JN positions. A green workflow is not a release pass.

The user expects explicit instructions, exact workflow decisions, permanent root-cause fixes, evidence links, and a clear completion state. Tell the user plainly whether they must dispatch anything; if prerequisites remain blocked, say exactly what must be fixed first. Do not claim completion until the actual new XLSX has been inspected and passes independent QA.


## 13. User clarification and additional evidence recovery — 11 December 2026

### Secret presence — safe verification added

The user expects both repository secrets to exist:
- `FOOTYSTATS_API_KEY`
- `MASTER_OMI_CANONICAL_PASSPHRASE`

GitHub's supported repository inspection does not expose secret presence through the read interface. A dedicated safe manual diagnostic has therefore been added:

- Workflow: [Oracle Safe Secret Presence Check (No Provider Calls)](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-secrets-presence-check.yml)
- File: `.github/workflows/oracle-secrets-presence-check.yml`
- It checks only whether both variables are non-empty.
- It outputs PRESENT/MISSING only; it never prints values.
- It makes zero provider API calls and uses zero FootyStats quota.

**User action:** run this secret-presence diagnostic once from GitHub Actions on branch `main`. Do not run a provider refresh or the OMI pipeline yet. A PASS confirms that both secret values are configured and non-empty; it does not validate that the API key is accepted or that quota remains.

### Library search — two missing seasons

An additional Library search found partial evidence for both season IDs:

- `Oracle_Selected50_Run169_Evidence_Trace_2026-11-01.csv`: selected-fixture evidence contains 8 Uruguay season-16708 records and 5 Australia A-League season-17326 records, plus some H2H/source-ID details.
- `Oracle_Selected50_Market_Intelligence_Reference_2026-11-01.xlsx`: also contains selected fixtures for both IDs and associated coverage summaries.
- These records are from the 31 October–1 November selected-fixture report. They are **not** complete two-year raw season histories and cannot replace the missing source packages.
- `Oracle_FootyStats_Archive_Feature_Audit_Run64.zip` was inspected: it contains 126 raw `matches.json` season folders, but neither provider season ID 16708 nor 17326 is present.
- `Project_Oracle_Recovery_Pack_2026-10-30_v4.zip` is a wrapper containing the V3 recovery pack and a coverage workbook; it does not supply either missing raw season payload. Run58 archive QA is aggregated QA evidence, not the raw match history.

Therefore, do not ask the user to recreate these files manually yet. Once the shared budget mechanism is certified, use the existing FootyStats credential (after the safe presence check) to request the exact missing season history under the approved request cap, or use a user-supplied original provider CSV/JSON/ZIP if already available. A usable source package must carry provider Fixture ID, provider season ID, home/away Team IDs, UTC kickoff, status, completed scores, retrieval/source timestamp and source hash. It must cover the full history required by the two-year derivations. Do not use the 8/5 selected fixture evidence as a full season archive.

### V1.6 engine — production recovery versus analysis-only output

The permitted public main tree does not contain the original V1.6 production engine files checked by the readiness workflow. The Library search found documents and old workflow references that name scripts such as `oracle_four_model_live_predict.py` and `oracle_all_markets_walk_forward_v1.py`, but did not recover the source code bundle or matching calibration/production build package.

Do not recreate an engine from descriptions, PDFs, predictions, or research notebooks and call it V1.6. Authentic production recovery would require the approved original source/commit or deployment image, its dependencies/configuration/calibration artifacts, code hash, and a corresponding same-generation ledger with strict pre-match provenance. If those cannot be recovered, production certification remains blocked.

**Important route forward:** V1.6 recovery is not a prerequisite for a separately labelled **ANALYSIS ONLY** OMI report containing fresh Market Intelligence CURRENT data. The existing V1.6 integration-v2 workflow can produce a `RESEARCH_INTEGRATION_ONLY` summary when the engine is absent, and the final gate can set `analysis_only=true` when production certification is unavailable, provided all other identity, source-generation, coverage and artifact gates pass. Keep every V1.6-dependent production prediction field unavailable. Do not label the workbook production-ready or betting eligible.

### Can a current OMI report be issued now?

**Not yet.** The currently persisted 533-row generation remains stale; the older 565-row reconciliation/MI source still has 32 IDs outside the locked cohort; the shared rolling-hour budget ledger is absent; and the scheduled 50-league validation still tests the wrong November dates. A fresh/current workbook cannot be certified from those files.

The recommended delivery is now split into two lanes:
1. **Priority A — current MI analysis-only report:** obtain a fresh exact-generation fixture/MI source, reconcile all 533 IDs and fixture lifecycle, pass recent-form/H2H and workbook/export gates, then generate and independently QA the XLSX with explicit unavailable reason codes. This lane does not need to wait for the original V1.6 engine.
2. **Priority B — V1.6 production restoration:** separately recover the original approved engine and a same-generation provenance-complete ledger. Until then all production predictions and betting eligibility remain blocked.

### Living handover maintenance

The reusable operating prompt is now stored at:
`docs/master_omi/PROJECT_ORACLE_ALWAYS_ON_PROMPT.md`

The single-writer **Oracle OMI Build & Forecast V3** task must maintain this handover and `MASTER_OMI_START_HERE.md` after every scheduled run and every material discovery/remediation. Each checkpoint must refresh the live HEAD, report-period/fixture manifest hashes and age, PR states, actual workflow artifact decisions, API-call and budget status, missing source coverage, V1.6 recovery status, secret diagnostic state, controlled XLSX/QA state, automation schedules, resolved/open blockers, exact next action and whether a user workflow is required. The independent validation and QA tasks remain read-only. Do not make repetitive empty commits; record a concise no-change check when appropriate.

## 14. Current manual instruction

Run only [the safe secret-presence diagnostic](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-secrets-presence-check.yml) on `main`. This makes zero provider requests. Do not run the provider refresh, one-click pipeline, final gate, export-resume or Excel export yet.

After it finishes, report the two booleans (PRESENT/MISSING), not the secret values. The next technical work is to implement and test the shared atomic request ledger and full-run budget reservation; then correct the December date validator and rebuild the exact 533-fixture current MI generation. The first user-facing workbook target is the analysis-only current-MI report; V1.6 production recovery continues separately.


## 15. Recurring-task configuration refreshed — 11 December 2026

The three ChatGPT task automations have been rechecked after updating their saved prompts. All three are currently enabled:

| Task | Role | Verified next run (Africa/Johannesburg) | State |
|---|---|---:|---|
| Oracle OMI Build & Forecast V3 | Single-writer build/remediation; must maintain the living handover after every run | 19:00 | ENABLED |
| Oracle Signal & Forecast Validation V3 | Independent read-only validation | 19:20 | ENABLED |
| Oracle Master OMI Artifact QA V3 | Independent read-only artifact QA | 19:40 | ENABLED |

The build task prompt has been refreshed to prioritize a current analysis-only OMI report with updated Market Intelligence CURRENT data, while keeping V1.6 production certification separate. It now explicitly updates this handover and `MASTER_OMI_START_HERE.md` after every scheduled run/material change. The validation and QA tasks remain read-only and now read the always-on prompt and living handover first.

**Manual user action remains limited to one safe check:** run the secret-presence diagnostic on `main`. No provider refresh or OMI export should be launched until the shared request ledger, exact-generation data and other gates pass.

Latest verified main HEAD before this handover update: `9fbeba642c06d06786699160621d19aa42485ea8` (11 Dec 2026 16:40:02 UTC). Recheck live main before relying on this SHA in any later session.


## 15. Safe secret-check UI remediation — 11 December 2026

The user opened the diagnostic workflow page and reported that clicking to run it did not show a form. Screenshot showed the workflow page with the green **Run workflow** button and an empty run history (`0 workflow runs`). This means no dispatch was submitted.

Live check confirmed the workflow exists on `main` and GitHub reports it as `active`. The workflow definition was then amended to add a required boolean input:
- Input: `confirm_safe_check`
- Description: confirms that the workflow only checks secret presence and makes zero provider API calls.
- Default: `false`; the user must explicitly tick it.
- The workflow exits unless the confirmation is `true`.
- It still prints only PRESENT/MISSING and makes zero provider API calls / consumes zero FootyStats quota.

Updated workflow: [Oracle Safe Secret Presence Check (No Provider Calls)](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-secrets-presence-check.yml)

Commit: `cfc7d6db547ec5b1ff8c321f85419cd5da3fdfe6`.

Post-update verification:
- GitHub workflow API: state `active`.
- Updated YAML present on `main`, blob SHA `01f98820c4b8f8309463649f509ad735a28ea5ce`.
- No run exists yet. User must still dispatch it manually.

**Exact user steps:** refresh the page (Ctrl+F5), click the green **Run workflow** button, select `main`, tick `confirm_safe_check`, then click the dropdown's green **Run workflow** button. If the form still does not open, use a private/incognito window or disable browser extensions affecting GitHub scripts, then reload the same workflow page. Do not run any provider workflow.

This UI configuration change does not verify that either secret is present; only the completed workflow result can do that.


## Scheduled single-writer checkpoint — 11 December 2026, 18:56 SAST (16:56 UTC)

This entry records a fresh live-state check. No provider workflow, child producer, final gate or export was dispatched. No provider API calls or quota were used by this run.

### Live repository and locked cohort

- Repository boundary respected: `dtnzv5by8c-ship-it/oracle-validation-learning` only.
- Live `main` HEAD: `515e435c06a5a3fb6e62a2876d72228501c5ea7c`, commit time 16:56:00 UTC, message: “Clarify secret-check workflow confirmation input”. This supersedes earlier checkpoint SHAs for current-main references.
- Locked config remains `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 UTC inclusive, 50 governed leagues, configured API request ceiling 500. Config blob: `a47a88a34513cee3abc74eb0bb9bafd797c9ba57`.
- Current fixture manifest blob: `9d7018fadc78bfb97483e8b8bc8c8bf209d6478a`; spine blob: `03489e661c17fd55fdc6ce65c235afe139f4d071`. Manifest still records 533 rows / 533 unique provider Fixture IDs, 39 fixture-bearing season IDs, generated `2026-12-04T22:31:22.951470Z`, 317 requests under its historical per-run ceiling of 500.
- At this checkpoint the manifest is approximately 162 hours 25 minutes old, far beyond the 60-minute freshness gate. It is not a current refresh. Its lifecycle/status fields include incomplete records; requalify all 533 locked IDs rather than assuming all are valid upcoming fixtures.
- No new current-generation fixture-ID-set hash or fresh MI manifest was found. The old 565-row reconciliation remains mismatched by 32 out-of-scope IDs; do not subset or silently reuse it.

### PR and workflow state

- Open PRs rechecked: #83 draft (head `13747a05253c82c8816df3a573c30ee364d03fac`); #81 draft/dirty (head `c2ca07e9e67dd247c68dec2e1439025ff04f45f8`); #31 draft research branch, now 2,639 commits / 1,011 files per the prior live review and not a merge shortcut. Other older open PRs remain research/legacy work; no PR was merged or modified in this run.
- Latest run on current main: [48808057589 duplicate reconciliation](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48808057589), GitHub conclusion success but actual JSON decision remains `BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH` (533 locked vs 565 source). Artifact metadata: [16534029395](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48808057589/artifacts/16534029395).
- [48807825986 V1.6 integration readiness](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48807825986) concluded technically successful, but actual decision remains `BLOCKED_MISSING_OR_INADMISSIBLE_PUBLIC_EVIDENCE`; no authentic public V1.6 engine or admissible same-generation ledger.
- [48751288072 live fixture validation](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48751288072) is not December evidence: its workflow YAML on main still hard-codes 7–21 November 2026 and it reports zero usable live-window fixtures / 50 data-gated leagues.
- [48709871448 freshness watchdog](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48709871448) confirmed stale source and explicit refresh requirement.
- Latest run/artifact listing shows no newer controlled XLSX release. The latest known workbook remains the stale 6 December N1 artifact; it is not the repaired live workbook and must not be certified.
- Safe secret workflow YAML is present on main (blob `01f98820c4b8f8309463649f509ad735a28ea5ce`) with required `confirm_safe_check` boolean. No run of that diagnostic appears in the latest run list. Secret presence remains UNKNOWN; do not infer PRESENT or request secret values.

### Budget, missing sources and production status

- `config/footystats_shared_rolling_budget.json` is absent on live main (404). No atomic shared rolling-60-minute ledger, cross-caller reservation, or race-safe 500-attempt orchestrator reservation is certified. Historical 317/500 is a December 4 per-run count only; it is not rolling-hour availability. All provider calls remain gated OFF.
- Seven required League Form / Team O1.5 artefacts remain absent from main: `current_roster.csv`, `current_roster_manifest.csv`, `current_fixture_match_history.csv`, `current_fixture_match_manifest.csv`, `season_league_map.csv`, `two_year_scorelines.csv`, `two_year_history_manifest.csv`.
- Season archives 16708 (Uruguay) and 17326 (Australia A-League) remain missing as complete two-year histories. Library evidence is partial selected-fixture samples only (8 and 5 records); Run64 archive has 126 seasons but neither target. Do not use those samples as complete history.
- The canonical foundation/decrypted CI workbook hash discrepancy remains unresolved (`84f557...` vs `9a02da...`). The passphrase-presence diagnostic has not run.
- Analysis-only output remains the priority and does not require V1.6, but source freshness, exact 533-ID lifecycle reconciliation, complete current MI/form/H2H and workbook identity/export QA gates are not met. No current XLSX was independently QA-passed. V1.6-dependent fields remain blocked; no production/betting label is allowed.

### ChatGPT task state and actions

- The 11 December saved handover records all three tasks enabled at :00 / :20 / :40 SAST. Direct task-state lookup by the stored IDs returned NOT_FOUND in this run, so current live enablement and run histories could not be independently re-confirmed through the automation connector. Do not claim fresh verification; recheck from the task control surface on the next run.
- Fixed this run: refreshed the live main/config/manifest/spine/workflow/PR/run/artifact checks and appended this evidence checkpoint. No code, production logic, workbook or provider state was changed.
- Remaining blockers unchanged: shared ledger and reservation; date-parameterized 50-league validator; 533-vs-565 reconciliation/lifecycle; seven source artefacts/two complete seasons; canonical binary/passphrase check; current analysis-only XLSX build and independent QA; authentic V1.6 engine/ledger for production.
- Exact next action: implement and regression-test the atomic shared rolling-hour budget ledger and full-run reservation on a controlled PR, while independently repairing the validator to accept the locked config dates. Keep provider calls disabled until every caller is guarded and the reservation is certified. User action still required only for the safe secret-presence workflow dispatch on main (tick `confirm_safe_check`); no secret values should be shared.


## 16. Safe secret diagnostic — final result and GUI workaround (11 December 2026, 19:29 SAST)

This section supersedes earlier instructions stating that the user still needs to run the secret diagnostic manually.

### Root cause and correction history

1. User's screenshots showed the GitHub Actions workflow page with the green Run workflow button but no dropdown/form and zero workflow runs. The YAML was present on the default `main` branch and GitHub reported the workflow active. This indicates a non-responsive GitHub web UI, not a missing `workflow_dispatch` trigger. GitHub's current documentation confirms manual runs are supported through the Actions UI, GitHub CLI or REST API; recent GitHub Community discussion dated 10 December 2026 describes the same unresponsive Run workflow dropdown.
2. Added a restricted `push` trigger for the exact path `.github/ORACLE_SAFE_SECRET_CHECK_TRIGGER` to bypass the UI. The manual workflow_dispatch path remains available with explicit `confirm_safe_check=true`.
3. First fallback run `48836574573` failed because the workflow did not check out the repository before looking for the marker file. This was a workflow implementation defect, not a secret/configuration failure.
4. Added `actions/checkout@v4` and reran using the marker path. The second run completed successfully.

### Verified successful result

- [Successful run #48836676716](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48836676716)
- Event: `push` on `main`.
- Head commit: `38b4abfb3b694f08bd5edd7b3c3d1f017af06def`.
- Run conclusion: `success`.
- Job: `verify-secret-presence`, completed successfully.
- `FOOTYSTATS_API_KEY`: **PRESENT** (environment variable non-empty).
- `MASTER_OMI_CANONICAL_PASSPHRASE`: **PRESENT** (environment variable non-empty).
- `provider_api_calls=0`; `quota_used=0`; `secret_values_printed=false`.
- Secret values were masked by GitHub and were not exposed in output.

This proves both repository secrets are configured and non-empty. It does not prove the API key is currently valid at FootyStats or reveal remaining account quota.

### Current operator action

**No further manual workflow action is required for secret presence.** The button/UI issue has been bypassed. A future re-check can be triggered safely by changing the content of `.github/ORACLE_SAFE_SECRET_CHECK_TRIGGER` while retaining the exact first line `RUN_SAFE_SECRET_CHECK=1`; the push trigger is restricted to that marker path on `main`. Do not run any provider refresh as part of this check.

The main outstanding work is unchanged: implement/certify the shared atomic FootyStats budget ledger and full-run reservation; correct the November date-window validator; rebuild the exact current 533-fixture source/MI generation; recover or honestly mark the seven derivation inputs and season histories; reconcile workbook hashes; then deliver and independently QA the analysis-only XLSX. V1.6 production recovery remains separate.


## 17. 50-League validator reporting-window remediation — 11 December 2026

### Defect addressed

The existing .github/workflows/oracle-50-league-live-fixture-source-validation.yml passed hard-coded 2026-11-07 / 2026-11-21 values to a validator whose target must follow the locked Master OMI reporting-period config. A successful run using those November dates was not valid evidence for the locked December cohort.

### Remediation staged for review

- **PR #84 — [Fix 50-league source validator reporting-window contract](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/84)**
  Base: research/oracle-50-league-readiness-audit. The validator resolves the locked report window from the authoritative config; it removes the November defaults and fails closed for missing/unreadable/unlocked/invalid/reversed configuration, incomplete date pairs, or explicit dispatch dates that do not exactly match the locked report period. The output records report_period_id and whether the window came from the locked config or manual dispatch.

- **PR #85 — [Wire 50-league validator workflow to locked OMI reporting dates](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/85)**
  Base: main. The workflow adds explicit window_start / window_end inputs for manual runs and checks out the authoritative main reporting-period config for scheduled runs. It runs the six-case reporting-window regression suite before any OpenFoot source request. The old November date constants are removed.

### Validation and safety state

- Six resolver scenarios were exercised locally: locked-config schedule path; exact dispatch match; wrong-cohort rejection; incomplete input-pair rejection; reversed-window rejection; and unlocked-config rejection.
- Six corresponding regression tests are committed in PR #84. GitHub Actions CI has not yet been observed for these PRs; keep both PRs draft until the changes are merged in dependency order and the test step passes.
- PR #84 compares as 3 commits ahead / 0 behind its research-branch base. PR #85 compares as 1 commit ahead / 0 behind main. PR #85 depends on PR #84 landing in the research branch first.
- No OpenFoot request, FootyStats request, provider refresh, one-click pipeline, final gate or Excel export was dispatched during this remediation. No FootyStats quota was consumed.
- No workbook, Market Intelligence A:ET, CURRENT schema, or Oracle V1.6 production logic was changed.

### Next action

1. Review and merge PR #84 into research/oracle-50-league-readiness-audit only after its regression checks pass.
2. Then merge PR #85 into main; it requires the validator code to be present on the checked-out research branch.
3. Inspect the first post-merge scheduled validator output and confirm its report_period_id, window_start and window_end match the locked Master OMI config. A technically complete 50-row league board is source-validation evidence only; it is not a workbook release pass.
4. Keep all FootyStats/API-producing and workbook-export workflows disabled until the shared atomic rolling-hour budget ledger, exact current cohort and all export gates pass.

No user-side workflow dispatch is required at this point. If manually dispatching after both PRs merge, use the exact locked dates 2026-12-04 and 2026-12-16; any other window is rejected unless the authoritative report-period config has first been formally updated.

## 18. Canonical V2.1.2 encrypted payload hash verification — 11 December 2026, 19:48 SAST

### Verified canonical versions

- Library copy `Oracle_Master_OMI_Report_FINAL_14Nov2026_FOOTYSTATS_APPENDED_ET_FIXED.xlsx` was materialized and SHA-256 verified as `84f557fdc297169a47a66458ba6ea9421ae94d003f71e7b55ccc96fbcd1761f1`, exactly matching the 14 November foundation record.
- Library copy `Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_15Nov2026.xlsx` was materialized and SHA-256 verified as `781bfba120751e1a5995f762729639e1cc3b7317c4e44aa42dc5c77eae152c19`, matching its separate description-complete template record.
- The V2.1.2 canonical CI payload is a distinct version: `ci/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx.gpg`. The V2.1.2 template pointer records expected whole-workbook SHA-256 `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e` and A:ET surface hash `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`.

### Safe CI verification

- Added `.github/workflows/oracle-canonical-payload-diagnostic.yml` with manual and restricted marker-path triggers. It decrypts only into GitHub runner temporary storage, verifies XLSX ZIP integrity and exact SHA-256, deletes the plaintext on exit, and does not upload or publish the workbook.
- Clean verification: [Run 48840255313 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48840255313). Decrypted SHA-256 exactly matched `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`; size 4,800,304 bytes; ZIP integrity PASS; provider API calls 0; FootyStats quota used 0; plaintext published false.
- An initial diagnostic run (48839920293) had shell-summary quoting warnings despite the exact hash gate passing. The quoting was corrected in workflow commit `15697c95a38c4969154ac6c57428a6a355ea6efc`; the clean rerun above has no `command not found` output.
- Result: the apparent `84f557...` vs `9a02da...` mismatch is explained by different named/template versions. The 14 November foundation and 15 November description-complete template are not the V2.1.2 encrypted CI canonical. The CI canonical payload hash is now verified.
- Scope limitation: this diagnostic did not recalculate the cell-level A:ET surface hash; it verified the exact complete encrypted canonical binary and ZIP structure. Keep the direct A:ET candidate-vs-canonical comparison in the actual workbook export QA gate.

## 19. Project Oracle scheduled-task state corrected — 11 December 2026, 19:49 SAST

The saved automation state was rechecked through the task control service. The earlier handover statement that all three tasks were enabled was stale: Build V3 and Artifact QA V3 were actually paused. Both have now been re-enabled and all three were rechecked active.

| Task | Role | Verified next run (Africa/Johannesburg) | State |
|---|---|---:|---|
| Oracle OMI Build & Forecast V3 | Single-writer build/remediation and living-handover writer | 20:00 | ENABLED |
| Oracle Signal & Forecast Validation V3 | Independent read-only validation | 20:20 | ENABLED |
| Oracle Master OMI Artifact QA V3 | Independent read-only workbook/artifact QA | 20:40 | ENABLED |

Re-enabling schedules does not mean a provider workflow has run or that the report is released. The build task remains bound by the shared-budget hard gate; validation and QA remain read-only. Latest recorded prior runs are 3 Dec for Build, 11 Dec 17:27 UTC for Signal Validation, and 16 Nov for Artifact QA. The newly enabled tasks have not yet produced a new run in this checkpoint.

## 20. Current continuation decision — 11 December 2026, 19:49 SAST

- Safe secret check: PASS; both required secrets present, no values exposed.
- V2.1.2 canonical payload SHA and XLSX ZIP integrity: PASS; distinct foundation/template hashes clarified.
- 50-league validator date defect: PR #84 and PR #85 are still draft. Six resolver behavior tests passed in a local test harness; committed GitHub CI has not yet been observed. PR #84 must land in the research base before PR #85 is merged to main.
- Shared FootyStats rolling-hour ledger/reservation: NOT IMPLEMENTED / NOT CERTIFIED. Keep provider calls OFF; do not dispatch refresh or one-click OMI pipeline.
- Current 533-fixture source: still stale under the 60-minute rule; old 565-row source mismatch remains unresolved.
- Seven derivation files, complete season archives 16708 and 17326, and the fresh controlled analysis-only XLSX remain outstanding. No actual 4–16 Dec XLSX has passed independent QA.
- No workflow, provider, spend, workbook or Oracle V1.6 production changes were made beyond the two validator draft PRs, the read-only canonical diagnostic, and task re-enablement.
- **Manual user action now:** none. Do not dispatch any provider refresh, one-click pipeline, final gate, resume-export or Excel export. Continue offline source/budget remediation and wait for the technical gates, not a user-triggered workflow, to be ready.

## 18. Three-lane hourly automation restored — 11 December 2026

All three Project Oracle tasks were updated and independently re-read from the Automations registry. They are enabled and use Africa/Johannesburg timezone with an hourly RRULE staggered at 20-minute intervals:

| Lane | Task | State | Hourly slot | Next scheduled run (SAST) |
|---|---|---|---|---|
| Single writer | Oracle OMI Build & Forecast V3 | ENABLED | :00 | 20:00 |
| Independent validation | Oracle Signal & Forecast Validation V3 | ENABLED | :20 | 20:20 |
| Artifact QA | Oracle Master OMI Artifact QA V3 | ENABLED | :40 | 20:40 |

Task IDs:
- Build: Automation_6aa2d1acda8c819189ebefc3238db39f
- Signal validation: Automation_a28a323f81f0819184d0c1facf5474c5
- Artifact QA: 6af78f88b3948191b916dcae39ecece8

Prompt controls refreshed:
- Build lane is the only writer. It must make safe, non-duplicative progress, handle PR #84 then PR #85 in dependency order only after CI passes, update this handover and START HERE after material build runs, and deliver the analysis-only OMI workbook without waiting for V1.6 recovery.
- Signal lane is read-only; it independently checks repository state, source identity/chronology/freshness, CI, PRs and actual gate artifacts. It may not dispatch workflows or alter files.
- Artifact QA lane is read-only; it independently inspects a newly produced actual XLSX and returns NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED as an expected completed audit when no new workbook exists.

Provider protection remains unchanged: no FootyStats/OpenFoot/API calls, provider workflows, one-click pipeline, final gate or Excel export until the shared race-safe 1,500-attempt rolling-hour ledger/reservation is implemented and independently certified (1,350 operating target; 150 reserve; all retries/pages/concurrent callers counted; full run reservation acquired before dispatch).

These schedules improve continuous execution and independent checking; they do not themselves certify the report. The report remains blocked until a fresh same-generation 533-ID analysis-only XLSX passes independent workbook QA. V1.6 production/betting certification remains a separate gate.


## 21. Build-lane checkpoint — 11 December 2026, 20:00 SAST / 18:00 UTC

### Live control-plane state
- Live `main` at checkpoint: `cad23fa8928a097db9fedecf8e13aadd7fa626e1`. Locked config re-read from `config/master_omi_reporting_period.json`: `OMI-2026-12-04_2026-12-16`, exact UTC inclusive 2026-12-04 through 2026-12-16, 50 governed leagues, API run ceiling 500.
- The current governed fixture file `data/fixtures/governed_50league_current.csv` contains 533 data rows / 533 unique `fixture_id` values (Git blob SHA `03489e661c17fd55fdc6ce65c235afe139f4d071`). Its paired `data/fixtures/governed_50league_current_manifest.json` (Git blob SHA `9d7018fadc78bfb97483e8b8bc8c8bf209d6478a`) records 533 IDs, 50 leagues, generation `2026-12-04T22:31:22.951470Z`, and prior run usage 317/500. At 2026-12-11 18:00 UTC it is approximately 6 days 19 hours 29 minutes old and fails the 60-minute freshness rule. The manifest does not publish a 533-ID set SHA-256.
- The older 565-row reconciliation CSV (Git blob SHA `4f38c6d0ccdf9c885b04447958cf23b1f7f63fbf`) was directly compared by exact `fixture_id`: all 533 target IDs are present in the 565 set; exactly 32 IDs are old-generation-only. They are not duplicates and are not silently discarded. IDs: `8764013, 8553123, 8620632, 8620545, 8620635, 8560612, 8568633, 8550433, 8583494, 8572853, 8572659, 8620551, 8623383, 8411792, 8573975, 8579415, 8565790, 8547800, 8551219, 8551220, 8551436, 8551462, 8551407, 8551413, 8550427, 8572451, 8614431, 8544955, 8548719, 8566218, 8570385, 8581415`.
- The old 565-row reconciliation generation is dated 2026-12-03 15:59:44 UTC; the later 533-row locked-cohort file is the correct target membership, but it is stale. Current-source freshness and generation provenance remain blocked pending a newly authorised, budget-safe source generation.

### PRs and CI
- PR #84 remains open/draft, base `research/oracle-50-league-readiness-audit`, head `1973e726d52a6d43e0ebe4ed1c942c4133cd0c34`. Targeted locked-window contract workflow Run [48839338743](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48839338743) passed. The broader H2H Exact-ID Join Tests Run [48839338715](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48839338715) failed because its archive manifest lookup found zero pinned `ingestion_manifest.json` files; no archive match rows or season mappings loaded. This is a real evidence blocker, so #84 was not merged.
- PR #85 remains open/draft, base `main`, head `9b756de9bceb511117facb9bc645134dd49439ab`. Its diff correctly adds explicit date inputs, checks out the locked main config, runs the resolver suite before OpenFoot, and removes the November constants. No green CI on this exact PR head was established. Dependency on #84 remains unmet; #85 was not merged.
- Auxiliary branch `fix/oracle-50-league-validator-workflow-window-20261211-v2` exposed a stale test assertion expecting the old workflow step label `Validate OpenFoot API access`, while the actual step is `Validate 50 governed league fixture sources`. Corrected that assertion only on the auxiliary branch (commit `bbd0608324028d6cf1737f45da59025e65988ef7`); its follow-up CI was still running at checkpoint. This is not a merge and does not change main, #84, #85, workbook data or provider logic.
- Main's read-only diagnostic Run [48842289123](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48842289123) succeeded. No post-merge locked-window validator output exists.

### Budget, sources and workbook
- Provider requests made by this build-lane run: **0**. The historical 533-row source manifest records 317/500 attempts from its earlier 4 Dec run; that is historical usage, not a current rolling-hour ledger.
- Shared atomic/race-safe 1,500-attempt rolling-60-minute ledger with 1,350 operating target, 150 reserve, and full 500-attempt pre-child reservation remains **NOT IMPLEMENTED / NOT INDEPENDENTLY CERTIFIED**. The passing request-budget/queue contract runs are not proof of a real shared atomic ledger. No provider/API workflow, child, one-click pipeline, final gate or Excel export was dispatched.
- The seven required League Form / Team O1.5 files remain absent from the last verified main tree and were not located by this Library search: `current_roster.csv`, `current_roster_manifest.csv`, `current_fixture_match_history.csv`, `current_fixture_match_manifest.csv`, `season_league_map.csv`, `two_year_scorelines.csv`, `two_year_history_manifest.csv`.
- Complete two-year archives for FootyStats seasons 16708 (Uruguay) and 17326 (Australia A-League) remain unverified; selected-fixture fragments are not substitutes.
- Library search found prior OMI N3/N4/N5 and review-copy workbooks for this period, but these are dated prior snapshots/review material, not a fresh controlled export for this run. No new XLSX has passed independent current-artifact QA. Workbook delivery remains **BLOCKED**; no sandbox or artifact link is asserted.
- Canonical binary identity clarification remains: 14 Nov foundation SHA-256 `84f557fdc297169a47a66458ba6ea9421ae94d003f71e7b55ccc96fbcd1761f1`, 15 Nov description-complete template SHA-256 `781bfba120751e1a5995f762729639e1cc3b7317c4e44aa42dc5c77eae152c19`, and V2.1.2 encrypted canonical payload SHA-256 `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e` are distinct approved assets, not a single-file hash mismatch. Direct A:ET comparison remains mandatory on the actual candidate export.
- Oracle V1.6 engine/current exact-cohort prediction ledger remain unavailable; V1.6-dependent fields stay explicitly UNAVAILABLE/BLOCKED. No production or betting eligibility.

### Automation and next action
- Live automation registry confirms Build V3 enabled/active at :00, Signal Validation V3 enabled/active at :20, Artifact QA V3 enabled/active at :40 (Africa/Johannesburg). They remain respectively single-writer, read-only and read-only. No automation schedule changes made in this run.
- Completed this run: re-read locked config and live main; rechecked PRs and workflow state; exact-ID 533-vs-565 reconciliation identified and enumerated all 32 old-only IDs; repaired one auxiliary workflow-test assertion without merging; searched Library for the seven datasets, season archives and candidate workbooks.
- Outstanding blockers: stale current fixture generation; missing shared atomic budget guard; unresolved seven datasets and complete 16708/17326 histories; H2H archive manifest/mapping gap; PR #84 broader CI failure; PR #85 dependency and CI; no fresh independently QA-passed XLSX; V1.6 remains blocked.
- Next action: continue offline remediation of the shared budget control and missing archive/manifest mapping; clear PR #84's broader CI blocker and verify its complete checks; then merge #84 into research only after green checks, validate #85 on its exact head and merge to main only after dependency and green checks. Obtain a newly authorised fresh 533-ID generation only after budget certification, then build and independently QA the analysis-only XLSX. **No user action is required now.**


## 22. CI follow-up — 11 December 2026, 20:01 SAST / 18:01 UTC
- Follow-up to Section 21: auxiliary branch `fix/oracle-50-league-validator-workflow-window-20261211-v2` test-label correction completed CI successfully: [Run 48842796717](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48842796717), commit `bbd0608324028d6cf1737f45da59025e65988ef7`. This is PR #88's auxiliary branch, not PR #85; it does not satisfy #85's exact-head CI requirement or #84's broader H2H archive-manifest blocker.
- Live main rechecked after the Section 21 documentation commits: `74bc22df97687fa3829dacf7af3e3ae142ce6a23`. The preceding code/evidence baseline remains `cad23fa8928a097db9fedecf8e13aadd7fa626e1`; the subsequent commits are documentation-only.
- No provider calls, source refresh, workbook export or merge occurred. The three automation states remain enabled/active as verified immediately before this checkpoint.

## 23. Locked-date validator merged; shared provider serialization under review — 11 December 2026, 20:07 SAST / 18:07 UTC

### 50-league date-window defect: corrected and merged

The hard-coded November window has now been removed from the validator and the GitHub workflow has been updated to use the locked report-period config.

- **PR #87** — [Fix 50-league validator to use the locked OMI report window](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/87) — merged to `research/oracle-50-league-readiness-audit` as `b24bd2e960f5dd108acbf45749b86f8be2ba3510`.
- Offline validator diagnostic [Run 48842289123](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48842289123) passed. Python compile passed; all six date-window regression tests passed: locked config, exact dispatch dates, wrong cohort, half-supplied inputs, reversed period and unlocked config.
- **PR #90** — [Wire 50-league source validation to the locked OMI date window](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/90) — merged to `main` as `41e8a380e5ff77606fa4ed6082bf97bd0393e77e`.
- Workflow contract CI [Run 48843276744](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48843276744) passed all five checks: required manual date pair, authoritative `main` config checkout, exact date pass-through, tests before OpenFoot validation and no hard-coded 7–21 November dates.
- Current locked config remains `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 UTC inclusive, 50 leagues, 533 original Fixture IDs. The workflow validator still needs a real post-merge output for the locked period; its code-level tests are not a current source refresh or report release.
- Superseded PRs #84, #85 and #88 have been closed. PR #87 and #90 are merged; no force merge was used.

### FootyStats provider queue: serialization prerequisite only

- **PR #91** — [Serialize all FootyStats workflows through one provider queue](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/91) — draft, not merged.
- All nine direct FootyStats workflows have been checked on its branch for the same job-level concurrency group `oracle-footystats-global-budget`, `cancel-in-progress: false`, `queue: max`, and the existing fail-closed `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'` condition.
- Offline contract [Run 48843738593](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48843738593) ran 20 orchestration/queue tests; all 20 passed.
- The branch adds a design contract at `docs/master_omi/reliability/FOOTYSTATS_GLOBAL_BUDGET_DESIGN_2026-12-11.md`. The existing old prototype uses a different 1,800/300 policy and runner-local lock, and is not valid for a shared cross-runner limit.
- **Critical distinction:** a common concurrency queue only serializes workflows. It does not count HTTP attempts, maintain a rolling 60-minute usage ledger, reserve quota atomically, propagate/settle run reservations, or recover conservatively after runner failure. PR #91 deliberately does not claim to implement those functions.
- PRs #86 and #89 were superseded by #91 and closed. PR #91 remains draft pending independent review; the full shared ledger/client/atomic reservation is still NOT IMPLEMENTED / NOT CERTIFIED.
- All nine direct provider jobs remain gated OFF. No FootyStats/OpenFoot calls, paid spend, source refresh, one-click pipeline, final gate or Excel export occurred in this cycle. Do not enable the guard variable or manually dispatch a provider child.

### Automation state recheck

- Build V3 ran at its 20:00 SAST slot; latest output was recorded at `2026-12-11T18:03:57Z` and correctly reported the OMI release blocked. Its live registry state was subsequently found paused (`is_enabled=false`) even though its next schedule remains listed. Re-enable and recheck it; do not describe this task as active until the registry confirms.
- Signal Validation V3 is enabled at :20 SAST. Its latest independent run remains the 19:18 SAST audit, which confirmed exact 533-ID parity of the current MI CSV with the locked spine (its source remains stale).
- Artifact QA V3 is enabled at :40 SAST. Its latest audit at 19:41 SAST found `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED`.
- Re-enabling a schedule does not create a fresh source generation or report artifact. Each lane's next run must be independently checked for completed status and actual evidence.

### Current release decision and next action

- **OMI release remains BLOCKED.** Current 533-fixture source snapshot is still stale beyond the 60-minute SLA; the separate 565-row reconciliation generation still has 32 old-only IDs; the shared atomic 1,500/1,350/150 rolling-hour budget ledger and full 500-attempt pre-child reservation are not built; seven League Form / Team O1.5 source files and complete two-year seasons 16708/17326 are not recovered; no fresh controlled XLSX exists or passed independent artifact QA.
- The validation audit did establish exact 533/533 MI CSV-to-spine membership and a fixture-ID set hash, but this is membership parity only, not freshness or semantic/source release certification. Keep the old 565 reconciliation exception separate.
- Canonical binary verification remains PASS: safe Run 48840255313 confirmed the encrypted V2.1.2 CI workbook SHA `9a02da...` and ZIP integrity. The 14-Nov foundation (`84f557...`) and 15-Nov template (`781bf...`) are distinct assets. Direct candidate-vs-canonical A:ET cell comparison is still required on a real candidate export.
- Authentic V1.6 engine and strict provenance-complete production ledger remain unavailable. Continue the analysis-only delivery separately; do not recreate or label a replacement as V1.6.
- **No manual workflow is required from the user now.** Do not dispatch provider workflows, one-click pipeline, final gate, resume-export or Excel export until the shared quota ledger/reservations and exact current-data/workbook gates are independently PASS.
- Next: complete and review PR #91 as serialization prerequisite; implement the real durable shared ledger/client/reservation with all-caller request routing and race/crash/retry/429 tests; recover source archives; produce a new exact-period generation only after budget certification; then create and independently QA the analysis-only workbook.

## 24. Shared provider queue merged; exact CURRENT MI membership clarified — 11 December 2026, 20:12 SAST / 18:12 UTC

### Provider workflow serialization: merged, quota ledger still outstanding

- PR #92 — [Serialize all FootyStats workflows through one provider queue](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/92) — merged to `main` as `4a637f873a63cb456d95de4c2c6eb0b4f8bd5903`.
- CI [Run 48844615743](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48844615743) passed the offline orchestration and provider-queue contract; all 20 tests passed.
- Direct inspection of all nine workflow files on the merged branch confirmed the same `oracle-footystats-global-budget` group, `queue: max`, `cancel-in-progress: false`, and continued fail-closed variable guard.
- PRs #86, #89 and #91 were superseded and closed. PR #92 is merged.
- The common queue is a serialization control only. It does not create a durable rolling-60-minute usage ledger, count request attempts, provide atomic quota reservations, settle actuals, handle runner-crash lease recovery, or reserve the full 500-attempt one-click run. No quota gate has been activated; all provider jobs remain OFF.

### Independent validation finding: current MI is 533/533 exact IDs

The independent Signal & Forecast Validation V3 run recorded at 19:18 SAST identified a material distinction that corrects the earlier 533-versus-565 narrative:

- Governed fixture spine: 533 rows, 533 unique Fixture IDs; sorted unique ID set SHA-256 `a135d8301e52feec2747090f259f79a867915ecf2f768e7b78fcd64a338f4a3b`.
- Current FootyStats Market Intelligence CSV: 533 rows and 533 exact Fixture IDs; zero missing or additional IDs; its sorted unique ID set hash matches the spine exactly.
- This is exact membership parity for the **current MI CSV**, not proof of source freshness or semantic validity for all fields.
- The separate legacy 565-row reconciliation generation is a different file; it contains all 533 target IDs plus 32 old-generation-only IDs. Those 32 IDs remain explicitly out-of-scope in that legacy file. Do not treat the legacy mismatch as a mismatch in the current MI CSV.
- The locked 533-row manifest and current MI snapshot were generated/retrieved on 4 December 2026. At the 11 December validation time the source was approximately 162.78 hours old, far beyond the 60-minute freshness gate.
- The independent audit counted 276 past scheduled kickoffs; provider statuses were 524 incomplete and nine suspended. It did not infer that past-kickoff fixtures had completed results.
- Last-5 form status was recorded as `VERIFIED_PRE_KICKOFF` for 533/533. H2H was verified pre-kickoff for 417/533; 116/533 were explicitly unavailable. The auditor inspected 41,574 source retrieval timestamp cells; no missing or at/after-kickoff timestamps were reported.
- These are useful provenance and membership results from the existing snapshot, but they do not make the snapshot fresh or create an approved current source generation. Actual results/settlement remain a separate post-match lane.

### Build automation state corrected again

- Build & Forecast V3 was re-enabled after the 20:00 SAST single-writer run had completed and the live registry showed it paused. Current registry check now reports it enabled, with next run at 21:00 SAST.
- Signal Validation V3 and Artifact QA V3 remain enabled at :20 and :40 SAST. All three tasks are currently enabled; their latest recorded runs still need to be distinguished from their next scheduled run.
- Build prompt has been updated with the merged validator, the merged queue prerequisite and explicit instruction that queue serialization is not the quota ledger.

### Current release gates

- **PASS:** safe secret presence (Run 48836676716); V2.1.2 encrypted canonical payload SHA and ZIP integrity (Run 48840255313); validator date resolver tests (Run 48842289123, six tests); validator workflow contract tests (Run 48843276744, five tests); provider queue contract tests (Run 48844615743, 20 tests); current MI CSV exact 533-ID membership parity (independent Validation V3 audit).
- **NOT PASS:** fresh exact-cohort generation (60-minute SLA); actual fixture lifecycle/status requalification for 276 past kickoffs; shared atomic 1,500/1,350/150 rolling-hour budget and full 500-attempt reservation; seven derivation files and full seasons 16708/17326; actual fresh controlled XLSX; direct A:ET cell-by-cell candidate comparison; independent artifact QA; authentic V1.6 engine and same-generation admissible production ledger.
- The shared concurrency queue being merged is not permission to run any provider workflow. Do not set `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE=true` or dispatch provider, one-click, final-gate or export jobs until the actual ledger/client/reservation and all data/workbook gates pass.
- **User action:** none now. Do not ask the user to run a provider or export workflow. Continue offline build/remediation and authorized source recovery.



## 25. Single-writer continuation — 11 December 2026, 21:02 SAST / 19:02 UTC

### Live source-of-truth recheck
- Live main observed at 292baa097f998550226bab1738346f16b2622616 (commit message: Mark provider serialization merged while keeping ledger gate blocked).
- Locked config config/master_omi_reporting_period.json is unchanged; Git blob SHA a47a88a34513cee3abc74eb0bb9bafd797c9ba57. Period remains OMI-2026-12-04_2026-12-16, 4–16 December 2026 UTC inclusive, 50 governed leagues, 533 original exact Fixture IDs, 500 maximum attempts per authorised run.
- Current manifest: data/fixtures/governed_50league_current_manifest.json; Git blob SHA 9d7018fadc78bfb97483e8b8bc8c8bf209d6478a; generated 2026-12-04T22:31:22Z; 533 rows / 533 unique Fixture IDs. At this checkpoint its age is approximately 164.52 hours, versus the 60-minute freshness ceiling: FAIL.
- Previously independently verified sorted exact Fixture-ID set SHA-256 remains a135d8301e52feec2747090f259f79a867915ecf2f768e7b78fcd64a338f4a3b. Current MI CSV membership is 533/533 against the locked spine. This is historical membership evidence only, not current freshness or lifecycle requalification.
- The separate legacy 565-row generation remains 533 shared IDs plus 32 explicit old-generation-only IDs. The IDs are not duplicates and must not be silently removed or mixed into the locked 533-row cohort.

### PR, CI and workflow status
- PR #87 is merged to the research readiness branch; validator CI Run 48842289123 passed six locked-window regression tests and compile.
- PR #90 is merged to main as 41e8a380e5ff77606fa4ed6082bf97bd0393e77e; workflow contract CI Run 48843276744 passed five tests. A real post-merge December source-validation JSON is still absent.
- PR #92 is merged to main as 4a637f873a63cb456d95de4c2c6eb0b4f8bd5903; Run 48844615743 passed 20 offline serialization/queue tests. All nine direct FootyStats workflows share the non-cancelling queue. This is not a numerical quota ledger.
- Current open draft PRs observed: #81 (CURRENT mapping / historical goal and xG repair; pending controlled export and QA) and #83 (archived pre-match MI reconciliation; 532/533 exact full identity/chronology matches, one fixture excluded for kickoff mismatch). Neither is a fresh controlled report release. No other open PR surfaced in the current Master OMI / budget searches; search scope is not a substitute for a complete GitHub Actions dashboard.
- The commit-scoped push-run lookup for current main returned no associated runs. It does not prove that no independently triggered workflow is active; no producer workflow was dispatched, rerun or cancelled in this cycle.

### Provider budget and source recovery
- Provider/API requests this build cycle: 0. No provider spend, OpenFoot or FootyStats call, workflow dispatch, export or final gate was performed.
- The merged queue remains only a serialization prerequisite. The durable shared rolling-60-minute 1,500-attempt ledger, 1,350 operating target, 150 reserve, atomic full 500-attempt pre-child reservation, per-attempt retry/page/failure accounting, reservation propagation/settlement, leases/crash recovery and race/429/retry/interruption tests remain NOT IMPLEMENTED / NOT CERTIFIED. Keep all provider paths gated OFF; do not enable FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE.
- Repeated authorised Library search for the seven exact League Form / Team O1.5 filenames did not recover any of those files. The search returned prior coverage audits and stale OMI artefacts only; no substitute dataset admitted.
- Complete two-year raw histories for seasons 16708 (Uruguay) and 17326 (Australia A-League) remain unavailable. Prior Library material documents only 8 and 5 selected-fixture fragments respectively; the known Run64 archive omitted both complete season payloads. These fragments are not full histories.
- Canonical binary discrepancy remains governed by the previously verified encrypted V2.1.2 payload check; candidate workbook A:ET direct cell/type comparison remains required on a new real export.

### Workbook, model and automation state
- No new controlled analysis-only XLSX is available or independently QA-passed. Latest independent Artifact QA result (run 7da524b4-49e4-8330-836e-503b20db4621) found NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED; workbook-level inspections were correctly not run on an unchanged stale review copy.
- 274-column CURRENT contract, formula/cached-value integrity, heading comments, provenance, supporting tabs and direct A:ET candidate equality remain unverified for a fresh current-period export. A:ET remains untouched.
- Authentic Oracle V1.6 engine/ledger remains UNAVAILABLE / BLOCKED. All V1.6-dependent fields must stay explicitly UNAVAILABLE/BLOCKED. Any eventual workbook must be labelled ANALYSIS ONLY and not production-ready or betting-eligible.
- Live automation registry check: Build & Forecast V3 enabled/active (single writer; its current scheduled execution was in progress at inspection); Signal & Forecast Validation V3 enabled/active (read-only; latest recorded audit completed); Artifact QA V3 was found paused and has now been re-enabled, confirmed active, next scheduled at 21:40 SAST. Its next run remains read-only. Other legacy Oracle/OMI tasks are paused/finished and are not part of the three governed lanes.
- No user action is required. No provider workflow or manual export should be run by the user.

### Completed in this cycle and next action
- Re-read the three mandatory continuation documents and the locked config from live main.
- Reconciled current 533-ID membership evidence against the distinct legacy 565-row set without changing the cohort.
- Re-ran authorised Library discovery for the exact missing source filenames and target season archives; no admissible complete source recovered.
- Re-enabled the paused independent Artifact QA V3 schedule; verified it is active.
- Next action: implement the actual durable shared budget/atomic reservation across every provider caller and certify it independently; in parallel continue exact-source recovery and reconcile the 533/565 generation provenance. Only after all non-V1.6 gates pass may the single-writer lane create a fresh analysis-only workbook for independent binary QA. V1.6 certification remains a separate decision.


## 26. Current live continuation and independent QA — 11 December 2026, 23:21 SAST / 21:21 UTC

This section supersedes earlier schedule, PR and data freshness statements where they conflict with the live evidence below. It records a build/validation/QA continuation cycle; it does not claim report release.

### Live repository, locked cohort and source integrity

- Authorised repository only: `dtnzv5by8c-ship-it/oracle-validation-learning`.
- Live main HEAD at the start of this cycle: `b155f18143d6a9745c118c7fc4ae64f425e5ba14` (documentation pointer update). Latest underlying code/evidence baseline referenced by the preceding build result: `292baa097f998550226bab1738346f16b2622616`.
- Locked config SHA: `a47a88a34513cee3abc74eb0bb9bafd797c9ba57`; report ID `OMI-2026-12-04_2026-12-16`; exact UTC inclusive dates 2026-12-04 through 2026-12-16; 50 governed leagues; 533 original exact provider Fixture IDs; configured per-run ceiling 500.
- Manifest SHA: `9d7018fadc78bfb97483e8b8bc8c8bf209d6478a`; generated `2026-12-04T22:31:22.951470Z`; 533 rows / 533 unique IDs; 39 season IDs with fixtures. At this checkpoint it is approximately 166.8 hours old; freshness ceiling is 60 minutes: FAIL.
- Fetched the live fixture-spine CSV and current FootyStats MI CSV directly from main and independently compared exact IDs plus identity fields:
  - Fixture spine: 533 rows / 533 unique IDs; blob SHA `03489e661c17fd55fdc6ce65c235afe139f4d071`.
  - Current MI CSV: 533 rows / 533 unique IDs; blob SHA `8aef620b1a6b1f236d45c49eef11b7f4ffabcd95`; raw CSV has 834 columns (not the workbook's 274-column CURRENT contract).
  - Missing IDs: 0; additional IDs: 0; kickoff, ordered home/away provider Team IDs, season IDs and league codes mismatches: 0.
  - This proves exact membership/identity parity for the persisted generation, not freshness or valid lifecycle status.
- Freshness watchdog [Run 48870080996](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48870080996) technically succeeded, but its actual business decision was `EXPLICIT_REFRESH_REQUIRED`, reason `stale_or_past_kickoff`, period 2026-12-04 to 2026-12-16, provider dispatch `NOT_AUTOMATIC; requires explicit authorization`. At the watchdog execution it measured age 597,740.6 seconds, 533 rows / unique IDs and 294 past kickoffs. No provider request was made.
- Prior independent current-snapshot audit recorded 524 provider statuses incomplete and 9 suspended. Past-kickoff lifecycle must be requalified from admissible current evidence; no result status was inferred.
- Keep the distinct legacy 565-row reconciliation separate: it shares the locked 533 IDs and contains 32 old-generation-only IDs. Do not call them duplicates, trim them or combine generations.

### PRs and CI — current corrected state

- PR #87 merged to research readiness branch as `b24bd2e960f5dd108acbf45749b86f8be2ba3510`; locked-window validator compile and six regression tests passed in [Run 48842289123](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48842289123).
- PR #90 merged to main as `41e8a380e5ff77606fa4ed6082bf97bd0393e77e`; five workflow-window contract tests passed in [Run 48843276744](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48843276744). The previous November hard-coded date window was removed. A real current December source-validation result remains unproven.
- PR #92 merged to main as `4a637f873a63cb456d95de4c2c6eb0b4f8bd5903`; 20 provider queue tests passed in [Run 48844615743](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48844615743). Nine provider callers are serialized through a non-cancelling queue. This is not a shared numerical quota ledger.
- Current open drafts include [PR #81](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81) (historical goal/xG remediation; dirty/not mergeable in the live PR metadata) and [PR #83](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/83) (archived pre-match cache reconciliation; 532/533 full-identity/chronology matches, one kickoff mismatch). Neither is a fresh current-source generation or a controlled workbook release.
- Superseded PRs #84/#85 and prior queue PRs are not current dependencies; treat #87/#90/#92 as the current merged remediations.

### Provider safety and source recovery

- Provider/API attempts during this continuation: 0. No FootyStats/OpenFoot call, provider dispatch, one-click dispatch, final gate or export was performed.
- The shared FootyStats workflow queue is merged, but the durable shared rolling-60-minute 1,500-attempt ledger, 1,350 operating target, 150 reserve, per-attempt accounting, atomic full-run reservation, child reservation propagation/settlement and crash/recovery/race/retry/pagination/429 tests remain NOT IMPLEMENTED / NOT CERTIFIED. Keep `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE` OFF. Do not run provider or export workflows.
- An exhaustive paged authorized Library search (15 pages / up to 375 search results) did not recover any of the seven exact files:
  `data/league_form/current_roster.csv`,
  `data/league_form/current_roster_manifest.csv`,
  `data/league_form/current_fixture_match_history.csv`,
  `data/league_form/current_fixture_match_manifest.csv`,
  `data/team_o15/season_league_map.csv`,
  `data/team_o15/two_year_scorelines.csv`,
  `data/team_o15/two_year_history_manifest.csv`.
- The same search did not recover the complete two-year FootyStats match-history payloads for season 16708 (Uruguay Primera División) or 17326 (Australia A-League). Previously surfaced selected-fixture fragments and the Oct 30 coverage workbook are not complete archives and are not admissible replacements.
- Preserve source-unavailable reasons; do not fabricate, approximate or infer missing historical inputs.

### Controlled workbook and release QA

- The latest workflow artifact available for the relevant Master OMI export remains [Run 47617088257](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47617088257), artifact `15974150965`, “OMI Report 06 Dec 2026 N1”, created 2026-12-06 06:20 UTC, ZIP SHA-256 `a6576e5577365bf94ca93ccf56eab2b78ccf4875dadaf29c19a9b9fdace5bebe`. No newer current-controlled XLSX was located in the authorized Library title search.
- The Dec 6 numeric-types-fixed workbook is a review copy derived from an older N1 export, not a new controlled export. Do not reissue it as current.
- Independent Artifact QA result remains `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED`. Workbook-level A:ET equality, 274-column CURRENT, formulas/cached values, types, heading comments, provenance and supporting tabs cannot be certified without a new controlled XLSX. Do not mark QA PASS.
- The canonical encrypted V2.1.2 payload diagnostic remains passed (Run 48840255313) with decrypted SHA `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e` and ZIP integrity PASS. The 14-Nov foundation and 15-Nov description-complete template are distinct binaries; direct A:ET comparison against a new candidate remains mandatory.
- Authentic Oracle V1.6 production engine and provenance-complete same-generation ledger remain UNAVAILABLE / BLOCKED. An eventual valid non-V1.6 export may be ANALYSIS ONLY; no production/betting certification.

### Automation health and run interpretation

- Live registry check confirms all three schedules enabled/active in Africa/Johannesburg:
  - Build & Forecast V3: hourly :00, next 2026-12-12 00:00 SAST; single writer.
  - Signal & Forecast Validation V3: hourly :20, next 2026-12-12 00:20 SAST; read-only.
  - Master OMI Artifact QA V3: hourly :40, next 2026-12-11 23:40 SAST; read-only.
- Last inspected registry run records: Build scheduled 21:00 SAST and QA scheduled 21:40 SAST carry `recorded_status=failed`; their returned result text is a remediation / QA audit rather than an actionable stack trace. Signal's 23:20 SAST audit is recorded completed. The automation registry does not expose a definitive exception explaining the Build/QA failed labels. Do not describe all three latest executions as successful merely because the schedules are active.
- Manual run-now continuation was initiated for each lane. The Builder continuation performed the live repository/source checks above; Signal validation independently reconfirmed 533/533 exact MI/spine membership and stale source; QA found no new controlled XLSX and correctly retained the release block. These are audit/remediation outcomes, not a workbook release.

### Decision and next ranked actions

1. **BLOCKED — fresh current source generation / lifecycle requalification.** Resolve only after a certified shared quota ledger is integrated at every FootyStats caller and the full approved run ceiling is atomically reserved. Until then, no provider call or source refresh.
2. **OPEN — recover exact historical inputs.** Continue searches for the seven files and full season archives 16708/17326; record source hash, provider IDs and retrieval/cutoff timestamps if recovered.
3. **OPEN — controlled analysis-only workbook.** Once all non-V1.6 source, identity, chronology, Team State, Recent Form, H2H and data-coverage gates pass, create a fresh controlled XLSX and immediately run independent binary QA. A:ET stays immutable; V1.6 remains a separate certification gate.
4. **OPEN — automation diagnostics.** Schedule registry remains active, but the Build/QA recorded failed labels need an exposed runtime exception or a clean subsequent execution before declaring the run layer healthy.

No user workflow dispatch is required or safe at this checkpoint. No provider spend occurred. No changes were made to protected workbook cells or Oracle V1.6.


## 27. Cumulative reporting-period API allowance — mandatory cap clarification — 11 December 2026, 23:27 SAST

The 500-attempt approved allowance for this reporting-period refresh is a **cumulative period ceiling**, separate from the 1,500-attempt rolling-60-minute provider hard cap.

- The locked current manifest `data/fixtures/governed_50league_current_manifest.json` records `api_requests_used=317` and `api_request_ceiling=500`.
- The authorised Library / Oracle memory-pack record explicitly states 317 of 500 total attempts were already used and only **183 attempts remain** for this reporting period.
- Never treat a new one-click dispatch as receiving a fresh 500. Do not reset this total or dispatch a child workflow with more than 183 remaining attempts.
- A 183-attempt refresh may be insufficient. If an evidence-based preflight cannot complete the required refresh inside 183, it must stop before the first provider request. Do not spend the 183 partially and then claim a complete/current generation.
- Any increase above the remaining 183 requires Nolan's explicit new aggregate allowance approval. “Continue to completion” does not reset or increase the previously approved provider-spend ceiling.
- The shared budget implementation must enforce both controls independently: (1) the cumulative remaining report-period allowance, currently 183; and (2) the 1,500-attempt rolling-hour hard ceiling, with 1,350 operating target and 150 reserve. It must also reconcile any known historical consumption conservatively before declaring itself ACTIVE.
- Current pipeline code contains `APPROVED_MAX_API_REQUESTS=500` as a per-run constant. Although the provider guard presently prevents execution, this constant must be replaced by a remaining-period allowance backed by the shared controller before any future run. A successful unit test or a green queue workflow is not sufficient.

**Decision:** provider access remains OFF. No API request or workflow dispatch was made in this continuation. Treat 183 as the maximum known remaining period allowance unless Nolan separately authorizes an increase.


## 28. Live single-writer continuation — 11 December 2026, 23:55:51 SAST / 21:55:51 UTC

### Repository and locked report identity
- Repository boundary observed: `dtnzv5by8c-ship-it/oracle-validation-learning` only; prohibited private repository was not accessed.
- Live `main` HEAD at this checkpoint: `baf65e01fa858864ffbbb9cd939e5640993e66b2` (commit 21:32:11 UTC, documenting cumulative 183-attempt allowance).
- Locked config remains `OMI-2026-12-04_2026-12-16`, 2026-12-04 through 2026-12-16 UTC inclusive, 50 governed leagues, original 533 exact provider Fixture IDs, configured ceiling 500. Config content was reread; its current blob SHA is recorded in the preceding live fetch context if needed. No period change.
- Current manifest blob SHA `9d7018fadc78bfb97483e8b8bc8c8bf209d6478a`; generated `2026-12-04T22:31:22.951470Z`; 533 rows / 533 unique IDs / 39 season IDs; 317/500 cumulative attempts used, maximum remaining 183. At checkpoint the manifest is approximately 7 days 23 hours old and fails the 60-minute freshness rule.
- Current fixture spine blob SHA `03489e661c17fd55fdc6ce65c235afe139f4d071` (533 rows); current MI CSV blob SHA `8aef620b1a6b1f236d45c49eef11b7f4ffabcd95` (raw CSV, 11,337,300 bytes; not itself the 274-column workbook). Prior exact identity parity was 533/533. This is persisted-generation identity evidence only, not freshness or workbook QA.
- Keep the legacy 565-row generation separate: 533 shared IDs and 32 explicitly old-generation-only IDs. No silent de-duplication or substitution.

### Workflow, PR and source evidence
- No active GitHub Actions runs were present in the latest live run listing at inspection.
- Freshness Watchdog Run [48870080996](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48870080996) completed technically SUCCESS, but its actual JSON decision is `EXPLICIT_REFRESH_REQUIRED`, reason `stale_or_past_kickoff`; at 20:33:43 UTC it measured age 597,740.6 seconds and 294 past kickoffs. Provider dispatch was `NOT_AUTOMATIC; requires explicit authorization`. No provider request was made.
- PR #87 remains merged to the research readiness branch; PR #90 and #92 remain merged to main as previously recorded. Open PRs were rechecked. PR #31 is open/draft/non-mergeable research-only resolver work with no verified CI approval; PR #83 is an archived 533-fixture reconciliation record, not a current source generation; PR #81 remains open/draft historical field repair. None is a current controlled XLSX release. Preserve PR history; do not merge these as a substitute for missing source gates.
- The seven exact League Form / Team O1.5 CSVs and complete two-year season histories 16708 (Uruguay) and 17326 (Australia A-League) remain unrecovered from the authorized sources in the prior exhaustive search. Partial selected-fixture fragments remain inadmissible as complete archives.

### Provider safety and build decision
- Provider/API attempts this continuation: **0**. No FootyStats/OpenFoot call, provider workflow, child dispatch, one-click pipeline, final gate or Excel export was run.
- The merged nine-workflow queue remains serialization only. No certified durable shared atomic rolling-60-minute ledger/client/reservation/lease/recovery/settlement system exists. Keep `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE` OFF.
- Both independent limits remain binding: 1,500 attempts per rolling 60 minutes (operating target 1,350, reserve 150), and cumulative period allowance 500 total with 317 already consumed / **183 maximum remaining**. The one-click 500 constant is not a fresh allowance. Fail preflight before any provider call if the required complete refresh cannot fit within 183.
- No fresh controlled XLSX is available. Latest library-controlled files remain the 6 Dec N1 export and 6 Dec review copy; both are stale/old-generation review artifacts, not eligible for reissue. Independent Artifact QA at 23:39 SAST returned `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED`. No workbook SHA or new QA pass exists.
- Authentic Oracle V1.6 engine and matching provenance-complete current ledger remain UNAVAILABLE/BLOCKED. V1.6-dependent fields must remain explicitly unavailable; any future workbook is ANALYSIS ONLY / NOT PRODUCTION OR BETTING CERTIFIED unless separately certified.

### Automation state correction
- Build & Forecast V3 (:00) is enabled/active and remains the only writer. Registry currently reports its 22:00 SAST run as in progress; no overlapping GitHub producer workflow was found.
- Signal & Forecast Validation V3 (:20) is enabled/active and read-only; latest inspected audit completed.
- Artifact QA V3 (:40) was found paused/disabled despite the previous checkpoint saying all three schedules were active. It has now been re-enabled without changing its schedule or read-only prompt. Update result confirmed active; next run 2026-12-12 00:40 SAST. Its previous audit decision remains `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED`.
- Older duplicate QA schedules remain paused; do not activate duplicate lanes.

### Work performed, status and next action
- Re-read all three mandatory governance documents and the locked config from live main; rechecked live main, manifest and current source hashes, workflow state, open PRs, Library workbook/source evidence and automation registry.
- Re-enabled the intended independent :40 QA lane after detecting the schedule drift.
- Updated this handover and START HERE pointer only; no workbook, protected A:ET cells, provider quota or Oracle V1.6 logic was changed.
- Release decision: **BLOCKED — no fresh analysis-only XLSX and no independent binary QA pass**. No user action is currently required for secret presence. A new provider allowance is not assumed.
- Next ranked action: implement and independently certify the durable shared request ledger enforcing both rolling-hour and cumulative 183-period remaining ceilings; in parallel recover the exact missing archives and reconcile lifecycle/quarantine. Only then, if evidence-based preflight fits the 183 ceiling, authorize a single controlled source refresh and build, followed by independent XLSX QA.


## 29. Live status and automation recovery — 12 December 2026, 05:47 SAST

- Live locked period remains `OMI-2026-12-04_2026-12-16`, 4–16 Dec UTC inclusive, 50 leagues, 533 exact Fixture IDs. Config SHA `a47a88a34513cee3abc74eb0bb9bafd797c9ba57`; manifest SHA `9d7018fadc78bfb97483e8b8bc8c8bf209d6478a`, generated 4 Dec 22:31:22 UTC. At 05:47 SAST on 12 Dec, manifest age is approximately 173 hours 16 minutes, failing 60-minute freshness SLA.
- Manifest still records 317/500 cumulative provider attempts used; 183 maximum remain under that existing period allowance. This is separate from 1,500 rolling-hour hard cap / 1,350 operating target / 150 reserve. No new allowance is authorized.
- Latest independent Signal Validation run: 12 Dec 05:15 SAST, recorded completed. It confirms the locked scope, stale manifest, no certified shared numerical budget controller, and no controlled XLSX.
- Latest Artifact QA run: 12 Dec 00:41 SAST, read-only outcome `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED`. The 6 Dec N1 export remains the latest available controlled export; do not represent it as current.
- Automation registry at 05:47 SAST showed Build V3 and Artifact QA V3 paused/disabled; Signal V3 remained active. Re-enabled all three through the automation registry and verified:
  - Build & Forecast V3: active, hourly :00, next 06:00 SAST, single writer.
  - Signal & Forecast Validation V3: active, hourly :20, next 06:20 SAST, read-only.
  - Master OMI Artifact QA V3: active, hourly :40, next 06:40 SAST, read-only.
- Re-enable operation returned success for all three. This restores schedules but does not prove the next executions will complete. The prior Build and QA runs have `recorded_status=failed` labels, while their returned content includes audit output; no underlying exception/stack trace is exposed in the registry. Root cause of the automatic pause is therefore unconfirmed. Verify the next scheduled executions and capture exposed runtime diagnostics if they fail again.
- No provider/API calls, credits, GitHub workflow dispatches or XLSX exports were made in this check. The shared durable atomic rolling-hour ledger and cumulative-period enforcement are still not implemented/certified. The one-click pipeline still contains a 500-request per-run constant; it must not be treated as authority to reset the remaining 183 cumulative attempts. Do not start provider refresh/export.
- Latest source-generation identity parity remains 533/533 between persisted fixture spine and MI CSV, with zero identity mismatches. This is historical persisted parity only; it does not cure stale freshness or lifecycle. 294 past kickoffs were recorded by the freshness watchdog; all lifecycle/actuals require valid cutoff-aware reconciliation.
- Release decision: `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED`. No defensible delivery ETA can be stated until safe source refresh eligibility is restored, missing source dependencies are resolved or explicitly quarantined with governed coverage, and the resulting controlled XLSX passes independent binary QA. V1.6 remains a separate unavailable production certification gate; an analysis-only report is permissible once all non-V1.6 gates pass.
- Next actions: (1) confirm Build and QA execute on their next schedule without pausing; (2) implement and independently test a truly shared atomic budget controller enforcing both the 1,500 rolling-hour and 183 remaining cumulative period limits; (3) resolve/recover exact source dependencies; (4) only then refresh and export, followed immediately by independent workbook QA. No user dispatch is requested.


## FINAL USER DECISIONS — 12 DECEMBER 2026 (SUPERSEDES OLDER BUDGET / RANGE INSTRUCTIONS)

Nolan has explicitly approved the following final operating decisions. These decisions supersede any conflicting earlier text in this document, prior handovers, manifests, workflow prompts or audit notes:

1. **Provider allowance:** The former 500 cumulative reporting-period allowance is superseded and must not be enforced. The previously recorded 317 consumed / 183 remaining is historical usage information only, not a current cumulative cap. Use only actual available provider-account capacity and never exceed **1,500 actual provider requests in any rolling 60-minute window**. Count every request, including retries, pagination, failures and all concurrent workflows. Maintain the conservative 1,350 operating target / 150 reserve unless the provider's own available capacity or limits require less. User approval does not create credits or override provider-side limits.
2. **Budget safety remains mandatory:** No provider requests or provider workflow dispatch until a durable, shared, race-safe rolling-hour controller is implemented at every caller and independently certified. Workflow queue serialization alone is insufficient. Once certified, the builder may use available account capacity within the rolling-hour ceiling; do not reintroduce the old 500 cumulative cap.
3. **Workbook protection:** Protect each worksheet through that worksheet's own actual last populated column, measured from the current candidate workbook. Do not use one universal fixed range and do not assume A:JI. Latest inspected 6-Dec workbook reference extents were Market Intelligence CURRENT A:JN (274 columns), OMI REBUILD A:JO (275 columns), and Market Intelligence A:JD (264 columns). These are reference measurements for that binary only; re-measure each candidate. Preserve existing values, formulas, headings, types, formats, metadata and column order; no insertion, deletion, renaming, reordering or overwrite of existing columns. Append new fields only beyond each sheet's measured protected boundary.
4. **Delivery classification:** Continue the locked OMI-2026-12-04_2026-12-16 period (4–16 Dec 2026 UTC inclusive), governed 50-league universe and original 533 exact Fixture IDs. Include completed matches as clearly labelled actuals and future matches as forecasts. Analysis-only release is authorised without V1.6; V1.6-dependent fields must be explicitly unavailable and the workbook must not be labelled production- or betting-certified. Use verified alternatives for missing historical evidence and mark unsupported fields unavailable. Refresh first; if refresh cannot complete, an interim snapshot may be issued only with explicit source timestamp and prominent stale-data warning.

The three scheduled automations have been updated to carry these decisions. Build & Forecast V3 was re-enabled as the sole writer; Signal Validation V3 and Artifact QA V3 remain read-only. Their schedules remain :00 / :20 / :40 Africa/Johannesburg. Automation enablement is not evidence that a new build has completed or that a controlled workbook has passed QA.


## 30. 12 December 2026 06:32 SAST — Interim report route and no-loop protocol

**Live authorised repository at checkpoint:** main `e939efef3e0e2deb33a6d79814d914485626bad5`; remediation branch `fix/omi-stale-interim-and-full-sheet-protection` opened from that head. The branch has focused changes for full-width protected-sheet validation, stale interim disclosure, data-currency flags, and regression tests. It is not merged and no new XLSX has been created yet.

**Source evidence:** the locked fixture spine remains 533 unique IDs / 50 leagues, generated 4 Dec 2026 22:31:22 UTC and older than the 60-minute live-source SLA. The exact-ID actuals source `recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv` has 565 rows (533 in-scope plus 32 out-of-scope) and retrieval evidence through 9 Dec 2026 06:07:56 UTC. The official exact-ID admission helper admits 243 verified actuals for the 533 cohort; the other 290 remain pending (past unverified versus future fixture state is recalculated at build time). No later actuals snapshot was found in Library during this check.

**Important source separation:** the 50-league registry validation run returned 21 ready leagues, 29 data-gated leagues and 145 fixtures. It is not the required FootyStats 533-fixture cohort and must not replace it. No provider API calls have been made; the shared numerical 1,500-per-rolling-hour budget controller remains uncertified.

**Interim route:** Nolan has approved the offline pinned-snapshot route if a live refresh cannot be safely obtained. The report must prominently state pre-match source generation and age, latest admitted actuals timestamp, 243/533 verified actuals coverage, and stale-data restrictions. Future fixtures remain in the workbook; Oracle V1.6 forecast fields and non-admitted JI:JN research fields remain unavailable. No raw or research value is promoted as an Oracle forecast.

**Protection remediation:** the 6-Dec reference workbook extents were CURRENT A:JN, OMI REBUILD A:JO and Market Intelligence A:JD. The current validator compared only A:ET; this was identified as a root-cause control defect. The new branch changes the validator to compare all 264 canonical Market Intelligence columns against the baseline, adds stale snapshot labelling, records dynamic worksheet extents, and adds tests. CI and merge are still pending.

**Next execution:** complete regression tests and PR review; merge only when checks pass. Then Nolan must run the updated `Oracle Master OMI Excel Export` workflow once from the public repository with `reuse_locked_snapshot=true`. This performs the offline pinned-snapshot export and makes no provider refresh call. ChatGPT's GitHub connector has read-only workflow inspection/download capabilities but no workflow-dispatch action, so this one UI trigger is the only user action anticipated. Once the artifact is produced, the independent :40 QA lane must inspect that actual binary.

**User decisions required now:** NONE. API allowance, interim stale snapshot, analysis-only release, fixture lifecycle treatment and per-sheet protection boundaries have all been authorised. Do not re-ask. See `docs/master_omi/EXECUTION_BLOCKER_ESCALATION_PROTOCOL.md` for the blocker escalation/no-loop rule.


## 31. 12 December 2026 06:38 SAST — Interim export code and actuals pin verified

**Live main:** `4e17f43449111bc7c225cc2c01bfd2d2f8935667` (verified after PR #93 and #94 merges).

**PR #93:** merged as `eb406f959d7d10e0f21e20cccda99c1ae3c88671`. It corrects the canonical Market Intelligence integrity validator to compare the entire 264-column A:JD baseline (not only A:ET), dynamically records worksheet extents, applies the stale-interim warning to Report Metadata and Data Currency & Coverage, labels the report/file as INTERIM STALE, and adds tests for these requirements. CI passed on branch head `8dae072ae707daaaae3b71ea04aaa2db43078aa3` (H2H/exact-ID, locked snapshot alignment, provider queue contract).

**PR #94:** merged as `4e17f43449111bc7c225cc2c01bfd2d2f8935667`. The Dec 9 post-match actuals file had changed from the previous seven-result source blob `9862b88fd43678ecd2ba1e1b33d0220955d9dff7` to `386ea9974a57ed525f2954366ae2ca2432690515`. The locked snapshot validator now pins the newer exact blob; other pre-match source hashes remain unchanged. Regression CI passed on `5595c9cf603e686af42dfa1f6a026cadc2a13dc7`.

**Source status:** locked 533-ID / 50-league pre-match spine generated 4 Dec 2026 22:31:22 UTC; older than the 60-minute live SLA. The persisted 9 Dec actuals CSV contains 565 rows (533 in-scope plus 32 out-of-scope), retrieval timestamps through 9 Dec 06:07:56 UTC, and the official exact-ID admission helper accepts 243 verified actuals for the 533 cohort. The remaining 290 are pending; at build time, the helper classifies past fixtures without final results separately from future fixtures not yet completed. Do not use post-match values as pre-match features.

**Provider governance:** no requests made. Historical 317/500 values are provenance only. Active cap is 1,500 per rolling 60 minutes, target 1,350/reserve 150, subject to real account quota. Shared numerical controller is still not certified; live provider refresh remains disabled.

**Workbook state:** no new XLSX yet. Latest listed artifact remains `OMI Report 06 Dec 2026 N1`, run 47617088257. New interim export is authorized using the offline manual workflow only: `oracle-master-omi-excel.yml` with `reuse_locked_snapshot=true` and blank `coordinated_pipeline_run_id`. This workflow explicitly performs no provider refresh. Current connector has no workflow-dispatch capability, so Nolan must initiate that single manual workflow action in GitHub UI. Once artifact exists, the independent QA lane must inspect the exact XLSX; do not reuse old artifact or claim release beforehand.

**User action outstanding:** one manual workflow dispatch only (offline route); no additional decisions/questions. Do not dispatch the public live coordinator, provider jobs, or one-click provider pipeline. Follow the no-loop protocol for any subsequent issue.


## 32. 12 December 2026 07:12 SAST (05:12 UTC) — Interim XLSX generated; lifecycle QA exception and remediation PR #95

**Live source and locked scope**
- Authorised repository only: dtnzv5by8c-ship-it/oracle-validation-learning.
- Live main at export: 3d1a75b56a1277268429d6698fcce95af4d45696. PR #93 and PR #94 are merged. PR #83 remains open/draft and is an archive reconciliation record, not a release approval.
- Locked config: OMI-2026-12-04_2026-12-16, 4–16 December 2026 UTC inclusive, 50 governed leagues. Config blob SHA a47a88a34513cee3abc74eb0bb9bafd797c9ba57.
- Current fixture manifest SHA 9d7018fadc78bfb97483e8b8bc8c8bf209d6478a; generated 2026-12-04T22:31:22.951470Z. Current fixture CSV Git blob 03489e661c17fd55fdc6ce65c235afe139f4d071; content SHA-256 d9cfe1301bcf9bce7afc4a83f4eea2e377322cc8dde9f4d4e0c45103ccb511cf. 533 unique IDs / 50 leagues / 39 league-season IDs. Sorted Fixture-ID set SHA-256 bd97d8b605b599f9b0779b0b36c56310c6366055b46c22f735e1ca541d61c27b.
- Snapshot age at export: 174.42 hours; at this checkpoint approximately 174.55 hours. It is explicitly stale, not a live refresh.
- Latest actuals source blob 386ea9974a57ed525f2954366ae2ca2432690515; summary blob b40e6a2b67e5f0ff323f9d6b8f16196ad3ecd218, generated 2026-12-09T06:07:56.476388Z. Workbook metadata records latest admitted result-row retrieval 2026-12-09T06:06:12.733880Z. Official helper admitted 243/533 exact cohort actuals; 290 remain pending. Do not confuse summary generation time with latest individual result retrieval time.

**New interim workbook artifact**
- Manual offline export workflow completed successfully: Run 48933419266, created 12 Dec 2026 06:56 SAST. Inputs: reuse_locked_snapshot=true; blank coordinated pipeline run ID. Zero provider calls.
- Artifact: OMI Report 12 Dec 2026 INTERIM STALE N1, https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48933419266/artifacts/16599371620. Artifact ZIP SHA-256 607ec49215c762a342e112939bf55b2784c149a2e9d4b3c3e49c25e53e24bac1. Extracted XLSX SHA-256 4e3f50bf5a75af7f2f435898b176a1c16534975871824d41b10e6a682fb2ad18; 7,302,632 bytes; ZIP integrity passed.
- Workbook has 44 sheets. Market Intelligence CURRENT is 533 fixture rows x 274 columns (A:JN), with 274/274 heading comments. OMI REBUILD is 533 rows x 275 columns (A:JO), with 146,042 formulas. Market Intelligence is 264 columns (A:JD). Dynamic per-sheet populated extents were measured in the workflow for every worksheet.
- Workflow QA: exact 533-row fixture set and 50-league scope passed; full 264-column protected canonical comparison passed (protected-surface digest 39635457aa06e2fc1c359f258867e9f4acc98febf427bdce595a60e3c2845c14); OMI REBUILD QA passed with 148 COMPLETE, 87 ALL_UNAVAILABLE and 39 COMPLETE_WITH_EXCEPTIONS field rows, zero true pending-retrieval columns and zero unexplained blanks; 2 OMI REBUILD unit tests passed.
- Market Intelligence CURRENT PPG / GF/M / GA/M fields (columns 153–158) each have 533/533 values. Four FootyStats match-potential fields (265–268) have 487/533 values each; 46/533 are explicitly UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED. The six JI:JN research forecast fields are explicitly UNAVAILABLE: CURRENT_RESEARCH_SIDECAR_MISSING for all 533 rows. V1.6 prediction fields remain explicitly unavailable; no production or betting eligibility is granted.
- **Independent binary QA exception 1 — lifecycle:** 51 past-kickoff rows dated 5–11 Dec are labelled AWAITING_FIXTURE_COMPLETION / PENDING: FIXTURE_NOT_COMPLETED, although the user-approved rule requires past unverified results to remain pending as AWAITING_VERIFIED_FINAL_RESULT / PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED. The 51 Fixture IDs are: 8546272, 8546285, 8603976, 8551531, 8547566, 8623116, 8568532, 8568516, 8568434, 8623318, 8614523, 8570360, 8614199, 8614528, 8614466, 8614451, 8566507, 8566471, 8566472, 8566475, 8584157, 8584323, 8584326, 8620667, 8620640, 8620623, 8565275, 8597551, 8597523, 8620555, 8620607, 8550309, 8583437, 8572632, 8572708, 8620568, 8579470, 8565808, 8551449, 8551456, 8551454, 8551240, 8551366, 8550423, 8572425, 8584480, 8545206, 8548565, 8562248, 8566605, 8570529. The remaining 239 pending rows are on/after 12 Dec at export time. No actual scores were fabricated or leaked into pre-match fields.
- **Independent binary QA exception 2 — formula caches:** all 146,042 OMI REBUILD formula cells have empty cached <v/> values. Workbook calculation properties are calcMode=auto, fullCalcOnLoad=1, forceFullCalc=1, so Excel is instructed to recalculate on open, but cached-value integrity is not independently passed in this binary. Do not claim that cached formula values are already materialized.
- Therefore the artifact is a useful INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY review candidate, not yet a fully independently certified release. Do not label it production-ready or betting-eligible.

**Root-cause fix opened**
- PR #95, branch fix/omi-actuals-asof-anchor-20261212, created from main SHA 3d1a75b56a1277268429d6698fcce95af4d45696. It pins actuals lifecycle classification to the same timezone-aware REPORT_CREATED_SAST value used by the export label, passes it into the builder as OMI_AS_OF_UTC, resolves it once per build and adds past/future + naive-timestamp regression tests. PR was open/mergeable at checkpoint; CI runs 48934820020 and 48934820012 were queued. No merge claim until checks complete.
- The actuals helper already distinguishes past-unverified from future fixtures; the missing control was a single explicit run-level as-of timestamp consumed by the builder. PR #95 makes that dependency deterministic and testable. Rebuild the offline workbook after merge, then re-run independent lifecycle and formula/cache QA.
- Formula-cache follow-up remains open: ensure the workbook is recalculated by a supported spreadsheet engine before publication, or explicitly certify the Excel full-recalc-on-open behavior as acceptable. Do not alter protected canonical cells to work around it.

**Provider / data governance**
- Provider requests in this run: 0. No provider refresh or provider workflow was dispatched. Live account capacity / rolling-hour usage was not queried; actual available account capacity is unknown. Hard ceiling remains 1,500 requests per rolling 60 minutes, target 1,350 / reserve 150, but provider calls remain prohibited until the durable shared race-safe controller is implemented, integrated and independently certified.
- The old api_request_ceiling: 500 in the locked config and historical 317/500 manifest fields are legacy metadata only; they are not an active cumulative cap. Do not enforce them as a current allowance.
- The seven exact League Form / Team O1.5 datasets were not found in the authorized Library search or the live public repository tree: current_roster.csv, current_roster_manifest.csv, current_fixture_match_history.csv, current_fixture_match_manifest.csv, season_league_map.csv, two_year_scorelines.csv, two_year_history_manifest.csv. No complete public-repo paths for seasons 16708 or 17326 were found. Selected-fixture fragments remain inadmissible as full histories.
- The 533-vs-565 historical reconciliation remains separate: 533 current cohort IDs plus 32 old-generation-only IDs; never silently discard or relabel the 32 as duplicates.

**Automation / execution state**
- Build & Forecast V3: enabled / active, hourly :00 SAST, single writer; registry last-run timestamp remains 3 Dec 22:58 UTC.
- Signal & Forecast Validation V3: enabled / active, hourly :20 SAST, read-only; registry last-run timestamp 12 Dec 04:19 UTC.
- Master OMI Artifact QA V3: re-enabled and verified enabled / active, hourly :40 SAST, read-only; next run 07:40 SAST. This run will independently inspect the new artifact.
- GitHub run 48933419266 is completed-success; PR #95 validation runs were queued at checkpoint. No provider or coordinator runs are active or authorized.
- No user action is required for the PR/code remediation itself. After PR #95 passes and merges, one further UI dispatch of the same offline export workflow (reuse_locked_snapshot=true, blank coordinated run ID) will be needed because this connector cannot dispatch GitHub workflows. No API cap, workbook range or historical-data decision is outstanding.


## 33. 12 December 2026 07:15 SAST — Exact 533-vs-565 reconciliation completed

- Reconciled the locked current fixture spine against the pinned actuals integrity CSV by exact provider Fixture ID only.
- Current spine: 533 rows, 533 unique IDs; Git blob 03489e661c17fd55fdc6ce65c235afe139f4d071.
- Actuals source: 565 rows, 565 unique IDs; Git blob 386ea9974a57ed525f2954366ae2ca2432690515.
- Exact intersection: 533/533 current cohort IDs. Current spine IDs missing from the actuals source: 0. Duplicate actuals IDs: 0.
- Exact out-of-scope extras: 32 IDs — 8411792, 8544955, 8547800, 8548719, 8550427, 8550433, 8551219, 8551220, 8551407, 8551413, 8551436, 8551462, 8553123, 8560612, 8565790, 8566218, 8568633, 8570385, 8572451, 8572659, 8572853, 8573975, 8579415, 8581415, 8583494, 8614431, 8620545, 8620551, 8620632, 8620635, 8623383, 8764013.
- These 32 are unique rows outside the locked 533-ID cohort, not duplicates. The official exact-ID admission helper correctly ignores them for current workbook actuals. Preserve them in the historical source and never silently merge them into the current cohort.
- This closes the numeric 533-vs-565 reconciliation for the pinned source generation. It does not update the source or imply that the 32 are current fixtures.


## 34. 12 December 2026 07:16 SAST (05:16 UTC) — PR #95 merged; exact cohort reconciliation closed

- PR #95 merged cleanly with a merge commit (no force-push or conflict merge): d56b20f56e9c8ccb9bb9e80f6ca648f1bf7f0823. Live main rechecked at this exact SHA. The merge includes the report-as-of resolver, workflow OMI_AS_OF_UTC injection, builder single-timestamp use, regression tests, this handover checkpoint and START HERE updates.
- PR CI passed on the final PR head 2c036a732b6aa942a9e8f5ea7afaaf59aaceb0c5: run 48934967387 (locked snapshot alignment; includes 13 actuals tests and 15 other snapshot/OMI tests) and run 48934967298 (327 exact-ID tests, one skipped). The dedicated new report-as-of past/future regression passed.
- Main post-merge checks were queued at checkpoint: 48935022216 (Master OMI Research Forecast Contract Tests), 48935022178 (FootyStats Match Potential Cache Regression), and 48935022170 (Oracle Locked Snapshot Alignment Tests). Wait for these main checks before the next export; do not treat queued as passed.
- The exact 533-vs-565 reconciliation is complete for this pinned generation: 533/533 overlap, zero current IDs missing, zero duplicate source IDs, and the 32 explicit unique out-of-scope IDs recorded in Section 33.
- The 12 Dec workbook remains a review candidate only. Its 51 past-unverified rows require rebuild with the newly merged run-level as-of timestamp; its 146,042 formula cells still have empty cached values with Excel full recalculation on open enabled. No new XLSX has been generated from the merged code.
- Main still carries the locked config's legacy api_request_ceiling=500 field. This is historical metadata, superseded by the user's 1,500-per-rolling-60-minute hard ceiling and 1,350/150 target/reserve; do not treat 500 as active allowance. Shared numerical budget controller remains uncertified; provider calls remain prohibited.
- Current automation registry: Build & Forecast V3 active :00 SAST (single writer); Signal & Forecast Validation V3 active :20 SAST (read-only); Master OMI Artifact QA V3 active :40 SAST (read-only, re-enabled). Their registry last-run timestamps are respectively 3 Dec 22:58 UTC, 12 Dec 04:19 UTC and 16 Nov 23:41 UTC. QA's next scheduled check is 07:40 SAST.
- Next action: wait for the three main post-merge checks; then Nolan must run one offline export via the GitHub workflow UI with reuse_locked_snapshot=true and coordinated_pipeline_run_id blank. This connector cannot dispatch GitHub Actions. The next artifact must be independently checked for corrected 51-row lifecycle states, exact 533-ID cohort, all protected worksheet extents, formula caches/recalculation, and stale analysis-only labels.
- Provider requests by this automation run: 0. Live provider account capacity / rolling-hour usage remains unknown. No provider workflow, live coordinator or one-click provider pipeline was dispatched.
- User action required: after the main CI checks pass, one UI dispatch of the offline export workflow only. No further API-cap, report-date, cohort-size or workbook-range decision is needed.


## 35. 12 December 2026 07:17 SAST (05:17 UTC) — Post-merge CI passed; main verified

- Live main rechecked at e5f179ad088b4f080d099147c7c3c946185269a6. This includes the PR #95 merge d56b20f56e9c8ccb9bb9e80f6ca648f1bf7f0823 plus the append-only handover and START HERE commits.
- All three main post-merge CI runs completed successfully on merge SHA d56b20f56e9c8ccb9bb9e80f6ca648f1bf7f0823: 48935022216 (research forecast contract), 48935022178 (FootyStats match-potential cache regression), 48935022170 (locked snapshot alignment). PR #95's two required runs also passed.
- The merged lifecycle correction is now on main and regression-tested. The 12 Dec workbook has NOT been rebuilt from it; the existing artifact still has the 51 past-unverified lifecycle labels and blank formula caches described in Section 32.
- No active provider/one-click/export workflows. Provider calls this run: zero. No API account capacity query was made.
- Next and only user action: run the offline export workflow from GitHub UI, with reuse_locked_snapshot=true and coordinated_pipeline_run_id blank. Wait for run completion and artifact upload, then let the read-only QA lane inspect the actual new XLSX. No live refresh or provider workflow.
- Governing automation states remain active: Build :00 (single writer), Signal :20 (read-only), Artifact QA :40 (read-only).


## 36. 12 December 2026 07:20 SAST — Formula-cache remediation opened

- Independent inspection of the 12 Dec candidate confirmed all 146,042 OMI REBUILD formulas had empty cached values. The workbook requests full recalculation on open, but the artifact did not contain cached results; this was not accepted as a full formula/cache QA pass.
- PR #96, branch fix/omi-rebuild-formula-caches-20261212, adds an OOXML-only cache materialiser for the OMI REBUILD sheet. It resolves formulas by exact Fixture ID against Market Intelligence CURRENT, preserves formula text, source-sheet XML and all other ZIP members, writes cached results only to the formula mirror, and fails closed on unsupported formulas, missing IDs or duplicate source IDs.
- The export workflow invokes the cache materialiser immediately after OMI REBUILD generation and before QA. Regression tests cover numeric, text, blank-source (Excel INDEX returns zero), exact-ID mismatch and protected source-sheet byte equality.
- This PR is a candidate fix only until its CI passes. It does not modify Market Intelligence CURRENT, canonical Market Intelligence, V1.6 logic, probabilities, thresholds, betting eligibility or provider usage.
- The previous artifact remains a review candidate; do not reuse or relabel it as cache-certified. After PR #96 merges, another offline export is required, followed by independent QA of the actual XLSX.


## 37. 12 December 2026 07:22 SAST (05:22 UTC) — Formula-cache fix merged and main CI passed

- PR #96 merged cleanly as c6dceaa0d33f979d74830f3a9ea5c99be578cbb5. Live main was rechecked at that code merge SHA before this documentation checkpoint.
- PR CI runs 48935357705 (locked snapshot alignment) and 48935357683 (exact-ID join) passed. The OMI REBUILD test suite ran 77 tests, including both new cache tests; 1 existing workflow-only test was skipped because no generated workbook is present in source checkout. Exact-ID suite ran 327 tests with 1 skipped. The new tests prove numeric/text/blank formula caches are read correctly, unmatched IDs fail closed, and the protected source sheet XML is byte-identical.
- Post-merge main run 48935440323 passed. Its 77-test OMI REBUILD suite includes both cache tests; the same 1 workflow-only test was skipped.
- The production workflow now materialises the 146,042 exact-ID OMI REBUILD formula caches immediately after building the formula mirror and before QA. The cache step only changes the OMI REBUILD worksheet's cached formula values; formulas and the Market Intelligence CURRENT source sheet are preserved.
- The corrected run-level lifecycle timestamp from PR #95 and formula cache materialiser from PR #96 are both on main. No new XLSX has yet been generated using either fix.
- Main code SHA at merge: c6dceaa0d33f979d74830f3a9ea5c99be578cbb5. Documentation updates after this point may advance main without changing the merged code.
- No provider calls were made; the shared rolling-hour controller remains uncertified. The 533/565 exact reconciliation remains complete, and the 32 out-of-scope IDs remain listed in Section 33.
- Next action: Nolan can now dispatch the offline export workflow once, using reuse_locked_snapshot=true and coordinated_pipeline_run_id blank. Do not use the live coordinator/provider pipeline. The next workbook must be checked for 51 past-unverified lifecycle labels, all 146,042 formula caches, exact 533 IDs / 50 leagues, dynamic sheet-specific protected ranges, current stale-source warning and V1.6 UNAVAILABLE/BLOCKED status.
- User action required: one UI dispatch of the offline export workflow only. After the artifact is created, the :40 read-only QA task must independently inspect the actual XLSX. No API cap, date, cohort, provider permission or workbook-range decision is outstanding.



## 38. 12 December 2026 08:50 SAST — N3 offline interim export independently QA-passed

**Final artifact:** `OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`  
**Artifact ID:** `16604255712`  
**Export run:** `48943385535` — completed SUCCESS  
**Workflow:** https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48943385535  
**Source SHA:** `c914808def85c55202e58543ce9c4a0a31bf4f86`  
**Workbook SHA-256:** `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`  
**Release class:** `INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY`

### 38.1 Root causes corrected

- PR #97 merged as `12bbc93b0d868cfa9393901ea7414cb03de77f57`: removed the obsolete overwrite that replaced the recovered Run 85 Home/Away Evidence Risk labels and rationales with unavailable/not-graded placeholders. Added append-only V2 fields JO:KB.
- Builder lifecycle bug fixed at `c914808def85c55202e58543ce9c4a0a31bf4f86`: writer now uses the current fixture row `srow`, not a stale loop variable `r`, to evaluate kickoff and pending actual fields.
- Added exact-ID, export-time lifecycle validator `scripts/validate_master_omi_actuals_lifecycle.py`. It verifies ten actual-result fields across all 533 fixtures and fails publication on any mismatch.
- Added a regression test to prevent the stale-variable bug returning.
- Offline export trigger is restricted to the relevant main-branch paths and forces pinned-snapshot mode for push-triggered runs. No provider workflow or API request was made.

### 38.2 N3 workbook QA

- `Market Intelligence CURRENT`: A:KB, 288 columns, 533 fixtures, 533 unique Fixture IDs.
- Canonical `Market Intelligence`: full protected A:JD surface unchanged; workflow deterministic full-width comparison PASSED.
- OMI REBUILD: A:KC, 534 rows × 289 columns; 153,504 formulas; 0 empty formula caches; 0 cached Excel errors.
- Actual-results lifecycle: 243 SETTLED; 56 AWAITING_VERIFIED_FINAL_RESULT (kickoff is past but final result is not verified); 234 AWAITING_FIXTURE_COMPLETION (future at the report as-of time). Independent check: PASS, 0 mismatches across the 10 lifecycle fields for 533 fixtures.
- Home evidence risk: 511 LOW / 22 MODERATE; Away evidence risk: 511 LOW / 22 MODERATE. Both label fields and rationales populated across the full 533-row cohort.
- TFSI V1.0 research: 533/533 score records; 75 full-evidence and 458 partial-evidence. Research-only and distinct from LTSS V1.1.
- Market-implied 1X2: 95 verified pre-kickoff rows; all no-vig home/draw/away triplets sum to 100% (observed range 99.999999–100.000001); 438 explicitly unavailable (332 no exact odds snapshot, 83 invalid/incomplete odds, 23 source-kickoff mismatch).
- Existing A:JN values are not overwritten by N3 relative to the prior N2 candidate; canonical A:JD is unchanged. New supplementary evidence is appended JO:KB.

### 38.3 Data that remains unavailable for evidence reasons

- Report source snapshot is 4 Dec 2026 22:31:22 UTC and was 176.28 hours old at export. Verified actuals source latest retrieval is 9 Dec 2026 06:06:12 UTC. This is not a fresh-source report.
- Oracle V1.6 predictions and production/betting eligibility remain unavailable/not certified for all 533 fixtures. JI:JN research forecasts remain unavailable because there is no approved same-generation joint scoreline sidecar.
- LTSS V1.1 IR:JD source/method package remains unrecovered. TFSI V1.0 must not be substituted into those 50–150 fields.
- League Form CP:CQ / CR:CU and Team O1.5 FW:FX remain blocked by missing complete league-season roster, season crosswalk, and exact-Team-ID two-year match-history archives.
- Fixture-level xG and provider win/draw/risk fields remain unavailable where the required fixture-specific provider fields are not supplied; team-season averages are not fixture-level xG.
- 45 provider match-detail requests failed and one fixture identity differed; 22 standings positions are unavailable; H2H and prior-year comparison fields retain legitimate no-sample/insufficient-evidence states.
- These gaps must not be filled with zeroes, team averages, fuzzy joins, or substituted research probabilities.

### 38.4 Automation and next operating state

- Builder automation: enabled/active, single writer.
- Signal & Forecast Validation: enabled/active, read-only.
- Artifact QA automation was re-enabled and its saved prompt updated after this checkpoint; the three automations now verify as enabled/active. Next runs: Builder 09:00 SAST, Signal 09:20 SAST, Artifact QA 09:40 SAST. The previous recorded QA run predates N3 and was failed/blocked, so it must not be mistaken for N3's current release decision. N3 itself has independently passed in this conversation.
- Do not claim the recurring lane is fully healthy until all three automations are verified enabled and their saved prompts reference PR #97, N3, the A:KB contract, and lifecycle split.
- No provider/API requests have been made during this remediation. Shared atomic rolling-hour request-budget control remains a precondition for live refresh; preserve the approved 1,500/60-minute hard ceiling, 1,350 target and 150 reserve.
- N3 can be used as the current interim analysis workbook, with the stale-source warning and production/betting restrictions intact. A genuinely fresh report still requires an approved budget controller and new provider data.

### 38.5 User action

No further decision or manual UI dispatch is required to use N3 as the interim analysis workbook. No request is made to change the report period, universe, API ceiling, or canonical worksheet protection.


### 38.6 Automation state correction — 12 December 2026 08:55 SAST

All three governed automations were re-read after updates and now verify enabled/active:
- Oracle OMI Build & Forecast V3 — next run 09:00 SAST.
- Oracle Signal & Forecast Validation V3 — next run 09:20 SAST.
- Oracle Master OMI Artifact QA V3 — re-enabled; next run 09:40 SAST.
All saved prompts include the N3 checkpoint and current A:KB / lifecycle rules. The QA task was also invoked read-only in this conversation and its N3 inspection was completed independently; its stored last-run metadata still refers to the earlier N2 blocked run until the next scheduled/manual run completes.


## 39. 12 December 2026 09:04 SAST (07:04 UTC) — post-N3 live-state and recovery checkpoint

### Live repository, cohort and source identity
- Repository boundary observed: `dtnzv5by8c-ship-it/oracle-validation-learning` only. Live `main` ref re-read at `21edcbcab622e73054f78f5dfad1f6aa925542d2`. No access to the prohibited private repository.
- Locked config remains `OMI-2026-12-04_2026-12-16`, 2026-12-04 through 2026-12-16 UTC inclusive, 50 governed leagues. Config blob SHA: `a47a88a34513cee3abc74eb0bb9bafd797c9ba57`.
- Current fixture manifest remains 533 rows / 533 unique provider Fixture IDs / 39 season IDs. Manifest Git blob SHA: `9d7018fadc78bfb97483e8b8bc8c8bf209d6478a`. Generation timestamp: `2026-12-04T22:31:22.951470Z`; age at this checkpoint approximately 176.54 hours. Manifest still carries historical `api_requests_used=317` and `api_request_ceiling=500`; these are legacy provenance only and MUST NOT be used as a current cumulative cap or fresh provider-capacity measure.
- The locked 533-vs-565 reconciliation remains 533 shared target IDs plus 32 explicit old-generation-only IDs. No fuzzy matching or silent duplicate/subset treatment is permitted.

### Build/export and QA state
- N3 remains the current interim workbook: artifact `16604255712`, export run `48943385535`, workbook SHA-256 `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`. Do not create another export from the identical pinned snapshot/hash.
- N3's recorded independent QA remains PASS: 533 exact IDs; 50-league cohort; CURRENT A:KB (288 columns); canonical Market Intelligence A:JD unchanged; OMI REBUILD 153,504 formulas with zero empty caches and zero cached errors; 243 settled, 56 past-unverified and 234 future, with zero lifecycle mismatches across ten fields; home/away evidence-risk labels and rationales populated; 95 no-vig market triplets sum to 100%, 438 odds rows explicitly unavailable.
- Classification remains `INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY`. Source generation 4 Dec 22:31:22 UTC was 176.28 hours old at N3 export; latest admitted actuals retrieval remains 9 Dec 06:06:12 UTC (approximately 72.97 hours old at this checkpoint). This is not a live refresh. V1.6, LTSS V1.1 and betting eligibility remain unavailable/not certified. Preserve all explicit field-level gaps.

### Live workflow, PR and CI audit
- No GitHub Actions runs were in progress at the time of inspection. Latest relevant successful main test run: `48943622707` (locked snapshot alignment tests, 12 Dec 06:49:31 UTC; commit `221b8cc5c0c911b031240778083b024af7985c30`). It corrected a YAML multiline trigger assertion. Earlier failed attempts `48943603061` and `48943401067` were superseded by this successful run.
- N3 export run `48943385535` is SUCCESS. Its related run `48943385505` failed the snapshot-alignment check, but the corrected rerun above passed. Match-potential cache regression `48943385494` and research forecast contract `48943385510` passed.
- PR #97 is merged and its V2 append/evidence-risk repair is present. PR #83 remains open/draft as a read-only archived-cache reconciliation record; it is not a workbook release and does not close the missing-history data gates. No new release PR was created in this checkpoint.

### Shared FootyStats budget controller and request usage
- Re-read `docs/master_omi/reliability/FOOTYSTATS_GLOBAL_BUDGET_DESIGN_2026-12-11.md` and current provider workflow files. The durable shared ledger, atomic reservation client, per-attempt persistence/interception, child reservation propagation, settlement and crash/recovery leases are still NOT IMPLEMENTED / NOT CERTIFIED. All nine direct provider workflows remain fail-closed behind `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'` and the shared serialization group.
- Provider calls and provider/one-click/final-gate/export dispatches for a live refresh remain prohibited. Provider requests made by this checkpoint: 0. Actual available account capacity was not exposed by the inspected repository/Library evidence and is therefore UNKNOWN; do not infer it from historical 317/500. Governing policy remains max 1,500 actual requests per rolling 60 minutes, 1,350 operating target, 150 reserve, subject to a lower provider-side limit.

### Historical-source recovery and automation state
- Authorized Library search for the seven exact League Form / Team O1.5 files (`current_roster.csv`, `current_roster_manifest.csv`, `current_fixture_match_history.csv`, `current_fixture_match_manifest.csv`, `season_league_map.csv`, `two_year_scorelines.csv`, `two_year_history_manifest.csv`) did not locate a complete archive. Public main tree likewise contains no files with these exact names. The known selected-fixture fragments and incomplete Run64 archive are not substitutes. Complete two-year seasons 16708 (Uruguay) and 17326 (Australia A-League) remain unrecovered.
- All three automations re-read enabled/active: Build & Forecast V3 (:00, sole writer), Signal & Forecast Validation V3 (:20, read-only), Artifact QA V3 (:40, read-only). Their latest recorded results are not equivalent: Signal's latest run completed; Artifact QA's latest stored run was a failed/blocked N2-era result and still needs its next read-only cycle to record N3 explicitly. The builder's stored run metadata shows a stale in-progress run record from 07:03 UTC, while GitHub reports no active workflow; treat that task-run status as stale/unresolved metadata, not proof of an active export.

### Changes, blockers and next action
- No workbook was rebuilt or modified; no provider calls were made; no Oracle V1.6 logic or canonical worksheet was touched. No repeated same-hash export was launched.
- Non-duplicative next work: implement the shared numerical ledger/client/reservation layer across every direct caller, add the full race/retry/pagination/429/interruption/recovery contract tests, then obtain independent certification before enabling any provider workflow. In parallel, continue searching only for complete authorized historical archives; do not admit partial fragments.
- User action required: NONE for the interim N3 workbook. No provider-capacity approval can substitute for the missing controller or provider-side capacity evidence.


## 40. 12 December 2026, 12:01 SAST (10:01 UTC) — N3 archived, locked and handed to Nolan for review

### Canonical artifact and durable storage
- Canonical N3 review workbook: `OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`.
- Verified SHA-256: `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`; the exact local artifact used for hashing exists at `/mnt/data/omi_n3_inspect/OMI%20Report%2012%20Dec%202026%20INTERIM%20STALE%20N3.xlsx`.
- Durable Library archive: `/Project Oracle/Reports/OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`; Library file ID `file_00000000ed708211abcc7e243506ff6d`, Library file ref `libfile_f7acc549649c81919749a5a3ce7b3a22`. The exact path was re-listed after upload and confirmed present (8,695,912 bytes).
- GitHub Actions run #48943385535 is SUCCESS; artifact ID `16604255712` (artifact retention ends 11 Jan 2027). Prefer the permanent Library copy; the GitHub artifact is a secondary, expiring copy.
- PR #97 is merged as `12bbc93b0d868cfa9393901ea7414cb03de77f57`; lifecycle correction/export source commit is `c914808def85c55202e58543ce9c4a0a31bf4f86`. Current main has continued with documentation commits after these production changes; always recheck live HEAD.

### Locked scope, structure and QA state
- Report ID `OMI-2026-12-04_2026-12-16`; exact UTC dates 4–16 Dec 2026 inclusive; 50 leagues; 533 unique exact provider Fixture IDs. No substitution with rolling dates, November data, 565-row legacy reconciliation or upcoming-only rows.
- `Market Intelligence CURRENT`: 533 fixture rows × 288 columns A:KB. Existing A:JN retained; supplemental V2 is appended only at JO:KB. Canonical `Market Intelligence` A:JD is unchanged, with full-width deterministic comparison PASS.
- `OMI REBUILD`: 534 × 289 (A:KC), 153,504 formulas, zero empty formula caches, zero cached Excel errors.
- Actuals lifecycle: 243 SETTLED, 56 past kickoff / awaiting verified result, 234 future. Ten fields × 533 fixtures independently checked; zero mismatches.
- Run 85 evidence-risk labels/rationales: Home 511 LOW / 22 MODERATE; Away 511 LOW / 22 MODERATE. TFSI V1.0 research records 533/533 (75 full / 458 partial), distinct from LTSS. Market-implied no-vig 1X2: 95 verified triplets, each sums to 100% within tolerance; 438 rows have explicit unavailable reasons.
- These values and all prior release QA are fully detailed in `docs/master_omi/N3_RELEASE_LOCK_2026-12-12.md`.

### Release class and remaining field gaps
- N3 is `INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY`, not fresh-source, production-certified or betting-certified. Pre-match source generated 4 Dec 2026 22:31:22 UTC and was 176.28 hours old at N3 export. Latest admitted actuals retrieval is 9 Dec 2026 06:06:12 UTC.
- V1.6 forecasts and eligibility, JI:JN research goal forecasts, LTSS V1.1 IR:JD, full league cohort/form CP:CQ/CR:CU, exact-Team-ID two-year Team O1.5 FW:FX, fixture-level xG, provider fixture-level win/draw/risk fields and missing H2H/standings/history remain unavailable where their source or locked method is absent. Never fabricate or substitute.
- 45 provider match-detail failures, one fixture identity mismatch, 22 standings positions and the seven League Form / Team O1.5 source files plus complete seasons 16708 / 17326 remain recovery tasks.

### User review state and no-repeat rule
- Nolan has said he will review N3 and advise. User action required now: NONE. Do not ask for another workflow dispatch or repeat any prior API/range/model decisions.
- Do not generate another offline export from the same pinned source/manifest hashes; do not overwrite the Library N3 file. N3 is the immutable review baseline.
- On receipt of workbook feedback, capture each exact sheet/column/cell or rule, identify upstream owner/source, correct root cause, add regression coverage, preserve existing sheet extents/values/formulas and create a new version only when needed. Independently QA the changed workbook before delivery.
- If inputs have not changed and Nolan has not supplied review changes, do not repeat the same scan or build. Continue only non-duplicative source recovery and the shared provider quota-controller engineering.

### Persisted user decisions and upstream/downstream safety
- Provider requests: maximum 1,500 actual requests in any rolling 60 minutes, target 1,350 and reserve 150, subject to lower provider-side capacity. Old 500 cumulative / 317 used / 183 remaining figures are superseded historical provenance only.
- No provider calls or provider/one-click/final-gate dispatch until a durable shared race-safe numeric rolling-hour ledger/reservation controller is implemented across every caller and independently certified. Workflow queue serialization is not enough. Provider calls this remediation: ZERO.
- Workbook protection is dynamic per worksheet to its actual last populated column. Preserve formula/value/type/comment/format/metadata/order; append only beyond existing last populated column. Do not modify canonical A:JD or existing CURRENT A:JN.
- Builder remains the sole writer; Signal and Artifact QA are read-only. No new writer or duplicate export path.
- User-approved analysis-only release does not promote V1.6 production probabilities or betting eligibility. TFSI is never LTSS; market odds never Oracle probabilities; team-season xG never fixture xG.

### Automation registry correction
- At the 12:01 SAST live registry check, Build & Forecast V3 was initially PAUSED, Signal & Forecast Validation V3 ACTIVE, and Artifact QA V3 PAUSED. This corrects earlier status claims.
- Builder and Artifact QA were re-enabled; all three saved prompts were updated to the N3 release lock. A second live registry read confirmed all three ENABLED / ACTIVE. Next runs: Signal 12:20 SAST, Artifact QA 12:40 SAST, Builder 13:00 SAST. The most recent stored Builder and QA task records remain FAILED from earlier (07:00 / 07:40 SAST) runs; activation is not proof of a successful scheduled run. Signal's most recent stored run completed. Verify real results at the next executions.
- Schedules remain Africa/Johannesburg hourly offsets: Builder :00 (single writer), Signal :20 (read-only), QA :40 (read-only). Avoid repeated same-hash exports: builder should not issue another XLSX until review feedback or a material upstream generation change.

### Canonical next step
- Nolan reviews the archived N3 workbook and sends feedback. No user action is currently required.
- Before every future continuation read `docs/master_omi/N3_RELEASE_LOCK_2026-12-12.md`, then this living handover and `MASTER_OMI_START_HERE.md`; current N3 must not be reconstructed from scratch.


## 41. 15 December 2026 — FootyStats-only provider cutover

- Nolan explicitly confirmed OpenFoot is no longer used. FootyStats is now the sole approved active provider for fixture refreshes and current intelligence. This supersedes earlier OpenFoot validation, comparison and fallback instructions. Historical OpenFoot artifacts remain archival only.
- Public repository baseline inspected: `1fdf23930252db57dc225aa75385022ab241d3ab` (`dtnzv5by8c-ship-it/oracle-validation-learning` only). No private repository access.
- Current approved producer: `.github/workflows/oracle-50league-upcoming-mi-build.yml` (Oracle 50-League Upcoming Fixture + MI Build). It requires exact start/end dates and an explicit per-run `max_api_requests` value. That per-run counter is not the shared global rolling-hour controller.
- Retired OpenFoot workflows are being removed from the active default-branch path: `openfoot-27-league-coverage.yml`, `openfoot-target-competition-audit.yml`, and `oracle-50-league-live-fixture-source-validation.yml`. The old audit scripts remain for traceability but are guarded to exit before network access.
- Current locked report ID remains `OMI-2026-12-04_2026-12-16`, 4–16 December UTC inclusive, 50 leagues, 533 exact provider Fixture IDs. Its source generation is 4 Dec 2026 22:31:22 UTC and is stale against the 60-minute freshness SLA. The separate 565-row generation has 32 out-of-cohort IDs and cannot replace or be fuzzy-trimmed into the locked cohort.
- N3 remains the only available controlled workbook: `OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`, SHA-256 `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`, 533/533 IDs, independently QA-passed for interim analysis only. It is not fresh, production-certified or betting-certified.
- Live automation registry checked 15 Dec 2026: Build & Forecast V3, Signal & Forecast Validation V3, and Master OMI Artifact QA V3 are all PAUSED. Their stored runs are not evidence of a current fresh build. Keep paused until a safe provider route and quota guard are certified.
- No FootyStats or OpenFoot requests were made in this cutover review. Do not dispatch the FootyStats producer until a shared, race-safe numerical ledger/reservation controller covers every direct provider caller and is independently certified. Limits: 1,500 actual HTTP attempts maximum per rolling 60 minutes; operate at 1,350 and reserve 150; respect any lower provider-account capacity.
- Next engineering priority: implement and certify that controller. Then dispatch only the FootyStats producer for an explicitly approved exact window, reconcile same-generation IDs, rebuild all current intelligence, export, independently QA the actual XLSX and update this handover with evidence.


## 41. 15 December 2026 — user-approved reporting window supersedes prior next-report scope

**Authoritative current report ID:** `OMI-2026-12-11_2026-12-23`  
**Exact reporting window:** 11 December 2026 through 23 December 2026 inclusive, UTC.  
**Governed universe:** 50 leagues.  
**Approved provider:** FootyStats only; OpenFoot retired.

Nolan explicitly instructed that this window be locked. The live source of truth is `config/master_omi_reporting_period.json`. The configuration has been updated to this exact range and includes the 1,500 / 1,350 / 150 provider request policy with dispatch blocked while the guard is uncertified.

The fixture cohort for this period is **NOT GENERATED**. The former 533-fixture cohort belongs to the 4–16 December reporting period. It must not be reused, trimmed, extended, or mixed into the new generation. After the shared provider controller is independently certified, build a fresh 50-league fixture spine for the exact 11–23 December UTC dates and record its exact IDs, generation time, manifest and hash.

Provider dispatch remains prohibited. The durable shared race-safe rolling-60-minute ledger, atomic reservation control, all-caller enforcement and independent certification are not complete. Enforce the 1,500 hard ceiling, 1,350 operating target and 150 protected reserve across every actual HTTP attempt, retry, pagination call and concurrent workflow. No workflow dispatch, producer call, child workflow or provider-backed export was started for this lock.

The prior 4–16 December config was copied byte-for-byte to `config/archive/master_omi_reporting_period_2026-12-04_2026-12-16.json`. The offline 533-fixture historical validator was updated to pin and read that archived configuration, and a regression test was added so the old snapshot remains historically requalifiable without making it the active reporting window. This archive change does not make the old fixture source fresh.

The previous 500 cumulative allowance is superseded. The archived 500 ceiling and historical 317/500 values are provenance only. The orchestrator's old 500-attempt run reservation must be redesigned to reserve against the shared global controller and the 1,350 operating target while protecting the 150 reserve; do not use it to constrain or bypass the new policy.

**Next action:** implement the shared FootyStats ledger/client/reservation controller, prove every provider caller is guarded and pass concurrency, pagination, retry, failure and 429 tests. Independently certify the active ledger/guard manifest. Only then run the one-click pipeline for `report_start_date=2026-12-11` and `report_end_date=2026-12-23`.


## 42. 15 December 2026 — workflow run-readiness audit (provider budget and mixed-period cohort)

**Decision: DO NOT DISPATCH YET.** No provider requests were made in this audit.

### Live workflow findings

1. Nine known FootyStats entry-point workflows were inspected on main. Their provider jobs retain the fail-closed \`FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'\` condition and common job-level \`oracle-footystats-global-budget\` concurrency group. This is serialization only; it is not an actual request ledger or quota reservation.
2. \`config/footystats_shared_rolling_budget.json\` is still absent. No durable shared request client, timestamped actual-attempt ledger, atomic full-run reservation, child reservation propagation, settlement or crash-recovery lease has been implemented/certified.
3. The one-click coordinator \`.github/workflows/oracle-public-current-cohort-pipeline.yml\` still hardcodes \`APPROVED_MAX_API_REQUESTS=500\` and passes 500 to the producer. The coordinator checks for an ACTIVE 1,500/1,350/150 budget manifest, which is missing. The old 500 constant must be replaced with an atomic reservation computed from verified safe global capacity and actual provider-account capacity; do not merely change it to 1,350.
4. The producer \`.github/workflows/oracle-50league-upcoming-mi-build.yml\` excludes any fixture whose kickoff is at or before the generation timestamp and validates that every output kickoff is in the future. The newly locked 11–23 December report window overlaps dates already past at this checkpoint (11–14 December). Therefore, the existing upcoming-only producer cannot supply the complete requested window.
5. The pipeline needs separate exact-ID lanes for past fixtures/results and future fixtures/pre-match intelligence. Past fixtures must use trusted final actuals only unless original admissible pre-kickoff feature captures are available. A historical \`max_time\` query executed after kickoff does not qualify as a pre-match capture/retrieval. Missing pre-match fields must remain explicitly unavailable; no post-match leakage.

### Release preconditions and next action

- Implement the durable shared FootyStats ledger/client and atomic reservations across every provider caller.
- Preserve 1,500 hard cap / rolling 60 minutes, 1,350 operating target and 150 reserve; account for every retry, pagination and failed attempt.
- Replace the coordinator's legacy 500 constant and propagate one reservation through all children.
- Correct the 11–23 December cohort pipeline to reconcile historical actuals and future fixtures into the full exact 50-league window without fuzzy joins or mixed generations.
- Pass offline concurrency, retry, pagination, HTTP 429, failure, cancellation/recovery and all-caller bypass tests; independently certify the active manifest and actual usage.
- Only then dispatch the one-click pipeline with \`report_start_date=2026-12-11\` and \`report_end_date=2026-12-23\`.

Detailed source audit and preflight contract: \`docs/master_omi/reliability/FOOTYSTATS_BUDGET_AND_WINDOW_PREFLIGHT_2026-12-15.md\`. Original budget design superseding addendum: \`docs/master_omi/reliability/FOOTYSTATS_GLOBAL_BUDGET_DESIGN_2026-12-11.md\`.

**User action required now: NONE.** Keep the three automations paused and provider switch OFF. Do not ask Nolan to launch a workflow until the gates above are independently evidenced.

## 43. 15 December 2026 — live follow-up check and user-assistance request

Live main HEAD was rechecked: 8bb212aa2dfa324e15a301dc4ee5f23b4f7391ba. The authoritative reporting config remains OMI-2026-12-11_2026-12-23, 50 leagues, FootyStats only, cohort NOT_GENERATED, provider dispatch false and budget controller NOT_CERTIFIED. The required shared ledger file is absent. The coordinator still contains its legacy 500-attempt constant; the producer is upcoming-only.

All three Project Oracle automations remain paused. Latest stored results: Builder FAILED (12 Dec), Signal completed (14 Dec), QA FAILED (12 Dec). Their saved prompts contain the current reporting window and the no-dispatch readiness override. No automation was enabled or run. No provider call was made.

Open PRs #81 and #83 remain drafts and do not resolve the provider controller or new-period readiness. No push-triggered Actions run was returned for the latest documentation-only HEAD.

Authorized Library search returned:
- N3 interim stale workbook, whose admitted actual-results retrieval timestamp is 2026-12-09T06:06:12.733880Z;
- old Run100 fixture spine for 4–16 December, not the new 11–23 December cohort.
No newer results export for 11–14 December was identified in the relevant returned Library records.

Optional useful user input: an offline FootyStats completed-fixture/results export for 11–14 December. Required identity/provenance fields: provider Fixture ID, ordered home/away Team IDs, league-season ID, kickoff UTC, final status, home/away goals, source/export provenance and retrieval timestamp. It can populate actuals only after exact identity validation; it cannot create pre-match features or substitute for original pre-kickoff captures. Do not request or upload API secrets.

Next actions: implement shared ledger/client/reservations; replace the legacy coordinator cap and propagate atomic reservations; implement exact-ID historical-actual plus future-pre-match cohort handling; offline tests and independent certification; only then dispatch the one-click pipeline for 11–23 December. Detailed report: docs/master_omi/reliability/FOOTYSTATS_BUDGET_AND_WINDOW_PREFLIGHT_2026-12-15.md.

Nolan: no workflow is required now. Upload the 11–14 December results export only if you already have one; otherwise no additional action is needed while the software gates are built.

## 44. 15 December 2026 06:41 UTC — documentation checkpoint confirmation

Live main now resolves to 4153b4b60a0e87c122ffc1f557e68eb37604be3f (latest commit: “Record latest live state and optional results source”). This advances only the documentation trail after Section 43; it does not change provider workflow code, the locked config, the missing shared ledger, the coordinator's legacy 500 constant or the upcoming-only producer. All previous blockers and the no-dispatch decision remain in force. No provider request or workflow run was initiated.
