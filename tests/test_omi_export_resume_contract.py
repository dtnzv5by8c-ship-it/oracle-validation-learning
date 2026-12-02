import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/oracle-public-omi-export-resume.yml"


class OMIExportResumeContractTests(unittest.TestCase):
    def test_resume_requires_a_specific_final_gate_run(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", text)
        self.assertIn("final_gate_run_id:", text)
        self.assertIn("required: true", text)
        self.assertIn('gate_run.get("name")!="Oracle Public Final Gate Audit"', text)

    def test_resume_fails_closed_on_gate_and_generation_mismatch(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        for required in (
            'summary.get("status")=="READY_FOR_EXPORT"',
            'summary.get("phase")=="PRE_EXPORT"',
            'summary.get("pre_export_gate_pass") is True',
            'summary.get("export_allowed") is True',
            'summary.get("blockers")==[]',
            'summary.get("final_release_certified") is False',
            'manifest.get("governed_leagues")!=50',
            'spine_sha!=summary.get("rolling_spine_sha256")',
            'id_sha!=summary.get("fixture_id_set_sha256")',
            'set(team_ids)!=set(spine_ids)',
            'set(intelligence_ids)!=set(spine_ids)',
        ):
            self.assertIn(required, text)

    def test_resume_dispatches_only_excel_export_not_provider_stages(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn('oracle-master-omi-excel.yml/dispatches', text)
        self.assertNotIn('oracle-public-fixture-reconciliation.yml/dispatches', text)
        self.assertNotIn('oracle-public-current-footystats-fixture-intelligence.yml/dispatches', text)
        self.assertIn('group: oracle-public-current-cohort-coordinator', text)


if __name__ == "__main__":
    unittest.main()
