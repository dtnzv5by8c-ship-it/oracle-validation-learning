import unittest

from scripts.footystats_team_stats import flatten_team_stats, get_team_stat, get_team_position


class FootyStatsTeamStatsTests(unittest.TestCase):
    def test_merges_complementary_stats_blocks(self):
        team = {
            "id": 101,
            "name": "Home FC",
            "table_position": 4,
            "stats": [
                {"seasonPPG_overall": 1.8, "seasonPPG_home": 2.1},
                {"seasonScoredAVG_overall": 1.6, "seasonConcededAVG_overall": 1.2},
                {"seasonBTTSPercentage_overall": 62.5},
            ],
        }
        flat, conflicts = flatten_team_stats(team)
        self.assertEqual(conflicts, {})
        self.assertEqual(flat["id"], 101)
        self.assertEqual(flat["name"], "Home FC")
        self.assertEqual(flat["table_position"], 4)
        self.assertEqual(flat["seasonPPG_overall"], 1.8)
        self.assertEqual(flat["seasonScoredAVG_overall"], 1.6)
        self.assertEqual(flat["seasonConcededAVG_overall"], 1.2)
        self.assertEqual(flat["seasonBTTSPercentage_overall"], 62.5)

    def test_conflicting_duplicate_stat_is_quarantined(self):
        team = {
            "id": 101,
            "stats": [
                {"seasonPPG_overall": 1.8},
                {"seasonPPG_overall": 2.0},
            ],
        }
        flat, conflicts = flatten_team_stats(team)
        self.assertNotIn("seasonPPG_overall", flat)
        self.assertEqual(conflicts["seasonPPG_overall"], [1.8, 2.0])
        value, status, source_key = get_team_stat(team, "seasonPPG_overall")
        self.assertIsNone(value)
        self.assertEqual(status, "CONFLICT")
        self.assertEqual(source_key, "seasonPPG_overall")

    def test_top_level_value_and_zero_are_preserved(self):
        team = {
            "table_position": 0,
            "risk": 0,
            "stats": [{"seasonPPG_overall": 0}, {"seasonMatchesPlayed_overall": 0}],
        }
        value, status, key = get_team_stat(team, "table_position")
        self.assertEqual((value, status, key), (0, "DIRECT", "table_position"))
        value, status, key = get_team_stat(team, "seasonPPG_overall")
        self.assertEqual((value, status, key), (0, "DIRECT", "seasonPPG_overall"))

    def test_position_uses_positive_alias_when_legacy_field_is_zero(self):
        team = {
            "id": 101,
            "table_position": 0,
            "stats": [{"leaguePosition_overall": 3}],
        }
        self.assertEqual(get_team_position(team), (3, "DIRECT", "leaguePosition_overall"))

    def test_position_rejects_disagreeing_positive_aliases(self):
        team = {
            "id": 101,
            "table_position": 3,
            "stats": [{"leaguePosition_overall": 4}],
        }
        value, status, source_key = get_team_position(team)
        self.assertIsNone(value)
        self.assertEqual(status, "CONFLICT")
        self.assertEqual(source_key, "TABLE_POSITION_ALIASES_DISAGREE")

    def test_position_does_not_promote_zero_or_fractional_values(self):
        self.assertEqual(
            get_team_position({"table_position": 0}),
            (None, "INVALID", "table_position"),
        )
        self.assertEqual(
            get_team_position({"table_position": 2.5}),
            (None, "INVALID", "table_position"),
        )

    def test_valid_position_survives_invalid_alias_sentinel(self):
        team = {
            "table_position": 5,
            "stats": [{"leaguePosition_overall": 0}],
        }
        self.assertEqual(get_team_position(team), (5, "DIRECT", "table_position"))

    def test_named_stat_wrapper_is_supported(self):
        team = {
            "stats": [
                {"name": "seasonPPG_overall", "value": 1.75},
                {"name": "seasonScoredAVG_overall", "value": 1.25},
            ]
        }
        self.assertEqual(get_team_stat(team, "seasonPPG_overall")[0], 1.75)
        self.assertEqual(get_team_stat(team, "seasonScoredAVG_overall")[0], 1.25)

    def test_documented_team_metric_keys_are_the_selected_keys(self):
        team = {
            "stats": [{
                "seasonPPG_overall": 1.9,
                "seasonScoredAVG_overall": 1.7,
                "seasonConcededAVG_overall": 1.1,
                "seasonAVG_overall": 2.8,
                "seasonBTTSPercentage_overall": 58,
                "seasonOver15Percentage_overall": 76,
                "seasonUnder45Percentage_overall": 94,
            }]
        }
        expected = {
            "seasonPPG_overall": 1.9,
            "seasonScoredAVG_overall": 1.7,
            "seasonConcededAVG_overall": 1.1,
            "seasonAVG_overall": 2.8,
            "seasonBTTSPercentage_overall": 58,
            "seasonOver15Percentage_overall": 76,
            "seasonUnder45Percentage_overall": 94,
        }
        for key, expected_value in expected.items():
            value, status, selected_key = get_team_stat(team, key)
            self.assertEqual(status, "DIRECT")
            self.assertEqual(selected_key, key)
            self.assertEqual(value, expected_value)


if __name__ == "__main__":
    unittest.main()
