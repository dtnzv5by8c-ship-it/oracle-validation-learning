import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_oracle_50_league_live_fixture_sources.py"
SPEC = importlib.util.spec_from_file_location("oracle_live_source_validator", SCRIPT)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ReportingWindowContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.config_path = Path(self.tmp.name) / "period.json"
        self.config = {
            "status": "LOCKED",
            "report_start_date": "2026-12-04",
            "report_end_date": "2026-12-16",
            "period_id": "OMI-2026-12-04_2026-12-16",
        }
        self.write_config()

    def tearDown(self):
        self.tmp.cleanup()

    def write_config(self):
        self.config_path.write_text(json.dumps(self.config), encoding="utf-8")

    def test_schedule_uses_locked_report_config(self):
        result = VALIDATOR.resolve_reporting_window(self.config_path)
        self.assertEqual(result["window_start"], "2026-12-04")
        self.assertEqual(result["window_end"], "2026-12-16")
        self.assertEqual(result["report_period_id"], "OMI-2026-12-04_2026-12-16")
        self.assertEqual(result["window_source"], "LOCKED_REPORT_PERIOD_CONFIG")

    def test_dispatch_accepts_exact_locked_dates(self):
        result = VALIDATOR.resolve_reporting_window(self.config_path, "2026-12-04", "2026-12-16")
        self.assertEqual(result["window_source"], "WORKFLOW_DISPATCH_INPUTS")

    def test_dispatch_rejects_different_cohort(self):
        with self.assertRaisesRegex(ValueError, "DISPATCH_WINDOW_DOES_NOT_MATCH_LOCKED_REPORT_PERIOD"):
            VALIDATOR.resolve_reporting_window(self.config_path, "2026-11-07", "2026-11-21")

    def test_dispatch_rejects_half_supplied_window(self):
        with self.assertRaisesRegex(ValueError, "DISPATCH_WINDOW_REQUIRES_BOTH_DATES"):
            VALIDATOR.resolve_reporting_window(self.config_path, "2026-12-04", "")

    def test_config_rejects_reversed_window(self):
        self.config["report_start_date"] = "2026-12-16"
        self.config["report_end_date"] = "2026-12-04"
        self.write_config()
        with self.assertRaisesRegex(ValueError, "REPORT_PERIOD_CONFIG_WINDOW_REVERSED"):
            VALIDATOR.resolve_reporting_window(self.config_path)

    def test_config_must_be_locked(self):
        self.config["status"] = "DRAFT"
        self.write_config()
        with self.assertRaisesRegex(ValueError, "REPORT_PERIOD_CONFIG_NOT_LOCKED"):
            VALIDATOR.resolve_reporting_window(self.config_path)


if __name__ == "__main__":
    unittest.main()
