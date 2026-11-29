from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"


class OmiPipelineOrchestrationTests(unittest.TestCase):
    def read(self, name):
        return (WF / name).read_text(encoding="utf-8")

    def test_only_coordinator_has_hourly_schedule(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        producer = self.read("oracle-50league-upcoming-mi-build.yml")
        self.assertIn('cron: "15 * * * *"', coordinator)
        self.assertNotIn("schedule:", producer)

    def test_coordinator_runs_stages_in_required_order(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        stages = [
            '("oracle-50league-upcoming-mi-build.yml","Locked-Period 50-League Producer",60)',
            '("oracle-public-fixture-reconciliation.yml","Current Fixture-ID Reconciliation",25)',
            '("oracle-public-current-footystats-fixture-intelligence.yml","Current FootyStats Market Intelligence",65)',
            '("oracle-public-v1-6-fixture-integration-v2.yml","V1.6 Fixture Integration Audit",25)',
        ]
        positions = [coordinator.index(x) for x in stages]
        self.assertEqual(positions, sorted(positions))

    def test_children_are_dispatch_only_and_have_no_independent_schedule(self):
        for name in (
            "oracle-50league-upcoming-mi-build.yml",
            "oracle-public-fixture-reconciliation.yml",
            "oracle-public-current-footystats-fixture-intelligence.yml",
            "oracle-public-v1-6-fixture-integration-v2.yml",
        ):
            content = self.read(name)
            self.assertIn("workflow_dispatch:", content, name)
            self.assertNotIn("workflow_run:", content, name)
            self.assertNotIn("schedule:", content, name)

    def test_locked_period_is_not_replaced_by_lookahead_days(self):
        producer = self.read("oracle-50league-upcoming-mi-build.yml")
        self.assertNotIn("LOOKAHEAD_DAYS", producer)
        self.assertIn("master_omi_reporting_period.json", producer)
        self.assertIn("report_start_date", producer)
        self.assertIn("report_end_date", producer)

    def test_private_current_data_workflow_is_explicitly_disabled(self):
        legacy = self.read("oracle-public-current-data.yml")
        self.assertIn("DISABLED (Private Dependency)", legacy)
        self.assertIn("Fail closed", legacy)
        self.assertNotIn("git clone", legacy)


if __name__ == "__main__":
    unittest.main()
