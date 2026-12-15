# Project Oracle — FootyStats-Only Provider Lock
**Effective date:** 15 December 2026  
**Applies to:** all Project Oracle fixture refreshes, Market Intelligence extraction, Team State, Recent Form, H2H, provider-backed research and scheduled workflows.

## Binding provider decision

- **FootyStats is the sole approved active provider.**
- **OpenFoot is retired.** Do not call the OpenFoot API, use or request an OpenFoot credential, schedule or dispatch an OpenFoot workflow, or use OpenFoot as a fallback, reconciliation source, or substitute for FootyStats.
- Historical OpenFoot scripts, workflow records, audit reports and comparison documents may remain in Git history / archive for traceability. They are not current evidence and must not be used by current production or research pipelines.
- The authorised repository for this work remains `dtnzv5by8c-ship-it/oracle-validation-learning` only. Do not access the private `oracle-football-data` repository.

## Current source and report state verified 15 December 2026

- Live public `main` verification baseline: `1fdf23930252db57dc225aa75385022ab241d3ab`.
- Locked report configuration: `OMI-2026-12-04_2026-12-16`, 4–16 December 2026 UTC inclusive, 50 governed leagues.
- Locked fixture cohort: 533 unique exact FootyStats provider Fixture IDs.
- Current pinned pre-match source manifest: 533 rows, generated `2026-12-04T22:31:22.951470Z`; this is far outside the 60-minute source-freshness SLA.
- The old 565-row reconciliation is a different generation. It contains 32 IDs outside the locked 533-ID cohort; it is not acceptable as a substitute and must not be fixed by fuzzy matching or silently trimming rows.
- N3 remains the available, independently QA-passed **INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY** workbook. It is not a live refresh or a production/betting-certified report.
- The three scheduled automations (Build :00, Signal :20, Artifact QA :40; Africa/Johannesburg) were verified PAUSED on 15 December 2026. Keep them paused until their provider and source gates are safe.

## Approved FootyStats refresh workflow

Use **Oracle 50-League Upcoming Fixture + MI Build**:
`.github/workflows/oracle-50league-upcoming-mi-build.yml`

Inputs:
- `report_start_date`: exact start date in YYYY-MM-DD.
- `report_end_date`: exact end date in YYYY-MM-DD.
- `max_api_requests`: explicit integer run ceiling.

This workflow calls FootyStats and only admits future kickoffs. It is the approved fixture-spine and current FootyStats intelligence producer. Do not use the retired OpenFoot 50-league validation workflow or either historical OpenFoot audit workflow.

**Important:** the producer's `max_api_requests` field is only a per-run ceiling. It does not implement safe global rolling-hour accounting and must not be treated as a replacement for the shared controller.

## Non-negotiable request-budget gate

Nolan's approved limits:
- Absolute maximum: **1,500 actual HTTP request attempts in any rolling 60-minute window**.
- Operating target: **1,350**.
- Protected reserve: **150**.
- A lower FootyStats account/provider quota always takes precedence.

No provider request or provider workflow dispatch is permitted until a durable, shared, race-safe numerical ledger and atomic reservation controller is implemented across **every** direct FootyStats caller and independently certified. It must count every page, retry, failure and concurrent attempt; persist timestamps; reserve complete runs before starting; propagate child reservations; and settle or recover reservations after failure/interruption. Queue serialization and a per-run counter alone are insufficient. Never infer available account credits from historical usage fields.

## Workbook and model controls

- Preserve the locked reporting window and 50-league governance unless Nolan explicitly changes the dates.
- Use exact provider Fixture IDs, Team IDs, league-season IDs and ordered home/away identity. No fuzzy team-name joins or historical substitution for current rows.
- Enforce strict pre-kickoff feature cutoffs and source retrieval timestamps.
- Preserve the canonical Market Intelligence sheet and all existing formulas/cell references. Protect each worksheet only through that worksheet's actual last populated column; append new fields beyond the existing extent.
- Keep Oracle V1.6 production logic/probabilities unchanged. Unavailable source fields remain explicitly unavailable; never fabricate or zero-fill.
- Keep N3 immutable as the stale analysis-only review baseline. Do not produce a duplicate export from identical pinned source hashes.

## Required sequence before the next fresh report

1. Retire all remaining OpenFoot workflow entry points and add fail-closed guards to their legacy scripts.
2. Implement the shared global FootyStats ledger, atomic reservation, retry/page accounting and crash/recovery behavior across all direct callers.
3. Independently certify the full budget contract and only then enable the FootyStats provider guard.
4. Confirm the provider account's actual remaining capacity and verify the exact reporting dates.
5. Dispatch the FootyStats producer once for that exact date window.
6. Reconcile the newly generated same-generation fixture IDs, league/season IDs and ordered teams; resolve the 533-versus-565 lineage issue without fuzzy matching.
7. Rebuild Team State, Recent Form, H2H and FootyStats current Market Intelligence from the same source generation.
8. Generate a controlled XLSX, then run independent read-only QA on the actual binary, including exact fixture parity, provenance/freshness, formulas/caches, dynamic per-sheet protection and canonical-sheet immutability.
9. Update the living handover and memory pack with exact SHAs, source timestamps, request counts, run IDs, QA results and unresolved gaps.

## Retired OpenFoot entry points

These entry points are removed from the active default branch by the cutover change:
- `.github/workflows/openfoot-27-league-coverage.yml`
- `.github/workflows/openfoot-target-competition-audit.yml`
- `.github/workflows/oracle-50-league-live-fixture-source-validation.yml`

Their historical report/code evidence is retained for traceability; the legacy audit scripts now exit before any network request.  
