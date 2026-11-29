# Master OMI A:ET Serializer Recovery — 2026-11-29

## Release posture

**FAIL-CLOSED.** No A:ET hash implementation change is authorised from inference.

## Locked contract

- Canonical workbook SHA-256: `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`
- Immutable A:ET contract SHA-256: `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`
- A:ET width: 150 columns.
- Canonical Market Intelligence surface: 755 rows × 264 columns.
- The expected A:ET hash is a governed contract value; it must not be replaced, relaxed, or derived from a guessed serialization.

## Current public-main evidence

- Main HEAD inspected before this note: `d5fe5d0328b81b8c6f621a64e9b5f92e03c4359e`.
- Locked report period: `OMI-2026-11-27_2026-12-02`.
- Current rolling spine: 164 fixtures / 164 unique provider Fixture IDs / 50 governed leagues.
- Current spine manifest generated UTC: `2026-11-29T05:56:37.214457+00:00`.
- Current spine blob SHA: `34ee6e419a7b09e68910f698fc1e3ae7c619b54e`.
- Current prediction ledger blob SHA: `3b67353940fef27790442a38f8742a93a02f2b6b`; 164 data rows / 164 Fixture IDs.
- Current FootyStats MI blob SHA: `98be34972c82e0240fe7681261ba48e9774ff748`; 164 data rows / 164 Fixture IDs.
- Current Team State manifest: 164 rows / 164 Fixture IDs and exact rolling-spine SHA `21f9657717521074ef82d332fa076dcdbfbf83ad6f063da87c20f61dcb1ba219`.
- No governed writer/export/certification workflow was in progress when this evidence was captured.

## Exact serializer recovery searches performed

1. Searched public GitHub commit history for A:ET/canonical/hash/serializer/Run 11 evidence.
2. Inspected the public commit `c76ca9817736a2a10f0249efe52940b162201496` ("Fix governed A:ET hash serialization"). It introduced the current `canonical_aet_payload` using coordinate, value, `data_type`, `number_format`, and comment text, then JSON-serialized the list with `default=str` and compact separators.
3. The current implementation is **not** the original executable serializer: it has already failed against the locked contract and produced non-matching hashes in prior exporter runs.
4. Inspected the earlier public A:ET workflow implementation at `c5040c6c473600fe0b0f57adf1d48fc8baccda16`; it used only coordinate/value JSON and therefore cannot reproduce the governed full contract.
5. Searched the public repository code index for `canonical_aet_payload`, `data_type + number_format`, `comment.text`, and `surface_hash`. No second executable serializer was found.
6. Searched the accessible Library for the Run 11 workbook/evidence, A:ET hash values, serializer terminology, and executable/source references. The available Run 11 artifacts expose parity/hash results and QA findings, but no original executable serialization implementation or source transcript containing it.
7. Run 11 Library evidence records earlier value/content+type hashes, but none is documented as the executable that generated the locked `b790145...` contract. Those values therefore cannot be used to infer or substitute an algorithm.

## Current exporter evidence

- Canonical encrypted payload is present at:
  `ci/canonical/Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx.gpg`
- The latest inspected exporter run `46251805288` successfully decrypted and SHA-verified the canonical workbook, proving the runtime canonical binary is available.
- That run failed earlier at the 90-minute freshness gate because it executed against branch `feat/omi-report-release-naming-20261129` with stale producer state. It is not a valid current certification attempt.
- The previously observed A:ET baseline mismatch remains unresolved because the public implementation does not reproduce `b790145...`.

## Other release blockers

- Public V1.6 production certification/current authoritative production ledger with strict provenance is not established; the latest inspected V1.6 audit `46231366660` was not a production certification.
- Risk coverage evidence inspected in run `46246443518` was not demonstrated to be the latest same-generation 164-fixture release evidence.
- Therefore the required A–F gates are not all PASS and Master OMI export/certification must remain blocked.

## Smallest dependency required

Recover **the original executable A:ET serializer implementation (or its exact Automation Run 11 source/transcript)** that generated the locked contract hash `b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564`.

Once recovered, the only safe next technical action is:

1. Run the recovered function against the exact canonical workbook binary whose SHA is `9a02da12...`.
2. Require an exact reproduction of `b790145...` before changing the current builder.
3. Add a deterministic regression test using the recovered implementation.
4. Only then permit one current-generation Master OMI export attempt followed by independent final QA.

No inferred serializer, alternate hash, A:ET mutation, public canonical plaintext, provider call, or Oracle V1.6 change is permitted.
