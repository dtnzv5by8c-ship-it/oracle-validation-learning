# Master OMI — Column Contract Audit — 29 Nov 2026

## Current locked contract

The permanent Master OMI Market Intelligence schema is **264 columns**.

- Canonical workbook: `Oracle_Master_OMI_CANONICAL_v2_Last3PPG_LTSS_V1_H2H_FootyStats_LOCKED.xlsx`
- Whole-workbook SHA-256: `9a02da12dd61b8cd588278c99d7ed544f8bf1a09cc3218aad2629ccbe39f106e`
- Protected range: **A:ET = 150 columns**
- Append-only intelligence range: **EU:JD = 114 columns**
- Current fixture rows are variable and must exactly equal the fresh governed 50-league Fixture-ID set.
- Oracle V1.6 production logic, probabilities, thresholds and calibration remain unchanged.

## Column architecture

| Range | Columns | Purpose | Rule |
|---|---:|---|---|
| A:T | 20 | Core Oracle market/output surface and primary match intelligence | Protected |
| U:AM | 19 | Recent form, H2H summary, risk/setup and fixture identity | Protected |
| AN:ET | 111 | Provider IDs, schedule/PIT, form, research/goal context, actuals and historical intelligence | Protected |
| EU:IE | 89 | FootyStats provider intelligence, empirical goal/BTTS rates, xG provenance, historical context and source/quality metadata | Append-only after ET |
| IF:JD | 25 | Last-3 team-state intelligence and Team Score fields | Append-only after ET |

### Important recovery finding

The Library workbook named:

`Oracle_Master_OMI_Report_TEMPLATE_LOCKED_WITH_HEADING_DESCRIPTIONS_15Nov2026.xlsx`

is an **older 239-column template**. It ends at **IE** and therefore does not contain the later IF:JD Last-3/Team Score block.

It is useful historical evidence, but it must **not** be used as the current weekly template.

The current source of truth is the public V2.1.1 schema and the encrypted canonical workbook referenced above.

## High-value column blocks

### A:T — Oracle market surface
Includes:
- BTTS Yes
- Home 1X / Away X2
- Over 1.5 / Over 2.5 / Under 4.5
- Home/Away over 1.5
- combinations
- M-1UP Home/Away
- Draw Probability
- Goal Line Call
- Total-goals band

These remain unavailable/NO_BET whenever the authoritative V1.6 production gate has not admitted a prediction. Research outputs must never be substituted into these production fields.

### U:AE — form and H2H
Includes:
- Recent Form
- Last-5 points
- League position
- goals scored/conceded
- PPG
- indices
- H2H summary and average goals

### AN:ET — provenance and historical intelligence
Includes:
- exact Fixture ID and provider IDs
- schedule reconciliation
- PIT history cutoff
- Last-5 team state
- H2H detail
- goal-research fields
- actual settlement fields
- league/form context
- historical goal context

### EU:IE — FootyStats
Includes:
- Last-5 Form
- Last-5 PPG
- GF/M and GA/M
- venue form/PPG/GF/M/GA/M
- provider league position
- BTTS and goal-market empirical rates
- source Fixture IDs
- provider xG fields
- xG temporal-use/betting eligibility
- historical goal context
- FootyStats source/join/data-quality status

### IF:JD — Last-3 + Team Score
Includes:
- HOME/AWAY Last-3 PPG, points, WDL, GF, GA, sample
- Team Strength Version
- Team Score Window
- Home/Away Team Score
- score differential
- attack/defence scores
- score status/backtest note/as-of/confidence

## Permanent QA rule

Every generated workbook must be checked in this order:

1. Header contract = exactly 264 and unique.
2. Every non-empty heading has a comment.
3. Candidate A:ET is directly identical to the canonical binary.
4. Current surface, when present, is exactly 264 columns.
5. Current surface Fixture IDs exactly equal the current governed 50-league spine.
6. No Excel error literals.
7. Only then run the governed A:ET serializer/hash gate.
8. Independent QA remains the release authority.

The new validator `scripts/validate_master_omi_column_contract.py` performs these direct structural checks without inventing a replacement A:ET serializer.

## Do not do

- Do not rebuild A:ET from the old 239-column Library workbook.
- Do not insert/delete/reorder/rename A:ET.
- Do not pad current weekly rows to 754/755.
- Do not populate unavailable fields with zero or estimates.
- Do not use post-kickoff evidence.
- Do not promote xG without point-in-time provenance.
- Do not replace Oracle V1.6 production outputs with research/challenger outputs.
