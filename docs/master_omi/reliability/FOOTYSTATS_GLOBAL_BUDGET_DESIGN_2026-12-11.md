# FootyStats Shared Rolling-Hour Budget — Implementation Contract

**Date:** 11 December 2026  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning` only  
**Status:** SERIALIZATION MERGED — **SHARED LEDGER / CLIENT / RESERVATION NOT IMPLEMENTED; PROVIDER CALLS MUST REMAIN DISABLED**

## Policy

- Absolute hard cap: **1,500 HTTP attempts in any rolling 60-minute window**.
- Normal operating ceiling: **1,350**.
- Protected reserve: **150**.
- Count every attempted HTTP request, including retries, pagination, failed responses, HTTP 429s, timeouts and concurrent workflows.
- The existing one-click OMI producer reservation is at most 500 attempts and must be reserved atomically before any provider child is dispatched.
- No paid plan change, spend increase or quota-limit increase is authorized.

## Existing root cause

The current producer has a per-run counter and can stop when its explicit `max_api_requests` is reached. That control is local to one workflow run; it cannot aggregate requests from independently triggered/scheduled workflows.

The retired prototype `scripts/footystats_request_budget.py` is not reusable as the shared controller: it encodes a different 1,800-request / 300-headroom policy and its local file lock is scoped to one runner's filesystem. A lock file on runner A does not serialize runner B.

The old workflow `footystats-global-budgeted-endpoint-preflight.yml` is retired. Do not re-enable it.

## Serialization prerequisite staged for review

The nine direct FootyStats workflows are already fail-closed behind the repository variable `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'`. This remediation adds the same job-level concurrency group to all nine:

```yaml
concurrency:
  group: oracle-footystats-global-budget
  cancel-in-progress: false
  queue: max
```

This is only a **serialization prerequisite**, not a quota ledger. GitHub documents that a shared concurrency group permits one running job at a time; `queue: max` permits up to 100 pending jobs. Beyond that capacity, additional queued jobs are rejected/cancelled. GitHub also documents that queue order is based on when jobs start waiting, not guaranteed dispatch order. References:
- https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax

Accordingly:
- All nine provider callers must carry the exact same group name and `queue: max`.
- Provider jobs must not use `cancel-in-progress: true`; an in-flight request job must not be cancelled simply because another provider trigger arrived.
- Queue overflow must be detected and treated as a blocked execution, never as permission to bypass the queue or launch a child directly.
- This queue alone does **not** record attempts, enforce the 1,500 cap, or implement reservations.

## Shared ledger implementation requirements

Create a durable shared ledger at `config/footystats_shared_rolling_budget.json` (or an equivalently durable single-writer store) with at minimum:
- schema/version and exact policy values;
- timestamped actual attempt events (UTC), including provider, workflow/run ID, job ID, reservation ID, endpoint, attempt sequence and outcome class;
- active reservations with reservation ID, owner run, reserved maximum, creation/expiry/lease state and settlement status;
- most recent successful ledger update UTC, source commit/blob identity and integrity hash;
- explicit `ACTIVE`, `BLOCKED`, or `NOT_CERTIFIED` state.

Every provider caller must use one shared budget client. Direct `urlopen`, `requests.get/post`, retries or pagination that bypass the client are prohibited.

### Atomic reservation and attempt rules

1. The reservation transaction must occur inside the shared serialized lane and must durably commit before the first provider HTTP request.
2. Reservations must be counted as occupied capacity while active. Concurrent run requests cannot both reserve the same remaining capacity.
3. Before each HTTP attempt, the client must prove an available token exists within the run reservation. The token is consumed for that attempt before the HTTP request begins.
4. The client must count retries, pagination, transport failures, HTTP 429, timeouts and unsuccessful provider responses.
5. Actual attempt timestamps must be durably reconciled. Unused capacity can be released only after the complete attempt log is committed and verified.
6. If a runner crashes, is cancelled or cannot settle its reservation, the full remaining reservation must stay charged for a lease that exceeds the last possible attempt time by at least 60 minutes. It must not expire while any request made under it could still be inside the rolling window.
7. A failed/stale/corrupt ledger, stale reservation owner, missing token or uncertain write outcome must fail closed. Never infer remaining quota from a missing ledger or from the provider's credit balance.
8. The one-click coordinator must acquire the entire approved run reservation (500 or a lower explicitly approved amount) before dispatching any provider child. The reservation ID and strict sub-limits must be propagated to all children.

