import unittest

from scripts.footystats_goal_context import build_goal_context


class FootyStatsGoalContextTests(unittest.TestCase):
    def setUp(self):
        self.kickoff="2026-12-02T20:00:00+00:00"
        self.current=[
            {"id":"C1","date_unix":datetime_ts("2026-08-01T12:00:00+00:00"),"homeID":"10","awayID":"20","homeGoalCount":2,"awayGoalCount":1,"status":"complete"},
            {"id":"C2","date_unix":datetime_ts("2026-09-01T12:00:00+00:00"),"homeID":"30","awayID":"40","homeGoalCount":1,"awayGoalCount":0,"status":"complete"},
            {"id":"C3","date_unix":datetime_ts("2026-11-01T12:00:00+00:00"),"homeID":"20","awayID":"10","homeGoalCount":3,"awayGoalCount":2,"status":"complete"},
            {"id":"C_EQUAL","date_unix":datetime_ts(self.kickoff),"homeID":"50","awayID":"60","homeGoalCount":9,"awayGoalCount":9,"status":"complete"},
        ]
        self.history=self.current+[
            {"id":"P1","date_unix":datetime_ts("2025-12-10T12:00:00+00:00"),"homeID":"70","awayID":"80","homeGoalCount":2,"awayGoalCount":0,"status":"complete"},
            {"id":"P2","date_unix":datetime_ts("2025-12-20T12:00:00+00:00"),"homeID":"90","awayID":"91","homeGoalCount":1,"awayGoalCount":2,"status":"complete"},
            {"id":"OLD","date_unix":datetime_ts("2024-11-30T12:00:00+00:00"),"homeID":"70","awayID":"80","homeGoalCount":8,"awayGoalCount":0,"status":"complete"},
        ]

    def test_two_year_league_avg_counts_current_and_prior_seasons(self):
        result=build_goal_context(self.current,self.history,target_home_id="10",target_away_id="20",kickoff_utc=self.kickoff)
        # C1, C2, C3, P1 and P2 are strictly in-window; C_EQUAL and OLD are excluded.
        self.assertEqual(result["league_2y_sample_n"],5)
        self.assertEqual(result["league_2y_home_avg"],1.8)
        self.assertEqual(result["league_2y_away_avg"],1.0)
        self.assertEqual(result["league_2y_total_avg"],2.8)
        self.assertNotIn("OLD",result["league_2y_source_fixture_ids"])
        self.assertNotIn("C_EQUAL",result["league_2y_source_fixture_ids"])

    def test_prior_year_same_month_is_exact_year_and_month(self):
        result=build_goal_context(self.current,self.history,target_home_id="10",target_away_id="20",kickoff_utc=self.kickoff)
        self.assertEqual(result["prior_year_same_month_sample_n"],2)
        self.assertEqual(result["prior_year_same_month_home_avg"],1.5)
        self.assertEqual(result["prior_year_same_month_away_avg"],1.0)
        self.assertEqual(result["prior_year_same_month_total_avg"],2.5)

    def test_latest_season_is_current_fixture_season_and_pre_kickoff_only(self):
        result=build_goal_context(self.current,self.history,target_home_id="10",target_away_id="20",kickoff_utc=self.kickoff)
        self.assertEqual(result["latest_season_league_sample_n"],3)
        self.assertEqual(result["latest_season_league_home_avg"],2.0)
        self.assertEqual(result["latest_season_league_away_avg"],1.0)
        self.assertEqual(result["latest_season_league_total_avg"],3.0)

    def test_home_and_away_team_venue_averages_are_team_specific(self):
        result=build_goal_context(self.current,self.history,target_home_id="10",target_away_id="20",kickoff_utc=self.kickoff)
        # Team 10's only in-window home sample is C1.
        self.assertEqual(result["home_historical_home_scoring_avg"],2.0)
        self.assertEqual(result["home_historical_home_conceding_avg"],1.0)
        # Team 20's only in-window away sample is C1.
        self.assertEqual(result["away_historical_away_scoring_avg"],1.0)
        self.assertEqual(result["away_historical_away_conceding_avg"],2.0)


    def test_scored_noncompleted_records_are_not_admitted_to_goal_context(self):
        records=[
            {"id":"DONE","status":"complete","date_unix":datetime_ts("2026-11-01T12:00:00+00:00"),
             "homeID":"10","awayID":"20","homeGoalCount":1,"awayGoalCount":0},
            {"id":"SUSPENDED","status":"suspended","date_unix":datetime_ts("2026-11-02T12:00:00+00:00"),
             "homeID":"10","awayID":"20","homeGoalCount":0,"awayGoalCount":0},
            {"id":"INCOMPLETE","status":"incomplete","date_unix":datetime_ts("2026-11-03T12:00:00+00:00"),
             "homeID":"10","awayID":"20","homeGoalCount":0,"awayGoalCount":0},
        ]
        result=build_goal_context(records,records,target_home_id="10",target_away_id="20",kickoff_utc=self.kickoff)
        self.assertEqual(result["league_2y_sample_n"],1)
        self.assertEqual(result["league_2y_home_avg"],1.0)
        self.assertEqual(result["league_2y_away_avg"],0.0)

    def test_unlocked_research_formulas_are_not_invented(self):
        result=build_goal_context(self.current,self.history,target_home_id="10",target_away_id="20",kickoff_utc=self.kickoff)
        self.assertEqual(result["historical_goal_consensus"],"UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED")
        self.assertEqual(result["historical_consensus_strength"],"UNAVAILABLE: RESEARCH_ONLY_FORMULA_NOT_LOCKED")


def datetime_ts(value):
    from datetime import datetime
    return datetime.fromisoformat(value.replace("Z","+00:00")).timestamp()


if __name__=="__main__":
    unittest.main()
