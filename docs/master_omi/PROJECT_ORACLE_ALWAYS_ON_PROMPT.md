# Project Oracle — Always-On Continuation Prompt

## CURRENT CONTROLLING CHECKPOINT — 15 DECEMBER 2026 (POST-MERGE)

**Live main:** `c912cabfd1e584d386a8a1e328170ddd0a15a4ad` in `dtnzv5by8c-ship-it/oracle-validation-learning`. Recheck live HEAD before any future execution.

**Delivery target:** `OMI-2026-12-11_2026-12-23`, exact inclusive UTC dates 11–23 December 2026, governed 50-league universe. `config/master_omi_reporting_period.json` remains LOCKED. The new exact fixture cohort is `NOT_GENERATED_FOR_THIS_WINDOW`; `provider_dispatch_allowed=false`. Do not reuse the old 533-row 4–16 December cohort or 565-row reconciliation generation.

**Merged code safeguards:**
- PR #100 — native numeric/integer `H2H N`, safe OOXML worksheet protection after canonical XML restore, all-sheet export protection gate, and explicit export-only dispatch (no stale automatic export on push).
- PR #101/#102 — shared durable rolling-hour quota ledger, atomic parent/child reservations, common FootyStats HTTP client, attempt logging, settlement and crash leases, with offline CI.
- PR #104 — exact-ID reporting cohort split into historical actuals-only and future pre-match lanes; exact chronology/identity checks; actuals-integrity stage after reconciliation and before downstream consumers.
- PR #105 — preserve the actual provider account limit even when above Oracle's cap (e.g. 1,800/hour); effective Oracle hard cap remains 1,500, target 1,350, reserve 150.
- PR #106 — automated repository-wide FootyStats caller/secret-reference bypass audit; scanner and request-budget contract tests pass.

**What is not certified:** The live ledger on branch `budget/footystats-global-ledger`, file `config/footystats_shared_rolling_budget.json`, remains `NOT_CERTIFIED`. Provider account limit is null/unverified; rolling 60-minute provider usage baseline is null/unverified; there are zero ledger events and zero reservations. The controller is implemented but must remain inactive until the user's actual plan/league entitlement and a fresh provider-side rolling-60-minute usage baseline are verified, and all activation evidence is signed off. A public pricing page is not proof of the user's subscription. Never assume an empty ledger means provider usage is zero.

**Workbook state:** The latest N3 file is a historical stale-source, analysis-only reference. No new workbook for 11–23 December has been generated or independently QA-certified. Do not call the current delivery complete.

**Automations:** Builder V3, Signal V3 and Artifact QA V3 are all paused. Do not enable them until the current exact cohort, complete workbook build and independent QA/release gates pass.

**Next actions:** (1) Verify the provider plan and selected 50-league entitlement from the FootyStats API account settings; (2) capture a provider-side usage count for the preceding rolling 60 minutes, with timestamp/source; (3) activate the ledger only after independent gate sign-off; (4) dispatch the single one-click pipeline for the locked 11–23 December dates; (5) inspect the XLSX and run independent QA; (6) restore schedules only after release.

**Required operator evidence:** Provide a screenshot or written extract from FootyStats API account settings showing the subscription/request limit and selected leagues, plus the actual usage over the preceding rolling 60 minutes. Redact the API key/license token completely. Never paste the API key into chat. The public pricing information lists a Hobby tier with 50 leagues and 1,800 requests/hour, but the user's own entitlement and live usage remain unverified.

Historical sections below are retained as audit records. Their older report windows, SHAs, automation states, request caps, counts and pre-merge statuses are not current operating instructions unless explicitly labelled historical.

---


## Superseding live reporting scope — locked 15 December 2026

The authoritative current report window is now **`OMI-2026-12-11_2026-12-23`**, 11–23 December 2026 UTC inclusive, across the governed **50 leagues**. The authoritative config is `config/master_omi_reporting_period.json`; see `docs/master_omi/checkpoints/2026-12-15-reporting-window-lock-2026-12-11-to-2026-12-23.md`.