### Required offline tests

- policy schema fixed at 1,500 / 1,350 / 150;
- exact 1,500 hard-cap boundary and rejection of attempt 1,501;
- target and reserve boundary (do not release the 150 reserve);
- two concurrent reservation requests cannot overbook capacity;
- full 500-attempt run reservation is acquired before any child dispatch;
- child reservations cannot exceed the parent run reservation;
- retries, pagination, 429, timeout, 5xx and failed provider responses each consume an attempt;
- failed reservation write results in zero provider calls;
- process interruption between reservation, attempt and settlement remains conservatively charged;
- expired reservations are released only when no request can still be within the rolling 60-minute window;
- wall-clock regressions, malformed timestamps and corrupted ledger fail closed;
- repository contract test finds all nine direct callers, confirms the same global queue and verifies every provider call site uses the shared client;
- no unit or CI test makes external provider calls.

## Activation gate

Do not set `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE=true` and do not dispatch provider workflows until:
1. the durable shared ledger/reservation/client is implemented;
2. all nine callers and retries/pages are routed through it;
3. the full one-click 500-attempt reservation is proven;
4. concurrency, crash/recovery and rolling-window tests pass;
5. latest real usage/lease state is present and independently reconciled;
6. the offline integration suite passes on main; and
7. an independent review confirms no provider call bypass remains.

**Current decision:** serialization is staged; the ledger/client/reservation is not built or certified. Provider access remains OFF.

## Serialization delivery — merged 11 December 2026

- PR #92 merged to main as `4a637f873a63cb456d95de4c2c6eb0b4f8bd5903`.
- All nine direct provider workflows now use `oracle-footystats-global-budget`, `cancel-in-progress: false`, `queue: max`, and retain the disabled `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'` gate.
- Offline CI Run 48844615743 passed all 20 orchestration/queue tests.
- This satisfies only the shared-workflow serialization prerequisite. The durable ledger, client-side request interception, attempt persistence, atomic full-run reservation, child reservation propagation, settlement, leases/recovery and all-caller bypass audit described in this document remain outstanding.
- Do not change the repository release variable to true or dispatch any provider workflow until every remaining activation requirement below is met.

## Superseding policy and implementation checkpoint — 15 December 2026

Nolan's final decision supersedes the earlier 500-attempt run/cumulative allowance described in the original design. The governing policy is now:
- hard ceiling 1,500 actual attempts in any rolling 60 minutes;
- operating target 1,350;
- protected reserve 150;
- respect any lower actual FootyStats account-side limit;
- historical 500/317/183 figures are provenance only, not an active allowance.

The old one-click `APPROVED_MAX_API_REQUESTS=500` constant is therefore a known unresolved defect. Do not simply replace it with a static 1,350. The coordinator must acquire an atomic reservation whose maximum is computed from the current verified global ledger, active reservations and provider-account capacity, preserving the 150 reserve. The reservation ID and bounded child sub-limits must be propagated before provider child dispatch.

A 15 December source audit confirmed that the following controls remain absent: durable shared ledger, shared request client/interception, atomic reservations, child reservation propagation, durable per-attempt evidence, settlement and crash/recovery leases. The existing nine guarded provider entry points have fail-closed switch coverage and a common job concurrency group; this is serialization only, not certification. Keep `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE` disabled.

A separate reporting-window blocker was also identified. The current 50-league producer intentionally removes kickoffs at or before its generation time and validates an upcoming-only spine. The new user-approved period is 11–23 December 2026 UTC inclusive, while this checkpoint is 15 December. The producer therefore omits past fixtures from 11–14 December. A complete report needs an exact-ID historical actuals/results lane for past fixtures and a future-fixture pre-match lane. Never backfill pre-match features from a retrieval performed after kickoff; absent original pre-kickoff captures, mark those fields unavailable with explicit reasons.

No provider workflow or API request was dispatched during the 15 December audit. See `docs/master_omi/reliability/FOOTYSTATS_BUDGET_AND_WINDOW_PREFLIGHT_2026-12-15.md` for the release criteria and exact next action.
