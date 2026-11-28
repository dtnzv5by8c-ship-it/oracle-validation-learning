# Master OMI Overnight Remediation Checkpoint — 2026-11-29 01:20 SAST

## Live state
- Public main producer/current spine manifest: `data/fixtures/governed_50league_current_manifest.json`
- Report period: `OMI-2026-11-27_2026-12-02`
- Current persisted spine rows: 182
- Current spine blob SHA: `adba95c64665f80cdea3f4e1206a8d6ab532c85d`
- Current manifest blob SHA: `7b452182fa361dd3f091bfe5b7a5c082c58ae07e`
- Manifest generated UTC: `2026-11-28T22:33:55.499768+00:00`
- Producer run: `46197247672` — success
- Producer commit: `191fa5801fb5dc2d1639a465122bca2639a7e8e5`
- No private repository use, fuzzy matching, historical fallback, or production-model change recorded by the producer manifest.

## Serialization / downstream state
The public repository currently contains:
- `research/four_model/outputs/omi_prediction_ledger_current.csv` — 296 rows, blob SHA `bb1a250565997cf58d467d64d08bfab098ae45f8`
- `database/current_prematch_team_state.csv` — 296 rows, blob SHA `60599431eb8633e8fd9ef8f97caff87de1321d1b`
- both are tied to an older provenance spine/manifest and therefore MUST NOT be treated as current production inputs for the 182-row spine.
- `database/matches.csv` is not present on public main.
- The current public V1.6 integration audit run `46198932388` correctly remains `RESEARCH_INTEGRATION_ONLY` because it did not find an admissible current-date V1.6 production ledger.

## Identity state
The current reconciliation artifact `recovery/fixtures/current/governed_fixture_reconciliation.csv` contains 199 rows and is stale relative to the 182-row current spine. It contains 192 exact provider-ID matches and 7 ambiguous duplicate-ID rows from the older 199-row generation. It MUST NOT be used to certify the current 182-row spine.

PR #62 exact duplicate-collapse fix was merged at:
`191fa5801fb5dc2d1639a465122bca2639a7e8e5`.
A fresh natural reconciliation against the current 182-row spine is required.

## A:ET
Immutable contract remains:
`b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`

Canonical workbook SHA remains:
`9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`

The public specification requires the A:ET hash to cover cell reference, value, native type, number format and comment. The current public builder's `canonical_aet_hash` implementation is known not to reproduce the golden contract and therefore remains untrusted. No attempt was made in this cycle to alter the expected hash or A:ET.

Run 11 evidence remains parity evidence only; it does not expose the original executable serializer.

## Release decision
FAIL-CLOSED.

## Single next safe action
Obtain a fresh naturally scheduled reconciliation/current-state chain for the exact 182-row spine. Do not merge stale 296-row Team State/ledger data into the current chain. Separately continue recovery of the original A:ET serializer from public history/Library evidence. No workbook/A:ET/V1.6 mutation is authorized by this checkpoint.
