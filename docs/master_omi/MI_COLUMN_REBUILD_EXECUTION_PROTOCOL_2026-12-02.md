# Market Intelligence CURRENT — Controlled Column Rebuild Execution Protocol

**Effective:** 2 December 2026  
**Repository:** `dtnzv5by8c-ship-it/oracle-validation-learning` only  
**Purpose:** Rebuild current-period values field by field without changing the fixed workbook schema or breaking downstream formulas.

## 1. Non-negotiable workbook protection
- Do not rename, insert, delete, move or reorder any existing heading in `Market Intelligence CURRENT`.
- Do not modify row 1 headings or their approved comments during data repairs.
- Preserve the existing A:JD canonical 264-column positions and the JE:JH append-only FootyStats potential fields exactly as they are.
- Do not alter the locked historical `Market Intelligence` tab or its A:ET protected surface.
- Repairs may update only the data cells under their existing headings. New audit fields belong in QA/register sheets or in a separately approved append-only extension after the current boundary.
- Use exact Fixture ID, provider season ID, home team ID and away team ID as applicable. Never join by row number, display name or approximate match.
- Build a new candidate workbook from the approved input; do not destructively overwrite the only source copy.

## 2. What the existing OMI REBUILD does — and does not do
`OMI REBUILD` is the separate formula-driven mirror/calculation workspace. It pulls the values already present in `Market Intelligence CURRENT` by exact Fixture ID and exposes a field-level QA register.

It does **not** independently acquire missing FootyStats values or repair a blank source cell in `Market Intelligence CURRENT`. Therefore, a field marked READY by the mirror QA is not automatically provider-verified. The source-field audit described below must pass before the underlying CURRENT value is marked VALIDATED.

## 3. Field acceptance statuses
- `VALIDATED_SOURCE`: direct authoritative source value, exact identity, correct side/season/competition, valid time cutoff, native type and row-level checks all pass.
- `VALIDATED_DERIVED`: a documented deterministic calculation from validated inputs; formula/version, units, sample, missingness behaviour and arithmetic tests pass. Keep in the calculation layer unless the existing heading explicitly defines a derived field.
- `UNAVAILABLE_VALID`: the authoritative source does not supply a valid value for this fixture; display `N/A` and preserve a specific reason. This is a reconciled outcome, not an unfilled cell.
- `BLOCKED`: source identity, timestamp, season, certificate or another required gate fails. Do not populate with a substitute.
- `RESEARCH_ONLY`: experimental calculations are shown separately and are not promoted into Oracle V1.6 or betting fields.
- `NOT_YET_AUDITED`: no full row-level evidence has been collected.

A column is complete only when every fixture row is accounted for as a valid source value, a validated derivation, or a specific valid unavailable/block reason. 100% numeric population is not the target where the source genuinely lacks evidence.

## 4. Standard work sequence for every batch
1. Read the exact row-1 heading and comment from the workbook; treat the comment as the business definition.
2. Record the source endpoint/file, exact JSON/CSV field, provider IDs and side orientation.
3. Retrieve once per endpoint for the full current fixture cohort where possible; avoid making one API call per spreadsheet cell.
4. Bind the source snapshot to the reporting period, fixture-spine hash, fixture-ID-set hash and generation ID.
5. Enforce source retrieval timestamp and historical max-time strictly before fixture kickoff; for H2H/form/Last-X, every included match must be completed before kickoff.
6. Validate exact Fixture ID and applicable home/away team IDs, provider season and competition.
7. Convert only verified numeric/date values to native Excel types. Preserve true zero. Use `N/A` plus a separate reason for missing/invalid values; use `PENDING` only for an active retrieval.
8. Reconcile sample N, denominators, dates, points, goals and arithmetic wherever relevant.
9. Write values only beneath the existing headings. Do not change the heading order or comments.
10. Run field-level row QA, compare upstream → CURRENT → OMI REBUILD, record coverage and exceptions, and commit the source mapping/tests/register before promoting the candidate workbook.

## 5. Recommended rebuild batches
Use a maximum of about 10 fields per review batch, but keep related fields together even where a logical block is slightly smaller or larger. The following order prioritises identity, recent form and provider data before derived or restricted outputs.

### Batch 0 — identity foundation (9 fields)
`A:C` Fixture Date, League, Fixture; `AM:AR` Fixture ID, Provider Season ID, Home Team ID, Away Team ID, Schedule Reconciliation, History Cutoff UTC.
Acceptance: 100% exact fixture identity, unique IDs, correct teams/season/competition, valid UTC kickoff and one consistent source generation. No later batch starts if this fails.

### Batch 1 — recent-form summary (6 fields)
`U:Z` Recent Form (5), Recent Form Points, League Position, Avg. Goals Scored (Last 5), Avg. Goals Conceded (Last 5), Avg. Points (Last 5).
Acceptance: exact five-match chronology, W/D/L order, points arithmetic, PPG, GF/M, GA/M, side orientation and rank validity.

