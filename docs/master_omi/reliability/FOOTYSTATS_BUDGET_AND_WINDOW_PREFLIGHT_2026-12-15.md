# Project Oracle — FootyStats Budget and 11–23 December Window Preflight

**Checked:** 15 December 2026  
**Verified main HEAD at start of this audit:** `05b18536b95c445ec219ce02246344670d5278bb`  
**Current locked period:** `OMI-2026-12-11_2026-12-23`  
**Provider:** FootyStats only; OpenFoot retired.  
**Provider calls made during this audit:** 0.  
**Release decision:** BLOCKED — DO NOT DISPATCH.

## 1. Current repository and automation state

- The live reporting-period config is `config/master_omi_reporting_period.json`, locked to 11–23 December 2026 UTC inclusive and 50 governed leagues.
- The former 4–16 December config is preserved at `config/archive/master_omi_reporting_period_2026-12-04_2026-12-16.json`; the historical 533-fixture validator now pins the archive.
- The always-on prompt, Start Here, memory pack, living handover and all three Project Oracle automation prompts have been updated to the new scope and provider lock.
- The three automations are paused. Their saved prompts now contain the new period and FootyStats-only policy. They have not been re-enabled or run.

## 2. Global FootyStats budget gate — NOT IMPLEMENTED / NOT CERTIFIED

Static review of the nine known guarded provider-workflow entry points confirms:
- The jobs retain a fail-closed condition on `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'`.
- The provider-call jobs use the common `oracle-footystats-global-budget` job-level concurrency group, with non-cancelling queue semantics.
- This serializes jobs but does not count actual provider HTTP attempts, reserve shared capacity, persist events, or recover safely after a runner crash.
- The shared ledger file `config/footystats_shared_rolling_budget.json` is not present on main.
- The durable shared request client, atomic reservations, child reservation propagation, settlement and crash/recovery lease mechanism are not present/certified.
- The provider guard must remain disabled. A concurrency group or local per-run counter is not certification.

### Required policy

- Hard ceiling: 1,500 actual HTTP attempts per rolling 60 minutes.
- Operating target: 1,350.
- Protected reserve: 150.
- Count every request attempt, including pagination, retries, HTTP 429, timeouts, failures and concurrent workflows.
- Enforce lower provider-account limits if applicable.
- The former 500 cumulative allowance is superseded. Historical 500/317/183 values are provenance only; they are not the current allowance.

## 3. Coordinator still contains legacy 500-attempt logic

The current `.github/workflows/oracle-public-current-cohort-pipeline.yml`:
- Checks for a shared budget manifest and expects `status=ACTIVE`, the 1,500/1,350/150 policy, race-safe evidence and a recent numeric ledger.
- The required manifest does not exist, so its live preflight must block.
- Still hardcodes `APPROVED_MAX_API_REQUESTS=500` and passes 500 to the fixture producer.
- Does not yet acquire a durable full-run reservation or propagate a reservation ID and child-level sub-limits.

This old constant and reservation path must be replaced before any provider child dispatch. Do not merely change 500 to 1,350: the run ceiling must be dynamically authorised by the shared ledger based on safe global capacity and account-side limits.

## 4. Reporting-window semantics — additional blocker

The current `.github/workflows/oracle-50league-upcoming-mi-build.yml` is explicitly an upcoming-only producer:
- It filters fixtures to the requested date range.
- It then excludes any fixture with kickoff timestamp `<= now`.
- Its final output validation requires every persisted kickoff to be later than the source-generation timestamp.

The locked report period is 11–23 December 2026 inclusive, and the current date is 15 December 2026. Therefore, fixtures from 11–14 December are already past and will not appear in the upcoming producer's output. A dispatch using the correct dates today would not, by itself, produce a complete cohort for the requested period.

