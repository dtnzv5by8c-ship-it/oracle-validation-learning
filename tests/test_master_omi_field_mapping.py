import unittest

from scripts.master_omi_field_mapping import (
    current_summary_fields,
    prediction_release_gate,
    validate_exact_fixture_identity,
)


class MasterOMIFieldMappingTests(unittest.TestCase):
    def setUp(self):
        self.fixture = {
            "fixture_id": "9001",
            "date": "2026-11-29",
            "home_team": "Home FC",
            "away_team": "Away FC",
            "provider_home_id": "101",
            "provider_away_id": "202",
            "league_season_id": "17115",
        }
        self.intel = {
            "fixture_id": "9001",
            "home_team": "Home FC",
            "away_team": "Away FC",
            "provider_home_id": "101",
            "provider_away_id": "202",
            "league_season_id": "17115",
            "home_last5_form": "W W D L W",
            "away_last5_form": "L D W L D",
            "fs_home_table_position": "4",
            "fs_away_table_position": "9",
            "fs_home_table_position_status": "DIRECT_PROVIDER",
            "fs_away_table_position_status": "DIRECT_PROVIDER",
            "h2h_sample_n": "2",
            "h2h_status": "VERIFIED_PRE_KICKOFF",
            "h2h_last5_summary": "2026-02-01 Home FC 2-1 Away FC",
            "h2h_avg_goals": "2.5",
        }
        self.team = {
            "fixture_id": "9001",
            "home_team": "Home FC",
            "away_team": "Away FC",
            "provider_home_id": "101",
            "provider_away_id": "202",
            "league_season_id": "17115",
            "league_code": "Japan J1 League",
            "home_last5_gf_m": "1.6",
            "away_last5_gf_m": "1.2",
            "home_last5_ga_m": "1.0",
            "away_last5_ga_m": "1.4",
            "home_last5_ppg": "2.0",
            "away_last5_ppg": "1.0",
        }

    def test_exact_identity_maps_current_group_home_vs_away(self):
        fields = current_summary_fields(self.fixture, self.intel, self.team)
        self.assertEqual(fields["League"], "Japan J1 League")
        self.assertEqual(fields["Fixture"], "Home FC vs Away FC")
        self.assertEqual(fields["Recent Form (5)"], "W W D L W vs L D W L D")
        self.assertEqual(fields["Recent Form Points (Last 5)"], "10 vs 5")
        self.assertEqual(fields["League Position"], "4 vs 9")
        self.assertEqual(fields["Avg. Goals Scored (Last 5)"], "1.6 vs 1.2")
        self.assertEqual(fields["Avg. Goals Conceded (Last 5)"], "1.0 vs 1.4")
        self.assertEqual(fields["Avg. Points (Last 5)"], "2.0 vs 1.0")
        self.assertEqual(fields["TOTAL Index"], "UNAVAILABLE: SOURCE INDEX NOT PRESENT")
        self.assertEqual(fields["H2H Last 5 Summary"], "2026-02-01 Home FC 2-1 Away FC")
        self.assertEqual(fields["H2H Avg Total Goals"], "2.5")

    def test_identity_mismatch_fails_closed(self):
        bad_intel = dict(self.intel, away_team="Wrong Team")
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            validate_exact_fixture_identity(self.fixture, bad_intel, self.team)

    def test_missing_five_match_form_is_not_misrepresented_as_points(self):
        intel = dict(self.intel, home_last5_form="W D", away_last5_form="L")
        fields = current_summary_fields(self.fixture, intel, self.team)
        self.assertEqual(fields["Recent Form Points (Last 5)"], "UNAVAILABLE: BOTH TEAMS NEED FIVE VERIFIED MATCHES")

    def test_h2h_is_explicitly_unavailable_when_no_sample(self):
        intel = dict(self.intel, h2h_sample_n="0", h2h_status="UNAVAILABLE_NO_AUTHORITATIVE_H2H",
                     h2h_last5_summary="UNAVAILABLE", h2h_avg_goals="UNAVAILABLE")
        fields = current_summary_fields(self.fixture, intel, self.team)
        self.assertEqual(fields["H2H Last 5 Summary"], "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H")
        self.assertEqual(fields["H2H Avg Total Goals"], "UNAVAILABLE: NO_VERIFIED_SOURCE_VALUE")

    def test_production_forecasts_require_same_generation_certification(self):
        manifest = {"report_period_id":"OMI-X", "generated_utc":"2026-11-29T00:00:00Z"}
        integration = {
            "production_certification": False,
            "report_period_id":"OMI-X",
            "source_generated_utc":"2026-11-29T00:00:00Z",
            "rolling_spine_sha256":"abc",
            "fixture_id_set_sha256":"def",
            "governed_fixture_rows":1,
        }
        allowed, reason = prediction_release_gate(integration, manifest, "abc", "def", 1, [])
        self.assertFalse(allowed)
        self.assertIn("V1.6 PRODUCTION NOT CERTIFIED", reason)


if __name__ == "__main__":
    unittest.main()
