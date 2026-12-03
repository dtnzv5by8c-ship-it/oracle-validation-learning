import unittest
import numpy as np
import pandas as pd

from research.six_field_forecasting.build_split_preserving_h2h_challenger import (
    evaluate,
    scoreline_matrix,
    summarize_matrix,
    to_records,
)


class SplitPreservingH2HTests(unittest.TestCase):
    def test_directional_temperature_preserves_total_distribution(self):
        base = scoreline_matrix(2.65, 0.58, gamma_split=1.0)
        sharpened = scoreline_matrix(2.65, 0.58, gamma_split=1.35)
        base_total = summarize_matrix(base)["total_distribution"]
        sharpened_total = summarize_matrix(sharpened)["total_distribution"]
        self.assertTrue(np.allclose(base_total, sharpened_total, atol=1e-12))
        self.assertAlmostEqual(float(base.sum()), 1.0, places=12)
        self.assertAlmostEqual(float(sharpened.sum()), 1.0, places=12)

    def test_to_records_emits_distribution_required_for_metric_evaluation(self):
        frame = pd.DataFrame([{
            "base_lh": 1.55,
            "base_la": 1.10,
            "h2h_lh": 1.85,
            "h2h_la": 0.95,
            "date": "2026-02-14",
            "week_start": "2026-02-09",
            "training_cutoff_exclusive": "2026-02-09",
            "training_n": 2500,
            "league": "E0",
            "home_team": "home fc",
            "away_team": "away fc",
            "actual_home_goals": 2,
            "actual_away_goals": 1,
            "source_sha256": "test-source-sha",
        }])
        records = to_records(frame, gamma_split=1.1)
        self.assertEqual(len(records), 1)
        self.assertIn("total_distribution", records[0])
        self.assertEqual(len(records[0]["total_distribution"]), 41)
        self.assertAlmostEqual(sum(records[0]["total_distribution"]), 1.0, places=10)
        metrics = evaluate(records)
        self.assertEqual(metrics["n"], 1)
        self.assertAlmostEqual(metrics["probability_mass_min"], 1.0, places=10)
        self.assertAlmostEqual(metrics["probability_mass_max"], 1.0, places=10)
        self.assertIn("actual_outcome", records[0])
        self.assertIn("actual_profile", records[0])


if __name__ == "__main__":
    unittest.main()
