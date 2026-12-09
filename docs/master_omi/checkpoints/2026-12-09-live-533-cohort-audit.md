# Master OMI — live 533-fixture cohort audit
Date: 9 December 2026 (SAST)
Repository: `dtnzv5by8c-ship-it/oracle-validation-learning` only
Reporting period: `OMI-2026-12-04_2026-12-16` (UTC inclusive)
Governed universe: 50 leagues
Working branch: `research/omi-screenshot-field-remediation-20261205`
PR: [#81](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/pull/81)
PR head at audit: `0684afdb1114361049a438919f32b2d0c84fd4ee`
Main HEAD at audit: `1c74245f1669782be85037b698d4440409e092ae`

## Disposition

**RELEASE BLOCKED — no fresh certified workbook exists.** This checkpoint is an offline audit only. It does not change the Master OMI workbook, protected Market Intelligence A:ET, Oracle V1.6 production logic, calibration, or betting eligibility. No FootyStats API requests were made.

## 1. Locked cohort and old 565-row reconciliation

The locked current spine/manifest is 533 unique Fixture IDs across 50 governed leagues and 39 league-season IDs. Its generation timestamp is `2026-12-04T22:31:22.951470Z`; the freshness watchdog requires a maximum age of 60 minutes. The snapshot is now stale and cannot qualify as a fresh release.

An offline exact-ID comparison was made between:
- the locked 533-row `data/fixtures/governed_50league_current.csv`; and
- the older 565-row `recovery/fixtures/current/governed_fixture_reconciliation.csv`, whose provider source timestamp is `2026-12-03T15:59:44.722528Z`.

Results:
- 533/533 current Fixture IDs occur in the older reconciliation.
- All 533 are classified `MATCHED_EXACT_PROVIDER_FIXTURE_ID`, with provider Fixture ID equal to the governed Fixture ID.
- Home/away team names, provider Home/Away Team IDs, date, league code and league-season ID agree for all 533.
- 532/533 scheduled kickoff timestamps agree exactly.
- The remaining time discrepancy is Fixture ID `8603883`: the locked 533-row spine says `2026-12-12T15:30:00Z`; the older provider reconciliation says `2026-12-12T19:00:00Z`. This is a 3½-hour discrepancy and must be rechecked against a fresh provider response. No automatic time normalization is permitted.
- The other 32 rows in the older 565-row reconciliation are outside the current 533-row spine. All 32 had already passed kickoff by the 533 manifest generation timestamp on 4 December. They are not 32 missing current fixtures and must not be appended to the locked cohort.

**Interpretation:** the recurring 565-versus-533 workflow failure is a generation/scope mismatch, not evidence that the 533 current IDs are unmatched. The 565-row reconciliation remains legacy diagnostic evidence only. It is not a same-generation production reconciliation and must not replace the 533-row spine.

## 2. Actuals and schedule chronology

The PR branch's exact-cohort actuals ledger is filtered to the locked 533 Fixture IDs:
- 205 verified actuals;
- 328 not completed;
- zero missing actuals records;
- 532 dates confirmed;
- one date requiring review.

The review row is Fixture ID `8603976`: governed kickoff date 5 December, while the FootyStats Match Details record returned provider status `suspended` and provider kickoff date 23 December. It has no verified result and remains `NOT_COMPLETED` / `DATE_DIFFERENCE_REQUIRES_REVIEW`. It must not be scored or silently shifted into the reporting period.

Actual results are stored separately from pre-match features. The actuals ledger does not supply or repair missing pre-match forecast inputs.

## 3. Seven required derivation-source artefacts

All seven exact paths remain absent from the PR branch:
1. `data/league_form/current_roster.csv`
2. `data/league_form/current_roster_manifest.csv`
3. `data/league_form/current_fixture_match_history.csv`
4. `data/league_form/current_fixture_match_manifest.csv`
5. `data/team_o15/season_league_map.csv`
6. `data/team_o15/two_year_scorelines.csv`
7. `data/team_o15/two_year_history_manifest.csv`

These are needed to derive:
- CP:CQ and CR:CU — complete point-in-time league-roster form and rankings;
- FW:FX — exact-Team-ID rolling two-year Team Over 1.5 rates.

PR #81 contains the source builder, upstream producer changes and fail-closed validation for these files. The code change is not equivalent to having the seven data artefacts persisted. Do not populate these columns from partial fixture lists, team names, GF/M substitutes, or incomplete archives.

## 4. Provider request-budget control

The project instruction authorises no more than 1,500 FootyStats HTTP attempts in any rolling 60-minute period, with a 10% reserve (maximum operating target 1,350). The currently deployed controls do not yet provide one shared rolling-hour ledger across every direct FootyStats caller:
- the One-Click coordinator hard-codes a 500-request ceiling for its fresh build path;
- the producer has a per-run `max_api_requests` counter (1–5,000) that counts retries, but that is not a cross-workflow rolling-hour counter;
- `.github/workflows/footystats-global-budgeted-endpoint-preflight.yml` is explicitly retired as an API caller;
- multiple other workflows still contain direct FootyStats API calls.

Therefore a provider-backed run must not be launched on the assumption that a per-run counter alone enforces the 1,500/hour project limit. First implement and test a shared reservation/ledger covering every direct caller, then use the explicitly authorised budget. No provider request was made during this audit.

## 5. V1.6 and workbook status

The latest main-branch V1.6 readiness audit generated `BLOCKED_MISSING_OR_INADMISSIBLE_PUBLIC_EVIDENCE`:
- public V1.6 production engine absent;
- strict pre-match ledger provenance absent;
- production evidence inadmissible.

That audit examined the older 565-row set; it is not a 533-row current production certification.

The 6 December numeric-type-corrected workbook in the Library is an interim review copy, not a fresh controlled export. Its own QA record confirms stale source freshness and states that it is not a certified release. No new workbook was exported or certified in this audit. A new controlled export must be inspected cell-by-cell, including CURRENT row/Fixture-ID parity, all seven source-driven fields, numeric types, formulas, OMI REBUILD parity, heading comments and exact A:ET preservation.

## 6. Automation status

The three ChatGPT Oracle tasks were re-enabled and are active on their offset hourly schedules:
- OMI Build & Forecast — single-writer lane;
- Signal & Forecast Validation — read-only lane;
- Master OMI Artifact QA — read-only lane.

Immediate run requests were accepted for this conversation. The automation service's recorded histories still show older results; no fresh, separately recorded run result was returned at the time of this checkpoint. They must remain fail-closed until their prerequisites exist. The GitHub connector available to this session does not expose an Actions workflow-dispatch operation, so no GitHub Actions workflow dispatch is claimed.

## 7. Required release sequence

1. Implement and regression-test a shared rolling-hour FootyStats request reservation ledger across all direct provider callers.
2. Run the governed 4–16 December source producer within that shared budget; retain exactly the 533 locked fixture IDs unless a separately approved cohort revision is made.
3. Persist and validate the seven derivation-source artefacts, with exact fixture/team/league/season IDs, pagination completeness, source hashes and strict pre-kickoff cutoffs.
4. Produce a same-generation 533-row fixture reconciliation and FootyStats intelligence summary; explicitly resolve Fixture ID `8603883` and quarantine/re-adjudicate `8603976`.
5. Run current-head PR CI and all dedicated regression tests. PR #81 remains OPEN / DRAFT / UNMERGED; do not merge based on earlier commits' checks.
6. Generate the controlled Master OMI workbook from the canonical template.
7. Independently inspect the actual XLSX and certify only after every workbook and source gate passes.

No production model logic, protected A:ET cells, canonical workbook, or existing report formulas were changed.
