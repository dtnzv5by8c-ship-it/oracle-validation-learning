# Project Oracle — FootyStats Hobby Subscription Recalibration

**Date:** 15 December 2026  
**Live main before this documentation update:** `6bb63820e9854d65b9e6d843b2ea0df45befb6a6`  
**Reporting period:** `OMI-2026-12-11_2026-12-23` (11–23 December 2026 UTC inclusive)  
**Governed entitlement ceiling:** 50 leagues  
**Active account selection for this cycle:** 48 leagues; two available slots deferred at Nolan's direction  
**Provider:** FootyStats only; OpenFoot retired

## 1. Subscription evidence — account screenshot reviewed

A redacted FootyStats API Settings screenshot supplied by Nolan on 15 December 2026 confirms:
- Active package: **Hobby Package**.
- Account request allowance: **1,800 requests per hour**.
- League selector: **48 out of 50 selected**.
- Active API key shown as present, but the key itself is redacted and was not collected.

The account-side 1,800/hour limit is recorded in the dedicated shared ledger and marked verified.

Nolan has explicitly instructed Project Oracle to proceed with the **48 leagues already selected**. The other two Hobby selection slots are deferred; they are not a blocker for this reporting cycle and must not be represented as covered. No additional leagues should be selected or inferred now.

## 2. Oracle quota policy — unchanged

| Control | Project Oracle setting |
|---|---:|
| Verified account-side Hobby allowance | **1,800 requests/hour** |
| Oracle hard ceiling | **1,500 actual HTTP attempts per rolling 60 minutes** |
| Oracle operating target | **1,350 attempts per rolling 60 minutes** |
| Protected reserve | **150 attempts** |
| Current active provider selection | **48 selected leagues** |
| Deferred account slots | **2** |

The effective Oracle hard capacity is `min(1,500, 1,800) = 1,500`. The operating ceiling remains 1,350 before subtracting verified provider-side usage, recorded Oracle attempts and active reservations.

**No increase to Oracle's 1,500 hard ceiling is approved. Do not change the 1,350 target or 150 reserve. Do not replace dynamic reservations with a fixed 1,350-per-run allowance.**

## 3. Scope and producer recalibration

The locked reporting configuration now distinguishes:
- `governed_leagues=50`: the broader entitlement/governance ceiling;
- `provider_selected_leagues=48`: the active account selection for this cycle;
- `deferred_provider_league_slots=2`: explicitly deferred, not covered;
- `provider_selection_mode=chosen_leagues_only`.

The fixture scope is 11–23 December 2026 UTC inclusive, drawn only from the 48 leagues currently selected in the Hobby account.

The producer was recalibrated:
- Removed the hard-coded 50-season ID allowlist.
- Calls FootyStats `league-list` with `chosen_leagues_only=true`.
- Verifies the returned account-selected competition count equals 48 before ingesting fixtures.
- Derives exact provider season IDs from the returned catalogue.
- Fails closed if the count does not match; it never substitutes unselected competitions.
- Records the selected league names and a catalogue hash in the build manifest.
- Captures FootyStats `request_limit`, `request_remaining` and `request_reset_message` response metadata on authorised API responses, without logging credentials or full request URLs.

FootyStats' official league-list documentation confirms the `chosen_leagues_only=true` parameter returns only leagues selected by the account: https://footystats.org/api/documentations/league-list.

The API quota response fields are useful telemetry. The documentation example does not establish that `request_remaining` represents an exact historical rolling-60-minute usage count. It must not replace the provider-side baseline required by the controller.

## 4. Shared controller and current certification state

Merged controls include:
- PR #101/#102: durable shared rolling-hour ledger, atomic parent/child reservations, common FootyStats HTTP client, attempt accounting and recovery leases.
- PR #104: separates historical actuals/results from future pre-match fixture lanes.
- PR #105: preserves the actual provider account limit even when it exceeds Oracle's cap.
- PR #106: repository-wide provider-caller and secret-reference bypass audit.

The latest request-budget contract and offline caller audit runs passed:
- [Run 49549106736](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/49549106736).
- [Run 49549125907](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/49549125907).

These tests confirm offline code contracts. They do not make live FootyStats requests or prove the provider-side rolling usage baseline.

The dedicated ledger branch is `budget/footystats-global-ledger`. Current ledger state:
- Account request allowance: **1,800/hour, verified** from the supplied account screenshot.
- Provider-side rolling-60-minute usage baseline: **missing / unverified**.
- Internal ledger events: 0 recorded (not evidence of zero external provider usage).
- Active reservations: 0.
- Ledger status: **NOT_CERTIFIED**.

The shared controller remains fail-closed. The locked reporting-period config remains `provider_dispatch_allowed=false`. All three Oracle automations remain paused. No FootyStats API call or provider workflow dispatch was made during this recalibration.

## 5. Remaining release gates

The two deferred league slots are **not** an outstanding action for this report.

Remaining steps:
1. Obtain a trustworthy provider-side rolling-60-minute usage baseline with source and timestamp, or complete an independently reviewed, strictly metered bootstrap method if FootyStats does not expose such a baseline.
2. Record that evidence in the shared ledger and complete controller activation sign-off.
3. Confirm the locked reporting config and provider guard are intentionally authorised.
4. Run the single one-click public pipeline for `2026-12-11` through `2026-12-23`.
5. Reconcile exact fixture IDs, ordered teams, season IDs and temporal lanes for the 48 active account-selected leagues.
6. Build and independently QA the actual XLSX, including source freshness, formula caches, native numeric types, worksheet protection and canonical-sheet immutability.

Do not dispatch the producer, any provider child workflow, manual API script or scheduled provider task before quota certification. Do not reuse the previous 533-fixture cohort.

## 6. Workbook and model controls

- Preserve the canonical workbook schema, formulas, cell references and existing Market Intelligence columns.
- Keep the 11–23 December reporting window fixed.
- Keep the 48 active provider selections distinct from the 50-league entitlement ceiling.
- Historical actuals are not pre-match intelligence. No post-kickoff retrieval may be used to create pre-match features.
- Missing provider fields remain explicitly unavailable; never fabricate or zero-fill.
- No change to Oracle V1.6 production logic, probabilities, thresholds, calibration or betting eligibility.
- Use cached/delta refreshes through the shared controller. Count all pagination, retries, failed calls, HTTP 429s and timeouts.
- Do not re-enable the three scheduled automations until a new workbook has passed independent release QA.
