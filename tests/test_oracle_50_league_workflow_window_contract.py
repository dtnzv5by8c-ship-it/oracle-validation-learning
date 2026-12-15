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

    def test_active_run_scope_is_48_selected_from_50_entitled_slots(self):
        self.assertIn('period.get("provider_selected_leagues")!=48', self.source)
        self.assertIn('period.get("provider_selection_mode")!="chosen_leagues_only"', self.source)
        self.assertIn('period.get("deferred_provider_league_slots")!=2', self.source)
        config = (ROOT / "config" / "master_omi_reporting_period.json").read_text(encoding="utf-8")
        self.assertIn('"governed_leagues": 50', config)
        self.assertIn('"provider_selected_leagues": 48', config)
        self.assertIn('"deferred_provider_league_slots": 2', config)

    def test_explicit_dates_are_canonical_and_bounded(self):
        self.assertIn("start.isoformat()!=start_text or end.isoformat()!=end_text", self.source)
        self.assertIn("(end-start).days > 14", self.source)
        self.assertIn("report_start_date", self.source)
        self.assertIn("report_end_date", self.source)

    def test_exact_provider_fixtures_are_appended_to_the_cohort_before_lane_split(self):
        build_block = self.source.split("cohort_spine=[]", 1)[1].split("capture_reference_utc=", 1)[0]
        self.assertIn("cohort_spine.append({", build_block)
        self.assertNotIn("\n              spine.append({", build_block)
        self.assertIn("zip(cohort_spine,cohort_fixtures)", self.source)

    def test_producer_preserves_historical_and_future_lanes_without_postkickoff_features(self):
        self.assertIn("classify_temporal_lane", self.source)
        self.assertIn("HISTORICAL_ACTUALS_ONLY", self.source)
        self.assertIn("PREMATCH_CAPTURED_BEFORE_KICKOFF", self.source)
        self.assertIn("UNAVAILABLE_NO_PREMATCH_CAPTURE_AFTER_KICKOFF", self.source)
        self.assertIn("governed_50league_reporting_cohort.csv", self.source)
        self.assertIn('"post_kickoff_data_used_as_prematch":False', self.source)
        self.assertNotIn("if kickoff_ts <= now.timestamp():", self.source)

    def test_manifest_fixture_dates_must_match_the_locked_window(self):
        self.assertIn('manifest.get("window_start")==control.get("report_start_date")', self.source)
        self.assertIn('manifest.get("window_end")==control.get("report_end_date")', self.source)
        self.assertIn("persisted fixture dates outside locked OMI reporting period", self.source)

    def test_no_stale_november_window_is_hardcoded(self):
        self.assertNotIn("2026-11-07", self.source)
        self.assertNotIn("2026-11-21", self.source)


if __name__ == "__main__":
    unittest.main()