### Batch 2 — home recent form and venue split (7 fields)
`AS:AY` Home Last-5 Form, Home Last-5 N, Home Goals For Avg, Home Goals Against Avg, Home Points Per Game, Home-at-Home N, Home-at-Home Form.
Acceptance: overall Last-5 and home-venue form remain separate; sample N is explicit; venue sample is not presented as a complete five-match sample when fewer matches exist.

### Batch 3 — away recent form and venue split (7 fields)
`AZ:BF` Away Last-5 Form, Away Last-5 N, Away Goals For Avg, Away Goals Against Avg, Away Points Per Game, Away-Away N, Away-Away Form.
Acceptance: same tests as Batch 2, with strict away-team and away-venue orientation.

### Batch 4 — league position (3 fields)
`BG:BI` Home League Position, Away League Position, League Table Status.
Acceptance: positive integer rank only; zero, null, non-integer or invalid status is `N/A` with its exact reason. Confirm merged PR #78/#79 changes in the next export before signing off.

### Batch 5 — H2H (5 fields)
`AD:AE` H2H Last 5 Summary and H2H Avg Total Goals; `BJ:BL` H2H Last-5, H2H N and H2H Avg Total Goals.
Acceptance: same competition and qualifying history window; exact home/away team identities; newest-first ordering; every meeting pre-kickoff; sample count and total-goal average independently recomputed. No qualifying H2H is a valid `N/A` with reason.

### Batch 6 — Last-3 PPG (12 fields, two six-field side batches)
`IF:IK` home Last-3 PPG, points, WDL, GF, GA and sample; then `IL:IQ` equivalent away fields.
Acceptance: exactly the three most recent completed pre-kickoff matches per side, correct 3/1/0 points, correct PPG and GF/GA totals, and sample IDs retained in source evidence.

### Batch 7 — FootyStats team/league intelligence (EU:IE)
Review in endpoint-based batches of up to 10 fields, not arbitrary adjacent columns. Group PPG/GF/M/GA/M and form fields from the team Last-X source; venue metrics from the relevant venue source; percentages/potentials from their direct provider endpoint; H2H and league aggregates from their own history source; xG audit fields as a separate quarantined group.
Acceptance: exact provider field/key, denominator, sample, season, team side, fixture lineage, retrieval timestamp and cutoff for each field. Keep provider descriptive values distinct from Oracle probabilities. xG with no point-in-time capture proof remains `UNVERIFIED` and cannot enter predictive/betting use.

### Batch 8 — historical goal context and derived league environment (CZ:ET)
Split into endpoint/method groups of at most 10 fields. First validate the historical source match set and date window; then compute league averages, home/away rates, lambdas and comparison metrics only where their definitions and denominators are documented.
Acceptance: completed matches only, same competition/season rule as the heading, strict pre-kickoff chronology, sample N, recomputed arithmetic and formula version. No cross-league borrowing or stale snapshot fallback.

### Batch 9 — score semantics (IR:JD)
Do not populate legacy LTSS fields with `TFSI_V1.0` values. Legacy LTSS is a 50–150 contract; TFSI is a distinct 0–100 research score. Keep TFSI in a separately named research block/sheet until the two methods, comments and scales are explicitly separated. Do not promote either into Oracle V1.6.

### Restricted / conditional fields — do not force-fill
- `D:T`: Oracle/market outputs stay `N/A` or `NOT_CERTIFIED` until an authoritative same-generation V1.6 ledger and release certificate have exact fixture-set parity. FootyStats potentials and research estimates are not substitutes.
- `AA:AC`: legacy indices stay unavailable until their locked source/method and coefficients are recovered and verified.
- `AF:AL`: historical accuracy, evidence risk, A+ setup and independent analysis need governed definitions and evidence. Do not write subjective labels merely to remove blanks.
- `BM:BY` and `DA:DD` research fields: remain research-only until model specification, inputs, chronology and out-of-sample validation are approved.
- `BZ:CE`: eligibility/gate values must follow the actual production and source gates; retain `NO`/blocked status where certification is absent.
- `CF:CO`: actuals and settlement are expected to be unavailable before matches are completed; acquire results only after final status and reconcile to an authoritative result source.

## 6. Upstream and downstream acceptance
**Upstream:** date-window coordinator → 50-league fixture spine → FootyStats/provider snapshots → normalised exact-ID tables → Team State/H2H/history → source manifests and provenance.

**Current workbook:** the current builder maps verified source fields into the existing `Market Intelligence CURRENT` data columns, retaining headings and column positions.

**Downstream:** OMI REBUILD exact-ID mirror → field-level QA/missingness register → derived research calculations → independent workbook/A:ET certification → artifact publication.

Each layer must carry the same period ID, generation ID, fixture-spine SHA-256 and sorted Fixture-ID-set SHA-256. Test exact fixture-ID set equality and zero extras/missing rows at every handoff. Confirm the exact same field value and status upstream, in CURRENT, and downstream in OMI REBUILD.

## 7. Weekly completion definition
The weekly process is fully configured only when a fresh controlled export passes on the current public HEAD, every required field has a field-level acceptance status, all documented upstream/downstream joins and hashes match, formula outputs reconcile, the immutable historical surface passes direct comparison, and the artifact is published with its checksum and run ID.

