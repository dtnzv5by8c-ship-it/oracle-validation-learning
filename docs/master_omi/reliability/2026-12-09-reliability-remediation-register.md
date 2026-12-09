# Project Oracle Master OMI — Reliability Remediation Register

**Audit date:** 9 December 2026  
**Repository boundary:** `dtnzv5by8c-ship-it/oracle-validation-learning` only  
**Locked report period:** `OMI-2026-12-04_2026-12-16` (UTC inclusive)  
**Governed universe:** 50 leagues  
**Current release decision:** `BLOCKED — NOT A FRESH OR CERTIFIED REPORT`

This register is the operational control record. A workflow's technical success is not a release approval: the JSON gate decision and the workbook QA decision remain authoritative.

## Remediation register

| # | Failure / risk | Verified root cause | Prevention or remediation | State |
|---|---|---|---|---|
| 1 | Old fixture data can be exported as a current report | The coordinator can select the hash-pinned 4–16 Dec snapshot reuse branch based mainly on period and row-count metadata. The snapshot was generated 4 Dec and the freshness watchdog measured it at 104.81 hours old on 9 Dec. | PR #82 adds a live-period guard: active periods cannot use the historical snapshot route. A live build requires a verified shared request-budget control before it can dispatch. Regression tests cover the bypass. | **Code proposed in draft PR #82; not yet on main.** |
| 2 | FootyStats calls can exceed the user's rolling-hour allowance across workflows | Existing limits count requests within individual runs; they do not aggregate concurrent and separately scheduled provider callers. The coordinator also has a legacy per-run cap. Nine direct FootyStats workflows had their own trigger/concurrency paths, including two hourly scheduled callers. | PR #82 now puts all nine direct FootyStats provider workflows behind the repository Actions variable `FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE == 'true'`. With that switch unset, these provider jobs are skipped, including scheduled and manual entry paths. The coordinator separately checks the shared guard manifest. The eventual shared ledger/guard must prove: hard limit 1,500 attempts per rolling 60 minutes; operating target 1,350; reserve 150; retry attempts included; race-safe serialization; every provider caller covered; fresh usage ledger; contract tests pass. | **Safety switch proposed and covered by regression tests; shared guard itself still to be built and certified. No provider calls made in this audit. The switch must remain unset until the ledger is proven.** |
| 3 | 565-row and 533-row fixture cohorts are mixed | The reconciliation and provider-intelligence evidence belongs to a 565-fixture generation. The locked 50-league manifest and current Market Intelligence source belong to a 533-fixture generation. The 565 set contains 32 IDs not in the current 533 spine; all 533 current IDs are present in the old 565 set. | Keep exact Fixture ID set/hash and generation timestamp as hard gates. Do not trim 32 rows or label them duplicates. The offline classifier now writes an explicit `BLOCKED` summary with row-set differences instead of failing before evidence is persisted. | **Classifier fix proposed in PR #82. Underlying reconciliation still needs a same-generation rebuild.** |
| 4 | Seven source archives required for League Form / Team O1.5 are absent | These exact files are not in the public repository: `data/league_form/current_roster.csv`, `current_roster_manifest.csv`, `current_fixture_match_history.csv`, `current_fixture_match_manifest.csv`, `data/team_o15/season_league_map.csv`, `two_year_scorelines.csv`, and `two_year_history_manifest.csv`. | Recover exact provider Team IDs, complete paginated league rosters, two-year same-league scorelines, source hashes and per-fixture point-in-time manifests. Current partial archives (2,585 matches across 36 league-season IDs; older 11,304-match archive across 30 league codes) are not substitutes for the 50-league/two-year requirement. | **Open data-recovery blocker. Do not fabricate or approximate the missing history.** |
| 5 | Production V1.6 cannot be certified from public evidence | The public readiness audit did not find an admissible V1.6 production engine. Its prediction ledger is missing strict provenance fields: `prediction_timestamp`, `data_cutoff_date`, `feature_snapshot_id`, `source_manifest_hash`, `model_code_sha`, and `calibration_id`. | Recover the approved production engine and ledger from an authorised public source with immutable commit/hash provenance. Require exact fixture IDs, strict pre-match timestamps, model/calibration IDs and source manifests. Keep model logic and thresholds unchanged until governance approves a separate change. | **Open production-certification blocker. No performance or 90% accuracy claim is authorised.** |
| 6 | Verified actuals fail when a fixture is rescheduled on the same UTC date | The actuals join compared the provider-confirmed kickoff to the original scheduled kickoff to the second, although exact Fixture ID, league, teams and match date still matched. Two fixtures (8558008 and 8767819) exhibited this. | PR #82 anchors results on exact Fixture ID plus unchanged date/league/home/away identity; permits a different provider kickoff time only on the same UTC date; requires result retrieval after that provider-confirmed kickoff. Cross-date changes remain blocked. | **Code and regression tests proposed; latest pre-classifier CI passed. Re-run latest branch CI after all changes.** |
| 7 | The workbook can be missing while tasks continue reporting failure | The artifact QA lane previously marked a no-new-workbook check as a failed task execution instead of a normal blocked QA outcome. | The QA automation prompt now returns `NO_NEW_CONTROLLED_XLSX / RELEASE_QA_BLOCKED` and exits normally when there is no new controlled workbook. Signal validation stays read-only; the builder is the sole writer. During this audit the builder was found paused and has now been re-enabled at :00 SAST. | **Automation prompts updated and enabled; require post-update scheduler-run confirmation.** |
| 8 | No fresh controlled December workbook is available | The latest review copy was explicitly marked interim only, not a fresh pipeline export or certified release. No later controlled XLSX is in the accessible Library. | Export only after same-generation input gates and V1.6 pre-export gate pass. Independently open and QA the produced XLSX: row/column contracts, formulas/cached values, source lineage, freshness, exact fixture IDs, and formula/sheet immutability. | **Open release blocker; no new XLSX was created in this audit.** |
| 9 | Protected workbook formulas/sheets could be damaged by repairs | Market Intelligence A:ET is an established formula dependency and must not be shifted or rewritten. | Keep all new research/repair fields append-only after the protected range. Compare protected sheet XML, formulas and canonical template hash before/after export; fail closed on any change. | **Invariant retained; no workbook file changed in this audit.** |
| 10 | Workflow green checks can be mistaken for data readiness | Some workflows exit successfully while their JSON decision is `BLOCKED`; previous classifier code exited non-zero before saving a useful blocked artifact. | Always publish structured gate decisions and artifacts. Report technical run conclusion separately from data/release decision. Export must require the same-run pre-export artifact to explicitly allow export and contain no blockers. | **Classifier control proposed; existing final-gate same-run check retained.** |

