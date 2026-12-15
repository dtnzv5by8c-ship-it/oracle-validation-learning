import unittest
from datetime import datetime, timezone

from scripts.master_omi_temporal_lanes import (
    FUTURE_PREMATCH,
    HISTORICAL_ACTUALS_ONLY,
    PREMATCH_CAPTURE_UNAVAILABLE,
    classify_temporal_lane,
    exact_provider_fixture_identity,
    prematch_capture_is_valid,
    unavailable_lane_row,
)


class MasterOMITemporalLaneTests(unittest.TestCase):
    def test_fixture_after_capture_time_is_future_lane(self):
        self.assertEqual(
            classify_temporal_lane("2026-12-16T12:00:00Z", "2026-12-15T10:00:00Z"),
            FUTURE_PREMATCH,
        )

    def test_fixture_before_or_equal_to_capture_time_is_historical_lane(self):
        self.assertEqual(
            classify_temporal_lane("2026-12-14T12:00:00Z", "2026-12-15T10:00:00Z"),
            HISTORICAL_ACTUALS_ONLY,
        )
        self.assertEqual(
            classify_temporal_lane("2026-12-15T10:00:00Z", "2026-12-15T10:00:00Z"),
            HISTORICAL_ACTUALS_ONLY,
        )

    def test_naive_or_missing_timestamp_fails_closed(self):
        for kickoff, captured in (
            ("2026-12-16T12:00:00", "2026-12-15T10:00:00Z"),
            ("", "2026-12-15T10:00:00Z"),
            ("2026-12-16T12:00:00Z", "2026-12-15T10:00:00"),
        ):
            with self.subTest(kickoff=kickoff, captured=captured):
                with self.assertRaises(ValueError):
                    classify_temporal_lane(kickoff, captured)

    def test_pre_match_cutoff_and_retrieval_must_both_precede_kickoff(self):
        self.assertTrue(prematch_capture_is_valid(
            "2026-12-16T12:00:00Z", "2026-12-16T10:00:00Z", "2026-12-16T11:00:00Z"
        ))
        self.assertFalse(prematch_capture_is_valid(
            "2026-12-16T12:00:00Z", "2026-12-16T12:00:00Z", "2026-12-16T11:00:00Z"
        ))
        self.assertFalse(prematch_capture_is_valid(
            "2026-12-16T12:00:00Z", "2026-12-16T10:00:00Z", "2026-12-16T12:00:00Z"
        ))

    def test_exact_provider_identity_requires_ordered_teams_season_and_exact_kickoff(self):
        fixture = {
            "fixture_id": "123", "provider_home_id": "11", "provider_away_id": "22",
            "league_season_id": "333", "kickoff_utc": "2026-12-16T12:00:00+00:00",
        }
        provider = {
            "id": "123", "homeID": "11", "awayID": "22", "competition_id": "333",
            "date_unix": datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc).timestamp(),
        }
        self.assertEqual(exact_provider_fixture_identity(fixture, provider), (
            True, "EXACT_PROVIDER_FIXTURE_ID_TEAM_SEASON_AND_KICKOFF"
        ))
        for key, changed in (
            ("homeID", "22"), ("awayID", "11"), ("competition_id", "334"),
        ):
            altered = dict(provider, **{key: changed})
            self.assertFalse(exact_provider_fixture_identity(fixture, altered)[0])
        altered = dict(provider, date_unix=datetime(
            2026, 12, 16, 12, 1, tzinfo=timezone.utc
        ).timestamp())
        self.assertEqual(exact_provider_fixture_identity(fixture, altered)[1], "EXACT_IDENTITY_MISMATCH:kickoff_utc")

    def test_historical_placeholder_never_invents_numeric_zero(self):
        fixture = {
            "fixture_id": "123", "date": "2026-12-14", "kickoff_utc": "2026-12-14T10:00:00Z",
            "home_team": "Home", "away_team": "Away", "league_code": "League",
            "league_season_id": "333", "provider_home_id": "11", "provider_away_id": "22",
        }
        row = unavailable_lane_row(
            ["fixture_id", "home_team", "away_team", "league_season_id", "provider_home_id",
             "provider_away_id", "home_last5_n", "home_last5_ppg", "home_history_status",
             "intelligence_status", "temporal_data_lane", "pre_match_capture_status",
             "pre_match_unavailable_reason"],
            fixture,
            identity_fields=list(fixture),
        )
        self.assertEqual(row["fixture_id"], "123")
        self.assertEqual(row["home_last5_n"], "")
        self.assertEqual(row["home_last5_ppg"], "")
        self.assertEqual(row["home_history_status"], PREMATCH_CAPTURE_UNAVAILABLE)
        self.assertEqual(row["intelligence_status"], HISTORICAL_ACTUALS_ONLY)
        self.assertEqual(row["temporal_data_lane"], HISTORICAL_ACTUALS_ONLY)


if __name__ == "__main__":
    unittest.main()