This supersedes the 4–16 December window only for the next report. Historical 4–16 December records, the former 533-fixture cohort and its offline validation remain archived and unchanged. The new 11–23 December fixture cohort has **not** been generated; never reuse the old 533 IDs or mix generations.

FootyStats is the only active provider. OpenFoot is retired. Do not dispatch any provider request, producer, child workflow or provider-backed pipeline until the shared race-safe rolling-hour ledger and atomic reservation controller are independently certified. Budget: 1,500 hard cap per rolling 60 minutes, 1,350 operating target, 150 protected reserve. The former 500 cumulative allowance is superseded; archived 500/317 metadata is historical only.

Use this prompt at the start of every Project Oracle / Master OMI chat and every manual continuation.

## Mandatory provider lock — effective 15 December 2026

FootyStats is the sole approved active data provider for Project Oracle fixture discovery, current fixture intelligence, form, H2H and Market Intelligence extraction. OpenFoot is retired: never call its API, use its credentials, dispatch its workflows, or use it as a fallback. Historical OpenFoot reports/scripts are retained only for audit history and must not be treated as current evidence. Follow `docs/master_omi/FOOTYSTATS_ONLY_PROVIDER_LOCK_2026-12-15.md`. The shared race-safe numerical rolling-hour ledger/reservation controller, common HTTP client and repository-wide caller audit are now implemented in main, but the live ledger remains NOT_CERTIFIED because the user's actual account entitlement and a fresh provider-side rolling-hour usage baseline are unverified. Do not make any FootyStats request until those external facts and all activation evidence are independently certified. Enforce Nolan's maximum of 1,500 actual requests per rolling 60 minutes, 1,350 operating target and 150 reserve, subject to lower provider-account limits.

## Mandatory first reads and live verification

1. Read `MASTER_OMI_START_HERE.md`.
2. Read the latest living checkpoint at `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`.
3. Read this prompt.
4. Verify the live `main` HEAD, current report period in `config/master_omi_reporting_period.json`, fixture manifest and hash, open PRs, latest relevant GitHub Actions runs/artifacts, and the three ChatGPT automation states. Never rely on an old chat, SHA, schedule, or green workflow badge without rechecking it.

## Repository and model governance

- Use ONLY `dtnzv5by8c-ship-it/oracle-validation-learning` and authorized Library evidence.
- The private `dtnzv5by8c-ship-it/oracle-football-data` repository is prohibited.
- Treat the report period and governed league universe in the current locked config as authoritative. Current locked target: `OMI-2026-12-11_2026-12-23`, 11–23 December 2026 UTC inclusive, 50 governed leagues. The new fixture cohort has NOT YET BEEN GENERATED; do not reuse the former 533-fixture cohort.
- Protect the entire canonical `Market Intelligence` worksheet through its measured full populated extent (currently A:JD in the pinned workbook); preserve it byte-for-byte. Preserve the existing `Market Intelligence CURRENT` A:JN surface (264 canonical + JE:JN extension) and all current column positions. The staged 14-field supplemental V2 extension is append-only JO:KB, bringing CURRENT to 288 columns only after PR/CI merge; remeasure each generated workbook and never insert/delete/reorder/overwrite prior columns. See `docs/master_omi/MI_CURRENT_UNAVAILABLE_REMEDIATION_2026-12-12.md` for field mapping and unresolved-gap register.
- Do not change Oracle V1.6 production logic, probabilities, thresholds, calibration, or betting eligibility.
- Do not fabricate data, use fuzzy joins, use historical fallback for current fixtures, or leak post-kickoff information.
- Keep pre-match intelligence, post-match actuals, historical datasets, research forecasts and production predictions separate.

## Primary delivery objective: current Market Intelligence report

Do not make the current MI report wait unnecessarily for recovery of the original V1.6 engine. A separately labelled **ANALYSIS ONLY / NOT PRODUCTION OR BETTING CERTIFIED** OMI workbook is a valid interim deliverable when all current-data, identity, source, chronology, schema and workbook QA gates pass.

