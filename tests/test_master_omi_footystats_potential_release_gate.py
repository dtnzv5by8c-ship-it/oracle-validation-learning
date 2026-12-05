import unittest

from scripts.validate_master_omi_footystats_potential import (
    FIELD_MAP,
    cache_row_is_admissible,
    direct_values,
    source_generation,
)

PERIOD = "OMI-2026-12-04_2026-12-16"
SPINE_SHA = "spine-hash"
ID_SET_SHA = "fixture-set-hash"
KICKOFF = "2026-12-05T12:00:00+00:00"
CAPTURE = "2026-12-05T10:00:00+00:00"


def fixture():
    return {
        "fixture_id": "9001",
        "provider_home_id": "11",
        "provider_away_id": "22",
        "league_season_id": "333",
        "kickoff_utc": KICKOFF,
        "home_team": "Home FC",
        "away_team": "Away FC",
    }


def cache_row():
    row = {
        "fixture_id": "9001",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "fs_match_potential_match_id": "9001",
        "fs_match_potential_home_id": "11",
        "fs_match_potential_away_id": "22",
        "fs_match_potential_season_id": "333",
        "fs_match_potential_kickoff_utc": KICKOFF,
        "fs_match_potential_retrieved_utc": CAPTURE,
        "fs_match_potential_status": "VERIFIED_PRE_KICKOFF",
        "fs_match_potential_provider_match_status": "incomplete",
        "fs_match_potential_provider_no_home_away": "0",
        "fs_match_potential_spine_sha256": SPINE_SHA,
        "fs_match_potential_fixture_id_set_sha256": ID_SET_SHA,
        "fs_match_potential_report_period_id": PERIOD,
    }
    for _, (field, source_key) in FIELD_MAP.items():
        row[field] = "0"
        row[field + "_status"] = "DIRECT_PROVIDER"
        row[field + "_source_key"] = source_key
    return row


def trusted():
    return {(SPINE_SHA, ID_SET_SHA, PERIOD)}


class FootyStatsPotentialReleaseGateTests(unittest.TestCase):
    def test_exact_identity_and_pre_kickoff_capture_admitted(self):
        self.assertTrue(cache_row_is_admissible(cache_row(), fixture(), trusted()))

    def test_zero_is_a_valid_direct_provider_value(self):
        values = direct_values(cache_row())
        self.assertEqual(len(values), 4)
        self.assertTrue(all(value == 0 for value in values.values()))

    def test_changed_fixture_id_is_rejected(self):
        changed = fixture()
        changed["fixture_id"] = "9002"
        self.assertFalse(cache_row_is_admissible(cache_row(), changed, trusted()))

    def test_changed_home_provider_id_is_rejected(self):
        changed = fixture()
        changed["provider_home_id"] = "999"
        self.assertFalse(cache_row_is_admissible(cache_row(), changed, trusted()))

    def test_changed_kickoff_is_rejected(self):
        changed = fixture()
        changed["kickoff_utc"] = "2026-12-05T13:00:00+00:00"
        self.assertFalse(cache_row_is_admissible(cache_row(), changed, trusted()))

    def test_post_kickoff_capture_is_rejected(self):
        changed = cache_row()
        changed["fs_match_potential_retrieved_utc"] = "2026-12-05T12:00:00+00:00"
        self.assertFalse(cache_row_is_admissible(changed, fixture(), trusted()))

    def test_unregistered_source_generation_is_rejected(self):
        changed = cache_row()
        changed["fs_match_potential_spine_sha256"] = "unknown"
        self.assertFalse(cache_row_is_admissible(changed, fixture(), trusted()))

    def test_completed_provider_match_is_rejected(self):
        changed = cache_row()
        changed["fs_match_potential_provider_match_status"] = "complete"
        self.assertFalse(cache_row_is_admissible(changed, fixture(), trusted()))

    def test_no_home_away_provider_match_is_rejected(self):
        changed = cache_row()
        changed["fs_match_potential_provider_no_home_away"] = "1"
        self.assertFalse(cache_row_is_admissible(changed, fixture(), trusted()))

    def test_missing_one_provider_field_does_not_fabricate_it(self):
        changed = cache_row()
        field = "fs_o25_potential"
        changed[field] = ""
        changed[field + "_status"] = "PROVIDER_FIELD_MISSING"
        values = direct_values(changed)
        self.assertEqual(len(values), 3)
        self.assertNotIn(field, values)


if __name__ == "__main__":
    unittest.main()
