# Master OMI — Weekly Extraction Quickstart

## Purpose
Use one repeatable path for every weekly fixture extraction. Do not manually repair workbook columns.

## Inputs
1. Exact UTC reporting start date.
2. Exact UTC reporting end date.
3. Governed 50-league universe.
4. Same-generation fixture spine, Team State and FootyStats intelligence.

## Automated sequence
1. Build the exact current fixture spine.
2. Enrich the same fixture IDs with Team State and FootyStats.
3. Populate `Market Intelligence CURRENT`.
4. Build `OMI REBUILD` using exact Fixture ID formulas.
5. Run `OMI REBUILD QA` and the workbook/A:ET regression gates.
6. Publish the dated OMI workbook only if all gates pass.

## Field rule
Every field must have:
- heading/comment definition;
- authoritative source field;
- exact Fixture ID/team/season identity;
- pre-kickoff retrieval/cutoff;
- native output type;
- sample/arithmetic validation where applicable;
- explicit unavailable reason when the source cannot provide a valid value.

## Never do
- no row-position joins;
- no fuzzy team/fixture matching;
- no historical fallback;
- no zero-fill for missing data;
- no estimated provider values;
- no post-kickoff evidence;
- no changes to Market Intelligence A:ET;
- no changes to Oracle V1.6 production logic;
- no claim of production/betting certification without the V1.6 production gate.

## Current architecture
`50-league spine → Team State + FootyStats → Market Intelligence CURRENT → OMI REBUILD → QA → OMI workbook`

## Release rule
A successful workbook export is not sufficient by itself. The current-head export must explicitly show the OMI REBUILD build, regression and pull-through certification steps passing.

## Current checkpoint
As of 2 December 2026, the permanent rebuild code and operating specification are committed to the public repository. The next controlled export must certify those changes against the current HEAD before the rebuild is considered fully released.