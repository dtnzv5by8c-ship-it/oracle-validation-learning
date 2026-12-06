# Master OMI N1 — 6 December 2026 review checkpoint

**Status:** Saved review checkpoint; report is available for Nolan's review.  
**Repository boundary:** `dtnzv5by8c-ship-it/oracle-validation-learning` only.  
**Report period:** `OMI-2026-12-04_2026-12-16` (4–16 December 2026 inclusive, UTC).  
**Governed universe:** 50 leagues; 39 league-season IDs have fixtures in this period.  
**Export run:** [GitHub Actions run 47617088257](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47617088257).  
**Draft remediation PR:** [PR #81](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81).

## Artifact identity

- Workbook: `OMI Report 06 Dec 2026 N1.xlsx`
- SHA-256: `a89c4af04c276a19f55813dbcf5bada62a8756e229c538ad44e8c394808bdc3b`
- Workflow artifact ID: `15974150965`
- Artifact SHA-256 (ZIP): `a6576e5577365bf94ca93ccf56eab2b78ccf4875dadaf29c19a9b9fdace5bebe`

## Verified workbook structure

- 46 worksheets.
- `Market Intelligence`: 755 rows × 264 columns; 264/264 heading comments. This is the canonical/historical reference surface and must remain unchanged.
- `Market Intelligence CURRENT`: 534 rows × 274 columns (533 fixture rows); 274/274 heading comments.
- First 264 CURRENT headings match the canonical `Market Intelligence` headings exactly.
- Current Fixture ID column is AM; 533/533 IDs are present and unique.
- Fixture dates run from 4 December through 16 December 2026 UTC.
- 39 league labels appear in the fixture cohort; the governed control universe remains 50.
- `OMI REBUILD`: 534 × 275, exact Fixture-ID keyed formula mirror.
- `OMI REBUILD QA`: 274 field rows; 146,042 workbook formulas overall.
- No blank cells in the 274-column CURRENT fixture data area.
- QA field accounting: 156 COMPLETE, 39 COMPLETE_WITH_EXCEPTIONS, 79 ALL_UNAVAILABLE; no unexplained blanks.

## Data and governance findings

1. The current report fixture source is `Market Intelligence CURRENT`. The original `Market Intelligence` tab contains the prior historical cohort (6–24 November in this export) and must not be read as the current fixture cohort.
2. The 79 ALL_UNAVAILABLE fields are explicit fail-closed classifications, not empty cells. They include Oracle V1.6 prediction fields E:T (533/533 unavailable), evidence-risk fields AG:AH, goal research forecast fields BN:BY and DA:DH, provider 1X2/risk fields GV:GZ, fixture-level xG fields HC:HF, uncalibrated consensus labels, legacy team-strength outputs and JI:JN scoreline research forecasts.
3. These fields must not be populated with guessed values, season aggregates substituted for fixture probabilities, or research metrics relabelled as production outputs.
4. The 39 COMPLETE_WITH_EXCEPTIONS fields retain row-level exceptions, including H2H coverage, league positions, prior-year same-month history, venue form and verified post-match actuals.
5. 72 actual results are verified for exact fixture IDs. Actuals are post-kickoff only and must never flow into pre-match features.
6. FootyStats evidence audit reports 41,574 field instances: 38,376 direct provider values, 3,198 explicitly unavailable, zero unverified and zero denominator-unavailable.
7. Oracle V1.6 is unchanged. The report is ANALYSIS ONLY; production and betting certification are not claimed.

## Required permanent configuration correction

The generated workbook's `Report Configuration` worksheet contains stale inherited values and is not yet an authoritative current-generation configuration record. Specifically, it reports `configuration_version=1.1.0`, refers to the legacy workflow `.github/workflows/oracle-selected50-market-intelligence-repair.yml`, and contains obsolete schema descriptions such as A:CE/A:CS. These conflict with the current locked 264-column contract, append-only CURRENT extension through JN, and the dates-only One-Click public pipeline.

**Permanent fix required:** update the current workbook builder so every export writes a generated, current configuration block from the authoritative repository configuration and current generation manifests. The block must record the exact report period, 50-league manifest identity, current source-generation IDs/hashes, schema version, canonical/current sheet roles, append-only extension boundary, workflow name, production/betting status and artifact/run lineage. It must not copy forward stale template metadata. Add regression tests that fail if legacy workflow paths, old column boundaries or stale configuration versions reappear. Keep any configuration changes outside the protected `Market Intelligence` A:ET surface.

## Upstream/downstream release chain

**Upstream:** authoritative reporting-period config → selected-50 manifest and exact fixture spine → FootyStats/team-state/H2H/history snapshots → identity, side, season, source-time and pre-kickoff validation → current field mapper.

**Workbook:** `Market Intelligence CURRENT` receives verified source values under the existing headings; unavailable/blocked values retain precise reasons.

**Downstream:** exact Fixture-ID `OMI REBUILD` mirror → field-level QA and exceptions → derived/research-only worksheets → formula and source reconciliation → immutable canonical A:ET comparison → artifact publication.

The mirror is not a data-acquisition layer: it cannot repair missing upstream values. A field is complete only when it has a valid source value, validated derivation, or a precise justified unavailable/block status.

## Immediate continuation controls

- Keep PR #81 draft until its checks and the user's workbook review are complete; do not merge or promote it automatically.
- Recheck live default-branch HEAD before the next run.
- Use only the public repository named above; never use the prohibited private repository.
- Preserve the canonical 264-column `Market Intelligence` sheet and A:ET cell references/formulas; do not insert, delete, rename or reorder any protected columns.
- Keep additions append-only after the current extension boundary, subject to an explicit versioned schema update.
- Reuse the same governed pipeline; do not rebuild the template manually or start from scratch.
- The next run must regenerate the report configuration block, rebuild CURRENT and OMI REBUILD, run source-level and downstream QA, and publish the artifact only after all gates pass.
- Any unresolved source or production certification blocker remains visible; no guessed values or false readiness claims.

## User review status

Nolan is reviewing the 6 December N1 workbook. Incorporate his section-by-section findings into the permanent upstream mapping/tests, then issue a new controlled export. This checkpoint is the resume point; do not repeat the already completed analysis from scratch.


## Weekly execution automation boundary

The report/export chain is currently operator-dispatched through the dates-only One-Click Public Pipeline after the governed runtime generation is available. The hourly `Oracle Signal & Forecast Validation V3` task is a separate read-only validation lane; it does not build or publish the weekly OMI workbook. Do not describe the OMI export as fully scheduled/autonomous. A future weekly scheduler must wait for the successful current-generation upstream runtime, pass the exact start/end dates, and then await the same exporter QA gates before publication. Do not invent or reuse next week's dates before they are approved.
