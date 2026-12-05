import unittest
from openpyxl import Workbook

from scripts.master_omi_market_implied import (
    build_market_implied_rows,
    build_market_implied_sheet,
    market_implied_row,
)


def fixture():
    return {
        "fixture_id": "FIX-1",
        "date": "2026-12-06",
        "kickoff_utc": "2026-12-06T12:00:00+00:00",
        "league_code": "LEAGUE-X",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "league_season_id": "SEASON-1",
        "provider_home_id": "100",
        "provider_away_id": "200",
    }


def source():
    return {
        "source_match_id": "FIX-1",
        "source_provider": "FootyStats",
        "date_utc": "2026-12-06T12:00:00+00:00",
        "league_id": "SEASON-1",
        "home_id": "100",
        "away_id": "200",
        "source_retrieved_utc": "2026-12-05T08:00:00+00:00",
        "odds_ft_home_team_win": "2.0",
        "odds_ft_draw": "3.0",
        "odds_ft_away_team_win": "4.0",
    }


class MarketImpliedTests(unittest.TestCase):
    def test_normalises_inverse_decimal_odds_to_one_hundred(self):
        row = market_implied_row(fixture(), source())
        self.assertEqual(row["Status"], "VERIFIED_PRE_KICKOFF_MARKET_IMPLIED_1X2")
        self.assertAlmostEqual(
            row["Market-Implied Home % (No-Vig)"]
            + row["Market-Implied Draw % (No-Vig)"]
            + row["Market-Implied Away % (No-Vig)"],
            100.0,
            places=5,
        )
        self.assertAlmostEqual(row["Market-Implied Home % (No-Vig)"], 54.545455, places=5)
        self.assertAlmostEqual(row["Raw Overround %"], 8.333333, places=5)

    def test_rejects_wrong_team_season_and_fixture_identity(self):
        bad = source()
        bad["away_id"] = "999"
        row = market_implied_row(fixture(), bad)
        self.assertEqual(row["Status"], "UNAVAILABLE: SOURCE_TEAM_OR_SEASON_ID_MISMATCH")

    def test_rejects_kickoff_mismatch(self):
        bad = source()
        bad["date_utc"] = "2026-12-06T11:00:00+00:00"
        row = market_implied_row(fixture(), bad)
        self.assertEqual(row["Status"], "UNAVAILABLE: SOURCE_KICKOFF_MISMATCH")

    def test_rejects_post_kickoff_odds_capture(self):
        bad = source()
        bad["source_retrieved_utc"] = "2026-12-06T12:00:00+00:00"
        row = market_implied_row(fixture(), bad)
        self.assertEqual(row["Status"], "UNAVAILABLE: SOURCE_NOT_RETRIEVED_PRE_KICKOFF")

    def test_rejects_zero_or_missing_decimal_odds(self):
        bad = source()
        bad["odds_ft_draw"] = "0"
        row = market_implied_row(fixture(), bad)
        self.assertEqual(row["Status"], "UNAVAILABLE: INVALID_OR_INCOMPLETE_1X2_ODDS")

    def test_builds_one_row_for_every_current_fixture_and_keeps_missing_explicit(self):
        second = dict(fixture(), fixture_id="FIX-2", provider_home_id="101", provider_away_id="201")
        rows = build_market_implied_rows([fixture(), second], [source()])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["Status"], "VERIFIED_PRE_KICKOFF_MARKET_IMPLIED_1X2")
        self.assertEqual(rows[1]["Status"], "UNAVAILABLE: NO_EXACT_ODDS_SNAPSHOT")

    def test_duplicate_source_fixture_ids_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_SOURCE_MATCH_ID"):
            build_market_implied_rows([fixture()], [source(), source()])

    def test_worksheet_is_separate_and_has_complete_fixture_id_set(self):
        wb = Workbook()
        wb.active.title = "Market Intelligence CURRENT"
        result = build_market_implied_sheet(wb, [fixture()], [source()])
        self.assertEqual(result["verified_market_odds_rows"], 1)
        self.assertIn("Market-Implied 1X2", wb.sheetnames)
        sheet = wb["Market-Implied 1X2"]
        self.assertEqual(sheet["A2"].value, "FIX-1")
        self.assertEqual(sheet["Q2"].value, "")
        self.assertEqual(sheet.max_column, 17)


if __name__ == "__main__":
    unittest.main()
