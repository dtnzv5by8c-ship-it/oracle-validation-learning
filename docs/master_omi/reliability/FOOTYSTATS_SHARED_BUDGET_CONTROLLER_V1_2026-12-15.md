# FootyStats Shared Rolling-Hour Budget — Controller v1 Design

**Status:** IMPLEMENTATION BRANCH / NOT ACTIVE / NO PROVIDER CALLS AUTHORISED  
**Policy:** 1,500 hard attempts per rolling 60 minutes; 1,350 operating target; 150 protected reserve.

## Design
- GitHub Contents API stores durable state on a dedicated ledger branch. Updates use the current blob SHA as a compare-and-swap version and idempotency keys so an ambiguous network response cannot duplicate a reservation or settlement.
- The one-click run reserves the dynamically available safe capacity before any child is dispatched. Capacity is calculated from verified provider-account capacity, actual attempts in the last 60 minutes, and all unexpired reservations. No fixed 500 or fixed 1,350 run allowance is used.
- Provider jobs consume durable 25-attempt blocks from the parent reservation before sending HTTP. The block remains fully charged if a runner stops before settlement. Successful settlement records actual timestamps and outcomes and releases unused block capacity. Retries, pagination, errors, 429 responses and timeouts are separate attempts.
- A 14-hour parent lease outlasts the currently governed coordinator/child execution envelope plus the rolling-hour window. An interrupted parent is not released early.
- The client accepts only the FootyStats API host and stores endpoint paths, never query strings or API credentials.
- The provider guard remains disabled. The ledger starts NOT_CERTIFIED and cannot be activated until the provider account cap and a fresh provider-side rolling-hour usage snapshot are verified, every caller and common queue are covered, and CAS, rolling-boundary, crash-recovery, integration and independent bypass-audit tests pass. An empty local event list is never treated as proof of zero provider usage.

## Non-goals
- This controller does not call FootyStats during testing.
- It does not enable repository variables or dispatch workflows.
- It does not relax the 1,500 / 1,350 / 150 policy.
- It does not certify any model or change Oracle V1.6 predictions.

## Integration still required
The parent reservation ID and coordinator run ID must be created by the one-click coordinator and propagated to every child. Every real direct FootyStats HTTP call (including retries and pagination) must use BudgetedFootyStatsClient. The old per-run 500 input/counter must be removed. The offline bypass scan and full integration test must pass before activation.
