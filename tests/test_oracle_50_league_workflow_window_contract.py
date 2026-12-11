from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "oracle-50-league-live-fixture-source-validation.yml"


class LiveFixtureWorkflowWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORKFLOW.read_text(encoding="utf-8")

    def test_manual_window_inputs_are_required(self):
        self.assertIn("workflow_dispatch:", self.source)
        for field in ("window_start", "window_end"):
            self.assertIn(field + ":", self.source)
        self.assertGreaterEqual(self.source.count("required: true"), 2)

    def test_workflow_checks_out_authoritative_main_period_config(self):
        self.assertIn("ref: main", self.source)
        self.assertIn("path: control-plane", self.source)
        self.assertIn(
            "REPORT_PERIOD_CONFIG: control-plane/config/master_omi_reporting_period.json",
            self.source,
        )

    def test_explicit_dispatch_dates_are_passed_to_validator(self):
        self.assertIn("WINDOW_START:", self.source)
        self.assertIn("WINDOW_END:", self.source)
        self.assertIn("inputs.window_start", self.source)
        self.assertIn("inputs.window_end", self.source)

    def test_window_contract_tests_run_before_provider_validation(self):
        contract_test = self.source.index("test_oracle_50_league_window_contract.py")
        provider_validation = self.source.index("Validate 50 governed league fixture sources")
        self.assertLess(contract_test, provider_validation)

    def test_no_stale_november_window_is_hardcoded(self):
        self.assertNotIn("2026-11-07", self.source)
        self.assertNotIn("2026-11-21", self.source)


if __name__ == "__main__":
    unittest.main()
