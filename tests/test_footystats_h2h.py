import unittest
from datetime import datetime, timezone

from scripts.footystats_h2h import summarize_h2h


class FootyStatsH2HTests(unittest.TestCase):
    def setUp(self):
        self.kickoff="2026-12-02T20:00:00+00:00"
        # Historical matches contain both venue orders. Expected values below are
        # always normalised to the scheduled fixture Home FC vs Away FC.
        self.records=[
            {"fixture_id":"H5","timestamp":"2026-11-01T18:00:00+00:00","home_team_id":"20","away_team_id":"10","home_goals":3,"away_goals":1,"source_season_id":"2026","status":"complete"},
            {"fixture_id":"H4","timestamp":"2026-08-01T18:00:00+00:00","home_team_id":"10","away_team_id":"20","home_goals":2,"away_goals":0,"source_season_id":"2026","status":"complete"},
            {"fixture_id":"H3","timestamp":"2026-04-01T18:00:00+00:00","home_team_id":"20","away_team_id":"10","home_goals":1,"away_goals":1,"source_season_id":"2025","status":"complete"},
            {"fixture_id":"H2","timestamp":"2025-08-01T18:00:00+00:00","home_team_id":"10","away_team_id":"20","home_goals":0,"away_goals":1,"source_season_id":"2025","status":"complete"},
            {"fixture_id":"H1","timestamp":"2025-01-01T18:00:00+00:00","home_team_id":"20","away_team_id":"10","home_goals":2,"away_goals":1,"source_season_id":"2024","status":"complete"},
            {"fixture_id":"OLD","timestamp":"2024-11-30T18:00:00+00:00","home_team_id":"10","away_team_id":"20","home_goals":5,"away_goals":0,"source_season_id":"2024","status":"complete"},
            {"fixture_id":"EQUAL","timestamp":self.kickoff,"home_team_id":"10","away_team_id":"20","home_goals":9,"away_goals":0,"source_season_id":"2026","status":"complete"},
        ]

    def test_venue_orders_are_normalised_to_target_home_and_away(self):
        result=summarize_h2h(self.records,target_home_id="10",target_away_id="20",
                             target_home_name="Home FC",target_away_name="Away FC",
                             kickoff_utc=self.kickoff)
        self.assertEqual(result["sample"],5)
        # Home FC scored 1,0,1,2,1 in chronological H1...H5 order.
        self.assertAlmostEqual(result["current_home_avg_goals"],1.0)
        # Away FC scored 2,1,1,0,3.
        self.assertAlmostEqual(result["current_away_avg_goals"],1.4)
        self.assertEqual(result["goal_trend"],"RISING")
        self.assertEqual(result["source_fixture_ids"],"H1|H2|H3|H4|H5")
        self.assertEqual(result["source_season_ids"],"2024|2025|2026")
        self.assertEqual(result["history_window"],"2025-01-01 to 2026-11-01")
        self.assertTrue(result["last5_summary"].startswith("2025-01-01 Home FC 1-2 Away FC"))

    def test_two_year_window_and_strict_kickoff_cutoff(self):
        result=summarize_h2h(self.records,target_home_id="10",target_away_id="20",
                             target_home_name="Home FC",target_away_name="Away FC",
                             kickoff_utc=self.kickoff)
        self.assertNotIn("OLD",result["source_fixture_ids"])
        self.assertNotIn("EQUAL",result["source_fixture_ids"])

    def test_trend_requires_at_least_four_meetings(self):
        result=summarize_h2h(self.records[:3],target_home_id="10",target_away_id="20",
                             target_home_name="Home FC",target_away_name="Away FC",
                             kickoff_utc=self.kickoff)
        self.assertEqual(result["goal_trend"],"INSUFFICIENT_SAMPLE")

    def test_cap_is_five_most_recent_meetings(self):
        many=self.records + [
            {"fixture_id":"H6","timestamp":"2026-11-15T18:00:00+00:00","home_team_id":"10","away_team_id":"20","home_goals":2,"away_goals":2,"source_season_id":"2026","status":"complete"}
        ]
        result=summarize_h2h(many,target_home_id="10",target_away_id="20",
                             target_home_name="Home FC",target_away_name="Away FC",
                             kickoff_utc=self.kickoff)
        self.assertEqual(result["sample"],5)
        self.assertNotIn("H1",result["source_fixture_ids"])
        self.assertIn("H6",result["source_fixture_ids"])


    def test_scored_but_incomplete_suspended_or_canceled_records_are_excluded(self):
        nonfinal=[
            dict(self.records[0],fixture_id="INCOMPLETE",status="incomplete"),
            dict(self.records[1],fixture_id="SUSPENDED",status="suspended"),
            dict(self.records[2],fixture_id="CANCELED",status="canceled"),
        ]
        result=summarize_h2h(nonfinal,target_home_id="10",target_away_id="20",
                             target_home_name="Home FC",target_away_name="Away FC",
                             kickoff_utc=self.kickoff)
        self.assertEqual(result["sample"],0)
        self.assertEqual(result["status"],"UNAVAILABLE_NO_AUTHORITATIVE_H2H")

    def test_duplicate_match_id_with_conflicting_scores_is_rejected(self):
        bad=self.records + [dict(self.records[0],home_goals=99)]
        with self.assertRaisesRegex(ValueError,"conflicting"):
            summarize_h2h(bad,target_home_id="10",target_away_id="20",
                          target_home_name="Home FC",target_away_name="Away FC",
                          kickoff_utc=self.kickoff)


if __name__=="__main__":
    unittest.main()
