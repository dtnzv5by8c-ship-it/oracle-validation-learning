# Project Oracle — Blocker Escalation and No-Loop Execution Protocol

**Effective:** 12 December 2026  
**Applies to:** Build & Forecast V3, Signal Validation V3, Master OMI Artifact QA V3 and manual Project Oracle continuations.

## Operating rule

The objective is delivery of the controlled Master OMI workbook for `OMI-2026-12-04_2026-12-16`, covering 4–16 December 2026 UTC inclusive, 50 governed leagues and the original 533 exact provider Fixture IDs. A blocker is a condition to resolve, not a reason to restart the investigation or repeat an unchanged status report.

## Before reporting a blocker

1. Recheck live `main`, report config, manifest, fixture-ID set/hash, relevant source timestamps, workflow runs/artifacts, Library evidence and the three automation states.
2. Search the authorised public repository and authorised Library evidence for an existing solution or newer source. Do not assume an older handover is still current.
3. Identify the exact failing gate, evidence identifier/hash, affected rows/fields, root cause and report impact. Separate a technical workflow failure from a business-data gate.
4. Decide whether the issue can be remedied within the authorised scope. If so, implement the smallest durable fix, add a regression test, run relevant CI, and verify the actual result before reporting.
5. Do not repeat a check that has the same input hash, same source timestamp, same code SHA and same failing outcome. Repeat only after a new source, code change, user decision or other material evidence change.

## User escalation rule

Ask Nolan only when a specific user action, permission or business decision is genuinely required and cannot be completed through available tools or authorised evidence. Ask one concise question at a time. Each request must state:
- the exact item needed and why it is required;
- what has already been checked or attempted;
- the available choices, when there is more than one;
- the recommended choice and the immediate consequence of each option.

Once Nolan answers, record the decision in this protocol/handover and all relevant automation prompts, then proceed without asking the same question again. If the user cannot supply the item, offer the safest approved alternative and move forward where possible.

## Approved release path

- Refresh live sources first only after the shared provider budget controller is implemented and independently certified.
- The provider limit is actual available account capacity and no more than 1,500 requests in any rolling 60-minute window. Operate to 1,350 with a reserve of 150 where provider limits permit. Nolan superseded the old 500 cumulative allowance; historical 317/500 and 183 remaining figures are not active caps. User approval does not create provider credits or override account limits.
- Until the shared numerical controller is independently certified, make no provider/API requests and do not dispatch provider or one-click workflows.
- If the fresh source cannot be safely obtained, use the approved pinned snapshot route for an **INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY** report. Put the pre-match source generation time, age at export, latest admitted actuals retrieval time, actuals coverage and a prominent stale-data warning in the workbook and coverage worksheet.
- Actuals must be admitted only by exact Fixture ID and the approved identity/chronology rules. Unverified past fixtures remain pending final result; future fixtures remain upcoming. Never insert actuals into pre-match features.
- V1.6 absence does not block an analysis-only report. Every V1.6-dependent forecast remains explicitly unavailable and no research statistic/provider potential may be represented as a calibrated Oracle forecast.
- Missing optional historical derivation datasets are reported field-by-field with explicit unavailable reasons; do not fabricate or silently replace them.

## Workbook integrity

- Measure every worksheet's actual last populated column in each candidate workbook. Protect all existing columns through that sheet-specific boundary, not a universal fixed range.
- Preserve existing values, formulas, headings, native types, formats, comments/metadata and column order. No insert/delete/rename/reorder/overwrite of existing columns. Add only after each sheet's protected boundary.
- Independent QA must inspect the actual newly exported XLSX, the exact 533 IDs, 50-league scope, actuals/forecasts separation, stale disclosure, current and rebuild widths, formulas/cached values, all supporting tabs, cell-level protected-range equality and file SHA-256.

## Three-lane ownership

- Build & Forecast V3 at :00 SAST: sole writer for build and handover.
- Signal & Forecast Validation V3 at :20 SAST: independent read-only source/CI/workflow audit.
- Master OMI Artifact QA V3 at :40 SAST: independent read-only inspection of each new controlled XLSX.
- The read-only lanes do not call providers, edit files, or compete with the writer. A completed audit reporting a real release blocker is not a task failure.
- Automation enablement or a green CI run is never evidence that an XLSX exists or has passed independent QA.

## Required checkpoint fields

Every material build/remediation checkpoint records: SAST and UTC time; live main SHA; locked report ID/window/cohort; manifest generation/age/hash; actuals source generation/latest retrieval and admitted count; provider request count and guard certification status; changed files/PR/CI; artifact/run IDs and workbook SHA if available; per-gate QA; remaining blockers; exact user action needed (or `NONE`); and the next non-duplicative action.

**Completion rule:** Do not mark the task complete until a new controlled XLSX is available and independent QA has inspected that exact binary. Clearly label an interim stale snapshot and never claim production or betting certification without the separate V1.6 evidence.
