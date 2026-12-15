# Project Oracle — FootyStats Hobby Subscription Recalibration

**Date:** 15 December 2026  
**Repository baseline for this checkpoint:** `1194875c1e92a7232ec8f0ae81e784faa8112ec9`  
**Reporting period:** `OMI-2026-12-11_2026-12-23` (11–23 December 2026 UTC inclusive)  
**Governed entitlement ceiling:** 50 leagues  
**Active account selection this cycle:** 48 selected leagues; two available slots deferred at Nolan's direction  
**Provider:** FootyStats only; OpenFoot retired

## 1. Subscription evidence

A redacted FootyStats API Settings screenshot supplied on 15 December 2026 confirms:
- Active package: **Hobby Package**.
- Account request allowance: **1,800 requests per hour**.
- League selector: **48 out of 50 selected**.
- Active API key shown as present, but redacted and not collected.

The account-side 1,800/hour limit is recorded as verified in the dedicated shared ledger.

Nolan explicitly approved proceeding with the 48 leagues already selected. The other two Hobby selection slots are deferred; they are **not a blocker** for this reporting cycle and must not be represented as covered. No additional leagues should be selected or inferred now.

## 2. Oracle quota policy — unchanged

| Control | Project Oracle setting |
|---|---:|
| Verified account-side Hobby allowance | **1,800 requests/hour** |
| Oracle hard ceiling | **1,500 actual HTTP attempts per rolling 60 minutes** |
| Oracle operating target | **1,350 attempts per rolling 60 minutes** |
| Protected reserve | **150 attempts** |
| Current active provider selection | **48 selected leagues** |
| Deferred account slots | **2** |

The effective Oracle hard capacity is `min(1,500, 1,800) = 1,500`. The operating target remains 1,350 before subtracting verified provider-side usage, recorded Oracle attempts and active reservations.

**No increase to Oracle's 1,500 hard ceiling is approved. Do not change the 1,350 target or 150 reserve. Do not replace dynamic reservations with a fixed 1,350-per-run allowance.**

## 3. Producer and downstream recalibration

The locked reporting configuration distinguishes:
- `governed_leagues=50`: the broader entitlement/governance ceiling;
- `provider_selected_leagues=48`: the active account selection this cycle;
- `deferred_provider_league_slots=2`: explicitly deferred, not covered;
- `provider_selection_mode=chosen_leagues_only`.

The fixture scope is 11–23 December 2026 UTC inclusive, drawn only from the 48 leagues currently selected in the Hobby account.

The producer:
- Removed the hard-coded 50-season ID allowlist.
- Calls FootyStats `league-list` with `chosen_leagues_only=true`.
- Verifies the returned selected-competition count equals 48 before fixture ingestion.
- Derives exact provider season IDs from the returned account catalogue.
- Fails closed on a mismatch and never substitutes unselected competitions.
- Records selected league names and a catalogue hash in the build manifest.
- Captures FootyStats `request_limit`, `request_remaining` and `request_reset_message` response metadata on authorised requests, without logging credentials or full request URLs.

A shared fail-closed manifest validator now checks the same selected-48 scope against the locked reporting config in:
- fixture reconciliation and actuals;
- current FootyStats Match Potential / Market Intelligence;
- Recent Form and H2H;
- V1.6 fixture integration and risk coverage;
- final release gate, Excel export and export-resume.

This prevents a generation from passing only because it has `governed_leagues=50`; the active 48 selected leagues must also be evidenced. The two deferred selections are not claimed as covered.

Official FootyStats documentation confirms that `chosen_leagues_only=true` limits the league-list response to leagues selected in the account: https://footystats.org/api/documentations/league-list.

## 4. Shared quota controller and CI evidence

The shared controller code is merged:
- PR #101/#102: durable rolling-hour ledger, atomic parent/child reservations, common FootyStats HTTP client, attempt accounting, settlement and crash leases.
- PR #104: separate historical actual-results and future pre-match lanes.
- PR #105: preserves provider-side allowance above Oracle's internal cap.
- PR #106: repository-wide provider caller / secret bypass audit.

