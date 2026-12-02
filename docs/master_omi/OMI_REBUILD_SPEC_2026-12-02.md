# OMI REBUILD — Permanent Weekly Operating Specification
**Effective:** 2 December 2026
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning`

## Objective
Create a simple, repeatable calculation/reconciliation layer so every weekly fixture extraction can be refreshed without manually repairing workbook pull-through.

## Contract
1. `Market Intelligence` remains the locked historical/canonical reference.
2. `Market Intelligence CURRENT` is the current reporting-period source surface.
3. `OMI REBUILD` is a formula-driven mirror/calculation layer.
4. Every rebuild row is keyed by exact `Fixture ID`.
5. No row-number joins.
6. Every current Market Intelligence field is pulled from the exact source column in `Market Intelligence CURRENT`.
7. Missing values remain `N/A` or the source's explicit unavailable status; never zero-filled or estimated.
8. Heading comments are copied into the rebuild headers and the QA register.
9. Oracle V1.6 production logic is not changed by this layer.
10. Research-only calculations remain research-only until separately validated and promoted.

## Weekly sequence
**Fresh 50-league fixture spine → current Team State / FootyStats enrichment → Market Intelligence CURRENT → OMI REBUILD → QA → final OMI artifact.**

## QA gate
The build must confirm:
- current fixture IDs are present and unique;
- source and rebuild row counts match;
- all current source fields have a corresponding rebuild formula;
- every source field has a heading definition/comment;
- no blank source values are silently converted to zero;
- unavailable provider fields remain explicitly unavailable;
- the locked Market Intelligence A:ET surface remains unchanged;
- the workbook remains ANALYSIS ONLY when no same-generation V1.6 production certificate exists.

## Known intentional exceptions
- D:T production/market outputs remain blocked when the current authoritative V1.6 ledger does not have exact current Fixture-ID parity.
- AA:AC legacy indices remain unavailable when no authoritative source index exists.
- TFSI 0–100 and legacy LTSS 50–150 must not be conflated.
- FootyStats match potentials are provider indicators, not Oracle probabilities.
- xG remains quarantined from production use until point-in-time provenance is proven.

## Result
The weekly workflow only needs to refresh the governed source files and rerun the export. The rebuild layer automatically rebinds every field by Fixture ID and the QA sheet exposes exceptions instead of hiding them.


## 2 December 2026 — truthful field coverage QA amendment

The OMI REBUILD QA status now separates usable field coverage from row accounting. An explicit unavailable value is accounted for, but is not counted as a populated/usable metric.

Field-level statuses:
- `COMPLETE`: all fixture rows have supplied usable values or legitimate categorical outcomes, with no unavailable, pending or blank rows.
- `COMPLETE_WITH_EXCEPTIONS`: all rows are accounted for; some source rows are explicitly unavailable.
- `ALL_UNAVAILABLE`: every row is accounted for but no usable values exist. This is not a success for source coverage; it is a remediation signal and requires source/endpoint review.
- `PENDING_RETRIEVAL`: at least one source retrieval remains active; no release sign-off.
- `INCOMPLETE`: one or more unexplained blanks remain; no release sign-off.

The QA table now reports usable count, unavailable/blocked count, pending count, blank count, usable coverage percentage and row-accounting percentage. The workbook may pass the accounting gate with justified unavailable values, but the field-level coverage report must expose those low-coverage/all-unavailable fields. The rebuild must never hide them behind a generic READY status.

A numeric zero is a valid usable value. Categorical values such as `NO_BET` or `PRODUCTION_NOT_CERTIFIED` are valid decisions when they are the actual governed outcome. Empty cells and active retrieval are never treated as valid values.

This makes the target “no unexplained blanks” while keeping the separate target “maximise verified usable data”. It does not authorise fabricated or proxy predictions.
