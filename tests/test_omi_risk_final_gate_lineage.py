from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"


class OmiRiskFinalGateLineageTests(unittest.TestCase):
    def test_risk_reconciliation_runs_after_successful_v16_integration(self):
        risk = (WF / "oracle-public-risk-coverage-reconciliation.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", risk)
        self.assertNotIn("workflow_run:", risk)
        self.assertNotIn("schedule:", risk)
        self.assertNotIn("push:", risk)
        coordinator=(WF / "oracle-public-current-cohort-pipeline.yml").read_text(encoding="utf-8")
        self.assertLess(
            coordinator.index("oracle-public-v1-6-fixture-integration-v2.yml"),
            coordinator.index("oracle-public-risk-coverage-reconciliation.yml")
        )
        self.assertIn("concurrency:", risk)

    def test_risk_summary_persists_same_generation_identity(self):
        risk = (WF / "oracle-public-risk-coverage-reconciliation.yml").read_text(encoding="utf-8")
        for token in (
            "rolling_spine_sha256",
            "fixture_id_set_sha256",
            "report_period_id",
            "source_generated_utc",
            "v1_6_run_id",
            "footystats_run_id",
            '"status":"PASS" if not blockers else "BLOCKED"',
        ):
            self.assertIn(token, risk)
        self.assertIn("RECONCILIATION_FIXTURE_SET_OR_ROW_MISMATCH", risk)

    def test_final_gate_runs_after_risk_and_checks_same_generation(self):
        gate = (WF / "oracle-public-final-gate-audit.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", gate)
        self.assertNotIn("workflow_run:", gate)
        self.assertNotIn("schedule:", gate)
        self.assertNotIn("push:", gate)
        coordinator=(WF / "oracle-public-current-cohort-pipeline.yml").read_text(encoding="utf-8")
        self.assertLess(
            coordinator.index("oracle-public-risk-coverage-reconciliation.yml"),
            coordinator.index("oracle-public-final-gate-audit.yml")
        )
        for token in (
            "RISK_COVERAGE_GENERATION_MISMATCH",
            "risk.get('rolling_spine_sha256') == spine_sha",
            "risk.get('fixture_id_set_sha256') == fixture_id_set_sha",
            "risk.get('report_period_id') == manifest.get('report_period_id')",
            "risk.get('production_readiness') != 'READY_FOR_FINAL_ASSEMBLY'",
            "v16.get('rolling_spine_sha256') != spine_sha",
            "fs.get('rolling_spine_sha256') != spine_sha",
        ):
            self.assertIn(token, gate)
        self.assertNotIn("risk.get('status') not in ('PASS','READY')", gate)

    def test_workflow_run_resolution_is_main_branch_scoped(self):
        risk = (WF / "oracle-public-risk-coverage-reconciliation.yml").read_text(encoding="utf-8")
        gate = (WF / "oracle-public-final-gate-audit.yml").read_text(encoding="utf-8")
        self.assertIn("actions/runs?per_page=100&branch=main", risk)
        self.assertIn("runs?per_page=20&branch=main", gate)


if __name__ == "__main__":
    unittest.main()
