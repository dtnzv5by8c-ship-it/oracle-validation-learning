# Master OMI — 6 December 2026 numeric-type and configuration hardening checkpoint

**Purpose:** Preserve the current Master OMI work and record the permanent numeric cell-type correction requested after inspection of the 6 December N1 workbook.

## Repository and working boundary

- Public repository only: `dtnzv5by8c-ship-it/oracle-validation-learning`.
- Draft remediation PR: [#81](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81).
- Working branch: `research/omi-screenshot-field-remediation-20261205`.
- Checkpoint head when written: `407aa5cd0c00a6bf737c67d32efca8303708f3a2`.
- Keep PR #81 draft/unmerged until the new CI, controlled workbook export, artifact inspection, numeric type QA, configuration inspection, formula recalculation, and A:ET comparison all pass.
- Do not use the prohibited private repository; do not call FootyStats or other paid providers for this remediation.

## Evidence from the existing N1 workbook

The artifact from export run `47617088257` was inspected directly. It was generated from earlier commit `0216be7d183aabdc676eefaeef5d1257b618108a`, not the latest PR source.

- The current fixture sheet contains 533 fixture rows and 274 columns.
- All 533 populated `H2H N` sample-count cells were stored as text, although H2H sample counts are quantitative integer inputs.
- Fixture ID, Provider Season ID, Home Team ID and Away Team ID were also text. These four fields are identifiers and MUST remain text for exact-key joins; do not convert them into numeric values.
- Among the previous 139 registered numeric headings, the workbook scan found no numeric-looking text. The 533 H2H N cells were the defect in a quantitative field that the previous registry had omitted.
- The previous builder registry also listed `Research Predicted Total Goals` as an integer but did not include it in the numeric header set. Integer fields must always be a subset of numeric fields.

## Permanent numeric type contract

New authoritative contract:

`docs/master_omi/MASTER_OMI_NUMERIC_TYPE_CONTRACT_V1.json`

- 180 schema-aligned numeric headings.
- 32 integer headings, all included in the numeric set.
- Four explicit text-identifier headings.
- Explicit unavailable/status text remains text; missing evidence is never coerced to zero.
- Numeric-looking text, unclassified text, blanks, non-finite numbers, fractional values in integer fields, and Text (@) number formatting on numeric cells are release blockers.

Builder and independent QA changes:

- `scripts/build_master_omi_current.py` now loads the versioned contract instead of maintaining a second inline numeric registry.
- Valid numeric strings are converted to native numeric values.
- Integer headings are validated as whole numbers.
- Identifier headings remain text.
- Unexpected content in numeric headings fails the build; missing quantitative evidence is explicitly classified as unavailable rather than set to zero.
- Numeric cells do not retain Excel's Text (@) number format.
- The builder checks that the numeric and identifier registry matches the current schema.
- `scripts/validate_master_omi_numeric_types.py` independently audits native cell types, number formats, integer constraints, permitted unavailable classifications, and text identifier types.
- `tests/test_master_omi_numeric_types.py` covers numeric cells, numeric-looking text, integer validation, explicit unavailable states, Text formatting, and identifier preservation.
- The Excel export workflow runs the numeric-type validator immediately after building `Market Intelligence CURRENT`; the PR validation workflow also runs the new unit tests.

## Permanent report-configuration correction

The N1 workbook's inherited `Report Configuration` tab carried obsolete template metadata, including an old Selected-50 workflow reference and incorrect column-boundary descriptions.

The builder now regenerates that separate configuration worksheet from the current locked manifest, schema, extension contract, fixture spine, FootyStats intelligence and Team State file hashes. It records:

- exact UTC report window and report-period ID;
- governed league, fixture and season counts;
- canonical/current sheet roles and column counts;
- protected A:ET boundary and append-only JE:JN extension;
- canonical, manifest, schema, extension, spine, FootyStats and Team State hashes;
- source and export workflow paths;
- execution mode and source-snapshot freshness status;
- provider request usage and ceiling;
- private-repository, fuzzy-match and fallback flags;
- numeric contract version;
- Oracle V1.6, production and betting governance;
- export run ID and build commit lineage.

This metadata is written only to `Report Configuration`; the canonical `Market Intelligence` worksheet is not edited.

## Preservation controls

- The canonical 264-column `Market Intelligence` sheet and protected A:ET surface remain immutable.
- The current fixture sheet remains separate as `Market Intelligence CURRENT`.
- The append-only current extension remains JE:JN.
- No Oracle V1.6 probabilities, thresholds, calibration, production logic or betting governance are changed.
- The existing 533-fixture locked cohort is not silently refreshed or replaced. Its 4 December source generation is not to be described as live-fresh on 6 December; freshness remains a separate gate.
- Current report generation still requires operator dispatch. The hourly Oracle Signal & Forecast Validation V3 automation is a separate read-only validation lane and does not publish the OMI workbook.

## Commits and validation

Relevant PR commits include numeric contract creation, builder conversion/config regeneration, independent validator, unit tests, export gate, and PR CI integration. Recheck live PR head and workflows before treating this checkpoint as current.

The exporter has NOT yet produced a workbook from the new numeric-type changes. Do not claim that the published N1 XLSX is repaired. The next required action is:

1. Confirm PR CI at the latest head passes, including `test_master_omi_numeric_types.py`.
2. Run the controlled exporter against the exact governed locked source only when the relevant workflow is explicitly dispatched through GitHub.
3. Inspect the resulting XLSX and require zero numeric-looking text in every registered numeric field, 533 numeric `H2H N` values where the source evidence is available, and four text ID fields.
4. Inspect the regenerated Report Configuration tab and verify its hashes, run lineage, exact period and A:ET / JE:JN boundaries.
5. Recalculate formulas independently and inspect downstream results.
6. Verify OMI REBUILD pull-through, exact Fixture-ID parity and direct canonical A:ET comparison.
7. Retain the workbook SHA-256, artifact ID, workflow run IDs and QA output in the release record.

No new workbook is certified or released by this checkpoint.