Do not report 100% because a workflow completed, a cell is nonblank or the mirror sheet has formulas. Report 100% only against the field-level contract and its justified unavailable exceptions.

## 8. Governance
Repository scope is public `dtnzv5by8c-ship-it/oracle-validation-learning` only. Do not use the prohibited private repository. Preserve Oracle V1.6 production logic, thresholds, calibration and eligibility. Do not expose secrets, canonical workbook plaintext or private source payloads in public commits.

## 9. User's “every column must provide something” rule — precise interpretation
Every fixture row in every current field must be accounted for. The target is zero unexplained blanks, not artificial 100% numerical coverage. A value can be a validated provider observation, validated deterministic calculation, valid categorical decision/status, or a justified unavailable/block status with a precise reason. A cell may not be filled with a fabricated number merely to make it nonblank.

The rebuilt `OMI REBUILD QA` now reports these distinct states:
- `COMPLETE`: 100% usable/valid-status values.
- `COMPLETE_WITH_EXCEPTIONS`: all rows accounted for, but some are unavailable.
- `ALL_UNAVAILABLE`: all rows accounted for, zero usable values; this is an upstream remediation priority, not a passed source-coverage target.
- `PENDING_RETRIEVAL`: an active pull remains; not sign-off ready.
- `INCOMPLETE`: unexplained blanks exist; not sign-off ready.

QA columns report fixture rows, usable values, unavailable/blocked, pending, blanks, usable coverage and row-accounting separately. Numeric zero is a valid value; `NO_BET` and similar categorical outcomes are valid only when they are the genuine governed result. The export blocks on pending retrieval or unexplained blanks, but does not conceal all-unavailable fields: these remain visibly marked for remediation. A field with 0% usable coverage is not described as complete merely because it is fully accounted for.

## 10. Execution priority after the QA correction
First sign off the source-backed current blocks already indicated as having live identity parity (A:C, AM:AR, U:Z, AS:BF, IF:IQ, H2H, FootyStats EU:IE and JE:JH), after rebuilding against a fresh same-generation export. Then work through every `ALL_UNAVAILABLE` field by source/method group. For each one, prove its source, fetch or calculation, chronology, keys, row-level coverage and regression tests before writing the existing CURRENT data cells. Conditional fields (V1.6 forecasts, actuals before matches finish, historical accuracy without settlement, missing legacy indices, xG without capture timestamps) keep a legitimate status rather than invented metrics.


## 11. FootyStats field-level PIT correction and team metrics
For each team-side provider field, require `DIRECT_PROVIDER`, nonblank `source_key`, exact expected provider team ID for the relevant home/away side, timezone-aware source snapshot retrieval UTC and max-time cutoff UTC, with both timestamps strictly earlier than the fixture kickoff. The actual retrieval time may be earlier than the future max-time query boundary; do not require `retrieved_utc >= max_time_utc`. That ordering was incorrectly used in the old validator and suppressed valid pre-match data.

Apply field-native bounds before admission: percentages 0–100; PPG 0–3; sample counts nonnegative integers; league positions positive integers only; goals and xG nonnegative. Reject zero as an ordinal league-table position.

The current builder must use the field-level validated mapper for BTTS, O1.5/O2.5/O3.5/U4.5, clean-sheet and failed-to-score percentages. Preserve exact provider missingness. Team O1.5 is documented missing for the current supplied response; do not substitute match O1.5. Provider team-season win/draw/loss percentages are not fixture-level pre-match probabilities and must not be mapped to GV:GX. Provider risk percentages remain unavailable absent a direct field or approved risk method.

The empirical summary averages home and away team-season rates only when both sides pass the direct checks. U1.5 and U2.5 may be represented as 100 minus the validated O1.5/O2.5 mean. These remain historical empirical rates/complements, not forecasts or Oracle probabilities.

Team-season xG-for / xG-against may be exposed as descriptive research-only values if all four side/metric fields pass the same exact-ID and time checks. This does not admit fixture-level xG. Combined fixture xG and archived pre-match fixture xG audit columns remain unavailable; xG prediction-use remains research-only and betting eligibility NO.

### Current source audit snapshot
The persisted FootyStats current CSV (561 fixture rows; SHA-256 `df8e6677207083b7751cd2d50da580478270361a`) showed 561/561 valid direct records on each side for the team-season PPG, GF/M, GA/M, average goals, BTTS, O0.5–O4.5, U0.5–U4.5, clean-sheet, failed-to-score, win/draw/loss and team-season xG-for/xG-against metrics, where the field was actually supplied. Home/away positions were 540/561 valid positive integer ranks; 21 zero sentinels per side rejected. Team O1.5 was documented PROVIDER_FIELD_MISSING across all 561 rows. Fixture win/draw/win and prediction-risk fields were not present with the required meanings.

The source audit does not certify the workbook export. Re-run the current-head workbook export and independently verify values, source statuses and per-field usable coverage in the artifact.
