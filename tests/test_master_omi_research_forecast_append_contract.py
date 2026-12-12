import json
import unittest
from pathlib import Path

from scripts.master_omi_research_forecast_fields import (
    HEADINGS,
    _derive_from_scoreline_matrix,
    _unavailable,
)


ROOT = Path(__file__).resolve().parents[1]

from scripts.master_omi_excel_values import excel_cell_value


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
        self.assertIn('"v1_append_columns":10,"research_forecast_append_columns":6,"supplemental_append_columns":14',text)
        self.assertIn('"current_surface_extent":"A:KB"',text)

    def test_builder_includes_research_and_league_evidence_tabs(self):
        text=(ROOT/"scripts/build_master_omi_current.py").read_text()
        self.assertIn('"Research Forecast QA"',text)
        self.assertIn('"Backtest Evidence"',text)
        self.assertIn('"TFSI League Backtest"',text)
        self.assertIn('"TFSI Strength Bands"',text)
        self.assertIn('per_league_holdout',text)
        self.assertIn('holdout_strength_difference_bands',text)

    def test_backtest_snapshot_has_tfsi_paired_holdout_comparison(self):
        snap=ROOT/"reports/master_omi/research_backtest_snapshot.json"
        data=json.loads(snap.read_text())
        tfsi=next(x for x in data["experiments"] if x["experiment"]=="TFSI_V1.0_CHRONOLOGICAL_BACKTEST")
        self.assertEqual(tfsi["status"],"RESEARCH_ONLY_BACKTESTED_NOT_PROMOTED")
        self.assertEqual(len(tfsi.get("per_league_holdout",[])),23)
        self.assertEqual(len(tfsi.get("holdout_strength_difference_bands",[])),8)
        self.assertGreater(tfsi["metrics"]["paired_directional_mcnemar_exact_p"],0)
        self.assertLess(tfsi["metrics"]["paired_directional_mcnemar_exact_p"],0.05)


class TestExcelEvidenceCellValues(unittest.TestCase):
    def test_structured_confidence_intervals_are_serialized_as_json(self):
        value=[0.8616047388260636,3.8233710285406572]
        self.assertEqual(
            excel_cell_value(value),
            "[0.8616047388260636,3.8233710285406572]",
        )

    def test_mappings_are_serialized_deterministically(self):
        self.assertEqual(
            excel_cell_value({"upper": 3.8, "lower": 0.8}),
            '{"lower":0.8,"upper":3.8}',
        )

    def test_excel_scalars_keep_native_types(self):
        self.assertEqual(excel_cell_value(123),123)
        self.assertEqual(excel_cell_value(12.5),12.5)
        self.assertIs(excel_cell_value(None),None)
        self.assertIs(excel_cell_value(True),True)


if __name__=="__main__":
    unittest.main()