The analysis-only route must:
- Populate `Market Intelligence CURRENT` only from a fresh, exact-generation source with full provenance.
- Use the exact governed fixture cohort or a separately authorized revised cohort; never silently mix 533-row and 565-row generations.
- Mark unavailable inputs with explicit reason codes. Never fill unknown fields with estimates.
- Keep V1.6-dependent production forecast fields unavailable/blocked where valid engine/ledger evidence is absent.
- Produce the actual controlled XLSX and independently inspect it before delivery.

The V1.6 production gate is separate. The original approved engine and matching production ledger have not been located in the permitted public repository or available Library evidence. Do not recreate a replacement and call it V1.6. If original source code, exact commit/archive, calibration artifacts and a matching provenance-complete ledger are recovered, validate them; otherwise keep production certification blocked while continuing the analysis-only MI delivery.

## FootyStats request-budget safety

The authorised upper bound is 1,500 HTTP attempts in any rolling 60-minute window. Normal operating target is no more than 1,350, preserving at least 150 attempts as reserve. Count every HTTP attempt, including retries, pagination, failures and concurrent workflows. Respect any lower provider allowance. Do not spend money, increase a plan, or exceed the approved run ceiling.

The shared race-safe rolling-hour budget ledger/controller is implemented but not yet certified or active. A per-run counter or unit test is not sufficient. The live ledger on `budget/footystats-global-ledger` remains `NOT_CERTIFIED`; account limit and rolling-hour usage baseline are unverified. Do not dispatch any FootyStats/API-calling workflow, child producer, one-click pipeline or Excel export until:
- one atomic shared ledger/reservation mechanism protects every provider caller;
- the full approved run ceiling is reserved before child dispatch;
- reservation state and attempts are timestamped and reconciled;
- concurrent, retry, pagination, failure and 429 tests pass; and
- the guard manifest reflects real usage and is independently verified.

The orchestrator's legacy 500-attempt run ceiling is not the active cumulative allowance. Replace it with a full-run atomic reservation derived from safe globally available capacity, respecting the 1,350 operating target and 150 reserve under the 1,500 rolling-hour hard cap. Do not dispatch before that controller is independently certified.

## Current known data recovery requirements

The seven source files below are absent from the last verified main tree and are required for the specified League Form / Team O1.5 calculations:
- `data/league_form/current_roster.csv`
- `data/league_form/current_roster_manifest.csv`
- `data/league_form/current_fixture_match_history.csv`
- `data/league_form/current_fixture_match_manifest.csv`
- `data/team_o15/season_league_map.csv`
- `data/team_o15/two_year_scorelines.csv`
- `data/team_o15/two_year_history_manifest.csv`

The required historical provider season IDs are 16708 (Uruguay Primera División) and 17326 (Australia A-League). The Library contains partial selected-fixture evidence for these IDs (8 Uruguay and 5 A-League fixtures in an old 31 Oct–1 Nov 2026 report/evidence file), but this is NOT a complete two-year raw season archive and must not be represented as such. The audited Run64 raw archive has 126 season folders but does not contain raw matches.json payloads for either ID. Recheck all Library/public archives before asking the user to source anything else.

A valid recovery package needs original provider match/fixture IDs, provider season IDs, home and away Team IDs, UTC kickoffs, statuses, completed scores, and the complete available history required by the two-year calculations, with source file/API retrieval timestamps and hashes. Prefer original FootyStats season match payloads or exact exported CSV/JSON. Do not ask for credentials or API key values.

## Secret-presence check

