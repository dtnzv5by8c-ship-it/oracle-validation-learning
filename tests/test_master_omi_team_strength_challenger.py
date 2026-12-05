import unittest

from scripts.master_omi_team_strength_challenger import team_strength_challenger_fields

PERIOD = "OMI-2026-12-04_2026-12-16"
KICKOFF = "2026-12-04T12:00:00+00:00"
CAPTURE = "2026-12-03T10:00:00+00:00"


def fixture():
    return {
        "fixture_id": "9001",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "provider_home_id": "11",
        "provider_away_id": "22",
        "league_season_id": "333",
        "kickoff_utc": KICKOFF,
        "report_period_id": PERIOD,
    }


def intelligence():
    ids = "|".join(f"league-{i}" for i in range(30))
    return {
        "fixture_id": "9001",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "provider_home_id": "11",
        "provider_away_id": "22",
        "league_season_id": "333",
        "league_2y_home_avg": 1.5,
        "league_2y_away_avg": 1.2,
        "league_2y_sample_n": 30,
        "league_2y_source_fixture_ids": ids,
        "goal_context_history_source": "FootyStats league-matches exact provider league/team/match IDs",
        "goal_context_window_start_utc": "2024-12-04T12:00:00+00:00",
        "goal_context_window_end_utc": KICKOFF,
        "footystats_matches_retrieved_utc": CAPTURE,
    }


def team_state():
    row = {
        "fixture_id": "9001",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "provider_home_id": "11",
        "provider_away_id": "22",
        "league_season_id": "333",
        "state_pit_cutoff_utc": CAPTURE,
        "state_max_time_utc": "2026-12-03T09:55:00+00:00",
        "history_retrieved_utc": CAPTURE,
        "source_provider": "FootyStats",
        "source_scope": "FootyStats league-matches exact team IDs",
    }
    for side, form, points, ppg, gf, ga, venue_n, venue_gf, venue_ga in (
        ("home", "W W D W L", 10, 2.0, 2.0, 0.8, 5, 1.8, 0.7),
        ("away", "L D L W D", 5, 1.0, 1.0, 1.8, 4, 0.8, 2.0),
    ):
        ids5 = "|".join(f"{side}-last-{i}" for i in range(5))
        venue_ids = "|".join(f"{side}-venue-{i}" for i in range(venue_n))
        row.update({
            f"{side}_last5_n": 5,
            f"{side}_last5_form": form,
            f"{side}_last5_points": points,
            f"{side}_last5_ppg": ppg,
            f"{side}_last5_gf_m": gf,
            f"{side}_last5_ga_m": ga,
            f"{side}_last5_source_fixture_ids": ids5,
            f"{side}_last5_cutoff_utc": CAPTURE,
            f"{side}_venue_sample": venue_n,
            f"{side}_venue_gf_m": venue_gf,
            f"{side}_venue_ga_m": venue_ga,
            f"{side}_venue_source_fixture_ids": venue_ids,
            f"{side}_venue_cutoff_utc": CAPTURE,
        })
    return row