## What is currently verified

- The 533-row current Market Intelligence CSV has 533 unique Fixture IDs and exact parity with the 533-row governed fixture spine: no missing IDs and no extra IDs.
- The file has 834 source columns. The audited pre-match home/away form and PPG, GF/M and GA/M fields were populated across all 533 rows. This does **not** make the file fresh: its retrieval generation is 4 December 2026.
- The 565-row reconciliation generation is not interchangeable with the 533-row reporting generation.
- The actuals integration currently has 243 verified actual rows in the 533-fixture cohort; after the same-day reschedule correction, those rows satisfy the inspected source/date/team/result chronology checks.
- The last available workbook review copy was not a controlled fresh export. No report is certified by this register.
- Three automations are enabled with the builder/validator/QA lanes staggered at :00/:20/:40 SAST. The saved task schedules do not themselves prove a successful upstream pipeline run.

## Release acceptance gate — required every report run

A report may be called **fresh and release-ready** only when all of the following pass for the *same* report-period ID and fixture-ID-set hash:

1. The 50-league manifest and fixture spine are generated for the exact requested inclusive UTC dates; lifecycle state is current (scheduled, completed, postponed, suspended or cancelled) and no stale fixture is silently carried forward.
2. Fixture IDs match exactly across spine, reconciliation, team state, market intelligence, results/actuals and any production prediction ledger. Each source manifest identifies its generation time, retrieval time, source and hash.
3. All current provider snapshots meet the agreed freshness SLA, and every model feature remains strictly pre-kickoff. Actuals are post-match only.
4. The shared FootyStats control aggregates *all* provider attempts/retries across all workflows in a rolling 60-minute window, enforces the 1,500 hard limit, targets no more than 1,350, preserves at least 150 reserve, and prevents concurrent reservations from racing.
5. Required report fields are populated from approved sources or marked with a precise `UNAVAILABLE`/block reason. No blank, zero, stale or substituted value is silently treated as valid.
6. The canonical workbook retains the 274-column current-tab contract and the Market Intelligence A:ET protected range exactly; formulas, cached values, types, comments and row/fixture alignment pass automated QA.
7. V1.6 production engine, model code SHA, calibration ID, pre-match feature snapshot and prediction ledger provenance are independently verified. Research-only fields remain outside production logic.
8. The same-run pre-export gate has zero blockers and allows export. The controlled XLSX is created, then the separate artifact QA lane opens that exact file and returns a release decision of PASS.

A failed gate must return an explicit `BLOCKED` status, with no workbook presented as current. A technical workflow success alone is never sufficient.

## Change control

- This remediation branch is isolated in draft PR #82. It has not been merged into main.
- Existing PR #81 remains separate; do not force-merge or overwrite its unrelated work.
- No FootyStats API calls, purchases, workbook edits, protected A:ET changes or V1.6 model changes were made during this audit.
- The current report remains blocked until the open gates above are closed and independently verified.
