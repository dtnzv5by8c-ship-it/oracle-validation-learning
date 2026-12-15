from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "oracle-50league-upcoming-mi-build.yml"


class LiveFixtureWorkflowWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORKFLOW.read_text(encoding="utf-8")

    def test_manual_window_inputs_are_required(self):
        self.assertIn("workflow_dispatch:", self.source)
        for field in ("report_start_date", "report_end_date"):
            self.assertIn(field + ":", self.source)
            self.assertIn("required: true", self.source)

    def test_workflow_reads_but_never_rewrites_the_authoritative_reporting_period_lock(self):
        self.assertIn("config/master_omi_reporting_period.json", self.source)
        self.assertIn("period=json.loads(period_path.read_text", self.source)
        self.assertIn('period.get("status")!="LOCKED"', self.source)
        self.assertIn("expected_period_id=f\"OMI-{start.isoformat()}_{end.isoformat()}\"", self.source)
        self.assertIn('period.get("fixture_cohort_status")!="NOT_GENERATED_FOR_THIS_WINDOW"', self.source)
        self.assertIn('period.get("provider_dispatch_allowed") is not True', self.source)
        self.assertNotIn("period_path.write_text", self.source)
        period_lock_section = self.source.split("period_path=", 1)[1].split("selected_ids=", 1)[0]
        self.assertNotIn('"budget_reservation_id":reservation_id', period_lock_section)
        self.assertNotIn('"coordinator_run_id":coordinator_run_id', period_lock_section)

    def test_explicit_dates_are_canonical_and_bounded(self):
        self.assertIn("start.isoformat()!=start_text or end.isoformat()!=end_text", self.source)
        self.assertIn("(end-start).days > 14", self.source)
        self.assertIn("report_start_date", self.source)
        self.assertIn("report_end_date", self.source)

    def test_producer_is_upcoming_only_and_does_not_claim_past_fixture_coverage(self):
        self.assertIn("from scripts.oracle_upcoming_spine import filter_future_spine", self.source)
        self.assertIn("filter_future_spine", self.source)
        self.assertIn("persisted upcoming spine contains past/non-future kickoff", self.source)
        # Historical actuals and their original pre-match captures must be supplied
        # through a separate lane; this producer cannot stand in for that lane.
        self.assertNotIn("historical_actuals_lane", self.source)

    def test_past_fixtures_are_captured_separately_from_the_future_spine(self):
        self.assertIn("period_fixtures=[]", self.source)
        self.assertIn("period_fixtures.append(m)", self.source)
        self.assertIn("kickoff_ts <= now.timestamp()", self.source)
        self.assertIn("filter_future_spine(spine,snap_dt)", self.source)
        self.assertIn('history_csv=history_dir/"period_historical_fixture_candidates.csv"', self.source)
        self.assertIn("period_historical_fixture_candidates_manifest.json", self.source)
        self.assertIn('"pre_match_features_included":False', self.source)
        self.assertIn("historical_candidate_rows", self.source)
        self.assertIn("FAIL-CLOSED: elapsed dates exist in the locked reporting period but no historical fixture candidates were returned", self.source)
        self.assertIn("recovery/fixtures/current/historical/period_historical_fixture_candidates.csv", self.source)
        self.assertIn("recovery/fixtures/current/historical/period_historical_fixture_candidates_manifest.json", self.source)

    def test_manifest_fixture_dates_must_match_the_locked_window(self):
        self.assertIn('manifest.get("window_start")==control.get("report_start_date")', self.source)
        self.assertIn('manifest.get("window_end")==control.get("report_end_date")', self.source)
        self.assertIn("persisted fixture dates outside locked OMI reporting period", self.source)

    def test_no_stale_november_window_is_hardcoded(self):
        self.assertNotIn("2026-11-07", self.source)
        self.assertNotIn("2026-11-21", self.source)


if __name__ == "__main__":
    unittest.main()
