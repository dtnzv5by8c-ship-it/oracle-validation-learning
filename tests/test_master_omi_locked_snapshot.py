import unittest
from datetime import datetime, timezone

from scripts.validate_master_omi_locked_snapshot import (
    git_blob_sha1,
    parse_utc,
    require_before_kickoff,
    validate_exact_fixture_ids,
    PINNED_GIT_BLOBS,
    CURRENT_PROVIDER_MAX_REQUESTS_PER_ROLLING_60_MINUTES,
    CURRENT_PROVIDER_OPERATING_TARGET,
    CURRENT_PROVIDER_RESERVE,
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

    def test_locked_snapshot_pins_the_verified_dec9_actuals_blob(self):
        self.assertEqual(
            PINNED_GIT_BLOBS[
                "recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv"
            ],
            "386ea9974a57ed525f2954366ae2ca2432690515",
        )

    def test_historical_snapshot_validator_uses_archived_reporting_config(self):
        archived_config = "config/archive/master_omi_reporting_period_2026-12-04_2026-12-16.json"
        self.assertIn(archived_config, PINNED_GIT_BLOBS)
        self.assertNotIn("config/master_omi_reporting_period.json", PINNED_GIT_BLOBS)

    def test_current_provider_budget_is_rolling_hour_not_legacy_cumulative_cap(self):
        self.assertEqual(CURRENT_PROVIDER_MAX_REQUESTS_PER_ROLLING_60_MINUTES, 1500)
        self.assertEqual(CURRENT_PROVIDER_OPERATING_TARGET, 1350)
        self.assertEqual(CURRENT_PROVIDER_RESERVE, 150)

    def test_fixture_set_requires_exact_unique_parity(self):
        validate_exact_fixture_ids(["1", "2"], ["2", "1"], "test")
        with self.assertRaisesRegex(ValueError, "FIXTURE_ID_PARITY"):
            validate_exact_fixture_ids(["1", "2"], ["1", "3"], "test")
        with self.assertRaisesRegex(ValueError, "EXPECTED_IDS_INVALID"):
            validate_exact_fixture_ids(["1", "1"], ["1", "1"], "test")


if __name__ == "__main__":
    unittest.main()