Required correction:
1. Separate historical fixtures/results from future fixtures while preserving one exact 50-league reporting cohort.
2. For past fixtures, admit actual results only after exact Fixture ID, ordered teams, league/season, kickoff and trustworthy result-source checks.
3. Do not populate historical pre-match intelligence from a retrieval made after kickoff, even if a provider query contains a historical `max_time` parameter. Pre-match inputs must have admissible source capture/retrieval timestamps strictly before kickoff.
4. Where no original pre-kickoff capture exists, preserve explicit unavailable reason codes for those past-fixture pre-match fields.
5. For future fixtures, build current FootyStats pre-match intelligence using strictly pre-kickoff capture and retrieval.
6. Validate that the union of historical and future lanes equals the full exact target fixture-ID set for 11–23 December, without fuzzy joins or cross-generation mixing.

## 5. Exact conditions before Nolan can run the one-click workflow

The workflow may be dispatched only after all of the following are evidenced:

1. A durable shared rolling-hour ledger and atomic reservation mechanism are implemented.
2. Every FootyStats HTTP call, retry and pagination path in every provider caller goes through the same client; offline bypass scan confirms zero unguarded call sites.
3. Concurrent reservations, the 1,500 hard boundary, 1,350 operating ceiling, 150 reserve, retries, pagination, HTTP 429, timeout, failed writes, runner interruption and recovery/lease behavior pass offline tests.
4. The one-click coordinator reserves the full authorised run budget atomically before child dispatch; child workflows receive and enforce the same reservation ID/sub-limits; the legacy 500 constant is removed.
5. A live ledger and guard manifest are independently reconciled and marked ACTIVE using actual request-event evidence. Provider account capacity is checked; if unknown or lower, dispatch remains blocked.
6. The producer/reporting pipeline is corrected to cover both past actuals and future fixtures across the full inclusive reporting window, with exact identity and no post-kickoff feature leakage.
7. The offline integration suite passes on main, and an independent code review confirms the fail-closed gate cannot be bypassed.

After these gates pass, use only **Oracle Master OMI — One-Click Public Pipeline** with:
- `report_start_date=2026-12-11`
- `report_end_date=2026-12-23`

Do not dispatch the producer or children directly.

Workflow URL: https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-public-current-cohort-pipeline.yml

## 6. Current operator action

**Nolan: no manual workflow action is required now.** Keep the provider guard OFF and the three scheduled tasks paused. Do not enter any API key into chat or commit a secret. The next permitted workflow action is the one-click pipeline only after all seven release conditions above are independently evidenced.


## 15 December 2026 — live follow-up check (main HEAD 8bb212aa2dfa324e15a301dc4ee5f23b4f7391ba)

- Live main HEAD confirmed as 8bb212aa2dfa324e15a301dc4ee5f23b4f7391ba. No push-triggered workflow runs were returned for this documentation checkpoint.
- config/master_omi_reporting_period.json still reads OMI-2026-12-11_2026-12-23, 50 leagues, FootyStats only, fixture cohort NOT_GENERATED, provider_dispatch_allowed=false, budget NOT_CERTIFIED / BLOCKED.
- config/footystats_shared_rolling_budget.json still returns 404 / is absent.
- The coordinator still contains APPROVED_MAX_API_REQUESTS=500, and the producer remains upcoming-only. The preflight report remains valid; this addendum updates its inspected main SHA.
- The three Oracle automations remain PAUSED: Builder latest stored run FAILED (12 Dec); Signal latest stored run COMPLETED (14 Dec); QA latest stored run FAILED (12 Dec). Saved prompts contain the new report window and the workflow-readiness override. No task was enabled or run.
- Open repository PRs include #81 and #83 as drafts; neither certifies the shared budget controller or resolves the new period. No merge/readiness credit is assigned.
- Authorized Library search surfaced the N3 report and the old Run100 FootyStats fixture spine. N3's admitted actuals source was retrieved through 2026-12-09T06:06:12.733880Z; it is not results coverage for 11–14 December. Run100 is an old 4–16 December fixture-spine export, not the new 11–23 December cohort. No newer 11–14 December completed-results export was identified in the relevant returned Library records.
- If Nolan can supply an offline FootyStats completed-fixture/results export for 11–14 December, prefer it as actuals-only input, requiring Fixture ID, ordered home/away provider Team IDs, league-season ID, kickoff UTC, final status, home/away goals, source/export provenance and retrieval timestamp. Do not use it to create pre-match features; those require original pre-kickoff captures. No API key or credentials are needed in chat.
- Provider requests made in this follow-up: 0. Provider guard remains OFF. User action is optional: upload the dated results export if already available; otherwise recovery can proceed later after the controller is certified.

