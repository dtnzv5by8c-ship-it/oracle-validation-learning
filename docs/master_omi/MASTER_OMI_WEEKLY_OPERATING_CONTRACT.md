# Master OMI Weekly Operating Contract

**Purpose:** Generate a date-bounded Oracle Market Intelligence report for the user's explicitly requested inclusive start/end dates across the governed 50-league universe.

## Weekly request

The user supplies:
- start_date in YYYY-MM-DD
- end_date in YYYY-MM-DD

The dates are interpreted as inclusive UTC fixture dates. A new request updates config/master_omi_reporting_period.json and receives a deterministic OMI-START_END period ID. A period is locked before any fixture retrieval. The fixture cohort must never be silently changed to a rolling 7-day or runtime-date window. The current producer accepts reporting periods up to 14 calendar days; wider windows require an explicit contract change and tests.

## Execution policy

The weekly cohort coordinator and its provider-dependent children are **manual-dispatch only**:
1. 50-league fixture and current Team State producer.
2. Exact FootyStats Fixture-ID reconciliation.
3. Fixture-level FootyStats Market Intelligence enrichment.
4. Same-generation exact-ID Recent Form.
5. Same-generation, same-league/same-season H2H.
6. V1.6 integration and production eligibility audit.
7. Risk/coverage reconciliation from the identical generation.
8. Independent final gate.
9. Master OMI export only if the release gates pass.

Read-only validation may run separately. Provider retrieval must not run because of an hourly schedule, unrelated push, or change to a code file. Provider/API credits must not be spent or paid limits increased without explicit user authorization for that weekly request.

## Fixture identity and data integrity

Every current row must reconcile to one unique FootyStats Fixture ID. Every source must have exact set parity against the current fixture spine. For every fixture, validate:
- provider Fixture ID;
- home and away team names;
- home and away provider team IDs;
- league-season ID;
- kickoff and pre-match capture timestamps;
- row-level source-generation hashes.

A mismatch quarantines that row and blocks the report. No fuzzy team matching, row-order matching, historical fallback, zero-fill, estimation, or post-kickoff data is admissible.

Every populated field in Market Intelligence must have a declared source mapping, unit/scale, provider or derivation status, source timestamp and exact fixture/team identity. Coverage is measured by fixture × field, not by the mere presence of a non-empty cell. A non-empty error/status string is not counted as a valid metric.

## Field groups

- **A–C:** fixture date, league and home-vs-away fixture identity from the locked current fixture spine.
- **D–F:** BTTS and Double Chance model probabilities. They must come from the certified Oracle V1.6 production prediction ledger, never raw or research-only probabilities.
- **G–T:** goal-market and combined forecast outputs. These are model outputs, not descriptive FootyStats rates. They require the corresponding certified market output and current provenance. M-1UP is data-gated when authoritative event truth is stale or absent.
- **U–Z:** home-vs-away Last-5 form, five-match points, league position, GF/M, GA/M and PPG. Use exact-ID Team State and current FootyStats team-season evidence with a strict pre-kickoff cutoff.
- **AA–AC:** source-defined Attacking Index, Defensive Index and their Total Index. Do not substitute a different score scale or research-only LTSS value. The original index specification/executable must be recovered before these fields are populated.
- **AD–AE:** same-league/same-season H2H, joined by the two exact provider team IDs in either venue order, with all meetings strictly before kickoff. No H2H is explicitly classified as unavailable; it is not fabricated.
- **EU onward:** appended FootyStats and research enrichment. Every field must retain its exact provider mapping and provenance. A five-match sample count must never be used as a season played-match denominator.

## Missing-value policy

For every fixture × field, the QA matrix distinguishes:
- DIRECT_VERIFIED — supported source value, correct identity, valid units and strict chronology;
- INSUFFICIENT_SAMPLE — provider history exists but does not meet the field's sample rule;
- UNAVAILABLE_PROVIDER — the provider does not return the field for the fixture/team/season;
- UNVERIFIED_PROVENANCE — a value exists but cannot be proven admissible;
- IDENTITY_MISMATCH / CHRONOLOGY_FAIL — quarantined and release-blocking.

No missing value is changed to zero or inferred from another fixture/team. The workbook QA must show no unexplained blank values in the live current-data surface. Numeric-cell treatment for legitimate unavailable values must be agreed with the workbook formula owner so text status codes do not break formulas.

## Naming and daily numbering

The official certified workbook/artifact name is:

**OMI Report 28 Nov 2026 N4**

The date is the actual generation date in Africa/Johannesburg (SAST), not the fixture date range. N1, N2, and so on count **successfully certified reports created that SAST day**. Failed builds, blocked previews and research-only exports do not consume a number. The sequence is derived from the existing same-day certified release artifacts. The exporter requires:
- build status PASS and a valid workbook SHA-256;
- final gate PASS at 100% and production-ready for the same locked period/cohort;
- independent workbook QA PASS at 100% for the exact same workbook SHA-256.

## Release / non-regression requirements

Release requires:
- exact fixture set parity across spine, reconciliation, FootyStats MI, Team State and ledger;
- every populated field checked for source, identity, team orientation, units and point-in-time chronology;
- all required same-generation risk/coverage gates passed;
- a current, authoritative Oracle V1.6 production engine and ledger with complete pre-match provenance;
- the canonical A:ET value/type/number-format/comment SHA reproduced by the original approved serializer;
- 264-column workbook structure, formulas/comments/headers preserved, no Excel errors, and independent QA of the exact final binary at 100%.

Oracle V1.6 and the canonical Market Intelligence A:ET surface remain immutable. The live variable fixture data is held in Market Intelligence CURRENT to preserve the canonical worksheet. The final file must make it unambiguous which tab contains the current fixture cohort and must not claim that the locked historical surface has been refreshed.

## Known blockers requiring source recovery

1. The public repository currently lacks the approved Oracle V1.6 production engine and a fully provenance-bearing current production ledger. Current raw probabilities remain RAW_ONLY_UNVALIDATED.
2. The original Automation Run 11 A:ET serialization implementation/transcript is not yet recovered. The current JSON serializer does not reproduce the approved contract hash.
3. The approved original AA/AB index scale/source calculation is not currently available in the current Team State/FootyStats source files.

These are genuine release blockers; they must not be bypassed or relabelled as complete.
