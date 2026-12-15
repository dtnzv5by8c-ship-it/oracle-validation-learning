# Project Oracle — FootyStats Hobby Subscription Recalibration

**Date:** 15 December 2026  
**Live main at verification:** `671c329043fcc1befea6a1aa93f1b788119474bb`  
**Reporting period:** `OMI-2026-12-11_2026-12-23` (11–23 December 2026 UTC inclusive)  
**Governed universe:** 50 leagues  
**Provider:** FootyStats only; OpenFoot retired

## 1. Subscription evidence — account screenshot reviewed

A user-provided, redacted FootyStats API Settings screenshot was reviewed on 15 December 2026. It visibly confirms:
- Active package: **Hobby Package**.
- Account request allowance: **1,800 requests per hour** ("Your limit: 1,800 requests / hour").
- League selector: **48 out of 50 selected**.
- An active API key is displayed, but the key itself is redacted and was not collected.

The account screenshot is stronger evidence for this user's entitlement than the public pricing page. The account-side limit is now recorded in the dedicated ledger branch as 1,800/hour and marked verified.

**League-selection gap:** the account currently has 48 of the 50 available league selections enabled. Two selections remain. Project Oracle's governed universe remains 50 leagues, so the account selection must be reconciled to the governed 50 before a 50-league refresh. The screenshot does not reveal the full selected-league list, so the two missing league names cannot be safely identified from this image alone.

The screenshot does **not** show actual API usage during the preceding rolling 60 minutes. That value remains unknown and must not be inferred from the empty Oracle ledger.

Official provider references:
- Pricing and package comparison: https://footystats.org/api
- API FAQ and league-specific data coverage: https://footystats.org/api/documentations/faq
- API account setup and league selection: https://footystats.org/api/documentations/setup-the-api

FootyStats coverage/data availability differs by league. Match statistics are generally available around 20 minutes after full-time; this is a data update cadence, not permission to poll every endpoint every 20 minutes.

## 2. Oracle quota policy — unchanged

| Control | Project Oracle setting |
|---|---:|
| Verified account-side Hobby allowance | **1,800 requests/hour** |
| Oracle hard ceiling | **1,500 actual HTTP attempts per rolling 60 minutes** |
| Oracle operating target | **1,350 attempts per rolling 60 minutes** |
| Protected reserve | **150 attempts** |
| Provider | FootyStats only |
| Governed universe | 50 leagues |

The effective Oracle hard capacity is `min(1,500, 1,800) = 1,500`. The safe operating ceiling remains 1,350 before subtracting the provider-side usage baseline, recorded Oracle attempts and active reservations.

**No increase to Oracle's 1,500 hard ceiling is approved. Do not change the 1,350 target or 150 reserve. Do not replace dynamic reservations with a fixed 1,350-per-run allowance.**

## 3. Shared controller and current ledger state

Merged controls include:
- PR #101: durable shared rolling-hour ledger, atomic parent/child reservations, common FootyStats HTTP client, attempt accounting and recovery leases.
- PR #105: preserves provider account limits above Oracle's hard ceiling.
- PR #106: repository-wide provider-caller and secret-reference bypass audit integrated into budget-contract CI.
- PR #104: separates historical actuals/results from future pre-match fixture lanes for the 11–23 December window.

The latest main-branch FootyStats Request Budget Contract run reviewed, run **49542342664**, passed its offline repository-wide caller audit and request-budget tests.

The dedicated ledger branch is `budget/footystats-global-ledger`. Its account limit is now recorded as **1,800/hour, verified from the user's account screenshot**. However:
- provider-side rolling-60-minute usage baseline: **NOT PROVIDED / NOT VERIFIED**;
- Oracle ledger events: 0 recorded events (this is not proof of zero provider usage);
- active Oracle reservations: 0;
- ledger status: **NOT_CERTIFIED**.

The ledger remains fail-closed. Account allowance verification alone does not certify available capacity. The provider usage baseline must be current, sourced and timestamped; all activation evidence and independent sign-off are still required.

## 4. Remaining operator evidence and account setup

1. **Complete the league selection:** enable the two remaining leagues from the governed 50. Because the screenshot shows only the top portion of the selector and does not show all selected names, compare the full account selection with the governed league list before choosing the final two. Do not select arbitrary leagues.
2. **Provide a fresh usage baseline:** open the FootyStats account/API usage view, if available, and capture actual requests used over the preceding rolling 60 minutes with measurement time. This screenshot's request-limit panel does not show that information.
3. Record the verified account usage baseline in the shared ledger and complete independent activation sign-off. Keep the provider guard OFF until all requirements pass.

Never paste the API key, token or credentials into chat or commit them to the repository. The supplied screenshot redacted the key correctly.

## 5. Reporting window and dispatch decision

The locked reporting period remains:
- `report_start_date=2026-12-11`
- `report_end_date=2026-12-23`
- UTC inclusive; 50 governed leagues.

The locked period config remains `provider_dispatch_allowed=false`. **BLOCKED — DO NOT DISPATCH YET.** Do not run the one-click OMI producer, any provider child workflow, manual API script or scheduled provider task until the shared ledger is independently certified, the 50-league account selection is reconciled, and the locked report-period config is deliberately authorised.

Do not reuse the previous 533-fixture cohort. Keep historical actuals/results separate from future pre-match features, use exact provider identities, and never use post-kickoff retrievals to manufacture pre-match intelligence.

## 6. Operating recommendation after activation

Use cached/delta refreshes and the shared budgeted FootyStats client. Avoid repeatedly retrieving unchanged team, player and match detail across all 50 leagues. Every page, retry, failed request, timeout and HTTP 429 counts as an attempt. All provider callers must share the same durable ledger.
