# Project Oracle — live build continuation
Date: 6 December 2026
Repository: `dtnzv5by8c-ship-it/oracle-validation-learning` only
PR: #81 — https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81
Branch: `research/omi-screenshot-field-remediation-20261205`

## Current code and CI checkpoint

The latest inspected PR code head before this documentation-only checkpoint was:
`c2231df234833075f1a6011057ef4cd7f10d3d97`.

All five pull-request workflows on that exact code head completed successfully:
- FootyStats Request Budget Contract: 47641542962
- H2H Exact-ID Join Tests: 47641543000
- Oracle Upcoming Spine Cutoff Unit Tests: 47641542909
- Master OMI Historical Goal Consensus Tests: 47641542919
- Oracle Locked Snapshot Alignment Tests: 47641542905

PR #81 remains open, draft and unmerged. Passing CI is source-code/test evidence only; it is not workbook release certification.

## Governed report and workbook state

- Exact locked report period: `OMI-2026-12-04_2026-12-16` (UTC inclusive).
- Governed universe: 50 leagues.
- Locked fixture cohort: 533 unique exact Fixture IDs.
- CURRENT contract: 274 columns.
- Protected `Market Intelligence` A:ET is immutable.
- Oracle V1.6 production logic, probabilities, thresholds and betting eligibility remain unchanged.
- JI:JN, BN:CB and DA:DH stay unavailable until a trusted, exact-generation joint scoreline sidecar and all research admission gates pass.
- HC:HF fixture-level xG stays unavailable; HA:HB remain team-season xG only.
- GV:GX provider fixture 1X2 and GY:GZ provider risk stay unavailable until provider semantics are proven.
- The corrected League Form / Team O1.5 source-persistence code is in PR #81, but no new workbook exported from this corrected branch has yet been inspected.

The last known workbook export is `OMI Report 06 Dec 2026 N1.xlsx`, run 47617088257 / artifact 15974150965, SHA-256 `a89c4af04c276a19f55813dbcf5bada62a8756e229c538ad44e8c394808bdc3b`. It is a review artifact from the older source generation. CP:CQ / CR:CU and FW:FX remain unavailable across its 533 fixtures. Do not represent it as repaired or release-certified.

## FootyStats request authorisation — user update 6 Dec 2026

Nolan authorises FootyStats API use for this remediation subject to an absolute maximum of **1,500 HTTP request attempts in any rolling 60-minute window**. Count each pagination request and every retry separately. Apply at least a 10% safety reserve, meaning the operating target must not exceed 1,350 requests in any rolling 60-minute window.

This permission does not override provider/account plan quotas, credit exhaustion, costs or any lower limit. No paid upgrade, spending-limit increase or additional cost is authorised.

### Verified limits and blockers

- The locked source manifest at `data/fixtures/governed_50league_current_manifest.json` was generated at `2026-12-04T22:31:22.951470Z`; it records 533 fixtures and `api_requests_used=317`, `api_request_ceiling=500`. These are historical per-generation counters, not the current rolling-hour ledger or current account quota.
- The source workflow `.github/workflows/oracle-50league-upcoming-mi-build.yml` counts attempts and retries against a **per-run** limit. It does not presently enforce a shared rolling 60-minute rate limit across runs.
- The one-click coordinator `.github/workflows/oracle-public-current-cohort-pipeline.yml` retains `APPROVED_MAX_API_REQUESTS=500` for its one source-build dispatch. This is a lower per-run cap, but it is not evidence of a shared rolling-hour guard.
- No current live rolling-hour request ledger or FootyStats account remaining-quota evidence has been verified in the repository/session.
- Therefore, no FootyStats provider request was made in this continuation. Do not dispatch a provider build until the provider/account allowance and shared rolling-hour accounting are verifiable. Use cached/previously captured responses first and never reset a request budget merely because a new workflow run starts.

## Scheduled task lanes

