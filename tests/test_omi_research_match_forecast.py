import unittest

from scripts.omi_research_match_forecast import (
    HEADINGS,
    build_forecast_set,
    forecast_fixture,
    scoreline_probabilities,
)


class OMIResearchScorelineTests(unittest.TestCase):
    def test_scoreline_probability_mass_and_markets_sum_to_one(self):
        result = scoreline_probabilities(1.42, 1.08)
        self.assertAlmostEqual(result["probability_mass"], 1.0, places=10)
        self.assertAlmostEqual(sum(result["outcome_probabilities"].values()), 1.0, places=10)
        self.assertAlmostEqual(result["low_probability"] + result["high_probability"], 1.0, places=10)
        self.assertGreaterEqual(result["total_goals_mode_probability"], 0.0)
        self.assertLessEqual(result["total_goals_mode_probability"], 1.0)

    def setUp(self):
        self.spine = {
            "fixture_id": "FX-1",
            "date": "2026-12-04",
            "kickoff_utc": "2026-12-04T20:00:00+00:00",
            "league_code": "TEST",
            "league_season_id": "S1",
            "provider_home_id": "100",
            "provider_away_id": "200",
        }
        self.intel = {
            "fixture_id": "FX-1",
            "provider_home_id": "100",
            "provider_away_id": "200",
            "footystats_snapshot_utc": "2026-12-04T10:00:00+00:00",
            "footystats_max_time_utc": "2026-12-04T19:59:59+00:00",
            "footystats_matches_retrieved_utc": "2026-12-04T10:00:00+00:00",
            "latest_season_league_sample_n": "120",
            "league_2y_sample_n": "600",
            "latest_season_league_home_avg": "1.48",
            "latest_season_league_away_avg": "1.18",
            "league_2y_home_avg": "1.43",
            "league_2y_away_avg": "1.16",
            "h2h_sample_n": "5",
            "h2h_avg_goals": "2.8",
            "h2h_last_meeting_utc": "2026-10-01T12:00:00+00:00",
            "h2h_status": "VERIFIED_EXACT_PROVIDER_FIXTURE_IDS",
        }
        self.team_state = {
            "fixture_id": "FX-1",
            "provider_home_id": "100",
            "provider_away_id": "200",
            "home_history_status": "VERIFIED",
            "away_history_status": "VERIFIED",
            "state_pit_cutoff_utc": "2026-12-04T10:00:00+00:00",
            "state_max_time_utc": "2026-12-04T19:59:59+00:00",
            "history_retrieved_utc": "2026-12-04T10:00:00+00:00",
            "home_last5_cutoff_utc": "2026-11-28T18:00:00+00:00",
            "away_last5_cutoff_utc": "2026-11-29T15:00:00+00:00",
            "home_venue_cutoff_utc": "2026-11-28T18:00:00+00:00",
            "away_venue_cutoff_utc": "2026-11-29T15:00:00+00:00",
            "home_venue_gf_m": "1.8",
            "home_last5_gf_m": "1.6",
            "home_last3_gf_m": "2.0",
            "home_venue_ga_m": "0.9",
            "home_last5_ga_m": "1.0",
            "home_last3_ga_m": "0.7",
            "home_venue_sample": "5",
            "home_last5_n": "5",
            "home_last3_n": "3",
            "away_venue_gf_m": "1.1",
            "away_last5_gf_m": "1.2",
            "away_last3_gf_m": "1.0",
            "away_venue_ga_m": "1.4",
            "away_last5_ga_m": "1.3",
            "away_last3_ga_m": "1.7",
            "away_venue_sample": "5",
            "away_last5_n": "5",
            "away_last3_n": "3",
        }

    def test_fixture_forecast_returns_exact_six_outputs_and_bounded_probabilities(self):
        values, evidence = forecast_fixture(self.spine, self.intel, self.team_state)
        self.assertEqual(tuple(values.keys()), HEADINGS)
        self.assertEqual(evidence["status"], "FORECASTED_RESEARCH_ONLY")
        self.assertFalse(evidence["production_certified"])
        self.assertFalse(evidence["betting_eligible"])
        self.assertIsInstance(values["Research Predicted Total Goals"], int)
        for heading in (
            "Research Total Goals Probability %",
            "Research Match Outcome Probability %",
            "Research Scoring Profile Probability %",
        ):
            self.assertGreaterEqual(float(values[heading]), 0.0)
            self.assertLessEqual(float(values[heading]), 100.0)
        self.assertIn(values["Research Predicted Match Outcome"], {"HOME_WIN", "DRAW", "AWAY_WIN"})
        self.assertIn(values["Research Scoring Profile"], {"LOW", "HIGH"})

    def test_post_kickoff_feature_cutoff_is_rejected(self):
        changed = dict(self.team_state)
        changed["home_last5_cutoff_utc"] = "2026-12-04T20:00:00+00:00"
        values, evidence = forecast_fixture(self.spine, self.intel, changed)
        self.assertEqual(evidence["status"], "UNAVAILABLE")
        self.assertIn("PRE_KICKOFF_PROVENANCE_FAILED", evidence["reason"])
        self.assertTrue(all(str(values[h]).startswith("UNAVAILABLE") for h in HEADINGS))

    def test_wrong_team_id_is_rejected(self):
        changed = dict(self.team_state)
        changed["provider_away_id"] = "999"
        values, evidence = forecast_fixture(self.spine, self.intel, changed)
        self.assertEqual(evidence["status"], "UNAVAILABLE")
        self.assertEqual(evidence["reason"], "EXACT_AWAY_TEAM_ID_MISMATCH")

    def test_insufficient_venue_sample_is_rejected_without_zero_fill(self):
        changed = dict(self.team_state)
        changed["home_venue_sample"] = "1"
        values, evidence = forecast_fixture(self.spine, self.intel, changed)
        self.assertEqual(evidence["status"], "UNAVAILABLE")
        self.assertEqual(evidence["reason"], "RECENT_FORM_OR_VENUE_RATE_SAMPLE_INSUFFICIENT")

    def test_forecast_set_has_one_explicit_record_per_fixture(self):
        forecasts, summary = build_forecast_set(
            [self.spine],
            {"FX-1": self.intel},
            {"FX-1": self.team_state},
            report_period_id="OMI-TEST",
            spine_sha256="abc",
            fixture_id_set_sha256="def",
        )
        self.assertEqual(set(forecasts), {"FX-1"})
        self.assertEqual(summary["fixture_rows"], 1)
        self.assertIn(summary["forecast_rows"] + summary["unavailable_rows"], (1,))
        self.assertEqual(summary["report_period_id"], "OMI-TEST")
        self.assertEqual(summary["calibration_status"], "UNCALIBRATED_NO_ADEQUATE_OUT_OF_SAMPLE_VALIDATION")


if __name__ == "__main__":
    unittest.main()
