import unittest
from datetime import datetime, timezone

from scripts.validate_master_omi_locked_snapshot import (
    PINNED_GIT_BLOBS,
    git_blob_sha1,
    parse_utc,
    require_before_kickoff,
    validate_exact_fixture_ids,
    validate_post_match_actuals,
)


class LockedSnapshotValidationTests(unittest.TestCase):
    def test_git_blob_oid_matches_known_example(self):
        self.assertEqual(
            git_blob_sha1(b"test\n"),
            "9daeafb9864cf43055ae93beb0afd6c7d144bfa4",
        )

    def test_parse_utc_requires_timezone(self):
        with self.assertRaisesRegex(ValueError, "TIMEZONE_NAIVE"):
            parse_utc("2026-12-04T12:00:00", "kickoff")

    def test_cutoff_must_be_strictly_before_kickoff(self):
        kickoff = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
        require_before_kickoff("2026-12-04T11:59:59+00:00", kickoff, "ok")
        with self.assertRaisesRegex(ValueError, "NON_PREMATCH_TIMESTAMP"):
            require_before_kickoff("2026-12-04T12:00:00+00:00", kickoff, "equal")
        with self.assertRaisesRegex(ValueError, "NON_PREMATCH_TIMESTAMP"):
            require_before_kickoff("2026-12-04T12:00:01+00:00", kickoff, "after")

    def test_mutable_actuals_file_is_not_part_of_immutable_prematch_blob_pins(self):
        self.assertNotIn(
            "recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv",
            PINNED_GIT_BLOBS,
        )

    def test_current_cohort_actuals_are_revalidated_and_can_expand_as_matches_finish(self):
        spine = [{
            "fixture_id": "8581489",
            "date": "2026-12-04",
            "league_code": "Paraguay Primera Division",
            "home_team": "Guaraní",
            "away_team": "Sportivo Trinidense",
            "kickoff_utc": "2026-12-04T23:00:00+00:00",
        }]
        verified = {
            "provider_fixture_id": "8581489",
            "date": "2026-12-04",
            "league_code": "Paraguay Primera Division",
            "home_team": "Guaraní",
            "away_team": "Sportivo Trinidense",
            "provider_status": "complete",
            "provider_kickoff_unix": "1796425200",
            "provider_kickoff_utc_date": "2026-12-04",
            "kickoff_chronology_status": "MATCH_DATE_CONFIRMED",
            "actuals_status": "VERIFIED_ACTUALS",
            "home_goals_actual": "1",
            "away_goals_actual": "1",
            "total_goals_actual": "2",
            "btts_actual": "YES",
            "source": "FootyStats Match Details API",
            "retrieved_utc": "2026-12-05T09:43:17+00:00",
            "production_model_logic_changed": "FALSE",
            "master_omi_a_et_changed": "FALSE",
        }
        before = validate_post_match_actuals(
            spine, [verified],
            now_utc=datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(before["verified_actuals_rows"], 1)
        self.assertEqual(before["not_completed_or_unverified_rows"], 0)
        self.assertEqual(before["mode"], "MUTABLE_POST_MATCH_SOURCE_REVALIDATED")

        # A later post-match source capture is allowed to change its retrieval
        # timestamp without invalidating the immutable pre-match snapshot.
        later = dict(verified, retrieved_utc="2026-12-06T01:09:21.146414+00:00")
        after = validate_post_match_actuals(
            spine, [later],
            now_utc=datetime(2026, 12, 6, 2, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(after["verified_actuals_rows"], 1)

    def test_actuals_row_parity_and_duplicates_are_still_fail_closed(self):
        spine = [{
            "fixture_id": "8581489",
            "date": "2026-12-04",
            "league_code": "Paraguay Primera Division",
            "home_team": "Guaraní",
            "away_team": "Sportivo Trinidense",
            "kickoff_utc": "2026-12-04T23:00:00+00:00",
        }]
        source = {
            "provider_fixture_id": "8581489",
            "date": "2026-12-04",
            "league_code": "Paraguay Primera Division",
            "home_team": "Guaraní",
            "away_team": "Sportivo Trinidense",
            "provider_status": "complete",
            "provider_kickoff_unix": "1796425200",
            "provider_kickoff_utc_date": "2026-12-04",
            "kickoff_chronology_status": "MATCH_DATE_CONFIRMED",
            "actuals_status": "VERIFIED_ACTUALS",
            "home_goals_actual": "1",
            "away_goals_actual": "1",
            "total_goals_actual": "2",
            "btts_actual": "YES",
            "source": "FootyStats Match Details API",
            "retrieved_utc": "2026-12-05T09:43:17+00:00",
            "production_model_logic_changed": "FALSE",
            "master_omi_a_et_changed": "FALSE",
        }
        now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
        with self.assertRaisesRegex(ValueError, "ACTUALS_FIXTURE_ID_PARITY"):
            validate_post_match_actuals(spine, [], now_utc=now)
        with self.assertRaisesRegex(ValueError, "ACTUALS_FIXTURE_ID_PARITY"):
            validate_post_match_actuals(spine, [source, source], now_utc=now)

    def test_fixture_set_requires_exact_unique_parity(self):
        validate_exact_fixture_ids(["1", "2"], ["2", "1"], "test")
        with self.assertRaisesRegex(ValueError, "FIXTURE_ID_PARITY"):
            validate_exact_fixture_ids(["1", "2"], ["1", "3"], "test")
        with self.assertRaisesRegex(ValueError, "EXPECTED_IDS_INVALID"):
            validate_exact_fixture_ids(["1", "1"], ["1", "1"], "test")


if __name__ == "__main__":
    unittest.main()