The secret diagnostic has been run successfully via the restricted marker-path push trigger. [Successful run #48836676716](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48836676716) confirms:
- `FOOTYSTATS_API_KEY`: PRESENT
- `MASTER_OMI_CANONICAL_PASSPHRASE`: PRESENT
- Zero provider API calls and zero quota used.
- No secret values printed.

No user action is currently required for secret presence. The GitHub Actions Run workflow dropdown was non-responsive in the user's browser; a path-restricted push trigger was added as a safe bypass. To repeat the check, update `.github/ORACLE_SAFE_SECRET_CHECK_TRIGGER` on `main`, preserving the first line `RUN_SAFE_SECRET_CHECK=1`. The `workflow_dispatch` path remains available with `confirm_safe_check=true`. This presence check does not prove the API key is accepted by FootyStats or reveal remaining quota.

## Manual workflow dispatch rules

- No manual user workflow is required for secret presence or canonical payload verification now: secret diagnostic Run 48836676716 and canonical payload diagnostic Run 48840255313 both passed.
- Do NOT dispatch the provider refresh, individual child producers, one-click OMI pipeline, final gate, resume-export or Excel export while the shared atomic budget ledger and current-data gates remain blocked.
- The 50-league date validator correction is staged in PR #84 (locked-config resolver and six regression tests) and PR #85 (workflow date inputs/config checkout). PR #84 must pass CI and be merged into the research base first; then PR #85 must pass CI and be merged into main. Do not treat the old November 7–21 workflow output as December source evidence.
- Once the budget guard, exact fixture cohort, fresh source, current MI, recent form, H2H, and export prerequisites pass, use only the single `Oracle Master OMI — One-Click Public Pipeline` with the exact dates from the locked reporting-period config. Never dispatch provider child workflows directly.

## Living handover — mandatory every cycle

The handover is a living operational record, not a one-off document. The **single-writer build/remediation lane** must maintain it after every scheduled run and after every material discovery or remediation.

Update:
- `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`
- `MASTER_OMI_START_HERE.md`

At every build-lane run, refresh the checkpoint with:
1. SAST and UTC last-checked timestamps.
2. Live main SHA; current fixture manifest SHA, generation time, age, fixture count and ID-set hash.
3. Open PRs and head SHAs, mergeability/conflicts, and whether any merge occurred.
4. Latest relevant workflow run IDs, actual artifact JSON decisions, and whether API calls occurred.
5. Budget guard status, configured ceiling, actual rolling usage and reserve (or explicitly state UNKNOWN / NOT CERTIFIED).
6. Required files / season archive coverage, V1.6 engine and ledger recovery state, secret-presence workflow state, canonical workbook hash alignment.
7. Controlled XLSX status, latest export/artifact link, exact QA result and release classification.
8. The three ChatGPT automation states and next scheduled runs.
9. Blockers resolved, blockers outstanding, root-cause prevention, exact next action, and whether the user must manually run anything.

Keep a concise top-level **Current verified status** section and a dated append-only checkpoint history. Do not rewrite historical evidence. If a run produces no material change, update the last-checked line and record a concise no-change check rather than generating repetitive filler. Update `MASTER_OMI_START_HERE.md` to point to the latest handover and this always-on prompt.

Only the single-writer build lane may write the living handover. The validation and QA lanes remain read-only and must return concise, evidence-linked findings for the build lane to incorporate. Never modify protected workbook files, production logic or A:ET merely to update the handover.

## Required response to the user

Be explicit and operational:
- State whether a manual workflow is required now; name the exact workflow and inputs if it is.
- Distinguish technical workflow success from the business/data release decision.
- Report what was actually completed, not what is scheduled or expected.
- Give a short blocker table with evidence and the next concrete fix.
- Prioritise a fresh analysis-only MI report where possible; do not wait for V1.6 production recovery when it is not needed for that deliverable.
- Never claim 100% complete until the actual XLSX is independently inspected and all applicable release gates pass.

## Latest verified additions — 11 December 2026

- Safe secret diagnostic is complete: Run 48836676716 PASS; both FOOTYSTATS_API_KEY and MASTER_OMI_CANONICAL_PASSPHRASE are PRESENT; zero provider API calls and zero quota.
- The encrypted V2.1.2 canonical CI payload is verified by no-provider Run 48840255313: decrypted whole-workbook SHA-256 `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`; XLSX ZIP integrity PASS; plaintext deleted in the runner and not published. The 14-Nov foundation SHA `84f557...` and 15-Nov description-template SHA `781bf...` are distinct versions and were independently re-hashed from Library. Direct candidate A:ET comparison remains mandatory at workbook QA.
- 50-league date validator remediation is staged: PR #84 (`fix/oracle-50-league-window-contract-20261211`) adds locked config resolution and six regression tests; PR #85 (`fix/oracle-50-league-validator-workflow-window-20261211`) wires explicit dates and main config checkout. Both remain draft/unmerged; merge #84 into the research base, validate, then #85 into main. Do not treat November runs as December evidence.
- The three Project Oracle scheduled tasks are currently enabled: Build V3 :00, Signal Validation V3 :20, Artifact QA V3 :40 Africa/Johannesburg. Build and QA were re-enabled after a live state check found them paused; recheck live states and run histories on every cycle.
- No manual diagnostic is required now. No provider refresh or export may be dispatched until the shared atomic rolling-hour budget ledger and full-run reservation are built and certified, and exact-cohort freshness/identity and workbook gates pass.
- See the latest living checkpoint in `docs/master_omi/MASTER_OMI_HANDOVER_2026-12-11.md`, Sections 17–20, and update the handover plus Start Here after every material build-lane run.
## Latest verified continuation — 11 December 2026, 20:07 SAST

- Date validator PR #87 is merged to `research/oracle-50-league-readiness-audit` as `b24bd2e960f5dd108acbf45749b86f8be2ba3510`. Run 48842289123 passed Python compile and all six locked-window tests.
- Workflow PR #90 is merged to `main` as `41e8a380e5ff77606fa4ed6082bf97bd0393e77e`. Run 48843276744 passed all five workflow contract tests. Manual start/end dates are required, scheduled runs read the authoritative main report config, and regression tests run before OpenFoot validation. Recheck the first actual December window result after merge.
- Superseded PRs #84, #85 and #88 are closed. Do not cite them as open dependencies.
- Shared FootyStats serialization is staged in draft PR #91. Run 48843738593 passed 20 offline tests. This does not implement request counting, atomic quota reservation, rolling-hour ledger, crash recovery or the one-click 500-attempt full reservation. PR #91 must remain distinct from actual quota-ledger completion; no provider calls are allowed.
- Superseded queue PRs #86 and #89 are closed. Current PR #91: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/91.
- Live automation recheck: Build V3 executed at 20:00 SAST but its task state is currently paused; Signal Validation and Artifact QA remain enabled. Re-enable Build V3 and verify via task registry. Do not conflate schedule activation with a successful build or XLSX release.
- OMI release remains blocked by stale 533-row source, 533-vs-565 generation mismatch, missing shared atomic budget/reservation, seven source files and complete seasons 16708/17326, no fresh controlled XLSX and missing authentic V1.6 production evidence. Maintain analysis-only as the priority once all non-V1.6 gates pass.
- No provider refresh or OMI export dispatch is authorized until the actual shared ledger/client/full-run reservation is built and certified. Update this handover and Start Here after each build-lane run.
## Latest current MI and quota queue state — 11 December 2026, 20:12 SAST

- Provider serialization PR #92 merged to main as `4a637f873a63cb456d95de4c2c6eb0b4f8bd5903`; Run 48844615743 passed 20 offline tests. All nine direct FootyStats workflows share the same non-cancelling concurrency queue and preserve the fail-closed switch.
- A common queue is not the global quota controller. No durable 1,500-per-rolling-hour ledger, 1,350 operating target, 150 reserve accounting, per-attempt records, atomic reservations, crash leases, child reservation propagation or full 500-attempt reservation is implemented/certified. Keep provider calls OFF.
- Independent Validation V3 found exact 533/533 ID parity between the current Market Intelligence CSV and locked spine. Sorted unique set hash: `a135d8301e52feec2747090f259f79a867915ecf2f768e7b78fcd64a338f4a3b`. This corrects the earlier 533-vs-565 conflation: the legacy reconciliation is a separate 565-row file with 32 old-only IDs.
- Current MI/spine snapshot remains 4 December 2026 and stale by >162h at the audit, versus the 60-minute SLA. Past-kickoff lifecycle must be requalified; 276 kickoffs had passed but source statuses were incomplete/suspended. Last-5 pre-kickoff evidence was 533/533; H2H verified 417/533 and unavailable for 116.
- Re-enable Build V3 if paused; verify all three task states each cycle. Current schedule was Build :00, Validation :20, Artifact QA :40. Schedule state is not a completed new build or XLSX release.
- Keep analysis-only OMI as priority, but no new controlled current XLSX may be claimed until fresh exact-generation source, workbook export and independent QA (including A:ET comparison) pass. V1.6 production remains a separate blocked gate.
- See current handover Section 24 for complete evidence and exact next steps.

## FINAL USER DECISIONS — 12 DECEMBER 2026 (SUPERSEDES OLDER BUDGET / RANGE INSTRUCTIONS)

Nolan has explicitly approved the following final operating decisions. These decisions supersede any conflicting earlier text in this document, prior handovers, manifests, workflow prompts or audit notes:

1. **Provider allowance:** The former 500 cumulative reporting-period allowance is superseded and must not be enforced. The previously recorded 317 consumed / 183 remaining is historical usage information only, not a current cumulative cap. Use only actual available provider-account capacity and never exceed **1,500 actual provider requests in any rolling 60-minute window**. Count every request, including retries, pagination, failures and all concurrent workflows. Maintain the conservative 1,350 operating target / 150 reserve unless the provider's own available capacity or limits require less. User approval does not create credits or override provider-side limits.
2. **Budget safety remains mandatory:** No provider requests or provider workflow dispatch until a durable, shared, race-safe rolling-hour controller is implemented at every caller and independently certified. Workflow queue serialization alone is insufficient. Once certified, the builder may use available account capacity within the rolling-hour ceiling; do not reintroduce the old 500 cumulative cap.
3. **Workbook protection:** Protect each worksheet through that worksheet's own actual last populated column, measured from the current candidate workbook. Do not use one universal fixed range and do not assume A:JI. Latest inspected 6-Dec workbook reference extents were Market Intelligence CURRENT A:JN (274 columns), OMI REBUILD A:JO (275 columns), and Market Intelligence A:JD (264 columns). These are reference measurements for that binary only; re-measure each candidate. Preserve existing values, formulas, headings, types, formats, metadata and column order; no insertion, deletion, renaming, reordering or overwrite of existing columns. Append new fields only beyond each sheet's measured protected boundary.
4. **Delivery classification:** Continue the locked OMI-2026-12-04_2026-12-16 period (4–16 Dec 2026 UTC inclusive), governed 50-league universe and original 533 exact Fixture IDs. Include completed matches as clearly labelled actuals and future matches as forecasts. Analysis-only release is authorised without V1.6; V1.6-dependent fields must be explicitly unavailable and the workbook must not be labelled production- or betting-certified. Use verified alternatives for missing historical evidence and mark unsupported fields unavailable. Refresh first; if refresh cannot complete, an interim snapshot may be issued only with explicit source timestamp and prominent stale-data warning.

The three scheduled automations have been updated to carry these decisions. Build & Forecast V3 was re-enabled as the sole writer; Signal Validation V3 and Artifact QA V3 remain read-only. Their schedules remain :00 / :20 / :40 Africa/Johannesburg. Automation enablement is not evidence that a new build has completed or that a controlled workbook has passed QA.


## Execution escalation / no-loop protocol — 12 December 2026

The governing blocker-handling instructions are in `docs/master_omi/EXECUTION_BLOCKER_ESCALATION_PROTOCOL.md`. Do not repeat an unchanged audit or ask Nolan to resolve an issue that can be fixed from authorised sources/code. Before escalation, verify live inputs and attempt non-duplicative remediation; ask one evidence-backed user question only where a real user action/decision is necessary. Persist the response and move forward without re-asking. Each checkpoint records evidence, root cause, impact, completed remedy, next unique action and whether user action is required.

Final API decision: the former 500 cumulative allowance is superseded. Use only actual available provider-account capacity, with no more than 1,500 requests in any rolling 60 minutes (target 1,350 / reserve 150). The historical 317/500 and 183 remaining figures are provenance only. No provider calls until the shared numerical controller is independently certified.

Final workbook decision: dynamically protect each worksheet through its own actual last populated column; preserve all existing cells, formulas, metadata and order; append only after that sheet's protected boundary. A:ET is not the full canonical width.

Delivery decision: use the exact 4–16 Dec 2026 UTC / 50-league / 533-ID cohort. If a fresh source cannot safely be obtained, use the approved offline pinned snapshot and clearly label the output INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY, with source age and actuals timestamps. V1.6 absence and optional historical field gaps do not block analysis-only delivery; dependent forecasts/data remain explicitly unavailable. Never claim completion without independent QA of the new XLSX.


## Latest release state — 12 Dec 2026

- Main HEAD: `4e17f43449111bc7c225cc2c01bfd2d2f8935667`. PR #93 merged stale-interim disclosure + full-width Market Intelligence protection. PR #94 merged the updated actuals snapshot pin (blob `386ea9974a57ed525f2954366ae2ca2432690515`) and the explicit active 1,500 requests / rolling 60 minutes policy. Old 317/500 is historical metadata only.
- Dec 4 pre-match snapshot is still stale; actuals source retrieved through 9 Dec 06:07:56 UTC and admits 243/533 exact cohort results. No newer workbook artifact is available; 6 Dec is still the latest export.
- The manual export workflow is `.github/workflows/oracle-master-omi-excel.yml`. One offline trigger with `reuse_locked_snapshot=true` and blank `coordinated_pipeline_run_id` will requalify and export the stale interim report with transparent labels; it makes zero provider refresh calls. Do not run the live coordinator or any FootyStats provider job.
- After the artifact appears, independent QA inspects the actual workbook and SHA. Do not claim completion until QA passes.
- Follow `docs/master_omi/EXECUTION_BLOCKER_ESCALATION_PROTOCOL.md`; if the same hashes/timestamps/outcome persist, do the next non-duplicative action rather than repeating the scan. Ask Nolan only for a genuinely required user action, as one specific question.


## Current operating checkpoint — 12 December 2026, 08:50 SAST

- Current interim workbook: `OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`, GitHub Actions run `48943385535`, artifact `16604255712`, workbook SHA-256 `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`.
- `Market Intelligence CURRENT` is 533 unique exact-ID fixtures × 288 columns A:KB. The canonical `Market Intelligence` worksheet is protected through A:JD and the full-width deterministic comparator passed.
- Actual-results lifecycle independently passed: 243 verified, 56 past-but-unverified, 234 future; zero mismatches across ten lifecycle fields for all 533 fixtures.
- Recovered Run 85 evidence-risk labels/rationales are populated (home and away each 511 LOW / 22 MODERATE). TFSI V1.0 research scores are populated for 533 fixtures (75 full / 458 partial) and remain separate from LTSS V1.1. Market-implied 1X2 has 95 verified no-vig triplets summing to 100%, with 438 explicit unavailable states.
- OMI REBUILD has 153,504 formulas, zero empty cached results and zero cached Excel errors.
- Release status is `INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY`. Pre-match source date is 4 Dec 2026 22:31:22 UTC, age 176.28 hours at export; latest admitted results source retrieval is 9 Dec 2026 06:06:12 UTC. Oracle V1.6 and betting certification remain unavailable.
- Root fixes: PR #97 repaired Run 85 evidence-risk overwrite and appended JO:KB; builder lifecycle uses current writer row `srow`, not stale `r`. Lifecycle validator is a mandatory export gate.
- No provider/API calls were made. Do not repeat the same offline export. Do not call providers until a race-safe shared 1,500-request/rolling-60-minute budget is independently certified (1,350 target; 150 reserve).
- Remaining evidence gaps are documented in `docs/master_omi/MI_CURRENT_UNAVAILABLE_REMEDIATION_2026-12-12.md` and handover Section 38. Never substitute TFSI for LTSS, market-implied odds for Oracle probabilities, team-season xG for fixture xG, or guessed values for missing histories.
- Three scheduled lanes should be enabled: Builder :00 (single writer), Signal :20 (read-only), Artifact QA :40 (read-only). Recheck state before claiming automation recovery.


## CANONICAL N3 RELEASE LOCK — 12 DECEMBER 2026

Read `docs/master_omi/N3_RELEASE_LOCK_2026-12-12.md` before any new run. It is the authoritative current snapshot and supersedes older statements in this prompt and handovers that requested a manual export or described N3 as not yet generated.

N3 is already generated, archived in the Library at `/Project Oracle/Reports/OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`, and independently QA-passed. SHA-256 `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e`; export run 48943385535; artifact 16604255712. It is immutable review baseline; Nolan is reviewing and will advise. No user action is currently required. Do not repeat the same export from unchanged pinned inputs or overwrite N3.

Current scope: OMI-2026-12-04_2026-12-16, 4–16 Dec 2026 UTC inclusive, 50 leagues, 533 exact IDs. CURRENT 533 × 288 A:KB; existing A:JN preserved, supplemental V2 JO:KB; canonical Market Intelligence A:JD unchanged; OMI REBUILD 153,504 formula caches, zero empty/error. Actuals lifecycle 243 settled / 56 past-unverified / 234 future with zero mismatches across ten fields. Run 85 risk labels/rationales populated; TFSI research 533; market-implied 1X2 95 verified, 438 explicit unavailable. Release stays INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY; pre-match snapshot 4 Dec 22:31:22 UTC, age 176.28 hours at export; actuals retrieval 9 Dec 06:06:12 UTC. V1.6/betting remain unavailable.

Do not re-ask Nolan for the 533/50-league scope, 1,500/60-minute budget, 1,350/150 target/reserve, dynamic worksheet protection, actuals lifecycle handling, research-only separation or stale interim release: those are locked. No API calls until the shared numeric atomic rolling-hour budget controller is certified. Builder alone writes; Signal and QA are read-only. Do not repeat unchanged audits or re-export from the same snapshot; wait for review feedback or a materially changed source and work on unique source/controller remediation.

Automation registry at 12 Dec 2026 12:01 SAST: all three existing automations were re-enabled, prompts updated and post-update verified ENABLED / ACTIVE. Builder :00 (next 13:00), Signal :20 (next 12:20), Artifact QA :40 (next 12:40), Africa/Johannesburg. Builder and QA's prior stored runs remain FAILED from their earlier 07:00 / 07:40 SAST records; Signal's latest stored run completed. Treat activation and old failed runs accurately. Builder must not produce a duplicate N3 from identical inputs; monitor for new authoritative source hash or user review instructions. Record material changes only.


## 15 December 2026 — workflow run-readiness override

Current report: \`OMI-2026-12-11_2026-12-23\`, 11–23 December 2026 UTC inclusive, 50 leagues. Do not dispatch the one-click pipeline yet. The shared FootyStats ledger/client/atomic reservation and recovery controller is not implemented or certified; the one-click coordinator still contains the legacy \`APPROVED_MAX_API_REQUESTS=500\` constant. The producer remains upcoming-only and excludes kickoffs <= generation time; this would omit past fixtures (11–14 Dec) from the exact report period. Build separate exact-ID historical actuals and future pre-match lanes without post-kickoff leakage. See \`docs/master_omi/reliability/FOOTYSTATS_BUDGET_AND_WINDOW_PREFLIGHT_2026-12-15.md\` and handover Section 42. Keep provider switch OFF. Keep all three automations paused. Nolan need not run any workflow until the ledger, reservation, mixed-period cohort logic and independent certification gates pass.
