from pathlib import Path
import unittest

from scripts.master_omi_field_mapping import (
    current_summary_fields,
    footystats_empirical_fields,
    footystats_provider_xg_fields,
    prediction_release_gate,
    validate_exact_fixture_identity,
)


class MasterOMIFieldMappingTests(unittest.TestCase):
    def setUp(self):
        self.fixture = {
            "fixture_id": "9001", "date": "2026-11-29",
            "kickoff_utc": "2026-11-29T13:00:00+00:00",
            "home_team": "Home FC", "away_team": "Away FC",
            "provider_home_id": "101", "provider_away_id": "202",
            "league_season_id": "17115",
        }
        self.intel = {
            "fixture_id": "9001", "home_team": "Home FC", "away_team": "Away FC",
            "provider_home_id": "101", "provider_away_id": "202", "league_season_id": "17115",
            "home_last5_form": "W W D L W", "away_last5_form": "L D W L D",
            "fs_home_table_position": "4", "fs_away_table_position": "9",
            "fs_home_table_position_status": "DIRECT_PROVIDER",
            "fs_away_table_position_status": "DIRECT_PROVIDER",
            "fs_home_table_position_source_key": "table_position",
            "fs_away_table_position_source_key": "table_position",
            "fs_home_table_position_provider_team_id": "101",
            "fs_away_table_position_provider_team_id": "202",
            "fs_home_table_position_snapshot_cutoff_utc": "2026-11-29T12:59:59+00:00",
            "fs_away_table_position_snapshot_cutoff_utc": "2026-11-29T12:59:59+00:00",
            "fs_home_table_position_snapshot_retrieved_utc": "2026-11-29T10:00:00+00:00",
            "fs_away_table_position_snapshot_retrieved_utc": "2026-11-29T10:00:00+00:00",
            "h2h_sample_n": "2", "h2h_status": "VERIFIED_PRE_KICKOFF",
            "h2h_last5_summary": "2026-02-01 Home FC 2-1 Away FC", "h2h_avg_goals": "2.5",
            "h2h_current_home_avg_goals": "1.5",
            "h2h_current_away_avg_goals": "1.0",
            "h2h_available_history_window": "2025-10-01 to 2026-02-01",
            "h2h_goal_trend": "INSUFFICIENT_SAMPLE",
            "h2h_current_home_avg_goals": "1.5",
            "h2h_current_away_avg_goals": "1.0",
            "h2h_available_history_window": "2025-10-01 to 2026-02-01",
            "h2h_goal_trend": "INSUFFICIENT_SAMPLE",
        }
        self.team = {
            "fixture_id": "9001", "home_team": "Home FC", "away_team": "Away FC",
            "provider_home_id": "101", "provider_away_id": "202", "league_season_id": "17115",
            "league_code": "Japan J1 League",
            "home_last5_gf_m": "1.6", "away_last5_gf_m": "1.2",
            "home_last5_ga_m": "1.0", "away_last5_ga_m": "1.4",
            "home_last5_ppg": "2.0", "away_last5_ppg": "1.0",
        }

    def test_exact_identity_maps_home_vs_away_groups(self):
        fields = current_summary_fields(self.fixture, self.intel, self.team)
        self.assertEqual(fields["League"], "Japan J1 League")
        self.assertEqual(fields["Fixture"], "Home FC vs Away FC")
        self.assertEqual(fields["Recent Form (5)"], "W W D L W vs L D W L D")
        self.assertEqual(fields["Recent Form Points (Last 5)"], "10 vs 5")
        self.assertEqual(fields["League Position"], "4 vs 9")
        self.assertEqual(fields["League Table Status"], "VERIFIED_PRE_KICKOFF_PROVIDER_SNAPSHOT")
        self.assertEqual(fields["Avg. Goals Scored (Last 5)"], "1.6 vs 1.2")
        self.assertEqual(fields["Avg. Goals Conceded (Last 5)"], "1.0 vs 1.4")
        self.assertEqual(fields["Avg. Points (Last 5)"], "2.0 vs 1.0")
        self.assertEqual(fields["TOTAL Index"], "UNAVAILABLE: SOURCE INDEX NOT PRESENT")
        self.assertEqual(fields["H2H Last 5 Summary"], "2026-02-01 Home FC 2-1 Away FC")
        self.assertEqual(fields["H2H Last-5"], "2026-02-01: 2-1")
        self.assertEqual(fields["H2H Avg Total Goals"], 2.5)
        self.assertEqual(fields["H2H Available History Window"], "2025-10-01 to 2026-02-01")
        self.assertEqual(fields["H2H Current Home Avg Goals"], 1.5)
        self.assertEqual(fields["H2H Current Away Avg Goals"], 1.0)
        self.assertEqual(fields["H2H Avg Total Goals (2Y Available)"], 2.5)
        self.assertEqual(fields["H2H Sample N (2Y Available)"], 2)
        self.assertEqual(fields["H2H Goal Trend"], "INSUFFICIENT_SAMPLE")
        self.assertEqual(fields["H2H Available History Window"], "2025-10-01 to 2026-02-01")
        self.assertEqual(fields["H2H Current Home Avg Goals"], 1.5)
        self.assertEqual(fields["H2H Current Away Avg Goals"], 1.0)
        self.assertEqual(fields["H2H Avg Total Goals (2Y Available)"], 2.5)
        self.assertEqual(fields["H2H Sample N (2Y Available)"], 2)
        self.assertEqual(fields["H2H Goal Trend"], "INSUFFICIENT_SAMPLE")

    def test_h2h_compact_field_is_populated_latest_first(self):
        intel = dict(
            self.intel,
            h2h_sample_n="2",
            h2h_last5_summary=(
                "2025-12-15 Home FC 1-0 Away FC\n"
                "2026-02-01 Home FC 2-1 Away FC"
            ),
        )
        fields = current_summary_fields(self.fixture, intel, self.team)
        self.assertEqual(fields["H2H Last-5"], "2026-02-01: 2-1; 2025-12-15: 1-0")

    def test_zero_provider_table_position_is_not_presented_as_rank(self):
        bad = dict(self.intel, fs_home_table_position="0")
        fields = current_summary_fields(self.fixture, bad, self.team)
        self.assertEqual(
            fields["League Position"],
            "UNAVAILABLE: PROVIDER_TABLE_POSITION_INVALID_OR_MISSING",
        )
        self.assertEqual(
            fields["Home League Position"],
            "UNAVAILABLE: PROVIDER_TABLE_POSITION_INVALID_OR_MISSING",
        )
        self.assertEqual(fields["Away League Position"], "9")
        self.assertEqual(
            fields["League Table Status"],
            "PARTIAL_OR_INVALID_PROVIDER_TABLE_POSITION",
        )

    def test_builder_uses_validated_league_positions_for_duplicate_footystats_fields(self):
        builder = Path("scripts/build_master_omi_current.py").read_text(encoding="utf-8")
        self.assertIn(
            'row_data["FootyStats Home League Position"] = row_data["Home League Position"]',
            builder,
        )
        self.assertIn(
            'row_data["FootyStats Away League Position"] = row_data["Away League Position"]',
            builder,
        )

    def test_cross_team_identity_mismatch_fails_closed(self):
        bad = dict(self.intel, away_team="Wrong Team")
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            validate_exact_fixture_identity(self.fixture, bad, self.team)

    def test_points_are_not_computed_from_incomplete_form(self):
        bad = dict(self.intel, home_last5_form="W D", away_last5_form="L")
        fields = current_summary_fields(self.fixture, bad, self.team)
        self.assertEqual(fields["Recent Form Points (Last 5)"],
                         "UNAVAILABLE: BOTH TEAMS NEED FIVE VERIFIED MATCHES")

    def test_h2h_no_sample_is_explicitly_classified(self):
        bad = dict(self.intel, h2h_sample_n="0",
                   h2h_status="UNAVAILABLE_NO_AUTHORITATIVE_H2H",
                   h2h_last5_summary="UNAVAILABLE", h2h_avg_goals="UNAVAILABLE")
        fields = current_summary_fields(self.fixture, bad, self.team)
        self.assertEqual(fields["H2H Last 5 Summary"],
                         "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H")
        self.assertEqual(fields["H2H Last-5"],
                         "UNAVAILABLE: NO MATCHED SAME-LEAGUE H2H")
        self.assertEqual(fields["H2H Avg Total Goals"],
                         "UNAVAILABLE: NO_VERIFIED_SOURCE_VALUE")

    def _direct_provider_stat(self, side, metric, value, source_key):
        prefix="home_" if side=="home" else "away_"
        return {
            f"fs_{prefix}{metric}":str(value),
            f"fs_{prefix}{metric}_status":"DIRECT_PROVIDER",
            f"fs_{prefix}{metric}_source_key":source_key,
            f"fs_{prefix}{metric}_provider_team_id":self.fixture["provider_home_id" if side=="home" else "provider_away_id"],
            f"fs_{prefix}{metric}_provider_team_name":self.fixture["home_team" if side=="home" else "away_team"],
            f"fs_{prefix}{metric}_snapshot_cutoff_utc":"2026-11-29T10:00:00+00:00",
            f"fs_{prefix}{metric}_snapshot_retrieved_utc":"2026-11-29T10:10:00+00:00",
        }

    def test_empirical_goal_fields_are_means_of_two_exact_team_sides(self):
        intel=dict(self.intel)
        for side,values in {
            "home":{"avg_goals":2.8,"btts_pct":55,"over15_pct":75,"over25_pct":50,"under45_pct":95},
            "away":{"avg_goals":3.1,"btts_pct":65,"over15_pct":80,"over25_pct":60,"under45_pct":90},
        }.items():
            for metric,value in values.items():
                intel.update(self._direct_provider_stat(side,metric,value,"season_"+metric))
        fields=footystats_empirical_fields(self.fixture,intel)
        self.assertAlmostEqual(fields["FootyStats Pre-Match Avg Goals (Empirical)"],2.95)
        self.assertAlmostEqual(fields["FootyStats Pre-Match BTTS % (Empirical)"],60)
        self.assertAlmostEqual(fields["FootyStats Pre-Match O1.5 % (Empirical)"],77.5)
        self.assertAlmostEqual(fields["FootyStats Pre-Match O2.5 % (Empirical)"],55)
        self.assertAlmostEqual(fields["FootyStats Pre-Match U1.5 % (Derived)"],22.5)
        self.assertAlmostEqual(fields["FootyStats Pre-Match U2.5 % (Derived)"],45)
        self.assertAlmostEqual(fields["FootyStats Pre-Match U4.5 % (Empirical)"],92.5)
        self.assertTrue(str(fields["FootyStats Pre-Match O0.5 %"]).startswith("UNAVAILABLE:"))

    def test_empirical_pair_fails_closed_if_one_side_missing_or_cross_team(self):
        intel=dict(self.intel)
        for metric,value in (("over15_pct",76),("over25_pct",58)):
            intel.update(self._direct_provider_stat("home",metric,value,"provider_"+metric))
        away=intel.update(self._direct_provider_stat("away","over15_pct",81,"provider_over15"))
        intel["fs_away_over15_pct_provider_team_id"]="999"
        fields=footystats_empirical_fields(self.fixture,intel)
        self.assertTrue(str(fields["FootyStats Pre-Match O1.5 % (Empirical)"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["FootyStats Pre-Match O2.5 % (Empirical)"]).startswith("UNAVAILABLE:"))


    def test_provider_retrieval_timestamp_must_also_be_pre_kickoff(self):
        intel=dict(self.intel)
        for side in ("home","away"):
            intel.update(self._direct_provider_stat(side,"btts_pct",62,"seasonBTTSPercentage_overall"))
        intel["fs_home_btts_pct_snapshot_retrieved_utc"]="2026-11-29T14:00:00+00:00"
        fields=footystats_empirical_fields(self.fixture,intel)
        self.assertTrue(str(fields["FootyStats Pre-Match BTTS % (Empirical)"]).startswith("UNAVAILABLE:"))

    def test_xg_fields_are_point_in_time_but_research_only(self):
        intel=dict(self.intel)
        values={"home":(1.8,1.1),"away":(1.3,1.5)}
        for side,(xgf,xga) in values.items():
            intel.update(self._direct_provider_stat(side,"xg_for_avg",xgf,"xg_for_avg_overall"))
            intel.update(self._direct_provider_stat(side,"xg_against_avg",xga,"xg_against_avg_overall"))
        fields=footystats_provider_xg_fields(self.fixture,intel)
        self.assertAlmostEqual(fields["FootyStats Home xG For AVG (Provider)"],1.8)
        self.assertAlmostEqual(fields["FootyStats Away xG For AVG (Provider)"],1.3)
        self.assertEqual(fields["FootyStats xG Temporal Provenance Status"],"VERIFIED_PRE_KICKOFF_TEAM_SEASON_SNAPSHOT")
        self.assertEqual(fields["FootyStats xG Prediction Use Status"],"RESEARCH_ONLY_NOT_USED_IN_ORACLE_V1_6")
        self.assertEqual(fields["FootyStats xG Betting Eligibility"],"NO")

    def test_xg_post_kickoff_or_wrong_team_id_is_not_promoted(self):
        intel=dict(self.intel)
        for side in ("home","away"):
            intel.update(self._direct_provider_stat(side,"xg_for_avg",1.2,"xg_for_avg_overall"))
            intel.update(self._direct_provider_stat(side,"xg_against_avg",0.8,"xg_against_avg_overall"))
        intel["fs_away_xg_for_avg_provider_team_id"]="999"
        intel["fs_home_xg_for_avg_snapshot_cutoff_utc"]="2026-11-29T12:00:00+00:00"
        intel["fs_home_xg_for_avg_snapshot_retrieved_utc"]="2026-11-29T14:00:00+00:00"
        fields=footystats_provider_xg_fields(self.fixture,intel)
        self.assertTrue(str(fields["FootyStats Home xG For AVG (Provider)"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["FootyStats Away xG For AVG (Provider)"]).startswith("UNAVAILABLE:"))
        self.assertEqual(fields["FootyStats xG Temporal Provenance Status"],"UNAVAILABLE_OR_UNVERIFIED_PROVIDER_XG")

    def test_predictions_require_same_generation_v16_certificate(self):
        manifest = {"report_period_id": "OMI-X", "generated_utc": "2026-11-29T00:00:00Z"}
        integration = {
            "production_certification": False,
            "report_period_id": "OMI-X",
            "source_generated_utc": "2026-11-29T00:00:00Z",
            "rolling_spine_sha256": "abc", "fixture_id_set_sha256": "def",
            "governed_fixture_rows": 1,
        }
        allowed, reason = prediction_release_gate(integration, manifest, "abc", "def", 1, [])
        self.assertFalse(allowed)
        self.assertIn("V1.6 PRODUCTION NOT CERTIFIED", reason)


if __name__ == "__main__":
    unittest.main()
