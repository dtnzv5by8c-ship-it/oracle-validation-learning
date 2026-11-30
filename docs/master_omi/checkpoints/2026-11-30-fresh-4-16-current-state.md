# Project Oracle — Fresh 4–16 Dec 2026 Current-State Checkpoint

Generated: 2026-11-30

## Current governed period

- Period ID: `OMI-2026-12-04_2026-12-16`
- Start: `2026-12-04` UTC
- End: `2026-12-16` UTC
- Status: LOCKED
- Public main HEAD at checkpoint: `4df7e000a8f854d79d68319e3755a2cb42b0dd66`

## Fresh fixture spine

Public workflow run `46389367035` completed successfully on public repository `dtnzv5by8c-ship-it/oracle-validation-learning`.

- Fixture rows: 556
- Unique provider Fixture IDs: 556
- Identity: 556/556 EXACT_PROVIDER_FIXTURE_ID
- Fixture dates: 2026-12-04 through 2026-12-16
- Governed universe: 50 leagues; 37 league seasons contain fixtures in this window
- Provider: FootyStats
- Fuzzy matching: false
- Historical fallback: false
- Production model logic changed: false
- Market Intelligence A:ET changed: false
- Rolling spine SHA-256: `1a9ee8e28fa48a12668c5b1eccb860cbfdfe621e744ca5c6ee515894c0bc3af0`
- Fixture-ID-set SHA-256: `166c79d0ddcc9dd91139404eac8b2ec250f5b1082677b70965fcc5b62690ad4c`

## Current FootyStats MI evidence

The same successful workflow produced artifact `15362172285`, digest `sha256:0eb7fe9e22f91e472eac5608b5bbf43e1208d28ba0fe8711899c2de256010fcc`.

Artifact MI file:

- 556 fixture rows
- 834 columns
- SHA-256: `73410acf4d8e2b457f68570630a9487242343120c64dbbfb7cea9d7334b503b7`
- intelligence_status: DIRECT_PROVIDER_PREMATCH for 556/556
- exact provider Fixture ID: 556/556
- Last-5: VERIFIED_PRE_KICKOFF for 556/556
- Last-3: VERIFIED_PRE_KICKOFF for 556/556
- Venue Last-5: VERIFIED_PRE_KICKOFF for 555/556; one explicit insufficient-sample case
- xG status: VERIFIED_PRE_KICKOFF_TEAM_SEASON_SNAPSHOT for 556/556
- PPG/GF/M/GA/M provider fields: direct provider values where the provider field exists; unavailable provider fields remain explicitly unavailable
- No provider-unavailable values were imputed or zero-filled.

The GitHub Contents API connector cannot return the large 11.7 MB MI CSV body directly, but the successful workflow artifact is the admissible persisted evidence for this run and the workflow itself copied the same file into the governed current path.

## Current Team State

- Manifest status: PASS
- Rows: 556
- Unique Fixture IDs: 556
- Exact parity with current spine: PASS
- Strict pre-kickoff: true
- Rolling spine SHA-256: `1a9ee8e28fa48a12668c5b1eccb860cbfdfe621e744ca5c6ee515894c0bc3af0`
- Fixture-ID-set SHA-256: `166c79d0ddcc9dd91139404eac8b2ec250f5b1082677b70965fcc5b62690ad4c`

## Remaining release blockers

1. Authoritative Oracle V1.6 production engine/current ledger with strict provenance is not established for this new 556-fixture generation. The existing public ledger remains RAW_ONLY_UNVALIDATED and is not promoted.
2. Same-generation risk coverage is therefore not admissible.
3. Original A:ET serializer reproducing locked hash `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564` remains unrecovered. No substitute serializer is inferred.
4. Excel export and independent final certification remain blocked until the mandatory production/provenance and A:ET gates pass.
5. No `OMI Report DD Mon YYYY N#` registry entry is created until a successful certified export exists.

## Governance

- Private repository was not used.
- Oracle V1.6 logic, probabilities, thresholds, calibration, market definitions and eligibility were not changed.
- A:ET was not changed.
- No stale prior-period fixture set was substituted.
- No report was declared 100%.

## Next safe action

Obtain/establish an admissible same-generation V1.6 production prediction ledger with strict provenance. In parallel, recover the original Run 11 A:ET serializer implementation from admissible public/Library evidence. Only after both are proven should risk coverage, workbook export and independent final QA proceed.
