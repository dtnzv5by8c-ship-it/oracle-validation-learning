# Project Oracle — FootyStats Hobby Subscription Recalibration

**Date:** 15 December 2026  
**Repository baseline before this documentation update:** `865571637b8305d09ef35809da1df85feda57923`  
**Reporting period:** `OMI-2026-12-11_2026-12-23` (11–23 December 2026 UTC inclusive)  
**Governed universe:** 50 leagues  
**Provider:** FootyStats only; OpenFoot retired

## 1. Subscription facts

Nolan has confirmed that the active FootyStats API subscription is **Hobby**.

The FootyStats public API pricing page, checked 15 December 2026, advertises the Hobby tier at **£29.99/month**, with **up to 50 selected leagues**, **1,800 API requests/hour**, and all API endpoints. This is the published tier specification, not yet an independently captured account-dashboard entitlement.

Official provider sources:
- Pricing and package comparison: https://footystats.org/api
- API FAQ and league-specific data coverage: https://footystats.org/api/documentations/faq
- API account setup and league selection: https://footystats.org/api/documentations/setup-the-api

Important data qualification: FootyStats says that data availability varies by league; match statistics are usually available within about 20 minutes after full-time. Its API is not a live/in-play data feed.

## 2. Oracle quota policy — unchanged

The Hobby allowance does **not** supersede Nolan's stricter Project Oracle controls:

| Control | Project Oracle setting |
|---|---:|
| Published Hobby tier allowance | 1,800 requests/hour |
| Oracle hard ceiling | **1,500 actual HTTP attempts per rolling 60 minutes** |
| Oracle operating target | **1,350 attempts per rolling 60 minutes** |
| Protected reserve | **150 attempts** |
| Provider | FootyStats only |
| Leagues | 50 governed leagues |

The shared controller already supports a provider-account limit higher than Oracle's hard ceiling. With a verified Hobby allowance of 1,800/hour, the effective hard capacity remains `min(1,500, 1,800) = 1,500`; the safe operating ceiling remains 1,350 before subtracting the verified provider-side usage baseline, recorded rolling-hour attempts and active reservations.

**No code change to increase Oracle's 1,500 hard ceiling is required or approved. Do not change the 1,350 target or 150 reserve. Do not replace the dynamic reservation with a fixed 1,350-per-run value.**

## 3. Current controller and repository status

At the start of this recalibration, live `main` was `865571637b8305d09ef35809da1df85feda57923`.

Merged controls:
- PR #101: durable shared rolling-hour ledger, atomic parent/child reservations, common FootyStats HTTP client, attempt accounting and recovery leases.
- PR #105: preserves the true provider-account limit even when it exceeds Oracle's 1,500 hard ceiling.
- PR #106: repository-wide provider-caller and secret-reference bypass audit, integrated into budget-contract CI.
- PR #104: separates historical actuals/results from future pre-match fixture lanes for the mixed 11–23 December reporting window.

The latest main-branch FootyStats Request Budget Contract run observed during this review, run **49542342664**, completed successfully. Its repository-wide caller audit and request-budget contract tests passed. These are offline controls; they do not prove the individual FootyStats account entitlement or its live usage.

The dedicated ledger branch remains:
`budget/footystats-global-ledger`

Its current ledger is still **NOT_CERTIFIED**:
- provider-account hourly limit: null / unverified;
- provider-side rolling-60-minute usage baseline: null / unverified;
- ledger attempt events: 0;
- active reservations: 0.

An empty internal ledger is not evidence that FootyStats has received zero requests.

The locked reporting-period config remains `provider_dispatch_allowed=false`; the provider guard remains blocked; the three Project Oracle automations remain paused. No provider request was made as part of this recalibration.

## 4. What remains before safe dispatch

The plan class is now user-confirmed and its published tier specification is independently visible. The remaining account evidence is:

1. Capture the FootyStats API account settings showing the active Hobby subscription, the account's actual hourly request entitlement, and the selected leagues (confirm the exact governed 50).
2. Capture the account's actual request usage over the preceding rolling 60 minutes, including the observation timestamp and source.
3. Enter the account allowance and usage baseline into the shared ledger as verified evidence, then complete independent activation sign-off. Keep the provider guard OFF until this is done.

Redact the API key, token and all credentials from any screenshot or written extract. Never paste a credential into chat or commit it to the repository.

## 5. Dispatch decision

**BLOCKED — DO NOT DISPATCH YET.**

Do not run the one-click OMI producer, any provider child workflow, manual API script or scheduled provider task until the shared ledger is independently certified and the locked report-period config is deliberately authorised.

After certification, use only the one-click public pipeline for the locked dates:
- `report_start_date=2026-12-11`
- `report_end_date=2026-12-23`

Do not reuse the previous 533-fixture cohort, and do not use post-kickoff retrievals to manufacture pre-match features.

## 6. Operating recommendation after activation

Use cached/delta refreshes and the common budgeted FootyStats client. Do not repeatedly re-pull all team, player and match detail for all 50 leagues when the stored values have not changed. Count every page, retry, failed request, timeout and HTTP 429 as an attempt. Maintain one shared ledger across all workflows and prevent independent jobs from bypassing it.

The 20-minute data update frequency is a provider data cadence, not permission to poll each endpoint every 20 minutes.