## 8. 15 December 2026 — direct-caller and workbook integration audit

**Current main checked:** `b8d825dc70a0e5b6e9f2220c212730da40ebc98c`.

### Budget implementation — still blocked

The shared ledger/config file `config/footystats_shared_rolling_budget.json` is absent. A common client at `scripts/footystats_request_budget.py` is also absent. Static code search found direct FootyStats HTTP call sites in three scripts and seven workflows:

Scripts:
- `scripts/oracle_footystats_form_rebuild.py`
- `scripts/oracle_selected50_one_season_identity_probe.py`
- `scripts/footystats_match_potential_enrichment.py`

Workflows:
- `.github/workflows/oracle-public-selected50-current-gap-probe.yml`
- `.github/workflows/oracle-public-fixture-reconciliation.yml`
- `.github/workflows/oracle-public-fixture-actuals-integrity.yml`
- `.github/workflows/footystats-selected50-catalogue-resolver.yml`
- `.github/workflows/oracle-public-schedule-difference-diagnostic.yml`
- `.github/workflows/oracle-50league-upcoming-mi-build.yml`
- `.github/workflows/oracle-public-footystats-market-intelligence.yml`

Some downstream workflows delegate to these entry points. The full set of active callers still requires a static call-graph audit. Existing guards are environment-variable/job-level controls; shared concurrency groups serialize some workflows but do not count actual provider requests.

### Contract-test defect

`tests/test_footystats_request_budget_contract.py` includes an assertion that the coordinator must contain `APPROVED_MAX_API_REQUESTS=500`, and tests only a per-workflow counter. It does not exercise the user's approved 1,500-attempt rolling-hour ceiling, target 1,350, reserve 150, shared concurrent reservations, child reservation propagation, durable attempt ledger, retries/pages across callers or crash recovery. Replace this test; do not simply change 500 to 1,350.

### Workflow status evidence

The current 15 December scheduled actuals-integrity workflow run (49483766762) ended `skipped`, behind its guarded provider job. It did not refresh results. The freshness watchdog and offline duplicate reconciler can complete successfully without proving provider freshness or release readiness.

### Workbook observations (uploaded review copies)

- All four uploaded review workbooks have zero protected worksheets in their workbook package.
- The 6-Dec review copy stores all 533 values in `Market Intelligence CURRENT!BK2:BK534` as native numeric cells.
- N1 and N3 store all 533 corresponding `BK2:BK534` values as inline text. Carry the native numeric type contract into the upstream generator and regression tests.
- N3 has 44 worksheets; `Market Intelligence CURRENT` is populated through KB; `OMI REBUILD` through KC and contains 153,504 formula cells; its static `Market Intelligence` sheet is through JD. No cached formula-error cells were found in the XML package scan, but that scan does not recalculate formulas.
- Dynamic protection must be applied on each candidate workbook through each sheet's own measured last populated column. Do not use a fixed A:ET/A:JD boundary for all sheets.

### Automation configuration

The Builder, Signal and Artifact QA task prompts were consolidated on 15 December to the current report window, FootyStats-only policy, quota controls and role boundaries. All three remain PAUSED. Builder is the only writer; Signal and QA are read-only. Their old stored run outcomes are historical and are not new build evidence.

### Next non-duplicative work

Implement the shared quota controller and all-caller client coverage on a development branch; replace the obsolete tests; design the past-actuals/future-pre-match split; carry native numeric typing and dynamic protection into the generator; add end-to-end tests. Keep provider workflows disabled until independent review passes.
