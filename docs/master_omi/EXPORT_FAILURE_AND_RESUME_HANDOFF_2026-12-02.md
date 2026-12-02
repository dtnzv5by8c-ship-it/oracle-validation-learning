# Master OMI Export Failure and Safe Resume Handoff — 2026-12-02

## Executive status
The user's public one-click coordinator Run #3 (46824023397) completed the current data-generation and pre-export stages for OMI-2026-12-04_2026-12-16, but the child Excel export failed during builder worksheet-part resolution. The failure is fixed in the public builder and covered by passing regression tests. A safe export-only resume workflow is now available so the existing freshly generated cohort and passed final gate can be reused without repeating provider-backed stages.

## Coordinator and child run evidence
Coordinator: 46824023397 — Oracle Master OMI — One-Click Public Pipeline — failed only because the export child failed.

Successful child stages:
- 50-league producer: 46824037321
- Fixture-ID reconciliation: 46824448567
- FootyStats Market Intelligence: 46824520755
- Recent Form: 46824590748
- H2H: 46824628555
- V1.6 fixture integration audit: 46824665380
- Risk coverage reconciliation: 46824701531 (workflow completed; risk status itself remains BLOCKED)
- Independent final gate: 46824773020 (pre-export gate PASS)

Failed export child:
- Excel export run #111: 46824841765
- Failed step: Build current Master OMI
- Exact exception: MASTER_OMI_BLOCKED_SHEET_PART_NOT_FOUND=Market Intelligence
- No Excel artifact was produced by this failed child.

## Current same-generation source state
- Period: OMI-2026-12-04_2026-12-16 (4–16 Dec 2026 inclusive UTC)
- Governed leagues: 50
- Fixtures: 561
- Spine SHA-256: 25e882d1eef98770794029a3ef7dde3c635c6d15098a159420bd14268ccf560e
- Fixture-ID-set SHA-256: 9e10975078a8944dc505d9933875401f276d308bae9053fad52959ae77ae0ba9
- Manifest generated UTC: 2026-12-02T06:24:30.000298+00:00
- Current Team State and FootyStats MI each have 561/561 exact Fixture-ID parity.
- Private repository use=false; fuzzy matching=false; historical fallback=false; pre-match-only=true.

## Final pre-export gate
Final Gate Run #51: 46824773020.
Artifact: 15576323017, oracle-public-final-gate-audit-46824773020.
Artifact digest: sha256:71d6281f04b771f55f67292fca7b5eff217afcfbd49a36baecee4e6c13556e5b.

Verified summary:
- status: READY_FOR_EXPORT
- phase: PRE_EXPORT
- pre_export_gate_pass: true
- export_allowed: true
- blockers: []
- 561 governed fixture rows; 561 exact identity rows (100%)
- Final gate binds to the same spine and Fixture-ID-set hashes above.
- analysis_only=true.
- v1_6_production_certified=false.
- risk_status=BLOCKED.
- final_release_certified=false.
- formula_count_preserved=false.
- pit_chronology_final_verified=false.

This is export permission for an ANALYSIS-ONLY workbook, not production or betting certification.

## Root cause
The XML restore block in scripts/build_master_omi_current.py used ElementTree findall() with a single hard-coded Transitional OOXML namespace. The canonical workbook's worksheet element was not found by that namespace-specific lookup, so the builder failed before the A:ET direct comparison step. This was a worksheet relationship parser incompatibility, not a source-data or fixture identity issue.

## Permanent correction
- New module: scripts/master_omi_ooxml.py — resolves worksheet and relationship elements by XML local name, supports Strict and Transitional OOXML, resolves absolute and workbook-relative targets, and verifies that the target ZIP member exists.
- Builder now calls the shared resolver.
- Tests: tests/test_master_omi_ooxml.py covers both namespace forms and fail-closed missing sheet behavior.
- Export workflow runs the resolver tests before workbook construction.
- Snapshot alignment workflow runs the resolver tests and export-resume contract tests.

Key commits:
- Builder fix: 20424828379a872d2e34e3b751ac821e785cb075
- Resolver tests: 40477c7191f91e5e8c1f320b3197ad6fc07854c2
- Export test gate: 3b2d78ed61e9602e11005dd4693810ecb3573a09
- Snapshot resolver regression: f89e8705fb0e2488e82345cd8dc5d154fd26184d
- Resume workflow: d539bb38282da57f1fb3734c25420c349b08c5d4
- Resume contract tests and snapshot workflow: 14a078a80fa9de3ecc27ad8a8385e3c046901dfc, 48a47dd5502ef4abeff392ea495cf837eb7a1154

Latest snapshot alignment workflow Run #64 (46826204604) completed SUCCESS on commit 48a47dd5502ef4abeff392ea495cf837eb7a1154. It passed:
- exact-ID two-year H2H tests
- two-year historical goal-context tests
- strict pre-match Last-X chronology tests
- OMI cohort/orchestration tests
- Master OMI builder contract regressions
- Strict/Transitional OOXML resolver regression tests
- export-only resume workflow contract tests

## Safe next action — do not repeat provider stages
Use the new manual workflow:
.github/workflows/oracle-public-omi-export-resume.yml

Input:
- final_gate_run_id = 46824773020

Workflow behavior:
1. Validates the supplied run is the successful Oracle Public Final Gate Audit.
2. Downloads and verifies that exact final-gate artifact.
3. Requires READY_FOR_EXPORT, PRE_EXPORT, pre_export_gate_pass=true, export_allowed=true, blockers=[] and analysis_only=true.
4. Verifies current live manifest, source freshness (maximum 12 hours), exact 50-league cohort, spine SHA, Fixture-ID-set SHA and exact 561-row ID parity across fixture spine, Team State and MI.
5. Checks for competing coordinator/export writers.
6. Dispatches ONLY oracle-master-omi-excel.yml with the validated gate run ID as the coordinated freshness reference.
7. Waits for the Excel export and verifies that exactly one named OMI artifact is published.

This resume route does not call FootyStats, repeat fixture production, repeat reconciliation, or initiate provider-backed stages. If any generation or gate hash has changed, it fails closed and requires a new authorized coordinator run.

## Reporting instructions
- Retrieve the actual successful Excel artifact after the resume workflow completes.
- Verify workbook checksum, period ID, exact fixture count, 264-column contract, canonical A:ET direct comparison and current-sheet Fixture-ID parity.
- Label the report according to the export workflow's actual daily sequence; do not assume N1 until confirmed.
- Clearly mark the report ANALYSIS ONLY. Do not claim V1.6 production certification, betting certification, full formula preservation, or final release certification.
