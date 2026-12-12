# 9 December 2026 — Locked 533-fixture pre-match MI cache reconciliation

## Decision

**ARCHIVED PRE-MATCH EVIDENCE RECOVERED — NOT ADMITTED FOR CURRENT EXPORT.**

This checkpoint reconciles the existing FootyStats fixture-intelligence source package against the locked report cohort `OMI-2026-12-04_2026-12-16`. It is a recovery/audit artifact only. It is not a workbook export and does not override the source freshness gate.

## Exact evidence

- Target spine: `data/fixtures/governed_50league_current.csv` — 533 rows, 533 unique Fixture IDs, 50 governed leagues declared, 39 fixture-bearing provider seasons.
- Target spine Git blob: `03489e661c17fd55fdc6ce65c235afe139f4d071`.
- Source MI: `recovery/fixtures/current/intelligence/footystats_current_fixture_intelligence.csv` — 44070 rows, 565 unique source fixture IDs, 39 metrics, source-generated 2026-12-03T15:59:44.722528+00:00.
- Source MI Git blob: `9692f29f4a15b8c04fd0c7f2eba2e075a0ef0db5`.
- Source report period: `OMI-2026-12-04_2026-12-16`, source spine generation hash `8b9326807628da726c1cde6a78451973518c03431aea0b6f6d83c9a715392e63`, source 565-fixture ID-set hash `2cd84fc1e02508c30f119af42fec946b46780433df5ee73eceb2a3ce90ff9ee3`.
- Source snapshot age at 9 December 13:45 UTC: approximately 141.75 hours.

## Target reconciliation

| Check | Result |
|---|---:|
| Target Fixture IDs found in source | 533/533 |
| Exact Fixture ID + home/away Team IDs + season + kickoff | 532/533 |
| Kickoff mismatch | 1 |
| Exact archived pre-kickoff rows meeting chronology checks | 532/533 |
| Export-admissible as current source | 0/533 |

For each of the 532 exact rows, all 39 metric codes are present with pre-kickoff chronology. Of those 39 codes, 36 have direct provider values and the following three Team Over 1.5 metric fields are explicitly unavailable: `TEAM_OVER15_PCT`, `TEAM_OVER15_PCT_HOME`, `TEAM_OVER15_PCT_AWAY`. These unavailable values must not be imputed.

The single kickoff-mismatch Fixture ID is excluded in the accompanying row-level CSV. It must be refreshed or resolved through exact provider lifecycle/identity evidence; no time adjustment is inferred.

## Match-potential cache — separate contract

The cache manifest `recovery/fixtures/current/intelligence/footystats_match_potential_cache_manifest.json` records a separate 533-fixture audit:
- 533/533 fixture IDs found.
- 532/533 exact fixture/team/season/kickoff identity.
- 487/533 with all four Match Details market-potential fields numeric.
- 45/533 request-failure or provider-unavailable rows.
- 1 kickoff mismatch.

These counts refer only to the four Match Details potential fields and must not be conflated with the 39-metric fixture-intelligence table.

## Why this does not release the workbook

The original MI source is generated on 3 December, approximately 141.75 hours old at this audit, and is therefore historical pre-match evidence rather than a fresh 9 December current snapshot. It cannot be labelled current or used to pass the freshness gate. The target fixture manifest is from 4 December and also requires current lifecycle requalification.

The seven League Form / Team O1.5 source artifacts are still absent from both `main` and PR #81. The older 11,304-match archive has no provider Team-ID columns; the 16 November FootyStats matches snapshot is limited to 2,083 matches across 45 provider season IDs and does not establish complete two-year history. Neither can satisfy the exact two-year provider-Team-ID scoreline contract.

## Next safe actions

1. Keep this recovered 532-fixture snapshot as historical pre-match provenance; do not overwrite it.
2. Obtain a new exact-cohort provider snapshot only after the shared rolling-hour FootyStats budget guard and current account allowance are verified.
3. Resolve the one kickoff mismatch by exact Fixture ID/team/season/lifecycle evidence.
4. Persist the seven required League Form / Team O1.5 artifacts with full manifests; otherwise keep affected fields explicitly unavailable.
5. Rebuild the workbook only after those upstream gates pass. Preserve A:ET and Oracle V1.6.

## Governance

- No provider calls or credits spent in this audit.
- No fuzzy matching or historical fallback.
- No protected A:ET, template, production logic, probability, threshold or eligibility changes.
- No private repository access.
