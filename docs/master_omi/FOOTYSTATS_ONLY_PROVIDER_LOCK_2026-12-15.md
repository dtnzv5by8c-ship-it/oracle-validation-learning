# Project Oracle — FootyStats-Only Provider Lock
**Effective date:** 15 December 2026  
**Applies to:** all Project Oracle fixture refreshes, Market Intelligence extraction, Team State, Recent Form, H2H, provider-backed research and scheduled workflows.

## Binding provider decision

- **FootyStats is the sole approved active provider.**
- **OpenFoot is retired.** Do not call the OpenFoot API, use or request an OpenFoot credential, schedule or dispatch an OpenFoot workflow, or use OpenFoot as a fallback, reconciliation source, or substitute for FootyStats.
- Historical OpenFoot scripts, workflow records, audit reports and comparison documents may remain in Git history / archive for traceability. They are not current evidence and must not be used by current production or research pipelines.
- The authorised repository for this work remains `dtnzv5by8c-ship-it/oracle-validation-learning` only. Do not access the private `oracle-football-data` repository.

## Current source and report state verified 15 December 2026

- Live public `main` baseline: `b8d825dc70a0e5b6e9f2220c212730da40ebc98c`.
- Authoritative report configuration: `OMI-2026-12-11_2026-12-23`, 11–23 December 2026 UTC inclusive, 50 governed leagues.
- New 11–23 December fixture cohort: **NOT GENERATED**. The old 533-fixture cohort is for 4–16 December and must not be reused, trimmed or mixed into the new period. The separate 565-row generation is not a substitute.
- Provider: FootyStats only. OpenFoot is retired.
- `config/footystats_shared_rolling_budget.json` is absent from main (404). Budget certification remains NOT CERTIFIED; active guard remains BLOCKED.
- No provider dispatch is authorised. The coordinator still contains the legacy `APPROVED_MAX_API_REQUESTS=500`; the current contract test asserts that obsolete design. The producer is future/upcoming-only and cannot by itself construct the whole period because 11–14 December are already past.
- The three Oracle automations (Builder, Signal and Artifact QA) are PAUSED. Their saved prompts have been consolidated to the current report and their separate roles.
- N3 remains an immutable, independently QA-passed *interim stale-source / analysis-only* workbook for the old 4–16 December cohort. It is not fresh, production-certified or betting-certified.
- The four review workbooks inspected on 15 December have no worksheet protection. N1/N3 have 533 text-typed H2H-N values in BK; the 6-Dec numeric-correction copy has those 533 values as native numbers. This fix must be implemented in generation code and tested; it must not be manually patched only in a delivery artifact.


## Existing FootyStats producer — blocked, not authorised to dispatch

The repository contains **Oracle 50-League Upcoming Fixture + MI Build**:
`.github/workflows/oracle-50league-upcoming-mi-build.yml`

Inputs:
- `report_start_date`: exact start date in YYYY-MM-DD.
- `report_end_date`: exact end date in YYYY-MM-DD.
- `max_api_requests`: explicit integer run ceiling.

This workflow calls FootyStats and only admits future kickoffs. It can eventually supply the future-fixture pre-match lane, but it is **not authorised to dispatch now** and cannot build the full 11–23 December cohort by itself. The reporting design must separately ingest past-fixture actuals by exact provider Fixture ID and retain strict no-post-kickoff leakage. Do not use retired OpenFoot entry points.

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

1. Implement a durable shared numerical rolling-60-minute ledger, atomic full-run reservations, child reservation propagation, actual-attempt recording, lease settlement and crash/interruption recovery.
2. Route every FootyStats caller through the common budgeted HTTP client. Static code scans and tests must prove that no direct caller bypasses it. The 500 cap is superseded; do not replace it with a hard-coded 1,350 per-run allowance.
3. Replace the old request-budget contract tests that currently assert the 500 coordinator constant with race, concurrency, rolling-window, 1,500 hard-boundary, 1,350 target/150 reserve, retry, pagination, timeout, 429, failure, recovery and bypass tests.
4. Independently certify the controller and all-caller coverage while all provider calls remain blocked.
5. Implement the exact 11–23 December cohort as two separate data lanes: verified final actuals for past fixtures, and strict pre-kickoff intelligence for future fixtures. The union must produce a complete exact-ID cohort without fuzzy joins or cross-generation mixing.
6. Confirm the actual provider-account capacity is sufficient and below any provider-side lower limit. Do not guess current account usage or available requests.
7. Only after the above gates pass, enable the provider guard and dispatch the one-click build for the exact locked UTC dates. Do not dispatch child workflows individually.
8. Reconcile exact provider Fixture IDs, ordered Team IDs, league-season IDs and kickoff UTC; rebuild Current Market Intelligence, Team State, Recent Form and H2H from the same generation.
9. Produce a controlled XLSX with native numeric values, text identifiers, formula recalculation/caches and dynamic worksheet-specific protection. Run independent QA on the actual binary and preserve the canonical sheet.
10. Record exact SHAs, source timestamps, actual attempt counts, reservation evidence, workflow run IDs, test results and any unavailable fields in the living handover. Keep V1.6 production/betting unavailable until the authentic engine and prediction provenance pass separate certification.

## Retired OpenFoot entry points

These entry points are removed from the active default branch by the cutover change:
- `.github/workflows/openfoot-27-league-coverage.yml`
- `.github/workflows/openfoot-target-competition-audit.yml`
- `.github/workflows/oracle-50-league-live-fixture-source-validation.yml`

Their historical report/code evidence is retained for traceability; the legacy audit scripts now exit before any network request.  


## 15 December 2026 — verified implementation blockers

- Direct FootyStats request code was located in these scripts: `scripts/oracle_footystats_form_rebuild.py`, `scripts/oracle_selected50_one_season_identity_probe.py`, `scripts/footystats_match_potential_enrichment.py`.
- Direct request code was located in these workflows: `oracle-public-selected50-current-gap-probe.yml`, `oracle-public-fixture-reconciliation.yml`, `oracle-public-fixture-actuals-integrity.yml`, `footystats-selected50-catalogue-resolver.yml`, `oracle-public-schedule-difference-diagnostic.yml`, `oracle-50league-upcoming-mi-build.yml`, and `oracle-public-footystats-market-intelligence.yml`.
- These workflow entry points have an environment-variable guard and some use a shared concurrency group, but no single request client/ledger intercepts every actual HTTP call. Concurrency is not quota accounting.
- Existing `tests/test_footystats_request_budget_contract.py` explicitly expects `APPROVED_MAX_API_REQUESTS=500`; it is a regression test for the obsolete per-run design, not proof of the approved rolling-hour policy.
- The scheduled actuals-integrity workflow on 15 December completed as `skipped`; no current provider actuals were retrieved.
- No provider calls were made during this audit. Keep the provider guard OFF.