class TeamStrengthChallengerTests(unittest.TestCase):
    def test_exact_pre_kickoff_inputs_produce_separate_attack_defence_and_overall_indices(self):
        result = team_strength_challenger_fields(fixture(), intelligence(), team_state())
        self.assertEqual(result["Version"], "TADSI_V0.1")
        self.assertGreater(result["Home Attack Index (0-100)"], result["Away Attack Index (0-100)"])
        self.assertGreater(result["Home Defence Index (0-100)"], result["Away Defence Index (0-100)"])
        self.assertGreater(result["Home Overall Index (0-100)"], result["Away Overall Index (0-100)"])
        self.assertGreater(result["Home minus Away Overall Index"], 0)
        self.assertEqual(result["Status"], "PARTIAL_RESEARCH_ONLY")
        self.assertEqual(result["Oracle V1.6 Use"], "NO")
        self.assertEqual(result["Betting Eligibility"], "NO")
        self.assertEqual(result["Home Last-5 Sample N"], 5)
        self.assertEqual(result["Away Venue Sample N"], 4)
        self.assertIn("home-last-1", result["Home Last-5 Source Fixture IDs"])
        self.assertIn("league-29", result["League Baseline Source Fixture IDs"])
        self.assertEqual(result["League 2Y Sample N"], 30)

    def test_full_five_match_venue_samples_are_marked_complete(self):
        state = team_state()
        state["away_venue_sample"] = 5
        state["away_venue_source_fixture_ids"] = "|".join(f"away-venue-{i}" for i in range(5))
        result = team_strength_challenger_fields(fixture(), intelligence(), state)
        self.assertEqual(result["Status"], "COMPLETE_RESEARCH_ONLY")
        self.assertEqual(result["Home Input Coverage %"], 100.0)
        self.assertEqual(result["Away Input Coverage %"], 100.0)

    def test_missing_optional_venue_metrics_falls_back_to_verified_last5(self):
        state = team_state()
        state["away_venue_sample"] = 4
        state["away_venue_gf_m"] = "UNAVAILABLE_INSUFFICIENT_SAMPLE"
        state["away_venue_ga_m"] = "UNAVAILABLE_INSUFFICIENT_SAMPLE"
        result = team_strength_challenger_fields(fixture(), intelligence(), state)
        self.assertIsInstance(result["Away Overall Index (0-100)"], float)
        self.assertEqual(result["Status"], "PARTIAL_RESEARCH_ONLY")
        self.assertEqual(result["Away Input Coverage %"], 60.0)
        self.assertEqual(result["Away Venue Component Weight"], 0.0)
        self.assertEqual(result["Away Venue Evidence Status"],
                         "EXCLUDED: VENUE METRICS / SAMPLE / CUTOFF NOT FULLY VERIFIED")
        self.assertEqual(result["Away Venue GF/M"], "UNAVAILABLE_INSUFFICIENT_SAMPLE")
        self.assertEqual(result["Oracle V1.6 Use"], "NO")
        self.assertEqual(result["Betting Eligibility"], "NO")

    def test_post_kickoff_team_or_league_source_is_rejected(self):
        state = team_state()
        state["home_last5_cutoff_utc"] = "2026-12-04T12:00:01+00:00"
        result = team_strength_challenger_fields(fixture(), intelligence(), state)
        self.assertEqual(result["Home Overall Index (0-100)"],
                         "UNAVAILABLE: HOME_LAST5_SOURCE_SAMPLE_OR_CUTOFF_INVALID")
        mi = intelligence()
        mi["footystats_matches_retrieved_utc"] = "2026-12-04T12:00:01+00:00"
        result = team_strength_challenger_fields(fixture(), mi, team_state())
        self.assertEqual(result["Status"], "BLOCKED_SOURCE_COVERAGE")

    def test_duplicate_sample_ids_and_invalid_league_population_fail_closed(self):
        state = team_state()
        state["home_last5_source_fixture_ids"] = "same|same|h3|h4|h5"
        mi = intelligence()
        mi["league_2y_source_fixture_ids"] = "duplicate|duplicate"
        mi["league_2y_sample_n"] = 30
        result = team_strength_challenger_fields(fixture(), mi, state)
        self.assertEqual(result["Status"], "BLOCKED_SOURCE_COVERAGE")
        self.assertTrue(str(result["Home Attack Index (0-100)"]).startswith("UNAVAILABLE:"))

    def test_exact_fixture_identity_mismatch_blocks_entire_row(self):
        mi = intelligence()
        mi["provider_home_id"] = "999"
        result = team_strength_challenger_fields(fixture(), mi, team_state())
        self.assertEqual(result["Status"], "BLOCKED_IDENTITY")
        self.assertEqual(result["Home Input Coverage %"], 0.0)

    def test_formula_outputs_remain_within_zero_to_one_hundred(self):
        result = team_strength_challenger_fields(fixture(), intelligence(), team_state())
        for key in (
            "Home Attack Index (0-100)", "Away Attack Index (0-100)",
            "Home Defence Index (0-100)", "Away Defence Index (0-100)",
            "Home Form Index (0-100)", "Away Form Index (0-100)",
            "Home Overall Index (0-100)", "Away Overall Index (0-100)",
        ):
            self.assertGreaterEqual(result[key], 0.0)
            self.assertLessEqual(result[key], 100.0)


if __name__ == "__main__":
    unittest.main()
