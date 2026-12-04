import json
import unittest
from pathlib import Path

from scripts.master_omi_research_forecast_fields import (
    HEADINGS,
    _derive_from_scoreline_matrix,
    _unavailable,
)


ROOT = Path(__file__).resolve().parents[1]


class TestResearchForecastAppendContract(unittest.TestCase):
    def test_canonical_schema_remains_264_columns(self):
        schema=json.loads((ROOT/"docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        self.assertEqual(schema["market_intelligence_columns"],264)
        self.assertEqual(len(schema["headers"]),264)

    def test_six_research_fields_append_after_existing_je_jh(self):
        ext=json.loads((ROOT/"docs/master_omi/CURRENT_MI_APPEND_V1.json").read_text())
        self.assertEqual(ext["base_columns"],264)
        self.assertEqual(ext["append_start_column"],"JE")
        self.assertEqual(ext["append_end_column"],"JN")
        self.assertEqual(len(ext["headers"]),10)
        self.assertEqual(ext["headers"][4:],list(HEADINGS))
        self.assertTrue(ext["append_only"])

    def test_all_six_have_explicit_unavailable_fallback(self):
        vals=_unavailable("UNAVAILABLE: TEST")
        self.assertEqual(tuple(vals),HEADINGS)
        self.assertEqual(set(vals.values()),{"UNAVAILABLE: TEST"})

    def test_forecasts_are_derived_from_one_joint_scoreline_distribution(self):
        matrix=[
            [0.20,0.10,0.05,0.00],
            [0.25,0.10,0.00,0.00],
            [0.10,0.05,0.05,0.00],
            [0.05,0.03,0.02,0.00],
        ]
        result=_derive_from_scoreline_matrix(matrix)
        self.assertIsNotNone(result)
        self.assertAlmostEqual(result["probability_mass"],1.0,places=8)
        self.assertIn(result[HEADINGS[2]],{"HOME_WIN","DRAW","AWAY_WIN"})
        self.assertIn(result[HEADINGS[4]],{"LOW","HIGH"})
        self.assertGreaterEqual(result[HEADINGS[1]],0.0)
        self.assertLessEqual(result[HEADINGS[1]],100.0)
        self.assertGreaterEqual(result[HEADINGS[3]],0.0)
        self.assertLessEqual(result[HEADINGS[3]],100.0)
        self.assertGreaterEqual(result[HEADINGS[5]],0.0)
        self.assertLessEqual(result[HEADINGS[5]],100.0)

    def test_invalid_probability_mass_is_rejected(self):
        self.assertIsNone(_derive_from_scoreline_matrix([[0.5,0.0],[0.0,0.2]]))

    def test_builder_calls_admission_gated_mapper(self):
        text=(ROOT/"scripts/build_master_omi_current.py").read_text()
        self.assertIn("research_six_field_fields(",text)
        self.assertIn('"append_end_column") != "JN"',text)
        self.assertIn('"append_columns":10,"research_forecast_append_columns":6',text)


if __name__=="__main__":
    unittest.main()
