import unittest
from pathlib import Path
from research.six_field_forecasting.current_fields import HEADINGS, research_six_field_fields

class SixFieldCurrentMappingTests(unittest.TestCase):
    def test_exact_six_headings_and_order(self):
        self.assertEqual(HEADINGS, (
            "Research Predicted Total Goals",
            "Research Total Goals Probability %",
            "Research Predicted Match Outcome",
            "Research Match Outcome Probability %",
            "Research Scoring Profile",
            "Research Scoring Profile Probability %",
        ))

    def test_missing_sidecar_fails_closed_with_explicit_statuses(self):
        out=research_six_field_fields(
            {"fixture_id":"fixture-that-cannot-exist"},
            {"report_period_id":"OMI-TEST"},
            "spine",
            "ids",
        )
        self.assertEqual(set(out),set(HEADINGS))
        self.assertTrue(all(isinstance(v,str) and v.startswith("UNAVAILABLE") for v in out.values()))

if __name__=="__main__":
    unittest.main()
