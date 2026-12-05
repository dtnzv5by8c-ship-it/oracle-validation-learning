# Master OMI — Market Intelligence CURRENT audit (5 December 2026, N2 upload)

**Repository:** \`dtnzv5by8c-ship-it/oracle-validation-learning\` only  
**Workbook reviewed:** \`OMI Report 05 Dec 2026 N2.xlsx\`  
**Workbook SHA-256:** \`abc04e091789ee027e299d415cab260baaaa2c8773615b244859358b4e895009\`  
**Reporting period:** \`OMI-2026-12-04_2026-12-16\`, UTC inclusive  
**Review scope:** full \`Market Intelligence CURRENT\` sheet, its appended fields, and downstream OMI REBUILD structure.

## 1. Workbook identity and structural result

The uploaded N2 workbook is byte-for-byte identical to the earlier N1 export downloaded from the public GitHub artifact. Both have SHA-256 \`abc04e091789ee027e299d415cab260baaaa2c8773615b244859358b4e895009\`. N2 is therefore not a new export containing the later source-code remediation.

The workbook contains 38 worksheets. \`Market Intelligence CURRENT\` is 533 fixture rows x 274 columns (A:JN). The 533 Fixture IDs are non-empty and unique. There are no physically blank columns and no blank data cells in that sheet: every cell is either a value or an explicit status. \`OMI REBUILD\` is 533 x 275 and \`OMI REBUILD QA\` is present. The current export's overall workbook gates passed, but those gates did not enforce the expected post-remediation JE:JH coverage.

## 2. Data coverage confirmed

The workbook metadata records:
- 50 governed leagues and 39 league-season IDs represented in the current cohort.
- 533 fixture rows, 533 exact FootyStats identities and 533 strictly pre-kickoff source fixtures.
- 1,066 verified Last-3 PPG side values.
- 41,574 FootyStats field instances audited; 38,376 direct provider values, 3,198 explicitly unavailable, zero unverified and zero denominator-unavailable (92.3% direct field coverage).
- Current Last-5 and Last-3 team form inputs, including PPG, GF/M and GA/M, are present where their source/sample rules permit.

This is not a blank workbook. The user-visible defect is that many fields show explicit unavailable/blocked states rather than usable values.

## 3. Priority defect — JE:JH did not pull through verified cache values

In the uploaded workbook, all 533 rows in each of these four fields still read \`UNAVAILABLE: EXACT_MATCH_OR_GENERATION_IDENTITY_NOT_VERIFIED\`:
- JE — FootyStats BTTS Potential %
- JF — FootyStats Over 1.5 Potential %
- JG — FootyStats Over 2.5 Potential %
- JH — FootyStats Under 4.5 Potential %

The current public cache manifest independently records a permitted per-fixture recovery for this exact cohort: 533 fixtures found in cache; 532 retain exact Fixture/team/season/kickoff identity; 533 captures are pre-kickoff; 487 fixtures have all four direct numeric provider fields; 45 are source request/provider failures; one has a changed kickoff and must remain blocked. The existing approved 500-attempt ceiling remains 317 used / 183 remaining. No new provider calls are required to reuse the 487 admissible cached responses, and the remaining budget was not consumed by this audit.

The upstream builder/cache correction is already committed and regression-tested. The N2/N1 workbook predates that corrected export and was not rebuilt. Therefore the 487 rows are recoverable in a new export, not in this uploaded binary. The 45 provider failures and one kickoff mismatch must stay explicitly unavailable unless valid new evidence is obtained.

## 4. Permanent release-control fix committed

The earlier export path accepted a workbook with all 533 JE:JH rows marked unavailable because it treated explicit unavailability as complete row accounting. This allowed the stale pre-remediation workbook to pass the ordinary completeness gate.

The following permanent additions are committed to public main:
1. \`scripts/validate_master_omi_footystats_potential.py\` — offline, row-by-row comparison of JE:JH against the persistent trusted cache; checks exact Fixture ID, home/away provider IDs, season, kickoff, team labels, registered source-generation lineage, incomplete provider status, home/away distinction, strict pre-kickoff retrieval, numeric bounds and source keys.
2. \`tests/test_master_omi_footystats_potential_release_gate.py\` — regression tests for exact identity, changed kickoff, team ID mismatch, post-kickoff capture, untrusted generations, completed/no-home-away matches, provider-missing fields and valid numeric zero.
3. \`.github/workflows/oracle-master-omi-excel.yml\` — executes the regression test and the new per-fixture JE:JH gate immediately after building the current workbook and before OMI REBUILD/export.
4. \`.github/workflows/footystats-match-potential-cache-regression.yml\` — includes the new validator/test in the push-triggered regression workflow, so changes to these files are automatically tested.

The new export gate compares the built workbook to the same registered cache and fails on missing, altered or unverified numeric values. It makes zero provider API calls. It does not alter Oracle V1.6 logic, the locked 264-column canonical sheet, A:ET, or existing workbook formulas.

Commits:
- Validator: \`1a3f4e1e0d1127ef06ae8f80d18ab2fbd4bdd91e\`
- Regression tests: \`cdf1b222792a9278d745eddca269ca9ed3675e92\`
- Master OMI export gate: \`ee9032e9223041ba9757dd7f7812049bbacf1ff2\`
- Push-triggered cache regression workflow: \`476b1ec3d70c70138d6812448b02290dd41a1076\`

## 5. Other unavailable groups — retain until evidence or a locked method exists

The user instruction is to eliminate unexplained missingness, not to fabricate values. The following groups are not validly fillable from the current approved inputs:

| Fields | Current reason | Required upstream evidence/action |
|---|---|---|
| D:T and CB | Oracle V1.6 prediction ledger is not exact-cohort matched/certified (164 ledger rows versus 533 fixtures); all forecast values remain unavailable | Public, same-generation, exact-ID production ledger and V1.6 certification. Do not substitute provider potentials or research measures |
| JI:JN | Current-cohort scoreline research sidecar absent; independent source-trust admission not passed | Approved, same-generation joint scoreline distribution and source trust; then recompute all six append-only fields |
| AA:AC | Source index not present; no approved formula | Recover the locked index specification/source. Do not substitute TFSI |
| AG:AH | No approved evidence-risk formula | Approve and regression-test an explicit risk methodology before populating |
| IR:JD | Locked LTSS V1.1 50–150 method/source/calibration is not recovered; TFSI V1.0 is a distinct 0–100 research score | Recover exact LTSS V1.1 definition and calibration. Never rescale TFSI into LTSS |
| BO:BW / CE:CL / selected historical-goal consensus fields | No admitted authoritative pre-match evidence or research formula | Lock a research methodology and same-generation point-in-time input source; descriptive empirical rates must not be mislabeled as probabilities |
| GV:GX, GY:GZ, FW:FX | Fixture-level provider outcome probabilities/risk and team O1.5 goal field are absent from the supplied response | Obtain the exact documented provider fields from an approved source; don't infer them from different metrics |
| HC:HF / HD:HF | No verified fixture-level combined xG; team-season averages are not fixture-linked xG | Fixture-linked pre-kickoff xG with timestamp and immutable provenance; xG remains quarantined until then |
| AD:AE, BJ:BL and related H2H fields | 116 fixtures have no matched same-league H2H in the permitted evidence | Accept explicit no-matched-history status unless a verified qualifying same-league match exists |
| W, BG:BH, FM:FN | 22 rows have invalid/missing table positions (zero sentinels are rejected) | Valid positive direct table positions from a current provider standings source |
| Actual-result fields CE:CL | No verified current-cohort actual-result rows admitted in this export | Verified final scores joined by exact Fixture ID after matches complete |

Every status should retain a specific reason and provenance. An unavailable value is not an acceptable substitute for a value when that value is present in the approved source; conversely, an explicit unavailable state is correct when no admissible source/method exists.

## 6. Required next export

Run the existing manual \`Oracle Master OMI Excel Export\` workflow from public main at the new HEAD after the push-triggered regression test passes. The workflow must:
1. build CURRENT from the exact 4–16 December cohort and persistent cache;
2. pass the new per-fixture JE:JH gate (expected current cache state: 487 all-four direct rows, 45 source failures, one changed-kickoff identity);
3. build OMI REBUILD and pass pull-through/row-accounting QA;
4. prove 533/533 exact fixture-ID parity and the protected A:ET comparison;
5. publish a new workbook artifact.

Do not describe the current N2/N1 binary as repaired. No fresh FootyStats request is being dispatched by this audit. The existing 183 remaining attempts are not reset or increased. All Oracle V1.6 forecast values remain analysis-only until their independent certification gate passes.



## Follow-up release and request-budget safeguards — 5 December 2026, 15:52 SAST

- The uploaded N2/N1 workbook has not been superseded by a new workbook export. The corrections below are committed source/workflow controls; they do not modify the existing binary.
- FootyStats JE:JH pull-through regression and cache provenance checks passed in [run 47525479964](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47525479964). The initial regression run [47525371197](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47525371197) failed because the new validator imported openpyxl at module load; import is now deferred to the workbook-validation function so unit tests can run without Excel libraries.
- The FootyStats request-budget contract initially failed because the test expectations still required the previous default-500 behavior. The tests were corrected to require explicit caps and verify that the one-click coordinator passes that cap through. Latest run [47527314596](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47527314596) passed.
- Permanent safeguards: provider producer workflow has no default 500 ceiling and fails if \`max_api_requests\` is omitted; one-click coordinator requires a numeric \`max_api_requests\` and forwards it into the producer dispatch; regression tests cover mandatory explicit cap, retry counting, fail-closed behavior and coordinator propagation. Commits: producer \`b627ae0b696295dc8080b5a8cff137f1cf607451\`; coordinator \`d23b9dc6b2c212715acf93ce969c03f6208471eb\`; regression test correction \`5a9104ba3b33de7f0f6c888176ccd917f584f250\`.
- Do not dispatch a repeat producer using a fresh/default 500. The previously approved overall cap is still 500 total attempts, with 317 used and 183 remaining. Any refresh of this reporting period must explicitly pass only the remaining approved amount unless Nolan separately authorizes a higher total. A 183-attempt refresh may be insufficient and could fail closed; do not claim completeness in advance.
- Latest public main HEAD at this note: \`5a9104ba3b33de7f0f6c888176ccd917f584f250\`.
- No workflow dispatch was executed from this assistant session; the connected GitHub capability is GET/read plus file writes and reruns, not Actions workflow dispatch. The corrected OMI Excel export has therefore not yet run. The N2/N1 workbook remains the only delivered workbook and remains stale.
- Next release: operator must dispatch the current-cohort pipeline in GitHub Actions with exact period \`2026-12-04\` to \`2026-12-16\` and \`max_api_requests=183\` only if proceeding within the remaining approved cap; then check producer success, current-spine freshness, final pre-export gate, and the new JE:JH row-level export gate. If the producer cannot refresh the full period within 183 attempts, stop and request a new explicit aggregate budget approval rather than resetting the counter.



### Critical period-preservation note — 5 December 2026

- Do NOT dispatch the normal live upcoming-fixture producer for 2026-12-04 to 2026-12-16 and assume it recreates the locked 533-fixture cohort. Its source code deliberately excludes any fixture where kickoff_ts <= now. On 5 December, this will omit all already-started fixtures from 4 December and any earlier 5 December fixtures.
- The requested OMI cohort remains the locked 533 exact Fixture IDs. The replacement build must preserve those 533 IDs, reuse each already-started fixture's original strictly pre-kickoff Team State / FootyStats snapshot (including the verified per-fixture match-potential cache), and obtain actual results separately by exact Fixture ID when available. Future fixtures may be refreshed, but must be merged onto the locked cohort without dropping past fixtures.
- Do not silently change the report window to 5–16 December, substitute a rolling window, or rebuild from a smaller upcoming-only spine.
- Freshness should be assessed as source freshness at the time each fixture's pre-kickoff snapshot was captured, with the historical capture timestamps and cutoff checked against that fixture's kickoff. A historical snapshot must not be mislabeled live-fresh; retain its snapshot generation and source timestamps explicitly.
- The current normal producer is not yet proven to implement this locked-cohort historical/future merge. Therefore the corrected N2 export has not been triggered; first implement and test the locked-period merge path, then run the exact 533-ID parity, JE:JH cache pull-through, OMI REBUILD, A:ET immutability, actual-results provenance and freshness-at-capture gates.


## Superseding release: N3 QA-passed workbook — 5 December 2026

The N2/N1 findings above describe the uploaded, pre-remediation workbook only. They are superseded for release status by N3.

**Published workbook:** `OMI Report 05 Dec 2026 N3.xlsx`  
**GitHub Actions:** [Run 47529464041 — SUCCESS](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47529464041) (31/31 job steps completed).  
**Artifact:** `OMI Report 05 Dec 2026 N3`, ID `15937150035`.  
**Downloaded XLSX SHA-256:** `1b9592318ab95af84d8ad30c7a81a572aaf05b2d311ab0f50752d6648ae78e5f`.

### Verified workbook state

- `Market Intelligence CURRENT`: A1:JN534 = 533 fixtures × 274 columns; exactly 533 unique Fixture IDs, 50 leagues and 39 league-season IDs, matching the locked 4–16 December 2026 period.
- Canonical `Market Intelligence`: 264 columns; protected A:ET cell-by-cell comparison passed. It remains unchanged.
- JE:JH: all four fields contain 487 numeric values each, 46 explicit unavailable statuses each, and zero blank cells. The 487 are the cache-admissible exact pre-kickoff records. The 46 exceptions comprise provider match-details failures / the changed-kickoff record which must not inherit stale data.
- The N3 workbook contains seven verified post-match result rows admitted in actual-results fields only. Exact fixture, match identity, date, league, provider kickoff, source status, result chronology and goal consistency are checked. No final score is used to alter pre-match inputs, form metrics, probabilities or predictions.

| Fixture ID | Match | Final score |
|---|---|---:|
| 8581489 | Guaraní – Sportivo Trinidense | 1–1 |
| 8759778 | Universitario – Sport Huancayo | 3–1 |
| 8553306 | JEF United – Kashima Antlers | 3–2 |
| 8553277 | Tokyo Verdy – Kyoto Sanga | 1–0 |
| 8553111 | Urawa Reds – Nagoya Grampus | 0–0 |
| 8553317 | Cerezo Osaka – Mito Hollyhock | 1–1 |
| 8553207 | V-Varen Nagasaki – Shimizu S-Pulse | 2–2 |

- `OMI REBUILD`: A1:JO534, 146,042 Fixture-ID lookup formulas. `OMI REBUILD QA`: 141 COMPLETE, 36 COMPLETE_WITH_EXCEPTIONS, 97 ALL_UNAVAILABLE; zero INCOMPLETE/PENDING_RETRIEVAL columns, zero unexplained blanks, 100% row accounting. **Do not confuse row accounting with usable data completeness.** The 97 all-unavailable columns remain a substantive gap pending source/method recovery.
- FootyStats team intelligence totals are unchanged: 41,574 field instances; 38,376 direct values; 3,198 explicit unavailable; zero unverified; zero denominator-unavailable (92.3% direct field coverage).
- API budget remains 317/500 used, 183 remaining. N3 required zero new provider requests.
- Report production state remains ANALYSIS ONLY: no exact-cohort authoritative Oracle V1.6 prediction ledger/certificate was admitted. V1.6 production logic was not modified. D:T/CB predictions, JI:JN research forecasts, AA:AC index, AG:AH risk, LTSS IR:JD and other source-absent fields remain unavailable for the reasons in section 5 above. Do not invent or re-label those values.
- A historical-snapshot requalification gate was added to preserve the exact 533 IDs and test every pre-match cutoff/retrieval before kickoff. It is not a claim of live freshness. The source blobs (including the actual-results CSV) are pinned and requalified.
- Exact actual-results source pin: `fixture_actuals_integrity.csv` blob `9862b88fd43678ecd2ba1e1b33d0220955d9dff7`. Actuals admission code: `scripts/master_omi_actuals.py`; builder maps only actual results; unit + exact-seven-fixture integration test passed in run 47529464041.
- One-off push trigger was removed after the export; manual historical reuse is retained behind an explicit `reuse_locked_snapshot` input and hash-pinned validation.
- Final repo main HEAD after release notes: `ff97caa077eb2de5eda34832c5a5ca8d9e59a45a`.

### Permanent next-cycle controls

1. Do not dispatch the normal upcoming-only producer to recreate this historical 4–16 Dec cohort; it filters past kickoffs and would drop fixture rows.
2. Do not alter the canonical 264-column sheet / protected A:ET; place new intelligence in the separate CURRENT surface or further append-only fields.
3. Do not spend/reset the 183 remaining API attempts without a new approved budget plan.
4. As fixtures complete, append new result admissions via the pinned/verified exact-ID actuals lane and publish a new versioned export. Keep actual results separate from pre-match evidence and prediction inputs.
5. Work the remaining 97 ALL_UNAVAILABLE columns upstream by recovering their named approved source or methodology, then rebuild and regression-test the same exact cohort. Do not mass-fill with proxies.

## 2026-12-05 follow-up — verified source-to-column mapping defects

Two existing source maps were missing in the current builder although the same exact fixture sources already existed:

- DP:DS (League Avg Home/Away/Total Goals (2Y Available), League Sample N (2Y Available)) now map from the same verified league_2y_* source fields used by HJ:HM. Mapper commit f973c497cf5b1bd2dabc8a624d06bef550964c50; regression test commit 2b0604d6c4b95ffdbda4ea6fbe811203e24c8040.
- CE (History Source Fixture IDs) now maps the five home Last-5 provider fixture IDs followed by the five away Last-5 IDs, semicolon-separated, matching historical Market Intelligence values against the Goal Intelligence sheet. It is emitted only when both five-match ID arrays pass the exact current form chronology/uniqueness gate. Mapper commit 7991079b687b507515ad9a866f9cd8576633b51e; regression test commit 24084d07721f04d1c827299c2166c24b9e085f00.

Status: code and regression tests are committed; tests and actual workbook export have not yet run on these commits. Current N3 file must not be described as incorporating them until a new successful manual export artifact is inspected. Workflow: .github/workflows/oracle-master-omi-excel.yml, with reuse_locked_snapshot=true for exact 4–16 Dec 2026 source reuse and no provider refresh.

Definition conflict requiring user decision: D (BTTS Yes) comment defines an empirical historical BTTS percentage; the LLM Data Dictionary calls it an Oracle V1.6 probability. Keep blocked until Nolan confirms the intended meaning.

## 2026-12-05 — CURRENT D BTTS empirical resolution

Nolan confirmed CURRENT D must follow its heading comment and contain empirical FootyStats BTTS history, not Oracle V1.6 probability. The N3 `Market Intelligence CURRENT` D1 comment explicitly defines a percentage of qualifying historical matches in which both teams scored; empirical evidence, not a guaranteed outcome probability.

Implemented in the current mapper/builder: `D = (Home_BTTS_% × Home_matches_played + Away_BTTS_% × Away_matches_played) / (Home_matches_played + Away_matches_played)`. For each side, source keys must be `seasonBTTSPercentage_overall` and `seasonMatchesPlayed_overall`, with DIRECT_PROVIDER status, exact team ID, percentage bounds, positive integer denominator and source cutoff/retrieval timestamps strictly before kickoff. Any failed gate returns an explicit unavailable reason.

Exact 4–16 December 2026 source audit: 533/533 direct Home BTTS values; 533/533 direct Away BTTS values; 533/533 Home matches-played denominators; 533/533 Away denominators; all identity, range and pre-kickoff checks jointly pass for 533/533 fixtures. Source blob `8aef620b1a6b1f236d45c49eef11b7f4ffabcd95`. No provider API calls or credits used. Empirical D outputs range 29.96296–88.88889%, cohort mean 55.19410%.

The current builder excludes D from V1.6 forecast headers, production alias assignment and NO_BET forecast handling. It adds a separate CURRENT-specific BTTS row to `LLM Data Dictionary`, leaving the locked historical canonical D dictionary entry unchanged. Existing GL is still the unweighted mean of the two team rates; D is the denominator-weighted pooled figure and is intentionally distinct.

Final CI: [Oracle Locked Snapshot Alignment Tests run 47534823451](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47534823451) SUCCESS; mapping suite 23 tests passed (one workflow-workbook-dependent skip), including the D weighted formula, invalid source-key rejection and builder lane assertions. [FootyStats Match Potential Cache Regression run 47534823462](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/47534823462) SUCCESS.

**Export not yet materialised:** uploaded N3 workbook has not been modified and still has blocked D values. Run `.github/workflows/oracle-master-omi-excel.yml` with `reuse_locked_snapshot=true` to rebuild exact 533-fixture period without paid provider refresh; verify 533 numeric D values and OMI REBUILD pull-through from the generated artifact before release sign-off.
