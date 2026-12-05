# OMI REBUILD QA remediation — expected post-match pending vs retrieval debt

**Date:** 5 December 2026  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning`  
**Affected export attempt:** parent run 47552492156; child Excel export 47552509949  
**Locked report period:** `OMI-2026-12-04_2026-12-16` (4–16 Dec 2026 UTC inclusive)  
**Current cohort:** 533 fixtures; 50 governed leagues

## Root cause

The child export completed canonical workbook materialisation, current-source parity, the 264-column contract, all listed pre-export unit gates, the 533 x 274 current workbook build, the four-field FootyStats pull-through audit (487 all-four direct; 46 explicit unavailable/partial), and the 533 x 275 OMI REBUILD generation. The OMI REBUILD unit tests also passed.

It stopped at step 24, **Certify OMI REBUILD pull-through and immutable A:ET surface**, with:

`MASTER_OMI_BLOCKED_REBUILD_QA_STATUS status_counts={'ALL_UNAVAILABLE': 87, 'COMPLETE': 148, 'COMPLETE_WITH_EXCEPTIONS': 29, 'PENDING_RETRIEVAL': 10}`

These counts describe 274 source columns in the OMI REBUILD QA worksheet, not 533 fixture rows.

The semantic defect was in `scripts/build_omi_rebuild.py`: `classify_value` treated every cell beginning `PENDING` as provider retrieval debt. The current-result builder intentionally writes exact post-match lifecycle statuses via `scripts/master_omi_actuals.py::pending_actuals_fields` for results not yet available:
- `PENDING: FIXTURE_NOT_COMPLETED`
- `PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED`
- `PENDING: VERIFIED_FINAL_RESULT_SOURCE_NOT_RECEIVED`
- `PENDING: WAITING_FOR_FINAL_RESULT`
- `PENDING: VERIFIED_FINAL_RESULT_AND_SETTLEMENT_JOIN`

These are correct actual-results lifecycle states. They are not missing pre-kickoff intelligence, and they must not be fabricated as 0–0 or counted as usable pre-match values. The generic QA classifier incorrectly escalated these known actuals statuses to `PENDING_RETRIEVAL`.

## Permanent correction

1. `classify_value(value, heading)` now uses a narrow allow-list of ten actual-result/source/review headings and the exact five approved lifecycle status values above. Only those exact combinations classify as `expected_pending`.
2. Any generic `PENDING` value, any unknown pending reason, and any pending value on a non-allow-listed field remains `pending` and is classified `PENDING_RETRIEVAL` (release-blocking).
3. `OMI REBUILD QA` adds append-only diagnostic column M, `Expected Post-Match Pending`. Existing QA columns A:L are preserved; control metadata remains in N:O.
4. Expected pending values contribute to row accounting because each is explicitly accounted for, but do **not** contribute to usable coverage. This preserves the distinction between accounted-for and usable source values.
5. Unexplained blanks remain `INCOMPLETE` and release-blocking. Real provider retrieval debt remains `PENDING_RETRIEVAL` and release-blocking.
6. The Excel certification step reports expected post-match pending count and the list of true pending-retrieval columns. It still blocks on `INCOMPLETE` and `PENDING_RETRIEVAL`.
7. No source values, Market Intelligence CURRENT headings, formulas, canonical historical sheet, A:ET cells, V1.6 logic, model probabilities, provider budget or forecast fields were changed.

## Commits

- `f21246fe342c86ffa225a1509cf3a6798b474510` — field-aware expected post-match pending classification in OMI REBUILD QA.
- `ef14532f6294b3cfd9cc7d379c22b76044e52315` — regression tests for expected actuals pending and generic pending retrieval.
- `fea11b6a0c5380d696dcbd25a571db8dcbb23893` — workbook certification now reports expected post-match pending values and true pending-retrieval columns.

## Regression evidence

- Snapshot Alignment workflow [47553030356](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47553030356) passed on the builder change.
- Snapshot Alignment workflow [47553050342](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47553050342) passed on commit `ef14532f6294b3cfd9cc7d379c22b76044e52315`; all 11 workflow steps passed. The new test confirmed exact expected post-match statuses are separately accounted, have 0% usable coverage when all cells are pending, and 100% row accounting. It also confirmed an unknown pending provider pull still classifies as `PENDING_RETRIEVAL`.
- One workbook-dependent test was skipped because the workflow-generated workbook is not present in the source checkout. Therefore CI confirms code and synthetic regression behaviour, not a completed current-cohort workbook export.

## Required next execution

Re-run the dates-only One-Click pipeline from the latest public `main` for 4–16 December 2026. The coordinator should select the same approved hash-pinned snapshot path and dispatch the exporter only; no provider refresh/API request is required. Verify the actual OMI REBUILD QA sheet, expected post-match pending counts, true pending-retrieval columns, unexplained blanks, full 533-fixture current cohort, Data Currency & Coverage, Evidence Risk QA, the direct A:ET comparison and final Excel artifact upload.

Do not bypass a remaining `PENDING_RETRIEVAL` or `INCOMPLETE` status. If the new run still has true retrieval blockers, report the exact column, heading, counts and row-level source reasons before deciding the next upstream repair. Do not label the report certified until the workbook artifact is published and independently inspected.

**Production status remains separately governed.** A successful Excel export is not Oracle V1.6 production or betting certification.
