import unittest
from datetime import datetime, timezone

from scripts.omi_report_naming import next_omi_report_label


class OmiReportNamingTests(unittest.TestCase):
    def evidence(self):
        sha = "a" * 64
        build = {"status": "PASS", "workbook_sha256": sha, "report_period_id": "OMI-X"}
        gate = {"status": "PASS", "completion_percent": 100, "production_ready": True,
                "report_period_id": "OMI-X"}
        qa = {"status": "PASS", "completion_percent": 100, "workbook_sha256": sha,
              "report_period_id": "OMI-X"}
        return build, gate, qa

    def test_next_daily_sequence_uses_sast_calendar_day(self):
        build, gate, qa = self.evidence()
        label = next_omi_report_label(
            generated_at=datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc),
            existing_artifact_names=[
                "OMI Report 28 Nov 2026 N1",
                "OMI Report 28 Nov 2026 N2.xlsx",
                "OMI Report 28 Nov 2026 N4",
                "OMI Report 27 Nov 2026 N9",
            ],
            build_status=build, final_gate=gate, independent_qa=qa,
        )
        self.assertEqual(label, "OMI Report 28 Nov 2026 N5")

    def test_utc_timestamp_near_midnight_uses_johannesburg_date(self):
        build, gate, qa = self.evidence()
        label = next_omi_report_label(
            generated_at=datetime(2026, 11, 28, 22, 30, tzinfo=timezone.utc),
            existing_artifact_names=[],
            build_status=build, final_gate=gate, independent_qa=qa,
        )
        self.assertEqual(label, "OMI Report 29 Nov 2026 N1")

    def test_blocked_or_sub_100_gate_does_not_consume_number(self):
        build, gate, qa = self.evidence()
        gate["status"] = "BLOCKED_FAIL_CLOSED"
        gate["completion_percent"] = 90
        with self.assertRaisesRegex(ValueError, "final gate"):
            next_omi_report_label(
                generated_at=datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc),
                existing_artifact_names=[], build_status=build,
                final_gate=gate, independent_qa=qa,
            )

    def test_independent_qa_must_match_exact_workbook_binary(self):
        build, gate, qa = self.evidence()
        qa["workbook_sha256"] = "b" * 64
        with self.assertRaisesRegex(ValueError, "does not match"):
            next_omi_report_label(
                generated_at=datetime(2026, 11, 28, 12, 0, tzinfo=timezone.utc),
                existing_artifact_names=[], build_status=build,
                final_gate=gate, independent_qa=qa,
            )

    def test_naive_datetime_is_rejected(self):
        build, gate, qa = self.evidence()
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            next_omi_report_label(
                generated_at=datetime(2026, 11, 28, 12, 0),
                existing_artifact_names=[], build_status=build,
                final_gate=gate, independent_qa=qa,
            )


if __name__ == "__main__":
    unittest.main()
