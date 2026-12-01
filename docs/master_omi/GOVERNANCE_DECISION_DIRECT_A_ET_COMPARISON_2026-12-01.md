# Master OMI — Direct A:ET Comparison Governance Decision — 2026-12-01

## Decision
Approved by Nolan on 2026-12-01: proceed with the direct A:ET comparison route.

## Active integrity control
- Canonical whole-workbook SHA-256 remains mandatory:
  `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`.
- Candidate A:ET must pass the deterministic cell-by-cell comparison against the exact canonical binary, including:
  - cell value
  - native Excel data type
  - number format
  - cell comment
  - exact cell position
- The comparison covers the full canonical A:ET surface (755 rows x 150 columns).
- The original `b790145...` A:ET serializer hash remains unchanged as a historical governance reference only.
- The unavailable Run 11 serializer is not reconstructed by guessing and the historical hash is not replaced.

## Delivery posture
- Reuse the successful current 50-league generation rather than repeat provider extraction unnecessarily.
- Current generation: 561 governed fixtures with exact Fixture-ID matching.
- Produce an analysis-only Master OMI workbook for review if all non-production export gates pass.
- Do not claim Oracle V1.6 production certification or betting certification unless the separate same-generation V1.6 production/provenance gate passes.
- Keep the seven undocumented legacy fields explicitly unavailable until their definitions are recovered or separately approved.
- Preserve A:ET unchanged; current intelligence remains on the append/current surface.

## Implementation
The Master OMI builder was updated so it no longer blocks on recomputation of the unavailable historical Run 11 serializer. It now verifies the canonical workbook's whole-file SHA and retains the historical serializer hash as metadata. The exporter-level direct A:ET validator remains the active integrity gate.

Commit: `0aede756f22ae35454d0eba81df79ca7c364472d`.
