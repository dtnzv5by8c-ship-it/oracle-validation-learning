import unittest

from scripts.footystats_league_table import extract_primary_league_table_positions


def payload():
    return {
        "success": True,
        "data": {
            "league_table": [
                {"id": "101", "position": 1, "points": 30},
                {"id": "202", "position": 2, "points": 27},
                {"id": "303", "position": 3, "points": 24},
            ],
            "all_matches_table_overall": [
                {"id": "999", "position": 1}
            ],
            "specific_tables": [
                {"round": "Group Stage", "table": [{"id": "888", "position": 1}]}
            ],
        },
    }


class FootyStatsLeagueTableTests(unittest.TestCase):
    def test_only_primary_league_table_is_admitted(self):
        positions, status = extract_primary_league_table_positions(payload())
        self.assertEqual(status, "VERIFIED_PRIMARY_LEAGUE_TABLE")
        self.assertEqual(positions, {"101": 1, "202": 2, "303": 3})
        self.assertNotIn("999", positions)
        self.assertNotIn("888", positions)

    def test_cup_or_multistage_null_primary_table_is_not_replaced(self):
        source = payload()
        source["data"]["league_table"] = None
        positions, status = extract_primary_league_table_positions(source)
        self.assertEqual(positions, {})
        self.assertEqual(status, "PRIMARY_LEAGUE_TABLE_NULL_CUP_OR_MULTI_STAGE")

    def test_missing_primary_table_is_not_replaced_by_aggregate_table(self):
        source = payload()
        del source["data"]["league_table"]
        positions, status = extract_primary_league_table_positions(source)
        self.assertEqual(positions, {})
        self.assertEqual(status, "PRIMARY_LEAGUE_TABLE_NULL_CUP_OR_MULTI_STAGE")

    def test_duplicate_team_id_fails_closed(self):
        source = payload()
        source["data"]["league_table"].append({"id": "101", "position": 4})
        positions, status = extract_primary_league_table_positions(source)
        self.assertEqual(positions, {})
        self.assertEqual(status, "PRIMARY_LEAGUE_TABLE_DUPLICATE_TEAM_ID")

    def test_duplicate_position_fails_closed(self):
        source = payload()
        source["data"]["league_table"][1]["position"] = 1
        positions, status = extract_primary_league_table_positions(source)
        self.assertEqual(positions, {})
        self.assertEqual(status, "PRIMARY_LEAGUE_TABLE_DUPLICATE_POSITION")

    def test_zero_fractional_or_missing_position_fails_closed(self):
        for value, expected in (
            (0, "PRIMARY_LEAGUE_TABLE_POSITION_NOT_POSITIVE_INTEGER"),
            (2.5, "PRIMARY_LEAGUE_TABLE_POSITION_NOT_POSITIVE_INTEGER"),
            (None, "PRIMARY_LEAGUE_TABLE_TEAM_ID_OR_POSITION_MISSING"),
        ):
            with self.subTest(value=value):
                source = payload()
                source["data"]["league_table"][1]["position"] = value
                positions, status = extract_primary_league_table_positions(source)
                self.assertEqual(positions, {})
                self.assertEqual(status, expected)

    def test_failed_provider_response_fails_closed(self):
        positions, status = extract_primary_league_table_positions({"success": False, "data": {}})
        self.assertEqual(positions, {})
        self.assertEqual(status, "PROVIDER_SUCCESS_FALSE")


if __name__ == "__main__":
    unittest.main()
