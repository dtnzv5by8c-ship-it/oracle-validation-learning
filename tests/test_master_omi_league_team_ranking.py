import unittest

from scripts.master_omi_league_team_ranking import build_league_form_rank_rows


def fixture():
    return {
        "fixture_id": "TARGET-1",
        "date": "2026-12-06",
        "kickoff_utc": "2026-12-06T10:00:00+00:00",
        "league_code": "League X",
        "provider_league_id": "L1",
        "league_season_id": "S1",
        "provider_home_id": "1",
        "provider_away_id": "4",
        "home_team": "Team 1",
        "away_team": "Team 4",
    }


def roster_rows():
    return [
        {
            "provider_league_id": "L1",
            "league_season_id": "S1",
            "provider_team_id": str(n),
            "team_name": f"Team {n}",
            "roster_snapshot_id": "R1",
            "roster_status": "DIRECT_PROVIDER",
        }
        for n in range(1, 5)
    ]


def roster_manifest(pagination=True):
    return [{
        "provider_league_id": "L1",
        "league_season_id": "S1",
        "roster_snapshot_id": "R1",
        "status": "VERIFIED_COMPLETE",
        "pagination_complete": pagination,
        "expected_team_count": "4",
        "observed_team_count": "4",
        "max_time_utc": "2026-12-06T08:59:59+00:00",
        "retrieved_utc": "2026-12-06T09:00:00+00:00",
        "source_sha256": "a" * 64,
    }]


def match_manifest():
    return [{
        "provider_league_id": "L1",
        "league_season_id": "S1",
        "target_fixture_id": "TARGET-1",
        "target_kickoff_utc": "2026-12-06T10:00:00+00:00",
        "match_snapshot_id": "M1",
        "status": "VERIFIED_COMPLETE",
        "pagination_complete": True,
        "expected_match_count": "10",
        "observed_match_count": "10",
        "max_time_utc": "2026-12-06T08:59:59+00:00",
        "retrieved_utc": "2026-12-06T09:00:00+00:00",
        "source_sha256": "b" * 64,
    }]


def match_rows():
    # Five prior matches per team, exact Team IDs, same provider league/season.
    rounds = [
        [("1", "2", 1, 0), ("3", "4", 1, 0)],
        [("1", "3", 2, 0), ("4", "2", 0, 1)],
        [("1", "4", 1, 0), ("2", "3", 2, 0)],
        [("1", "2", 1, 1), ("3", "4", 1, 0)],
        [("1", "3", 2, 0), ("4", "2", 0, 0)],
    ]
    output = []
    index = 0
    for round_no, matches in enumerate(rounds, start=1):
        for home, away, hg, ag in matches:
            index += 1
            output.append({
                "provider_league_id": "L1",
                "league_season_id": "S1",
                "match_snapshot_id": "M1",
                "provider_match_id": f"M{index:02d}",
                "status": "complete",
                "kickoff_utc": f"2026-12-0{round_no}T12:00:00+00:00",
                "home_team_id": home,
                "away_team_id": away,
                "home_goals": str(hg),
                "away_goals": str(ag),
                "max_time_utc": "2026-12-06T08:59:59+00:00",
                "retrieved_utc": "2026-12-06T09:00:00+00:00",
            })
    return output


