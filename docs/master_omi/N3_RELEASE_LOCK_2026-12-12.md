# Project Oracle — N3 Release Lock and Review Handover

**Checkpoint:** 12 December 2026, 12:01 SAST (10:01 UTC)  
**Owner / reviewer:** Nolan  
**Repository boundary:** `dtnzv5by8c-ship-it/oracle-validation-learning` only  
**State:** N3 delivered for user review. Do not repeat the export or re-run same-snapshot processing unless Nolan supplies workbook feedback or the underlying inputs materially change.

## 1. The controlled workbook — canonical review copy

- Workbook name: `OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`
- Persistent Library path: `/Project Oracle/Reports/OMI Report 12 Dec 2026 INTERIM STALE N3.xlsx`
- Library file ID: `file_00000000ed708211abcc7e243506ff6d`
- Library file ref: `libfile_f7acc549649c81919749a5a3ce7b3a22`
- Exact container copy used for hash verification: `/mnt/data/omi_n3_inspect/OMI%20Report%2012%20Dec%202026%20INTERIM%20STALE%20N3.xlsx`
- SHA-256: `c89f345194e471928c9e52e0b6c4ac89683674bef1708450d7768d91998c1e8e` (verified locally on 12 Dec 2026).
- GitHub Actions export run: [48943385535](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/48943385535) — SUCCESS.
- GitHub artifact ID: `16604255712`; artifact name `OMI Report 12 Dec 2026 INTERIM STALE N3`; size 8,125,872 bytes; GitHub retention expiry 11 Jan 2027. The Library copy above is the durable archive and should be preferred over the expiring Actions artifact.
- Export source commit: `c914808def85c55202e58543ce9c4a0a31bf4f86`. PR #97 code merge: `12bbc93b0d868cfa9393901ea7414cb03de77f57`.

## 2. Locked reporting scope

- Report ID: `OMI-2026-12-04_2026-12-16`.
- Period: 4–16 December 2026 UTC inclusive.
- Universe: 50 governed leagues.
- Fixture cohort: 533 unique exact provider Fixture IDs.
- Do not replace with rolling seven days, November fixtures, the 565-row reconciliation generation or an upcoming-only subset.
- Keep verified final results in actual-results columns only. Do not feed post-kickoff data back into pre-match features.

## 3. Workbook structure and integrity contracts

- Canonical `Market Intelligence`: protected through its actual populated extent A:JD. Full-width deterministic comparison passed; do not modify its values, formulas, types, comments, formatting, widths, row/column order or metadata.
- `Market Intelligence CURRENT`: 533 fixture rows × 288 columns A:KB.
  - The current exact contract is canonical columns A:JD (264 columns), the existing V1 append JE:JN (10 fields), and supplemental V2 append JO:KB (14 fields). Preserve every existing position and do not reinterpret or reposition any of these.
  - Existing A:JN is preserved. New supplemental fields are append-only JO:KB.
- `OMI REBUILD`: 534 rows × 289 columns A:KC, 153,504 formulas, zero empty formula caches and zero cached Excel errors.
- All worksheet protection must be measured dynamically to each sheet's actual last populated column. Never impose one universal fixed boundary.
- Preserve native cell types, formulas, formula caches, comments, headings, styles, names and references. No insert/delete/rename/reorder or overwrite of existing columns.

## 4. N3 independently checked results

- Exact fixture IDs: 533/533, unique; 50 governed leagues.
- Actuals lifecycle: 243 SETTLED; 56 AWAITING_VERIFIED_FINAL_RESULT (past kickoff, no verified final result); 234 AWAITING_FIXTURE_COMPLETION (future at report as-of). Ten actual-results fields across all 533 fixtures: zero lifecycle mismatches.
- Run 85 evidence-risk Home: 511 LOW / 22 MODERATE. Away: 511 LOW / 22 MODERATE. Labels and rationales populated.
- TFSI V1.0 research: 533/533; 75 full-evidence / 458 partial-evidence. Keep separate from LTSS V1.1.
- Market-implied 1X2: 95 verified pre-kickoff no-vig triplets; each sums to 100% within tolerance. 438 explicit unavailable reasons (332 missing exact odds, 83 invalid/incomplete odds, 23 kickoff mismatch).
- OMI REBUILD: all 153,504 formula caches populated; zero cached errors.
- Canonical `Market Intelligence` A:JD unchanged.
- N3 release QA: PASS for the stated interim analysis scope.

## 5. Release classification and freshness warning

The workbook must permanently retain the label:

`INTERIM — STALE SOURCE SNAPSHOT — ANALYSIS ONLY`

- Pre-match snapshot generated: 4 Dec 2026 22:31:22 UTC.
- Age at N3 export: 176.28 hours.
- Latest admitted actuals retrieval: 9 Dec 2026 06:06:12 UTC.
- This is not a current/live source refresh.
- Oracle V1.6 production forecasts and production/betting eligibility remain UNAVAILABLE / NOT CERTIFIED for the cohort.
- Do not claim fresh-source, production-ready or betting-certified status.

## 6. Root-cause corrections now locked

