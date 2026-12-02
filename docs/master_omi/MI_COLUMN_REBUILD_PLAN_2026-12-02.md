# Master OMI — Column-by-Column Rebuild Plan
**Version:** 1.0 — 2 December 2026  
**Status:** User-approved architecture; implementation not yet completed  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning`

## Objective
Rebuild the current-period Master OMI population systematically so every field is sourced, refreshed, typed, joined and validated for its own fixture. Make the build repeatable for every user-supplied UTC reporting window. Do not repair individual exports manually and do not alter Oracle V1.6 production logic.

## Workbook roles
| Sheet | Role | Rule |
|---|---|---|
| Market Intelligence | Historical/canonical reference (755 x 264 in the inspected upload) | Preserve exactly; do not replace its fixture rows with the current window |
| Market Intelligence CURRENT | Current fixture input (562 x 268 in the inspected upload) | Populate from the new same-generation sources using exact fixture identity |
| OMI REBUILD | New calculation layer | Create separately; formulas, derived metrics, diagnostics and configurable research calculations belong here |
| Market Data Coverage | Current-period aggregate QA | Refresh from the same fixture set and source manifests |
| Current Data Missingness | Proposed detail sheet | One row per fixture/field exception, including reason, source, owner/next action |

The uploaded workbook already contains the first, second and fourth sheets. It does not yet contain `OMI REBUILD` or `Current Data Missingness`. A separate immutable raw-source snapshot/manifest should also be persisted for each generation before any standardisation or calculation.

## Schema facts from the 2 Dec N2 upload
- `Market Intelligence`: A:JD, 264 columns, 754 fixture rows.
- `Market Intelligence CURRENT`: A:JH, 268 columns, 561 fixture rows.
- A:JD headings are identical between the two sheets.
- JE:JH are the four current FootyStats Match Potential fields.
- 264 header comments exist on the historical sheet and 268 on CURRENT.
- There are no Excel formula cells in the uploaded workbook.
- Current window: 4–16 December 2026 inclusive UTC; 561 fixtures; 50 governed leagues; 39 league seasons with fixtures.
- Use the comments attached to each row-1 heading as the field definition. Preserve the original comments on the historical sheet. Audit copied comments on CURRENT against the method actually stored in the column.

## Non-negotiable data rules
1. Exact Fixture ID join; never row position or display name as the primary key.
2. Validate exact Home Team ID, Away Team ID, provider season/competition and report-period identity where relevant.
3. Capture actual provider retrieval UTC, requested max_time/cutoff, source field, source IDs, sample fixture IDs, sample N, source file/API, and generation/spine hashes.
4. Every historical match must be completed and strictly earlier than the target fixture kickoff.
5. No fuzzy matching, no cross-league substitution, no fallback to older generations, no estimation, no zero-fill and no silent substitution.
6. Keep provider descriptive rates/potentials distinct from Oracle-calibrated probabilities.
7. Missing numeric data is displayed as `N/A`, with the reason kept separately. True numeric zero remains 0. `PENDING` is reserved for an active retrieval, not a missing value.
8. Convert admitted numeric strings to native numeric Excel values before they are consumed by formulas.
9. Every field has its own validation; a 561/561 fixture spine does not mean every metric has 561/561 valid evidence.
10. Keep historical snapshots immutable. Every refresh creates a new generation with its own manifest and hashes.

## Column rebuild register — required fields per record
For every column, document the following before marking it built:
- sheet and column letter;
- exact heading and exact source comment;
- business definition and interpretation;
- native output type, unit and display format;
- authoritative source system, file/API, endpoint and source JSON/CSV field;
- matching key(s);
- sample and history window;
- time cutoff and source retrieval timestamp;
- source/generation identifiers and provenance;
- formula/derivation and method version (or explicitly not derived);
- missing-value code and reason field;
- dependent fields in OMI REBUILD;
- validation tests and observed coverage;
- release status and unresolved issue.

## Build order
### Workstream 0 — fixture spine and identity
Start with:
- A Fixture Date
- B League
- C Fixture
- AM Fixture ID
- AN Provider Season ID
- AO Home Team ID
- AP Away Team ID
- AQ Schedule Reconciliation
- AR History Cutoff UTC

Gate: exact 561 current Fixture IDs; uniqueness; exact fixture/home/away/season IDs; valid UTC kickoff; report-period membership; consistent generation/spine hashes. Every later field depends on this workstream.

### Workstream 1 — Oracle production output fields
D:T, including BTTS, 1X/X2, goal lines, combinations, M-1UP, draw probability, goal-line call and total-goal band.
Source: authoritative same-generation Oracle V1.6 prediction ledger only, after the independent production certificate and release gate pass. Current N2 is ANALYSIS ONLY and lacks an admitted same-generation production ledger/certificate. Keep these values as `N/A` with `NOT_CERTIFIED`; never backfill using FootyStats potentials or research outputs.

### Workstream 2 — core recent form and team metrics
U:AC plus the explicit home/away form and venue block AS:BH.
Source: current same-generation Team State and the direct FootyStats team Last-X endpoint where applicable.
For every team-side metric, verify correct side, team ID, source match IDs, sample N, exact form string order, PPG and GF/M/GA/M calculations. The permanent FootyStats form convention is OLDEST → NEWEST, left-to-right; W/D/L are 3/1/0 points. Overall Last-5 and venue-specific form are different fields and must use their distinct provider fields. Partial samples keep the actual N and must not be represented as complete Last-5.

### Workstream 3 — H2H and goal history
AD:AE, the H2H detail block beginning BJ:BK, and all downstream historical goal-context fields.
Source: exact same-competition provider H2H / completed match spine. Use the two-year pre-kickoff window and only the most recent qualifying meetings defined by the governing H2H spec. Orient historical results to the current fixture’s exact home/away team IDs. If no qualifying matches exist, show `N/A` and a specific no-H2H reason; do not borrow cross-league or historical snapshot values.

### Workstream 4 — risk, quality and release governance
AF:AL and the corresponding evidence, source, confidence and release-status fields throughout the extension.
Source: same-generation source QA, sample sufficiency, provenance, coverage, and the independent Oracle release gate. These are governance outputs, not guesses or narrative sentiment. Distinguish data availability, data quality, research-only status and production certification.

### Workstream 5 — FootyStats provider intelligence
EU:ID and related FootyStats blocks, including form, PPG, GF/M, GA/M, venue statistics, percentages, samples, source fixture-ID lineage, empirical goal rates, xG audit/provenance, league goal environment and join status.
Source: persisted, current-generation provider snapshots. Verify every field to its exact provider endpoint/key and ensure the data is strictly pre-kickoff. Keep empirical provider rates, match potentials, derived complements, xG descriptions and Oracle probabilities as distinct concepts. xG remains quarantined for predictive/betting use until point-in-time provenance is proven.

### Workstream 6 — Last-3 PPG
IF:IQ.
Definition: points per game across each team's three most recent completed matches strictly before the target kickoff. Validate all three sample Fixture IDs, chronology, sample N, W/D/L, points, goals for/against and PPG arithmetic for each side. The current report metadata reports 1,122 verified side values, but field-level refresh and row-level lineage must still be revalidated on every new generation.

### Workstream 7 — team strength semantic repair
IR:JD contains the legacy team-strength version/window/overall/attack/defence/status/as-of/confidence contract. In the historical sheet, existing comments define LTSS on a 50–150 league-relative scale. The CURRENT sheet currently carries `TFSI_V1.0` values on a 0–100 scale in IT:IU:IV while copied comments still describe LTSS 50–150.

Do not mix these methods. Recommended correction:
- preserve legacy LTSS headers and meanings;
- populate LTSS values only from the recovered/verified locked LTSS V1.1 source, otherwise `N/A` with a reason;
- append separately named `TFSI_V1.0` fields after the existing CURRENT extension (after JH), with the explicit 0–100 scale, methodology version, evidence-weight coverage, status, and as-of timestamp;
- keep TFSI research-only until chronological out-of-sample backtesting is completed;
- correct CURRENT extension comments to describe the actual method and scale. Do not change the historical sheet comments.

TFSI V1.0 method reference: `docs/master_omi/TFSI_V1_METHOD.md`. Its weights and overlapping evidence are documented there. It is not Oracle V1.6 logic.

### Workstream 8 — FootyStats match-level potentials
JE:JH.
- BTTS Potential %
- Over 1.5 Potential %
- Over 2.5 Potential %
- Under 4.5 Potential %

The four values are provider match-level pre-match potentials, not Oracle probabilities. Only admit direct provider values with exact match/home/away/season/report-period identity, exact kickoff, matching generation hashes, provider home-away fixture checks, strict pre-kickoff retrieval, direct-provider status/key and a valid 0–100 numeric value. Current observed coverage is 517/561 per field; 44/561 are unavailable for the verified provider-match reason. Preserve N/A and the reason.

### Workstream 9 — OMI REBUILD formulas
Create `OMI REBUILD` as the independent calculation layer. Use Fixture ID to look up all current inputs from `Market Intelligence CURRENT`; never depend on row number alignment. Keep each derived output in a discrete formula column with its definition, inputs, formula version, missingness treatment and QA test. Formulas must handle N/A explicitly and preserve zero. Keep experimental research calculations separated from Oracle V1.6 outputs and clearly marked as research-only.

## Release criteria
A report is not "complete" because it exported or the workflow passed. For each field, require:
- current fixture identity parity;
- exact source and join-key parity;
- source timestamps strictly pre-kickoff;
- sample and arithmetic checks;
- native numeric/date types where appropriate;
- no unexplained text in numeric columns;
- explicit N/A reason for every missing field;
- correct header comment/definition;
- no formula errors or broken references in OMI REBUILD;
- immutable historical/canonical sheet comparison;
- production status remains ANALYSIS ONLY until the V1.6 certification gate passes.

## Immediate next actions
1. Recheck live public repository HEAD.
2. Re-audit the current builder and mapping code against the uploaded workbook and all header comments.
3. Generate the field register from the actual workbook comments and schema; resolve the TFSI/LTSS semantic conflict before using the score columns.
4. Implement and test Workstream 0 (A:C and AM:AR) first.
5. Only then move to the next source-backed field; record each result in the register and memory pack.


## 2 Dec live source audit update
See `docs/master_omi/MI_COLUMN_REBUILD_REGISTER_2026-12-02.md` for the complete current column register and source status. Exact fixture spine / Team State / FootyStats identity parity is 561/561. Last-3 and Last-5 evidence, sample sizes and PPG arithmetic pass for 1,122 sides per window. All seven Team State cutoff/retrieval fields are pre-kickoff for 561/561. PR #78 and PR #79 are merged and CI passed; next workbook export must confirm the new H2H and league-position mappings. The OMI REBUILD sheet has not yet been created. No workbook file was modified by this session.
