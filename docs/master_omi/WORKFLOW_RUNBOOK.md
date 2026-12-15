# PROJECT ORACLE — WORKFLOW RUNBOOK

## Why this exists

Use GitHub Actions as the repeatable execution layer so Oracle work does not depend on remembering long chat instructions.

## Before any Master OMI work

1. Read `MASTER_OMI_START_HERE.md`.
2. Read `ORACLE_MEMORY_PACK.md`.
3. Verify the canonical workbook/checkpoint.
4. Confirm Market Intelligence A:ET is unchanged.
5. Confirm new fields begin at EU or later.
6. Only then modify/populate data.

## Authorised repository boundary

Use only `dtnzv5by8c-ship-it/oracle-validation-learning` for the current Project Oracle / Master OMI work. The private `oracle-football-data` repository is prohibited for this workflow.

## Approved data provider

FootyStats is the only approved active provider. OpenFoot has been retired and must not be called, configured as a fallback, or used by any scheduled or manual workflow. Legacy OpenFoot scripts and reports are retained solely as historical audit evidence; the old scripts fail closed. See `FOOTYSTATS_ONLY_PROVIDER_LOCK_2026-12-15.md`.

## Existing recurring Oracle work

Three scheduled workstreams are governed:
- Oracle OMI Build & Forecast V3 (:00 SAST; single writer)
- Oracle Signal & Forecast Validation V3 (:20 SAST; read-only)
- Oracle Master OMI Artifact QA V3 (:40 SAST; read-only)

Live registry audit on 15 December 2026 found all three currently PAUSED. Do not reactivate them merely to create activity: first repair/certify the FootyStats global quota controller and remove the remaining source/reconciliation blockers. Each run must continue from durable GitHub state and must not repeat unchanged N3 work.

## FootyStats fixture refresh path

The approved producer is `.github/workflows/oracle-50league-upcoming-mi-build.yml` (GitHub Actions workflow: **Oracle 50-League Upcoming Fixture + MI Build**). It requires explicit `report_start_date`, `report_end_date`, and numeric `max_api_requests` inputs. Its per-run request ceiling is not a substitute for the shared global ledger. The workflow is guarded by `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE`; do not enable that guard or dispatch provider work until every direct caller uses the shared atomic rolling-hour ledger and the complete reservation/retry/pagination/crash-recovery tests pass.

For every live provider request, enforce no more than 1,500 actual requests in any rolling 60-minute window (operating target 1,350, protected reserve 150), and always respect a lower account/provider quota. Use the exact user-approved reporting dates; never infer rolling dates. The workflow only admits future kickoffs, so a new refresh later in an existing reporting window will not recreate already-past fixtures from the prior cohort.

## If a workflow cannot be dispatched by the assistant

Nolan can manually run the GitHub Action from the repository's Actions tab. The assistant should then inspect the resulting run/artifact and continue from that durable state.

## Workbook rule

A workflow must never generate a new incompatible Master OMI layout. It must use the canonical schema and append new intelligence after ET.

## Artifact rule

Whenever a workflow generates a Master OMI workbook:
- preserve the protected A:ET schema;
- preserve formulas/cell references;
- populate FootyStats fields with explicit provenance;
- retain definitions/governance;
- produce a deterministic artifact name;
- record the checkpoint/hash when the canonical template changes.

## Recovery

If a run fails:
1. Do not redesign Oracle.
2. Inspect the durable GitHub state and logs.
3. Identify the exact failure.
4. Repair the smallest necessary component.
5. rerun/continue.
6. record the result in GitHub.

## Never

- Do not silently change the Master OMI schema.
- Do not overwrite the canonical template with an experimental workbook.
- Do not promote research signals to production without OOS chronological validation.
- Do not fabricate missing FootyStats data.