- PR #97 merged: removed the post-calculation overwrite that had replaced recovered Run 85 evidence-risk labels/rationales with obsolete unavailable placeholders.
- PR #97 added the separately labelled JO:KB supplemental fields for TFSI research, fixture evidence-risk profile and market-implied 1X2 references.
- Lifecycle writer correction: use the current fixture row `srow`, not a stale loop variable, when determining actual-results status.
- Exact-ID actuals lifecycle validator is a mandatory export gate.
- OMI REBUILD formula-cache materialisation is in the export path.
- All three post-merge contract checks for PR #97 passed; export run #48943385535 passed.

## 7. Permanent user decisions — do not re-ask

1. Provider requests: no more than 1,500 actual provider requests in any rolling 60-minute window; target 1,350 and reserve 150, subject to lower provider-side capacity.
2. No provider calls or provider workflow dispatch until a durable shared race-safe numerical rolling-hour budget ledger/reservation controller is implemented at every caller and independently certified. Queue serialization alone is insufficient.
3. Earlier 500 cumulative cap and 317/500/183 remaining figures are superseded historical provenance only. Do not enforce or describe them as current limits/capacity.
4. Workbook protection: dynamic per-sheet actual populated extent; preserve all existing content; append only beyond the existing sheet extent.
5. Analysis-only delivery is authorised without V1.6. V1.6-dependent fields must remain explicitly unavailable. No fabricated data, fuzzy matches, zero-fill, historical fallback for current fixture rows or post-kickoff feature leakage.
6. Verified alternative historical evidence may be used only where exact ID, identity, season and chronology checks pass. Unsupported fields remain unavailable with precise reasons.
7. The 533-fixture 4–16 December cohort and 50 leagues remain locked.
8. Nolan is reviewing N3 and will advise on workbook changes. Do not ask him to repeat prior decisions or request workflow dispatch. Wait for his actual review feedback or a materially new data-source generation.

## 8. Field gaps that remain genuinely unresolved

- JI:JN: no admitted same-generation joint scoreline research sidecar.
- LTSS V1.1 IR:JD: original 50–150 method/package not yet recovered. Never substitute TFSI.
- CP:CQ and CR:CU: complete league rosters, exact-season team crosswalk and full pre-kickoff match histories unavailable.
- FW:FX: exact-Team-ID two-year scoreline archive unavailable.
- Fixture-level xG, provider fixture-level win/draw/risk measures and other unsupported semantics remain unavailable.
- 45 provider match-detail failures, one exact fixture identity/kickoff mismatch and 22 standings positions require targeted source recovery; no blind retries.
- H2H and prior-year same-month fields retain legitimate insufficient-sample/no-history states.
- Seven required League Form / Team O1.5 sidecar files and complete FootyStats seasons 16708 and 17326 are still unrecovered.

Do not fill these gaps with estimates, upcoming-team-only ranks, team-season xG presented as fixture xG, market-implied odds presented as Oracle probabilities, or TFSI presented as LTSS.

## 9. Three-lane operating contract

The three existing automations remain the only scheduled lanes. Preserve timezone Africa/Johannesburg and existing hourly offsets:
- Builder :00 — sole writer.
- Signal validation :20 — read-only.
- Artifact QA :40 — read-only.

No second writer, duplicate rebuild or parallel artifact editor. If a genuinely changed source generation or Nolan's workbook feedback arrives, builder changes the workbook; Signal and QA independently validate the resulting candidate. They must not edit it.

Registry correction: the 12:01 SAST audit initially found Builder and Artifact QA paused. They were re-enabled, their saved prompts aligned to N3, and a post-update live registry read confirmed all three tasks ENABLED / ACTIVE at 12 Dec 2026 12:01 SAST. Builder next run 13:00 SAST; Signal next run 12:20 SAST; Artifact QA next run 12:40 SAST. The most recent stored Builder run (07:00 SAST) and Artifact QA run (07:40 SAST) are still recorded FAILED from their earlier checkpoints; re-enabling does not retroactively make those runs pass. Signal's latest stored run at 09:20 UTC completed. The next scheduled runs must report actual results; do not claim a future success in advance.

## 10. No-repeat / user review operating rule

N3 is complete for its approved interim purpose and is handed to Nolan for review. Until review feedback or a materially changed upstream data generation occurs:

- Do not export another copy from the same pinned source/manifest hashes.
- Do not repeat the exact same full QA scan against the identical N3 binary merely to report the same outcome.
- Do not restart the report from scratch, reconstruct known formulas, re-audit already closed lifecycle or formula-cache root causes, or ask for approvals already given.
- Continue only non-duplicative work on source recovery, shared quota-controller design/implementation and root-cause prevention.
- When Nolan returns workbook comments, record each comment, identify the exact sheet/column/cell or business rule, implement the fix with a regression test, preserve protected surfaces, generate a new version only when needed, and independently QA that new file.
- Record the exact input/output hashes and changed scope. Keep N3 as immutable baseline; never overwrite the Library copy.
- Ask Nolan one specific question only when a new, genuinely user-controlled decision or missing user-owned package is required. State evidence, impact and recommended action. Never ask again after a decision is stored.

## 11. Immediate next state

**User action required now: NONE.** Nolan will review N3 and provide feedback.  
**Provider calls made during the N3 remediation:** ZERO.  
**Fresh-source rebuild:** NOT authorised until the shared numerical quota control is certified and a new complete source generation is available.  
**Current review baseline:** N3, the workbook stored at the Library path in Section 1.

This file is the canonical quick-start lock. Read it before continuing Project Oracle in a new chat. Use the living handover for dated run history and evidence.
