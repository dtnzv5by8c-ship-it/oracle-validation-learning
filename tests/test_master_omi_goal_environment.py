import unittest

from scripts.master_omi_goal_environment import (
    MIN_REFERENCE_SEASONS,
    build_goal_environment_rows,
    _linear_quantile,
)


def fixture(index=0, season=None, average=None):
    season = season or f"S{index:02d}"
    value = float(index if average is None else average)
    return {
        "fixture_id": f"F{index:02d}",
        "date": "2026-12-06",
        "kickoff_utc": "2026-12-06T10:00:00+00:00",
        "league_code": f"LEAGUE-{index:02d}",
        "home_team": f"Home {index}",
        "away_team": f"Away {index}",
        "league_season_id": season,
        "provider_home_id": f"H{index}",
        "provider_away_id": f"A{index}",
    }


def intelligence(fx, average):
    return {
        "fixture_id": fx["fixture_id"],
        "kickoff_utc": fx["kickoff_utc"],
        "league_season_id": fx["league_season_id"],
        "provider_home_id": fx["provider_home_id"],
        "provider_away_id": fx["provider_away_id"],
        "league_code": fx["league_code"],
        "league_2y_total_avg": str(average),
        "league_2y_sample_n": "1",
        "league_2y_source_fixture_ids": "HIST-" + fx["fixture_id"],
        "footystats_max_time_utc": "2026-12-06T08:59:59+00:00",
        "footystats_matches_retrieved_utc": "2026-12-06T09:00:00+00:00",
    }


class GoalEnvironmentTests(unittest.TestCase):
    def test_historical_only_fixture_has_no_goal_environment_quartile_or_reference_count(self):
        historic = dict(fixture(1), temporal_data_lane="HISTORICAL_ACTUALS_ONLY")
        output = build_goal_environment_rows(
            [historic], [intelligence(historic, 2.5)]
        )
        row = output[0]
        unavailable = "UNAVAILABLE: NO_PREMATCH_CAPTURE_AFTER_KICKOFF"
        self.assertEqual(row["Status"], "HISTORICAL_ACTUALS_ONLY")
        self.assertEqual(row["Target League 2Y Avg Total Goals"], unavailable)
        self.assertEqual(row["Reference League-Seasons N"], unavailable)
        self.assertEqual(row["Reference Q1"], unavailable)
        self.assertEqual(row["Reference Q3"], unavailable)
        self.assertEqual(row["Target Source Fixture IDs N"], unavailable)
        self.assertEqual(row["Reason"], unavailable)

    def test_excel_inclusive_quartile_interpolation(self):
        values = [float(n) for n in range(1, 11)]
        self.assertEqual(_linear_quantile(values, 0.25), 3.25)
        self.assertEqual(_linear_quantile(values, 0.75), 7.75)

    def test_target_fixture_is_classified_against_distinct_pre_kickoff_seasons(self):
        spine = [fixture(i, average=i) for i in range(10)]
        intelligence_rows = [intelligence(fx, i) for i, fx in enumerate(spine)]
        output = build_goal_environment_rows(spine, intelligence_rows)
        target = next(row for row in output if row["Fixture ID"] == "F04")
        self.assertEqual(target["Reference League-Seasons N"], MIN_REFERENCE_SEASONS)
        self.assertEqual(target["Reference Q1"], 2.25)
        self.assertEqual(target["Reference Q3"], 6.75)
        self.assertEqual(target["League Goal Environment"], "MEDIUM")
        self.assertEqual(target["Status"], "VERIFIED_PRE_KICKOFF_MEDIUM")
        self.assertEqual(target["Target Source Fixture IDs N"], 1)

    def test_reference_with_post_kickoff_max_time_is_excluded(self):
        spine = [fixture(i, average=i) for i in range(10)]
        intelligence_rows = [intelligence(fx, i) for i, fx in enumerate(spine)]
        intelligence_rows[9]["footystats_max_time_utc"] = "2026-12-06T10:00:00+00:00"
        output = build_goal_environment_rows(spine, intelligence_rows)
        target = next(row for row in output if row["Fixture ID"] == "F04")
        self.assertEqual(target["Reference League-Seasons N"], 9)
        self.assertEqual(
            target["League Goal Environment"],
            "UNAVAILABLE: INSUFFICIENT_ELIGIBLE_LEAGUE_SEASON_BASELINES:9<10",
        )

    def test_reference_retrieved_after_target_kickoff_is_excluded(self):
        spine = [fixture(i, average=i) for i in range(10)]
        intelligence_rows = [intelligence(fx, i) for i, fx in enumerate(spine)]
        intelligence_rows[8]["footystats_matches_retrieved_utc"] = "2026-12-06T10:00:01+00:00"
        output = build_goal_environment_rows(spine, intelligence_rows)
        target = next(row for row in output if row["Fixture ID"] == "F04")
        self.assertEqual(target["Reference League-Seasons N"], 9)
        self.assertTrue(target["League Goal Environment"].startswith("UNAVAILABLE:"))

    def test_only_one_latest_eligible_reference_per_season(self):
        spine = [fixture(i, average=i) for i in range(10)]
        duplicate_fixture = fixture(10, season="S00", average=12.0)
        duplicate_fixture["kickoff_utc"] = "2026-12-06T09:30:00+00:00"
        spine.append(duplicate_fixture)
        intelligence_rows = [intelligence(fx, i) for i, fx in enumerate(spine[:10])]
        duplicate = intelligence(duplicate_fixture, 12.0)
        duplicate["footystats_max_time_utc"] = "2026-12-06T09:20:00+00:00"
        duplicate["footystats_matches_retrieved_utc"] = "2026-12-06T09:20:30+00:00"
        intelligence_rows.append(duplicate)
        output = build_goal_environment_rows(spine, intelligence_rows)
        target = next(row for row in output if row["Fixture ID"] == "F04")
        self.assertEqual(target["Reference League-Seasons N"], 10)
        self.assertEqual(target["Reference Season IDs"].split("|").count("S00"), 1)
        self.assertIn("F10", target["Reference Fixture IDs"])

    def test_exact_fixture_team_and_season_identity_is_mandatory(self):
        spine = [fixture(i, average=i) for i in range(10)]
        intelligence_rows = [intelligence(fx, i) for i, fx in enumerate(spine)]
        intelligence_rows[0]["provider_away_id"] = "WRONG"
        with self.assertRaisesRegex(ValueError, "IDENTITY_MISMATCH"):
            build_goal_environment_rows(spine, intelligence_rows)

    def test_duplicate_fixture_ids_fail_closed(self):
        fx = fixture(0)
        with self.assertRaisesRegex(ValueError, "INVALID_SPINE_FIXTURE_IDS"):
            build_goal_environment_rows([fx, fx], [intelligence(fx, 2.0), intelligence(fx, 2.0)])


if __name__ == "__main__":
    unittest.main()
