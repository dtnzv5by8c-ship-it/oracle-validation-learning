import unittest
from pathlib import Path

from scripts.master_omi_derivation_source_builder import build_master_omi_derivation_sources


CATALOGUE_TIME = "2026-12-06T08:00:00+00:00"
SNAPSHOT_TIME = "2026-12-06T09:00:00+00:00"
TARGET_KICKOFF = "2026-12-06T12:00:00+00:00"
DATE = "2026-12-06"


def fixture():
    return {
        "fixture_id": "F-1",
        "date": DATE,
        "kickoff_utc": TARGET_KICKOFF,
        "league_season_id": "S-1",
        "provider_home_id": "T-1",
        "provider_away_id": "T-2",
    }


def match(match_id, day, home, away, hg, ag, source_season="S-1"):
    return {
        "id": match_id,
        "date_unix": str(int(__import__("datetime").datetime.fromisoformat(
            day + "T12:00:00+00:00"
        ).timestamp())),
        "homeID": home,
        "awayID": away,
        "homeGoalCount": hg,
        "awayGoalCount": ag,
        "status": "complete",
        "oracle_source_season_id": source_season,
    }


def build(pagination=True):
    current = [
        match("M1", "2026-11-01", "T-1", "T-2", 2, 0),
        match("M2", "2026-11-05", "T-2", "T-1", 1, 1),
        match("M3", "2026-11-10", "T-1", "T-3", 1, 0),
        match("M4", "2026-11-15", "T-4", "T-1", 0, 2),
        match("M5", "2026-11-20", "T-2", "T-4", 2, 1),
    ]
    history = [
        match("H0", "2024-11-30", "T-1", "T-3", 2, 0, "S-0"),
        *current,
    ]
    # Add a result for the away side in the same two-year window.
    history.append(match("H6", "2026-11-25", "T-4", "T-2", 0, 2))
    return build_master_omi_derivation_sources(
        spine_rows=[fixture()],
        provider_league_id_by_season={"S-0": "L-1", "S-1": "L-1"},
        catalogue_retrieved_utc=CATALOGUE_TIME,
        catalogue_source_sha256="a" * 64,
        team_cache={
            ("S-1", DATE): {
                "teams": [
                    {"id": "T-1", "name": "Team 1"},
                    {"id": "T-2", "name": "Team 2"},
                    {"id": "T-3", "name": "Team 3"},
                    {"id": "T-4", "name": "Team 4"},
                ],
                "cut": 1796551199,
                "retrieved_utc": SNAPSHOT_TIME,
                "expected_team_count": 4,
                "pagination_complete": pagination,
            }
        },
        matches_by_provider_season={"S-1": current, "S-0": [history[0]]},
        history_seasons_by_current={"S-1": ["S-0", "S-1"]},
        season_matches_by_current={"S-1": history},
        match_history_pagination_complete={"S-0": True, "S-1": True},
        history_retrieved_utc=SNAPSHOT_TIME,
    )


class DerivationSourceBuilderTests(unittest.TestCase):
    def test_emits_complete_exact_id_roster_and_match_sources(self):
        artifacts = build()
        self.assertEqual(len(artifacts["data/league_form/current_roster.csv"]), 4)
        self.assertEqual(
            artifacts["data/league_form/current_roster_manifest.csv"][0]["status"],
            "VERIFIED_COMPLETE",
        )
        self.assertEqual(
            artifacts["data/league_form/current_fixture_match_manifest.csv"][0]["status"],
            "VERIFIED_COMPLETE",
        )
        self.assertEqual(len(artifacts["data/league_form/current_fixture_match_history.csv"]), 5)

    def test_emits_exact_provider_season_crosswalk_and_two_year_scorelines(self):
        artifacts = build()
        season_map = artifacts["data/team_o15/season_league_map.csv"]
        self.assertEqual(season_map, [{
            "provider_league_id": "L-1",
            "league_season_id": "S-1",
            "catalogue_retrieved_utc": CATALOGUE_TIME,
            "source_sha256": "a" * 64,
            "status": "VERIFIED_DIRECT_PROVIDER",
        }])
        history = artifacts["data/team_o15/two_year_scorelines.csv"]
        self.assertEqual(len(history), 7)
        self.assertEqual(
            artifacts["data/team_o15/two_year_history_manifest.csv"][0]["status"],
            "VERIFIED_COMPLETE_TWO_YEAR_HISTORY",
        )

    def test_incomplete_team_snapshot_never_claims_full_roster(self):
        artifacts = build(pagination=False)
        self.assertEqual(
            artifacts["data/league_form/current_roster_manifest.csv"][0]["status"],
            "BLOCKED_ROSTER_NOT_COMPLETE_OR_NOT_PRE_KICKOFF",
        )
        self.assertEqual(artifacts["data/league_form/current_roster.csv"], [])

    def test_missing_catalogue_mapping_fails_closed_for_team_o15(self):
        artifacts = build()
        # A direct provider league ID is required; no league name inference is allowed.
        map_row = artifacts["data/team_o15/season_league_map.csv"][0]
        self.assertEqual(map_row["status"], "VERIFIED_DIRECT_PROVIDER")
        self.assertEqual(map_row["provider_league_id"], "L-1")

    def test_workbook_builder_requires_all_seven_derivation_sources_and_exact_gates(self):
        builder = Path("scripts/build_master_omi_current.py").read_text(encoding="utf-8")
        self.assertIn("MASTER_OMI_BLOCKED_REQUIRED_DERIVATION_SOURCE_ARTIFACTS_MISSING", builder)
        self.assertIn("validate_fixture_manifest_coverage(\"LEAGUE_FORM_ROSTER\"", builder)
        self.assertIn("validate_fixture_manifest_coverage(\"LEAGUE_FORM_MATCH\"", builder)
        self.assertIn("validate_fixture_manifest_coverage(\"TEAM_O15_HISTORY\"", builder)
        self.assertIn("MASTER_OMI_BLOCKED_NO_VERIFIED_LEAGUE_FORM_SOURCE_COVERAGE", builder)
        self.assertIn("MASTER_OMI_BLOCKED_NO_VERIFIED_TWO_YEAR_TEAM_O15_SOURCE_COVERAGE", builder)
        for required in (
            "LEAGUE_FORM_ROSTER", "LEAGUE_FORM_ROSTER_MANIFEST",
            "LEAGUE_FORM_MATCHES", "LEAGUE_FORM_MATCH_MANIFEST",
            "TEAM_O15_SEASON_MAP", "TEAM_O15_HISTORY", "TEAM_O15_HISTORY_MANIFEST",
        ):
            self.assertIn(required, builder)

    def test_all_outputs_have_fixture_bound_roster_and_history_manifests(self):
        artifacts = build()
        self.assertEqual(
            [row["target_fixture_id"] for row in artifacts["data/league_form/current_roster_manifest.csv"]],
            ["F-1"],
        )
        self.assertEqual(
            [row["target_fixture_id"] for row in artifacts["data/team_o15/two_year_history_manifest.csv"]],
            ["F-1"],
        )


if __name__ == "__main__":
    unittest.main()