The latest complete offline validation is:
- [FootyStats Request Budget Contract run 49550844078](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/49550844078) — **PASS**.
- Repository-wide direct-caller/bypass audit — PASS.
- Request-budget contract — PASS.
- Locked 11–23 December / 48-selected scope contract — PASS.
- Upstream/downstream active-scope regression across reconciliation, actuals, MI, Recent Form, H2H, V1.6 integration, risk and Excel release consumers — PASS.

These are offline checks and made **zero FootyStats API requests**.

**Additional controller validation — 15 December 2026:** [FootyStats Shared Budget Controller Offline Tests run 49554520724](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/49554520724), attempt 2, passed. It fetched and validated the durable ledger, verified fail-closed state, compiled the shared controller, and passed the full durable reservation/recovery unit suite. The first attempt caught an invalid integrity seal after the selected-scope metadata edit; the canonical SHA-256 seal was corrected and the second attempt passed. No provider API requests were made.

The current ledger remains `NOT_CERTIFIED`: account-side Hobby limit 1,800/hour is verified; active selection is recorded as `APPROVED_48_ACTIVE_2_DEFERRED`; provider rolling-60-minute usage baseline remains unverified; provider dispatch remains blocked. Latest ledger reseal commit: `7ceef12f653397669ba5209b7a086aac56f5d6c1`.

**Post-reseal controller CI — 15 December 2026:** [Run 49555586787](https://github.com/dtnzv5by8c-ship-it/oracle-validation-learning/actions/runs/49555586787) passed after the current ledger was resealed. The controller workflow now validates both `NOT_CERTIFIED` and `ACTIVE` states: it requires the provider baseline and dispatch permission to remain absent while blocked, and requires fresh baseline plus all activation evidence before accepting ACTIVE. This prevents the controller CI itself from failing when the ledger is legitimately activated. No provider API requests were made.



## 5. Remaining quota certification blocker

The dedicated ledger branch is `budget/footystats-global-ledger`.

Current ledger evidence:
- Provider account hourly limit: **1,800; verified from Nolan's screenshot**.
- Provider-side rolling-60-minute usage baseline: **missing / unverified**.
- Internal ledger events: 0 recorded (not evidence of zero provider-side usage).
- Active reservations: 0.
- Ledger status: **NOT_CERTIFIED**.

The screenshot shows the account limit, but not actual requests used over the preceding rolling 60 minutes. FootyStats' sample response includes `request_limit`, `request_remaining` and `request_reset_message`; the example message says the request limit is refreshed every hour. This is useful telemetry, but it does not on its own prove the precise prior rolling-60-minute usage required by Oracle's stricter controller. Do not treat a sample response or empty internal ledger as a substitute for a verified baseline.

**Dispatch remains BLOCKED.** Keep the provider guard OFF and `provider_dispatch_allowed=false`. Do not run the one-click pipeline, child workflow, manual provider script or scheduled provider task until the usage baseline (or written provider clarification establishing an equivalent trustworthy method) is recorded and independent controller activation sign-off is complete.

## 6. Reporting and workbook release sequence

After quota certification:
1. Authorise the locked `OMI-2026-12-11_2026-12-23` period and 48 selected leagues.
2. Run only the one-click public pipeline.
3. Generate a new exact fixture cohort; do not reuse the old 533-row 4–16 December or incompatible 565-row generation.
4. Reconcile exact Fixture IDs, ordered teams, league-season IDs and kickoff timestamps.
5. Keep historical actual results separate from future pre-match intelligence; never use post-kickoff retrievals to manufacture pre-match features.
6. Build and independently QA the actual XLSX, including current intelligence coverage, source freshness, formula caches, native numeric types, worksheet protection and canonical-sheet immutability.
7. Restore Builder, Signal and Artifact QA schedules only after release gates pass.

## 7. Workbook and model controls

- Preserve canonical workbook schema, formulas, cell references and existing Market Intelligence columns.
- Keep the 11–23 December UTC reporting window fixed.
- Keep 48 active provider selections distinct from the 50-league entitlement ceiling.
- Missing provider fields remain explicitly unavailable; never fabricate or zero-fill.
- No change to Oracle V1.6 production logic, probabilities, thresholds, calibration or betting eligibility.
- Use cached/delta refreshes through the shared controller; count all pages, retries, failed requests, timeouts and HTTP 429s.
- Keep the three Project Oracle automations paused until quota certification and workbook QA are complete.
