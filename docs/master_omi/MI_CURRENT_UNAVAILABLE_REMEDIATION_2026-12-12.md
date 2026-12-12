# Master OMI — Market Intelligence CURRENT Unavailable-Field Remediation

**Date:** 12 December 2026  
**Locked report:** OMI-2026-12-04_2026-12-16  
**Scope:** 4–16 December 2026 UTC inclusive; 50 governed leagues; 533 exact Fixture IDs  
**Repository:** dtnzv5by8c-ship-it/oracle-validation-learning only  
**Status:** source remediation staged on `fix/omi-current-tab-evidence-and-market-supplement`; no fresh workbook has yet been generated from these changes.

## Source workbook inspected

The uploaded `OMI_Report_12_Dec_2026_INTERIM_STALE_N1(1).xlsx` is byte-identical to the previous interim artifact (SHA-256 `4e3f50bf5a75af7f2f435898b176a1c16534975871824d41b10e6a682fb2ad18`). Its `Market Intelligence CURRENT` surface is 533 fixtures × 274 columns A:JN. The upload is not a newer source refresh.

## Root cause fixed in this branch

The builder calls `build_legacy_evidence_metrics()`, updates each current fixture row with its recovered Run 85 evidence-risk labels and rationales, and records a separately audited `Evidence Risk QA` row. The workbook contains 533 exact-ID rows on that QA sheet, all marked VERIFIED. The source builder then incorrectly overwrote the calculated `Home Evidence Risk` and `Away Evidence Risk` labels with `UNAVAILABLE: NO_APPROVED_EVIDENCE_RISK_FORMULA`, and overwrote rationales with `NOT_GRADED` placeholders.

The branch removes only those stale placeholder assignments. It does not change the recovered Run 85 method, thresholds, input gates or Oracle V1.6. Existing regression tests cover the index calculations, evidence-risk thresholds, insufficient samples, identity failure and point-in-time cutoff checks.

## Append-only CURRENT extension

Existing columns A:JN are not modified. The canonical `Market Intelligence` sheet (A:JD in the pinned source workbook) is not changed. The branch adds `CURRENT_MI_APPEND_V2.json`, a 14-field extension JO:KB, and maps only already-verified exact-ID evidence into it:

1. TFSI home/away research score, difference, status, evidence weight coverage, version and as-of timestamp.
2. Fixture evidence-risk profile percentage and failed-check list, copied from the same fixture's VERIFIED Run 85 QA record.
3. Three no-vig market-implied 1X2 percentages, exact market status and quote retrieval timestamp, using the existing persisted odds snapshot and the same strict exact Fixture ID, home/away Team ID, season, kickoff and pre-kickoff retrieval gates as the separate `Market-Implied 1X2` worksheet.

The TFSI values are explicitly TFSI_V1.0 research-only 0–100 scores. They must not be copied into the legacy LTSS_V1.1 50–150 fields IR:JD. Market-implied percentages remain separately labelled bookmaker/market reference values, never FootyStats probabilities, Oracle V1.6 forecasts or betting recommendations.

## Values available from existing workbook evidence

- `Evidence Risk QA`: 533 exact Fixture IDs; all 533 statuses VERIFIED. Home/away labels each: 511 LOW, 22 MODERATE. Fixture evidence-risk profile: 395 rows 0.0%; 138 rows 16.7%.
- `TFSI Research`: 533 exact Fixture IDs and numeric outputs; 75 CALCULATED_FULL_EVIDENCE, 458 CALCULATED_PARTIAL_EVIDENCE. Research-only.
- `Market-Implied 1X2`: 95 verified pre-kickoff odds observations. The other 438 are unavailable in this persisted odds source: 332 no exact odds snapshot, 83 invalid/incomplete odds, 23 source kickoff mismatch.

## Gaps that remain genuinely unresolved

- Oracle V1.6 production and betting forecasts: keep unavailable until original production engine, configuration, calibration and exact-generation prediction ledger are recovered and independently certified.
- Research goal forecasts JI:JN: remain unavailable until the independently admitted same-generation joint scoreline probability sidecar exists.
- LTSS V1.1 IR:JD: remain unavailable pending Nolan's original 50–150 method package. Never substitute TFSI.
- League Form CP:CQ / CR:CU and Team O1.5 FW:FX: required full team rosters, season crosswalk and complete rolling two-year exact Team-ID match histories are not present. Do not derive from upcoming-fixture teams or infer from GF/M.
- H2H unavailable/insufficient sample, prior-year same-month no-sample, fixture xG and provider win/risk fields with mismatched semantics remain explicitly unavailable.
- 45 FootyStats match-detail request failures and one exact-fixture identity mismatch remain targeted retrieval/investigation items. Do not retry until the shared rolling-hour API budget controller is implemented and independently certified.
- 22 missing standings positions need exact point-in-time league-table retrieval, not a fuzzy team or display-name join.
- The source is stale: pre-match source generation 4 December 2026 22:31:22 UTC. Existing exact-ID verified actuals were retrieved through 9 December 2026 06:07:56 UTC. A fresh-source report must not be claimed from the uploaded workbook.

## Branch-level QA added

- Main builder uses the additional schema and populates JO:KB from exact-ID sidecars.
- Independent column-contract validator checks JO:KB headers, comments, typed numeric ranges, all 533 explicit field states, TFSI version/status, evidence-risk status/rationales, and market probability totals/consistent unavailable reasons.
- Regression tests assert the stale risk override is gone and the new append-only fields are mapped.
- The export workflow and research/snapshot CI workflows now include the new 288-column CURRENT schema.
- The export will still be analysis-only; there is no V1.6 production or betting certification.

## Release gate / next steps

1. Run CI for this branch and resolve failures before merge.
2. Merge only after relevant PR checks pass.
3. Build a new workbook from the approved offline snapshot only if an actual dispatch path is available; do not make provider requests while the shared budget controller is uncertified.
4. Independently inspect the exact newly generated XLSX, verify A:JN unchanged and new JO:KB exact-ID values, workbook formula caches, current sheet widths, stale-source disclosure, 533 fixture identity parity and all regression gates.
5. Deliver the rebuilt artifact and a new unavailable-field register. Do not mark complete before that exact XLSX is independently QA'd.

**User decisions needed:** NONE for the mappings above.  
**User action needed now:** NONE.  
**Provider/API requests made for this remediation:** ZERO.
