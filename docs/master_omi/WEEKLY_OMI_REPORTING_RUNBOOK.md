# Master OMI — weekly operating runbook

## User input
Each weekly OMI build starts only after the report owner supplies:
- Start date: `YYYY-MM-DD`
- End date: `YYYY-MM-DD`

The dates are the UTC fixture-date admission window. They are never inferred from the current date, a rolling seven-day lookahead, or a previous reporting period. The coordinator passes the supplied dates as workflow-dispatch inputs to the single-writer producer.

## Controlled execution order
1. Build the exact 50-league fixture spine for the supplied dates.
2. Persist the report-period manifest and same-generation fixture IDs.
3. Reconcile provider fixture IDs.
4. Extract and audit FootyStats team intelligence from the persisted provider snapshot.
5. Generate same-generation pre-match Team State and recent form.
6. Build same-competition, two-year H2H using exact team IDs and completed matches only.
7. Run the V1.6 fixture integration audit.
8. Reconcile risk coverage against the same fixture-set and report-period hashes.
9. Run the independent final release gate.
10. Export the workbook only after every upstream stage has completed successfully.

The downstream stages are manually dispatched by the coordinator in this sequence. Source-data commits do not independently launch the risk, final-gate, or workbook-export workflows.

## Data admission rules
- Join a fixture by its exact provider Fixture ID.
- Join Home and Away statistics by the exact provider Team IDs in that fixture row.
- Preserve provider season/competition identity. Do not cross-match competitions with similar names.
- Only completed historical matches (`status=complete`) contribute to Last-3, Last-5, venue form, H2H, or historical goal-context metrics.
- Every historical input must have a timestamp strictly earlier than the target fixture kickoff.
- Retain requested provider `max_time`, actual data retrieval time, source field/key, source IDs, match counts, and missingness reason.
- A value without verifiable fixture/team identity or pre-kickoff provenance is unavailable, not a usable statistic.
- Partial recent-form samples retain their real sample count and are not labelled as complete Last-3 or Last-5 form.
- No fuzzy matching, row-number joins, historical fallback, zero-fill, estimation, or silent substitutions.

## Market Intelligence interpretation
- C–F: fixture identity and the principal model outputs. The forecast fields are populated only from the authoritative current-generation V1.6 prediction ledger after its production certification passes.
- G–T: additional market and combination forecasts. These are model outputs, not FootyStats team-season descriptive statistics; they remain explicitly unavailable/NO_BET unless the same V1.6 production gate admits them.
- U–Z: recent form, recent points, league position, goals for/against and PPG. Populate only from exact-ID current Team State or direct pre-match provider values with adequate sample and status evidence.
- AA–AC: attacking, defensive, and total team indices. Use only the locked LTSS V1.1 method and its validated league-window evidence. Do not reverse-engineer or invent separate attack/defence coefficients. Keep unavailable until the canonical calculation source is recovered and verified.
- FootyStats empirical percentages are descriptive team/league rates; they are not Oracle fixture probabilities.
- Team xG averages are provider team-season descriptions, not a fixture-level xG prediction. They remain research-only and are not admitted to Oracle V1.6 or betting eligibility.

## Workbook integrity
- The canonical `Market Intelligence` A:ET range (150 columns) is immutable.
- The canonical A:ET expected hash remains `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`. A mismatch blocks the export; the expected hash must not be changed to make a build pass.
- The current 264-column contract is append-only. Never insert, delete, rename, or reorder canonical headings.
- Each output is labelled `OMI Report DD Mon YYYY N#` using `Africa/Johannesburg`. N counts successful exports for that SAST calendar day; failed runs do not consume a report number.
- A report is not certified until its fixture set, row identities, source timestamps, required column mapping, formula/error checks, and independent final gate have passed.

## Completion policy
Do not declare 100% because a workflow is green or because the fixture ID count is complete. Report separate coverage for fixture identity, each provider metric, recent form/H2H, model forecasts, risk, workbook checks, and the final release gate. An unavailable cell must have a specific reason and owner/next action. The report remains blocked if a mandatory release condition is not evidenced.

## Current open items
- Recover the exact locked LTSS V1.1 attack/defence calculation source. No coefficients or scores are to be inferred from prior workbook outputs.
- Reproduce the immutable A:ET serializer/hash contract. Do not relax or replace the expected hash.
- Obtain same-generation authoritative V1.6 production certification and current prediction ledger.
- Complete the first user-dated live run and verify every Market Intelligence row against its provider Fixture ID and Home/Away Team IDs.
