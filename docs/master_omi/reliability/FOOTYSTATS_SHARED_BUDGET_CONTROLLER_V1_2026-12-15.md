# FootyStats Shared Rolling-Hour Budget — Controller v1

**Status:** IMPLEMENTED IN PR #101 / NOT ACTIVE / NO PROVIDER CALLS AUTHORISED  
**Policy:** 1,500 hard attempts per rolling 60 minutes; 1,350 operating target; 150 protected reserve.

## Implemented controls
- A dedicated GitHub ledger branch persists the shared state. GitHub Contents updates use the current blob SHA as compare-and-swap version, with idempotency keys for ambiguous update responses. A controlled concurrent test against the real repository Contents API produced exactly one accepted write and one HTTP 409 stale-SHA rejection.
- The ledger is presently seeded as `NOT_CERTIFIED`, with no assumed provider limit, no assumed provider usage baseline, no events and no reservations. It is the default fail-closed state.
- The one-click coordinator calculates and reserves dynamic safe capacity before dispatching any child. Available capacity derives from verified provider-account capacity, actual attempts in the rolling hour, the 150 reserve and all unexpired reservations. No fixed 500 or fixed 1,350 run allowance is used.
- The ledger stores the provider's actual account-side hourly allowance even when it exceeds Oracle's 1,500 hard ceiling (for example, a 1,800/hour plan). Safe capacity is still calculated using `min(1,500, provider_account_limit)`, then the 1,350 operating target and 150 reserve. Verified account-usage baselines may exceed 1,500 when they remain within the verified provider account limit; such a high baseline correctly reduces safe new capacity to zero.
- Provider jobs consume durable 25-attempt blocks before sending HTTP. Blocks remain fully reserved if a runner stops before settlement. Settlement records actual attempt timestamps and outcomes and releases unused capacity. Retries, pagination, errors, 429 responses and timeouts each consume an attempt.
- Parent reservations have a 14-hour lease. Each client revalidates its parent lease and child block before every HTTP attempt, so a child cannot continue using a locally held block after the durable reservation expires.
- The common client permits direct HTTPS requests only to the FootyStats API host, blocks automatic redirects so hidden follow-up HTTP requests cannot escape accounting, and stores endpoint paths rather than query strings or API credentials.
- The nine provider-calling workflows in the governed execution path and the three direct FootyStats scripts are routed through the common client; provider child dispatch requires the parent reservation ID and coordinator run ID and runs through the shared non-cancelling queue.
- Offline tests cover concurrency, dynamic capacity, rolling-hour boundaries, reserve blocks, settlement, crash recovery, credential redaction, transport failures, redirects, HTTPS host validation and lease expiry. The live ledger branch itself is now fetched and validated by the CI workflow without any provider calls.

## Not yet certified — activation is blocked
The following external/operator evidence is still mandatory:
1. Verify the actual FootyStats subscription request limit and selected-league entitlement from the account dashboard. The public pricing page is not proof of this individual account's plan or add-ons.
2. Capture a fresh provider-side usage baseline for the preceding rolling 60 minutes, with source and timestamp. An empty GitHub ledger is not evidence that FootyStats has received zero requests.
3. Complete an independent repository-wide bypass audit against the current PR head and confirm every real provider caller is covered, including any separately dispatched workflows or manual scripts.
4. Confirm the provider guard and locked report-period permission remain disabled until all three items above plus the CI/CAS/crash-recovery/integration gates have been signed off.

## Non-goals
- No FootyStats calls are made by unit tests or the controller regression workflow.
- No repository guard variable is enabled and no provider workflow is dispatched by this PR.
- The controller does not change the 1,500 / 1,350 / 150 policy.
- It does not certify a model or change Oracle V1.6 predictions.

## Reporting-window dependency
The current 50-league producer is upcoming-only. The exact 11–23 December cohort requires a separate historical results lane for fixtures already kicked off and a strictly pre-kickoff future lane. Post-kickoff retrieval can verify actual results, but it cannot recreate pre-match inputs. Do not reuse the prior 533-fixture 4–16 December cohort.