class LeagueTeamRankingTests(unittest.TestCase):
    def calculate(self, roster=None, roster_meta=None, matches=None, match_meta=None):
        return build_league_form_rank_rows(
            [fixture()],
            roster if roster is not None else roster_rows(),
            roster_meta if roster_meta is not None else roster_manifest(),
            matches if matches is not None else match_rows(),
            match_meta if match_meta is not None else match_manifest(),
        )

    def test_full_roster_rank_and_quartiles_follow_approved_tie_breaks(self):
        row = self.calculate()[0]
        self.assertEqual(row["Status"], "VERIFIED_FULL_PROVIDER_COHORT_LAST5")
        self.assertEqual(row["League Form Sample (Teams)"], 4)
        self.assertEqual(row["League Roster Size"], 4)
        self.assertEqual(row["Home Form Rank (League)"], 1)
        self.assertEqual(row["Home Form Tier"], "Q1")
        self.assertEqual(row["Away Form Rank (League)"], 4)
        self.assertEqual(row["Away Form Tier"], "Q4")
        self.assertEqual(row["Roster Team IDs"], "1|2|3|4")

    def test_partial_roster_pagination_fails_closed(self):
        row = self.calculate(roster_meta=roster_manifest(pagination=False))[0]
        self.assertEqual(row["Status"], "BLOCKED")
        self.assertEqual(row["Home Form Rank (League)"], "UNAVAILABLE: PROVIDER_PAGINATION_NOT_COMPLETE")

    def test_post_kickoff_match_is_not_used_and_incomplete_team_sample_blocks_cohort(self):
        matches = match_rows()
        matches[0]["kickoff_utc"] = "2026-12-06T10:00:00+00:00"
        row = self.calculate(matches=matches)[0]
        self.assertEqual(row["Status"], "BLOCKED")
        self.assertEqual(row["Reason"], "UNAVAILABLE: FULL_ROSTER_LAST5_SAMPLE_INCOMPLETE")

    def test_roster_snapshot_retrieved_after_target_kickoff_is_rejected(self):
        manifest = roster_manifest()
        manifest[0]["retrieved_utc"] = "2026-12-06T10:00:01+00:00"
        row = self.calculate(roster_meta=manifest)[0]
        self.assertEqual(row["Reason"], "UNAVAILABLE: PROVIDER_SNAPSHOT_NOT_CAPTURED_PRE_KICKOFF")

    def test_target_fixture_teams_must_be_in_complete_roster(self):
        roster = roster_rows()[:3]
        manifest = roster_manifest()
        manifest[0]["expected_team_count"] = "3"
        manifest[0]["observed_team_count"] = "3"
        row = self.calculate(roster=roster, roster_meta=manifest)[0]
        self.assertEqual(row["Reason"], "UNAVAILABLE: FIXTURE_TEAMS_NOT_IN_VERIFIED_LEAGUE_ROSTER")

    def test_exact_season_manifest_resolves_provider_league_id(self):
        target = fixture()
        target.pop("provider_league_id")
        row = build_league_form_rank_rows(
            [target], roster_rows(), roster_manifest(), match_rows(), match_manifest()
        )[0]
        self.assertEqual(row["Status"], "VERIFIED_FULL_PROVIDER_COHORT_LAST5")
        self.assertEqual(row["Provider League ID"], "L1")

    def test_fixture_keyed_roster_snapshots_support_multiple_dates_in_one_season(self):
        first = fixture()
        second = fixture()
        second["fixture_id"] = "TARGET-2"
        second["date"] = "2026-12-07"
        second["kickoff_utc"] = "2026-12-07T10:00:00+00:00"
        second["provider_home_id"] = "1"
        second["provider_away_id"] = "4"
        roster = roster_rows() + [
            {**row, "roster_snapshot_id": "R2"} for row in roster_rows()
        ]
        roster_meta = [
            {**roster_manifest()[0], "target_fixture_id": "TARGET-1"},
            {**roster_manifest()[0], "target_fixture_id": "TARGET-2", "roster_snapshot_id": "R2"},
        ]
        match_meta = [
            match_manifest()[0],
            {**match_manifest()[0], "target_fixture_id": "TARGET-2",
             "target_kickoff_utc": second["kickoff_utc"]},
        ]
        rows = build_league_form_rank_rows(
            [first, second], roster, roster_meta, match_rows(), match_meta
        )
        self.assertEqual(len(rows), 2)
        self.assertEqual([row["Status"] for row in rows], [
            "VERIFIED_FULL_PROVIDER_COHORT_LAST5",
            "VERIFIED_FULL_PROVIDER_COHORT_LAST5",
        ])
        self.assertEqual(rows[0]["Roster Snapshot ID"], "R1")
        self.assertEqual(rows[1]["Roster Snapshot ID"], "R2")

    def test_missing_season_to_provider_league_crosswalk_fails_closed(self):
        target = fixture()
        target.pop("provider_league_id")
        row = build_league_form_rank_rows(
            [target], roster_rows(), [], match_rows(), match_manifest()
        )[0]
        self.assertEqual(row["Reason"], "UNAVAILABLE: PROVIDER_LEAGUE_SEASON_CROSSWALK_NOT_PERSISTED")
    def test_ambiguous_season_to_provider_league_mapping_fails_closed(self):
        manifests = roster_manifest() + [{
            "provider_league_id": "L2",
            "league_season_id": "S1",
            "roster_snapshot_id": "R2",
            "status": "VERIFIED_COMPLETE",
            "pagination_complete": True,
            "expected_team_count": "4",
            "observed_team_count": "4",
            "max_time_utc": "2026-12-06T08:59:59+00:00",
            "retrieved_utc": "2026-12-06T09:00:00+00:00",
            "source_sha256": "c" * 64,
        }]
        target = fixture()
        target.pop("provider_league_id")
        row = build_league_form_rank_rows(
            [target], roster_rows(), manifests, match_rows(), match_manifest()
        )[0]
        self.assertEqual(row["Reason"], "UNAVAILABLE: PROVIDER_SEASON_TO_LEAGUE_CROSSWALK_AMBIGUOUS")


if __name__ == "__main__":
    unittest.main()
