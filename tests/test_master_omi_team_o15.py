import unittest

from scripts.master_omi_team_o15 import build_team_o15_rows


def fixture():
    return {
        "fixture_id": "TARGET-1",
        "date": "2026-12-06",
        "kickoff_utc": "2026-12-06T10:00:00+00:00",
        "league_season_id": "S1",
        "provider_home_id": "T1",
        "provider_away_id": "T2",
        "league_code": "League X",
        "home_team": "Home",
        "away_team": "Away",
    }


def season_map():
    return [{
        "league_season_id": "S1",
        "provider_league_id": "L1",
        "status": "VERIFIED_DIRECT_PROVIDER",
        "catalogue_retrieved_utc": "2026-12-06T08:00:00+00:00",
        "source_sha256": "a" * 64,
    }]


def history_manifest():
    return [{
        "provider_league_id": "L1",
        "target_fixture_id": "TARGET-1",
        "target_kickoff_utc": "2026-12-06T10:00:00+00:00",
        "history_snapshot_id": "H-TARGET-1",
        "status": "VERIFIED_COMPLETE_TWO_YEAR_HISTORY",
        "pagination_complete": True,
        "complete_two_year_window": True,
        "expected_match_count": "5",
        "observed_match_count": "5",
        "window_start_utc": "2024-12-06T10:00:00+00:00",
        "window_end_utc": "2026-12-06T09:59:59+00:00",
        "max_time_utc": "2026-12-06T09:59:59+00:00",
        "retrieved_utc": "2026-12-06T09:00:00+00:00",
        "source_sha256": "b" * 64,
    }]


def history():
    home_goals = [2, 1, 3, 0, 2]
    away_goals = [1, 0, 2, 1, 1]
    output = []
    for index, (hg, ag) in enumerate(zip(home_goals, away_goals), start=1):
        output.append({
            "provider_league_id": "L1",
            "history_snapshot_id": "H-TARGET-1",
            "provider_match_id": f"M{index}",
            "kickoff_utc": f"2026-12-0{index}T12:00:00+00:00",
            "status": "complete",
            "home_team_id": "T1",
            "away_team_id": "T2",
            "home_goals": hg,
            "away_goals": ag,
        })
    return output


class TeamOver15Tests(unittest.TestCase):
    def calculate(self, source=None, manifest=None, crosswalk=None):
        return build_team_o15_rows(
            [fixture()],
            crosswalk if crosswalk is not None else season_map(),
            manifest if manifest is not None else history_manifest(),
            source if source is not None else history(),
        )

    def test_historical_only_fixture_has_unavailable_team_o15_fields(self):
        historic = dict(fixture(), temporal_data_lane="HISTORICAL_ACTUALS_ONLY")
        row = build_team_o15_rows([historic], [], [], [])[0]
        unavailable = "UNAVAILABLE: NO_PREMATCH_CAPTURE_AFTER_KICKOFF"
        self.assertEqual(row["Team O1.5 Derivation Status"], "BLOCKED")
        self.assertEqual(row["FootyStats Home Team O1.5 %"], unavailable)
        self.assertEqual(row["FootyStats Away Team O1.5 %"], unavailable)
        self.assertEqual(row["Home Team O1.5 Sample N"], unavailable)
        self.assertEqual(row["Away Team O1.5 Sample N"], unavailable)
        self.assertEqual(row["Team O1.5 Block Reason"], unavailable)

    def test_team_scored_two_plus_empirical_rates_use_exact_team_scores(self):
        row = self.calculate()[0]
        self.assertEqual(row["Team O1.5 Derivation Status"], "VALIDATED_DERIVED_TWO_YEAR_EXACT_TEAM_SCORELINES")
        self.assertEqual(row["FootyStats Home Team O1.5 %"], 60.0)
        self.assertEqual(row["FootyStats Away Team O1.5 %"], 20.0)
        self.assertEqual(row["Home Team O1.5 Sample N"], 5)
        self.assertEqual(row["Away Team O1.5 Sample N"], 5)
        self.assertEqual(row["Home Team O1.5 Source Fixture IDs"], "M1|M2|M3|M4|M5")

    def test_post_kickoff_match_is_not_used(self):
        rows = history()
        rows[0]["kickoff_utc"] = "2026-12-06T10:00:00+00:00"
        row = self.calculate(source=rows)[0]
        self.assertEqual(row["Team O1.5 Derivation Status"], "VALIDATED_DERIVED_TWO_YEAR_EXACT_TEAM_SCORELINES")
        self.assertEqual(row["Home Team O1.5 Sample N"], 4)
        self.assertEqual(row["FootyStats Home Team O1.5 %"], 50.0)

    def test_missing_exact_season_to_league_crosswalk_stays_unavailable(self):
        row = self.calculate(crosswalk=[])[0]
        self.assertEqual(row["Team O1.5 Block Reason"], "EXACT_PROVIDER_LEAGUE_SEASON_CROSSWALK_NOT_PERSISTED")

    def test_incomplete_two_year_pagination_stays_unavailable(self):
        manifest = history_manifest()
        manifest[0]["pagination_complete"] = False
        row = self.calculate(manifest=manifest)[0]
        self.assertEqual(row["Team O1.5 Block Reason"], "TWO_YEAR_HISTORY_NOT_COMPLETE_OR_NOT_POINT_IN_TIME_VERIFIED")

    def test_source_retrieved_after_kickoff_stays_unavailable(self):
        manifest = history_manifest()
        manifest[0]["retrieved_utc"] = "2026-12-06T10:00:01+00:00"
        row = self.calculate(manifest=manifest)[0]
        self.assertEqual(row["Team O1.5 Block Reason"], "TWO_YEAR_HISTORY_NOT_COMPLETE_OR_NOT_POINT_IN_TIME_VERIFIED")

    def test_wrong_provider_team_ids_do_not_cross_join(self):
        rows = history()
        rows[0]["home_team_id"] = "WRONG"
        row = self.calculate(source=rows)[0]
        # Four valid observations remain, which is still a valid four-match empirical rate
        self.assertEqual(row["Home Team O1.5 Sample N"], 4)
        self.assertEqual(row["FootyStats Home Team O1.5 %"], 50.0)


if __name__ == "__main__":
    unittest.main()