The three V3 automations remain enabled and are spaced 20 minutes apart in Africa/Johannesburg:
- Oracle OMI Build & Forecast V3 — hourly at :00, single-writer build/remediation lane.
- Oracle Signal & Forecast Validation V3 — hourly at :20, independent read-only lane.
- OMI 274-Column QA & Calibration V3 — hourly at :40, independent read-only workbook QA lane.

Immediate run requests were issued for all three; live PR, CI, workflow and workbook evidence was checked in this continuation. The latest scheduled-task results still include older recorded failures/results; treat the live PR-head CI list above as the current code-check evidence, not the older summaries. Keep QA and signal lanes read-only. Do not allow the three lanes to write the same files.

## Workflow execution interface

The connected GitHub actions available in this session can inspect PRs, files, workflow runs, jobs and artifacts, but do not expose a `workflow_dispatch` action. Do not simulate dispatch with shell/network/API workarounds.

Once a safe, verified current source generation exists, the controlled Master OMI Excel export must be launched in GitHub Actions using the corrected PR branch and the approved input for the exact locked period. Export entry point:
https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/workflows/oracle-master-omi-excel.yml

A run on `main` alone will not include draft PR #81 source changes. Ensure the selected workflow ref includes the corrected PR branch before expecting its builder fixes to appear in the XLSX.

## Required next gates

1. Implement and test a shared rolling-hour FootyStats request guard or equivalent durable accounting across every provider-calling workflow; do not claim the existing per-run counter enforces 1,500/hour.
2. Verify the live provider/account request allowance and any plan quota; keep the request target at or below 1,350 per rolling hour and respect any lower limit.
3. Refresh only the exact `OMI-2026-12-04_2026-12-16` cohort, persist/hash all seven derivation source artefacts, maintain exact 533 Fixture-ID parity and strict pre-kickoff chronology.
4. Rebuild from the corrected PR branch and export the actual XLSX; inspect the workbook directly.
5. Verify 50-league scope, 533 unique Fixture IDs, 274 CURRENT columns, numeric types, heading comments, all source/field coverage and explicit unavailable/blank counts, Last-3 lineage, TFSI/LTSS separation, supporting tabs, OMI REBUILD/QA, actuals chronology, and exact protected A:ET comparison.
6. Do not merge PR #81 or release until the new workbook and all independent gates pass.

No provider request, code modification, workbook modification, PR merge or production-model change was made during this continuation.

 
## Additional API budget audit — all provider-calling stages

A deeper scan of the downstream workflow files found two additional FootyStats callers that are not covered by the producer's per-run request counter:

1. `.github/workflows/oracle-public-fixture-reconciliation.yml` directly calls FootyStats `todays-matches`, `league-list` and paginated `league-matches`. It has retry loops but no explicit `max_api_requests`, request-attempt counter or rolling-window accounting.
2. `.github/workflows/oracle-public-current-footystats-fixture-intelligence.yml` invokes `scripts/footystats_match_potential_enrichment.py`, which directly calls the FootyStats Match Details endpoint and retries up to four attempts per fixture. This workflow also has no visible explicit request budget input/counter.

These workflows share the `oracle-public-current-evidence-writer` concurrency group with the 50-league producer, so their execution is serialized at workflow level. Serialization does not create a rolling-hour request ledger: sequential runs/stages can still cumulatively exceed the user's 1,500/hour ceiling, and the coordinator's 500 limit is passed only to the source producer.

**Hard stop:** do not dispatch the one-click full pipeline or any provider-calling child workflow until all FootyStats callers use a common rolling-60-minute budget mechanism (or an equivalent centrally enforced aggregate quota), every retry and pagination attempt is counted, the aggregate total stays at or below 1,350 attempts per rolling hour (10% reserve), and the live provider/account quota is verified. Do not assume the provider workflows are safe just because the 50-league producer test passes.

The other coordinator stages appear to consume persisted files/artifacts and GitHub Actions data; the audit above explicitly identified the two additional direct FootyStats paths requiring budget instrumentation. Re-audit all provider callers before enabling calls.
