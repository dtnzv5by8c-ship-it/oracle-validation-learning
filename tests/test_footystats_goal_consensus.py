import unittest

from scripts.master_omi_field_mapping import (
    footystats_goal_context_fields,
    footystats_goal_context_qa_row,
)

KICKOFF = "2026-12-04T09:30:00+00:00"


def source_row():
    return {
        "fixture_id": "9001",
        "date": "2026-12-04",
        "kickoff_utc": KICKOFF,
        "home_team": "Home FC",
        "away_team": "Away FC",
        "provider_home_id": "101",
        "provider_away_id": "202",
        "league_season_id": "17115",
        "goal_context_history_source": "FootyStats league-matches exact provider league/team/match IDs",
        "goal_context_window_start_utc": "2024-12-04T09:30:00+00:00",
        "goal_context_window_end_utc": KICKOFF,
        "footystats_max_time_utc": "2026-12-04T09:29:00+00:00",
        "footystats_matches_retrieved_utc": "2026-12-03T22:10:00+00:00",
        "league_2y_total_avg": "2.80",
        "league_2y_sample_n": "5",
        "league_2y_source_fixture_ids": "h1|h2|h3|h4|h5",
        "latest_season_league_total_avg": "3.00",
        "latest_season_league_sample_n": "3",
        "latest_season_source_fixture_ids": "h1|h2|h3",
        "prior_year_same_month_total_avg": "2.50",
        "prior_year_same_month_sample_n": "2",
        "prior_year_same_month_source_fixture_ids": "p1|p2",
    }


class FootyStatsGoalConsensusTests(unittest.TestCase):
    def test_three_verified_baseline_types_produce_median_spread_and_descriptive_range(self):
        row = source_row()
        fields = footystats_goal_context_fields(row)
        self.assertEqual(fields["Historical Goal Consensus"], 2.8)
        self.assertEqual(fields["FootyStats Historical Goal Consensus"], 2.8)
        self.assertEqual(fields["Historical Consensus Spread"], 0.5)
        self.assertEqual(fields["FootyStats Historical Consensus Spread"], 0.5)
        self.assertEqual(
            fields["Potential Total Goals Research Range"],
            "2.50-3.00 goals (descriptive baseline envelope; 3/3 baseline types)",
        )
        self.assertIn("COMPLETE_3_OF_3", fields["Historical Goal Evidence Quality"])
        self.assertIn("BASELINE_WINDOW_OVERLAP=YES", fields["Historical Goal Evidence Quality"])
        self.assertIn("DESCRIPTIVE_ONLY_NOT_STATISTICAL_CONFIDENCE", fields["Historical Goal Evidence Quality"])
        self.assertEqual(fields["Historical Consensus Strength"],
                         "UNAVAILABLE: CONSENSUS_STRENGTH_SCALE_NOT_APPROVED")
        self.assertEqual(fields["FootyStats Goal Signal"],
                         "UNAVAILABLE: GOAL_SIGNAL_THRESHOLD_NOT_APPROVED")
        self.assertEqual(fields["FootyStats Signal Quality"],
                         "UNAVAILABLE: SIGNAL_QUALITY_RULE_NOT_APPROVED")
        self.assertIn("BASELINE_WINDOWS_MAY_OVERLAP", fields["FootyStats Evidence Label"])

    def test_two_baselines_produce_partial_median_and_spread_without_inventing_prior_month(self):
        row = source_row()
        row["prior_year_same_month_total_avg"] = "UNAVAILABLE: NO_MATCHES_IN_PRIOR_YEAR_SAME_MONTH"
        row["prior_year_same_month_sample_n"] = "0"
        row["prior_year_same_month_source_fixture_ids"] = ""
        fields = footystats_goal_context_fields(row)
        self.assertEqual(fields["Historical Goal Consensus"], 2.9)
        self.assertAlmostEqual(fields["Historical Consensus Spread"], 0.2)
        self.assertEqual(
            fields["Potential Total Goals Research Range"],
            "2.80-3.00 goals (descriptive baseline envelope; 2/3 baseline types)",
        )
        self.assertIn("PARTIAL_2_OF_3", fields["Historical Goal Evidence Quality"])
        self.assertIn("PRIOR_YEAR_SAME_MONTH_N=N/A", fields["Historical Goal Evidence Quality"])

    def test_post_kickoff_retrieval_blocks_all_consensus_outputs(self):
        row = source_row()
        row["footystats_matches_retrieved_utc"] = "2026-12-04T09:30:01+00:00"
        fields = footystats_goal_context_fields(row)
        self.assertTrue(str(fields["Historical Goal Consensus"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["Historical Consensus Spread"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["Potential Total Goals Research Range"]).startswith("UNAVAILABLE:"))
        self.assertEqual(fields["Historical Consensus Strength"],
                         "UNAVAILABLE: CONSENSUS_STRENGTH_SCALE_NOT_APPROVED")
        self.assertEqual(fields["FootyStats Evidence Label"],
                         "UNAVAILABLE: HISTORICAL_MATCH_SOURCE_IDENTITY_OR_CHRONOLOGY_NOT_VERIFIED")

    def test_source_id_count_mismatch_excludes_only_that_baseline(self):
        row = source_row()
        row["latest_season_source_fixture_ids"] = "h1|h2"
        fields = footystats_goal_context_fields(row)
        self.assertEqual(fields["Historical Goal Consensus"], 2.65)
        self.assertAlmostEqual(fields["Historical Consensus Spread"], 0.3)
        self.assertIn("PARTIAL_2_OF_3", fields["Historical Goal Evidence Quality"])

    def test_qa_row_retains_exact_fixture_ids_samples_and_cutoffs(self):
        fixture = {
            "fixture_id": "9001",
            "home_team": "Home FC",
            "away_team": "Away FC",
        }
        row = source_row()
        qa = footystats_goal_context_qa_row(fixture, row)
        self.assertEqual(qa["Fixture ID"], "9001")
        self.assertEqual(qa["Admitted Baseline Count"], 3)
        self.assertEqual(qa["2Y Sample N"], 5)
        self.assertEqual(qa["2Y Source Fixture IDs"], "h1|h2|h3|h4|h5")
        self.assertEqual(qa["Latest Season Source Fixture IDs"], "h1|h2|h3")
        self.assertEqual(qa["Prior-Year Same-Month Source Fixture IDs"], "p1|p2")
        self.assertEqual(qa["Actual Retrieval UTC"], "2026-12-03T22:10:00+00:00")


if __name__ == "__main__":
    unittest.main()
