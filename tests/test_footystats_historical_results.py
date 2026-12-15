import unittest
from datetime import datetime, timedelta, timezone

from scripts.footystats_historical_results import (
    fixture_id_hash,
    validate_historical_candidates,
    verify_match_detail,
)

NOW = datetime(2026, 12, 15, 12, 0, tzinfo=timezone.utc)
CANDIDATE = {
    "fixture_id": "9001",
    "date": "2026-12-12",
    "kickoff_utc": "2026-12-12T15:00:00Z",
    "home_team": "Home FC",
    "away_team": "Away FC",
    "league_season_id": "16571",
    "league_code": "League A",
    "provider_home_id": "101",
    "provider_away_id": "202",
    "provider_status": "complete",
    "provider": "FootyStats",
    "identity_status": "EXACT_PROVIDER_FIXTURE_ID",
    "candidate_status": "PAST_FIXTURE_PENDING_DETAIL_VERIFICATION",
}
PERIOD = {
    "status": "LOCKED",
    "period_id": "OMI-2026-12-11_2026-12-23",
    "report_start_date": "2026-12-11",
    "report_end_date": "2026-12-23",
}
MANIFEST = {
    "status": "CANDIDATES_CAPTURED",
    "report_period_id": PERIOD["period_id"],
    "window_start": PERIOD["report_start_date"],
    "window_end": PERIOD["report_end_date"],
    "governed_leagues": 50,
    "provider": "FootyStats",
    "candidate_rows": 1,
    "unique_fixture_ids": 1,
    "fixture_id_set_sha256": fixture_id_hash(["9001"]),
    "as_of_utc": "2026-12-15T11:00:00Z",
    "exact_fixture_id_required": True,
    "home_away_order_preserved": True,
    "season_id_required": True,
    "kickoff_utc_required": True,
    "pre_match_features_included": False,
    "results_verified": False,
}
DETAIL = {
    "id": "9001",
    "homeID": "101",
    "awayID": "202",
    "competition_id": "16571",
    "date_unix": 1797087600,
    "status": "complete",
    "homeGoalCount": 2,
    "awayGoalCount": 1,
    "totalGoalCount": 3,
    "pre_match_home_ppg": 2.4,
    "pre_match_away_ppg": 0.8,
}


class HistoricalResultsIdentityTests(unittest.TestCase):
    def test_candidate_manifest_and_exact_identity_pass(self):
        validate_historical_candidates([CANDIDATE], MANIFEST, PERIOD)

    def test_duplicate_candidate_fixture_id_blocks(self):
        with self.assertRaisesRegex(ValueError, "DUPLICATE_FIXTURE_IDS"):
            validate_historical_candidates([CANDIDATE, CANDIDATE], {**MANIFEST, "candidate_rows": 2, "unique_fixture_ids": 2}, PERIOD)

    def test_candidate_with_future_kickoff_blocks(self):
        future = {**CANDIDATE, "kickoff_utc": "2026-12-20T15:00:00Z", "date": "2026-12-20"}
        with self.assertRaisesRegex(ValueError, "FUTURE_FIXTURE_IN_PAST_LANE"):
            validate_historical_candidates([future], MANIFEST, PERIOD)

    def test_wrong_period_blocks(self):
        with self.assertRaisesRegex(ValueError, "WINDOW_MISMATCH"):
            validate_historical_candidates([CANDIDATE], {**MANIFEST, "window_start": "2026-12-01"}, PERIOD)

    def test_exact_identity_and_result_are_verified(self):
        row = verify_match_detail(CANDIDATE, DETAIL, "2026-12-12T17:00:00Z")
        self.assertEqual(row["actuals_status"], "VERIFIED_ACTUALS")
        self.assertEqual(row["home_goals_actual"], 2)
        self.assertEqual(row["away_goals_actual"], 1)
        self.assertEqual(row["total_goals_actual"], 3)
        self.assertEqual(row["match_result_actual"], "HOME")
        self.assertEqual(row["btts_actual"], "YES")
        self.assertFalse(row["pre_match_features_used"])
        self.assertFalse(row["production_prediction_eligible"])
        self.assertNotIn("pre_match_home_ppg", row)

    def test_wrong_fixture_id_blocks(self):
        with self.assertRaisesRegex(ValueError, "FIXTURE_ID_MISMATCH"):
            verify_match_detail(CANDIDATE, {**DETAIL, "id": "9999"}, "2026-12-12T17:00:00Z")

    def test_swapped_home_away_ids_blocks(self):
        with self.assertRaisesRegex(ValueError, "HOME_TEAM_ID_MISMATCH"):
            verify_match_detail(CANDIDATE, {**DETAIL, "homeID": "202", "awayID": "101"}, "2026-12-12T17:00:00Z")

    def test_wrong_season_id_blocks(self):
        with self.assertRaisesRegex(ValueError, "LEAGUE_SEASON_ID_MISMATCH"):
            verify_match_detail(CANDIDATE, {**DETAIL, "competition_id": "999"}, "2026-12-12T17:00:00Z")

    def test_wrong_kickoff_blocks(self):
        with self.assertRaisesRegex(ValueError, "KICKOFF_MISMATCH"):
            verify_match_detail(CANDIDATE, {**DETAIL, "date_unix": 1797087601}, "2026-12-12T17:00:00Z")

    def test_results_cannot_be_retrieved_before_kickoff(self):
        with self.assertRaisesRegex(ValueError, "NOT_RETRIEVED_POST_KICKOFF"):
            verify_match_detail(CANDIDATE, DETAIL, "2026-12-12T14:59:59Z")

    def test_not_completed_match_has_no_actual_values(self):
        row = verify_match_detail(CANDIDATE, {**DETAIL, "status": "incomplete"}, "2026-12-12T17:00:00Z")
        self.assertEqual(row["actuals_status"], "NOT_COMPLETED")
        self.assertEqual(row["home_goals_actual"], "")

    def test_complete_match_without_score_is_not_verified(self):
        row = verify_match_detail(CANDIDATE, {**DETAIL, "homeGoalCount": None}, "2026-12-12T17:00:00Z")
        self.assertEqual(row["actuals_status"], "ACTUALS_MISSING")
        self.assertEqual(row["home_goals_actual"], "")

    def test_invalid_total_score_blocks(self):
        with self.assertRaisesRegex(ValueError, "TOTAL_GOALS_MISMATCH"):
            verify_match_detail(CANDIDATE, {**DETAIL, "totalGoalCount": 4}, "2026-12-12T17:00:00Z")


if __name__ == "__main__":
    unittest.main()
