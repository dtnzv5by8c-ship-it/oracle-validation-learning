from pathlib import Path
import unittest

from scripts.master_omi_field_mapping import (
    current_summary_fields,
    footystats_empirical_fields,
    footystats_provider_xg_fields,
    footystats_team_intelligence_fields,
    prediction_release_gate,
    validate_exact_fixture_identity,
)


class MasterOMIFieldMappingTests(unittest.TestCase):
    def setUp(self):
        self.fixture = {
            "fixture_id": "9001",
            "date": "2026-12-04",
            "kickoff_utc": "2026-12-04T09:30:00+00:00",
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
            "fs_home_table_position_source_key": "table_position",
            "fs_away_table_position_source_key": "table_position",
            "fs_home_table_position_provider_team_id": "101",
            "fs_away_table_position_provider_team_id": "202",
            "fs_home_table_position_snapshot_cutoff_utc": "2026-12-04T09:29:59+00:00",
            "fs_away_table_position_snapshot_cutoff_utc": "2026-12-04T09:29:59+00:00",
            "fs_home_table_position_snapshot_retrieved_utc": "2026-12-02T06:22:10+00:00",
            "fs_away_table_position_snapshot_retrieved_utc": "2026-12-02T06:22:10+00:00",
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
            "home_last5_form": "W W D L W",
            "away_last5_form": "L D W L D",
            "home_last5_n": "5",
            "away_last5_n": "5",
            "home_last5_source_fixture_ids": "h1|h2|h3|h4|h5",
            "away_last5_source_fixture_ids": "a1|a2|a3|a4|a5",
            "home_last5_cutoff_utc": "2026-12-03T12:00:00+00:00",
            "away_last5_cutoff_utc": "2026-12-03T12:00:00+00:00",
            "state_pit_cutoff_utc": "2026-12-03T13:00:00+00:00",
            "state_max_time_utc": "2026-12-04T09:29:59+00:00",
            "history_retrieved_utc": "2026-12-03T13:05:00+00:00",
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
        self.assertEqual(fields["Home Form PPG"], 2.0)
        self.assertEqual(fields["Away Form PPG"], 1.0)
        self.assertEqual(fields["Form PPG Differential"], 1.0)
        self.assertEqual(fields["Form Edge Signal"], "HOME_FORM_PPG_ADVANTAGE")
        self.assertEqual(fields["Home Form Rank (League)"], "UNAVAILABLE: COMPLETE_LEAGUE_TEAM_COHORT_AND_TIEBREAK_REQUIRED")
        self.assertEqual(fields["TOTAL Index"], "UNAVAILABLE: SOURCE INDEX NOT PRESENT")
        self.assertEqual(fields["H2H Last 5 Summary"], "2026-02-01 Home FC 2-1 Away FC")
        self.assertEqual(fields["H2H Avg Total Goals"], 2.5)


    def test_history_source_fixture_ids_are_home_then_away_last5_ids(self):
        team = dict(
            self.team,
            home_last5_source_fixture_ids="h1|h2|h3|h4|h5",
            away_last5_source_fixture_ids="a1|a2|a3|a4|a5",
        )
        fields = current_summary_fields(self.fixture, self.intel, team)
        self.assertEqual(
            fields["History Source Fixture IDs"],
            "h1;h2;h3;h4;h5;a1;a2;a3;a4;a5",
        )

    def test_history_source_fixture_ids_are_withheld_for_invalid_last5_cutoff(self):
        team = dict(
            self.team,
            home_last5_source_fixture_ids="h1|h2|h3|h4|h5",
            away_last5_source_fixture_ids="a1|a2|a3|a4|a5",
            away_last5_cutoff_utc="2026-12-04T09:30:00+00:00",
        )
        fields = current_summary_fields(self.fixture, self.intel, team)
        self.assertEqual(
            fields["History Source Fixture IDs"],
            "UNAVAILABLE: BOTH_TEAMS_REQUIRE_FIVE_VERIFIED_LAST5_FIXTURE_IDS",
        )

    def test_form_ppg_is_withheld_when_last5_source_is_post_kickoff(self):
        team = dict(self.team, home_last5_cutoff_utc="2026-12-04T09:30:00+00:00")
        fields = current_summary_fields(self.fixture, self.intel, team)
        self.assertEqual(fields["Home Form PPG"], "UNAVAILABLE: LAST5_PPG_NOT_VERIFIED")
        self.assertEqual(fields["Form PPG Differential"], "UNAVAILABLE: NO_VERIFIED_SOURCE_VALUE")
        self.assertEqual(fields["Form Edge Signal"], "UNAVAILABLE: LAST5_SOURCE_OR_CHRONOLOGY_NOT_VERIFIED")

    def test_form_ppg_recomputed_from_wdl_and_not_blindly_copied(self):
        team = dict(self.team, home_last5_ppg="2.4")
        fields = current_summary_fields(self.fixture, self.intel, team)
        self.assertEqual(fields["Home Form PPG"], "UNAVAILABLE: LAST5_PPG_NOT_VERIFIED")


    def _direct_metric(self, field, value, team_id, source_key):
        return {
            field: str(value),
            field + "_status": "DIRECT_PROVIDER",
            field + "_source_key": source_key,
            field + "_provider_team_id": str(team_id),
            field + "_snapshot_cutoff_utc": "2026-12-04T09:29:59+00:00",
            # Retrieval is on 2 Dec; max-time is the future kickoff-minus-one-second.
            "retrieval_note": "snapshot retrieval and query cutoff are different clocks",
            field + "_snapshot_retrieved_utc": "2026-12-02T06:22:10+00:00",
        }

    def test_current_summary_preserves_team_empirical_means_over_2y_league_context(self):
        intel = dict(self.intel)
        metrics = {
            "home": {
                "avg_goals": 2.8, "btts_pct": 55, "over05_pct": 95,
                "over15_pct": 75, "over25_pct": 50, "over35_pct": 30,
                "over45_pct": 10, "under35_pct": 70, "under45_pct": 95,
            },
            "away": {
                "avg_goals": 3.1, "btts_pct": 65, "over05_pct": 90,
                "over15_pct": 80, "over25_pct": 60, "over35_pct": 20,
                "over45_pct": 8, "under35_pct": 80, "under45_pct": 90,
            },
        }
        for side, values in metrics.items():
            team_id = self.fixture["provider_home_id" if side == "home" else "provider_away_id"]
            for metric, value in values.items():
                intel.update(self._direct_metric(
                    f"fs_{side}_{metric}", value, team_id, f"season_{metric}"
                ))

        # Deliberately conflicting league-history figures detect a mapping collision:
        # GK:GU are governed as the mean of the two direct team-season values.
        intel.update({
            "league_2y_total_avg": "4.25",
            "league_2y_btts_pct": "99",
            "league_2y_over05_pct": "98",
            "league_2y_over15_pct": "97",
            "league_2y_over25_pct": "96",
            "league_2y_over35_pct": "95",
            "league_2y_over45_pct": "94",
            "league_2y_under15_pct": "3",
            "league_2y_under25_pct": "4",
            "league_2y_under35_pct": "5",
            "league_2y_under45_pct": "6",
            "league_2y_sample_n": "674",
            "goal_context_history_source": "DIRECT_PROVIDER_2Y_MATCH_HISTORY",
            "goal_context_window_start_utc": "2024-12-04T00:00:00+00:00",
            "goal_context_window_end_utc": "2026-12-03T23:59:59+00:00",
        })

        fields = current_summary_fields(self.fixture, intel, self.team)
        expected = {
            "FootyStats Pre-Match Avg Goals (Empirical)": 2.95,
            "FootyStats Pre-Match BTTS % (Empirical)": 60.0,
            "FootyStats Pre-Match O0.5 %": 92.5,
            "FootyStats Pre-Match O1.5 % (Empirical)": 77.5,
            "FootyStats Pre-Match O2.5 % (Empirical)": 55.0,
            "FootyStats Pre-Match O3.5 %": 25.0,
            "FootyStats Pre-Match O4.5 %": 9.0,
            "FootyStats Pre-Match U1.5 % (Derived)": 22.5,
            "FootyStats Pre-Match U2.5 % (Derived)": 45.0,
            "FootyStats Pre-Match U3.5 %": 75.0,
            "FootyStats Pre-Match U4.5 % (Empirical)": 92.5,
        }
        for heading, value in expected.items():
            with self.subTest(heading=heading):
                self.assertAlmostEqual(fields[heading], value)

        # The distinct 2Y league benchmark still belongs in its own named field.
        self.assertAlmostEqual(fields["FootyStats League Avg Total Goals (2Y)"], 4.25)
        self.assertEqual(
            fields["FootyStats Evidence Label"],
            "UNAVAILABLE: HISTORICAL_MATCH_SOURCE_IDENTITY_OR_CHRONOLOGY_NOT_VERIFIED",
        )

    def test_legacy_2y_league_goal_aliases_share_exact_provider_source_values(self):
        intel = dict(
            self.intel,
            league_2y_home_avg="1.42",
            league_2y_away_avg="1.18",
            league_2y_total_avg="2.60",
            league_2y_sample_n="534",
            goal_context_history_source="DIRECT_PROVIDER_2Y_MATCH_HISTORY",
            goal_context_window_start_utc="2024-12-04T00:00:00+00:00",
            goal_context_window_end_utc="2026-12-03T23:59:59+00:00",
        )
        fields = current_summary_fields(self.fixture, intel, self.team)
        pairs = (
            ("FootyStats League Avg Home Goals (2Y)", "League Avg Home Goals (2Y Available)", 1.42),
            ("FootyStats League Avg Away Goals (2Y)", "League Avg Away Goals (2Y Available)", 1.18),
            ("FootyStats League Avg Total Goals (2Y)", "League Avg Total Goals (2Y Available)", 2.60),
            ("FootyStats League Sample N (2Y)", "League Sample N (2Y Available)", 534),
        )
        for source_heading, legacy_heading, expected in pairs:
            with self.subTest(legacy_heading=legacy_heading):
                self.assertAlmostEqual(float(fields[source_heading]), expected)
                self.assertAlmostEqual(float(fields[legacy_heading]), expected)


    def test_btts_yes_is_weighted_pooled_empirical_rate_with_verified_match_counts(self):
        intel = dict(self.intel)
        for side, team_id, rate, sample_n in (
            ("home", 101, 60, 10),
            ("away", 202, 40, 30),
        ):
            intel.update(self._direct_metric(
                f"fs_{side}_btts_pct", rate, team_id, "seasonBTTSPercentage_overall"
            ))
            intel.update(self._direct_metric(
                f"fs_{side}_matches_played", sample_n, team_id, "seasonMatchesPlayed_overall"
            ))
        fields = current_summary_fields(self.fixture, intel, self.team)
        # Pool 6 BTTS matches from 10 with 12 from 30, rather than taking
        # the unweighted mean of 60% and 40%.
        self.assertAlmostEqual(fields["BTTS Yes"], 45.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match BTTS % (Empirical)"], 50.0)

    def test_btts_yes_is_withheld_if_denominator_source_key_is_not_verified(self):
        intel = dict(self.intel)
        for side, team_id, rate, sample_n in (
            ("home", 101, 60, 10),
            ("away", 202, 40, 30),
        ):
            intel.update(self._direct_metric(
                f"fs_{side}_btts_pct", rate, team_id, "seasonBTTSPercentage_overall"
            ))
            intel.update(self._direct_metric(
                f"fs_{side}_matches_played", sample_n, team_id, "seasonMatchesPlayed_overall"
            ))
        intel["fs_away_matches_played_source_key"] = "wrong_denominator"
        fields = current_summary_fields(self.fixture, intel, self.team)
        self.assertEqual(
            fields["BTTS Yes"],
            "UNAVAILABLE: EMPIRICAL_BTTS_SOURCE_KEY_NOT_VERIFIED",
        )

    def test_current_builder_uses_empirical_btts_for_d_not_v16_forecast(self):
        builder = Path("scripts/build_master_omi_current.py").read_text(encoding="utf-8")
        forecast = builder.split("forecast_headers = {", 1)[1].split("}", 1)[0]
        self.assertNotIn('"BTTS Yes"', forecast)
        self.assertNotIn('"BTTS Yes":"BTTS_raw"', builder)
        self.assertNotIn('and h in {"BTTS Yes",', builder)
        self.assertIn('if "LLM Data Dictionary" in wb.sheetnames:', builder)
        self.assertIn('"Market Intelligence CURRENT"', builder)
        self.assertIn("Weighted pooled rate", builder)
        mapping = Path("scripts/master_omi_field_mapping.py").read_text(encoding="utf-8")
        self.assertIn('"BTTS Yes": verified_empirical_btts_rate(fixture, intelligence)', mapping)

    def test_empirical_provider_metrics_accept_retrieval_before_future_max_time(self):
        intel = dict(self.intel)
        intel.update(self._direct_metric("fs_home_avg_goals", 2.95, 101, "seasonAVG_overall"))
        intel.update(self._direct_metric("fs_away_avg_goals", 2.63, 202, "seasonAVG_overall"))
        intel.update(self._direct_metric("fs_home_btts_pct", 47, 101, "seasonBTTSPercentage_overall"))
        intel.update(self._direct_metric("fs_away_btts_pct", 53, 202, "seasonBTTSPercentage_overall"))
        intel.update(self._direct_metric("fs_home_over05_pct", 95, 101, "seasonOver05Percentage_overall"))
        intel.update(self._direct_metric("fs_away_over05_pct", 90, 202, "seasonOver05Percentage_overall"))
        intel.update(self._direct_metric("fs_home_over15_pct", 74, 101, "seasonOver15Percentage_overall"))
        intel.update(self._direct_metric("fs_away_over15_pct", 70, 202, "seasonOver15Percentage_overall"))
        intel.update(self._direct_metric("fs_home_over35_pct", 30, 101, "seasonOver35Percentage_overall"))
        intel.update(self._direct_metric("fs_away_over35_pct", 20, 202, "seasonOver35Percentage_overall"))
        intel.update(self._direct_metric("fs_home_over45_pct", 10, 101, "seasonOver45Percentage_overall"))
        intel.update(self._direct_metric("fs_away_over45_pct", 8, 202, "seasonOver45Percentage_overall"))
        intel.update(self._direct_metric("fs_home_under35_pct", 70, 101, "seasonUnder35Percentage_overall"))
        intel.update(self._direct_metric("fs_away_under35_pct", 80, 202, "seasonUnder35Percentage_overall"))
        intel.update(self._direct_metric("fs_home_over25_pct", 47, 101, "seasonOver25Percentage_overall"))
        intel.update(self._direct_metric("fs_away_over25_pct", 37, 202, "seasonOver25Percentage_overall"))
        intel.update(self._direct_metric("fs_home_under45_pct", 74, 101, "seasonUnder45Percentage_overall"))
        intel.update(self._direct_metric("fs_away_under45_pct", 84, 202, "seasonUnder45Percentage_overall"))

        fields = footystats_empirical_fields(self.fixture, intel)
        self.assertAlmostEqual(fields["FootyStats Pre-Match Avg Goals (Empirical)"], 2.79)
        self.assertAlmostEqual(fields["FootyStats Pre-Match BTTS % (Empirical)"], 50.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match O1.5 % (Empirical)"], 72.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match O2.5 % (Empirical)"], 42.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match U1.5 % (Derived)"], 28.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match U2.5 % (Derived)"], 58.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match U4.5 % (Empirical)"], 79.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match O0.5 %"], 92.5)
        self.assertAlmostEqual(fields["FootyStats Pre-Match O3.5 %"], 25.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match O4.5 %"], 9.0)
        self.assertAlmostEqual(fields["FootyStats Pre-Match U3.5 %"], 75.0)

    def test_empirical_provider_metrics_reject_post_kickoff_retrieval(self):
        intel = dict(self.intel)
        for side, team_id, value in (("home", 101, 2.95), ("away", 202, 2.63)):
            intel.update(self._direct_metric(f"fs_{side}_avg_goals", value, team_id, "seasonAVG_overall"))
        intel["fs_home_avg_goals_snapshot_retrieved_utc"] = "2026-12-04T09:30:00+00:00"
        fields = footystats_empirical_fields(self.fixture, intel)
        self.assertEqual(
            fields["FootyStats Pre-Match Avg Goals (Empirical)"],
            "UNAVAILABLE: BOTH TEAM-SIDE VALUES REQUIRED",
        )

    def test_empirical_provider_metrics_reject_wrong_team_and_invalid_percentage(self):
        intel = dict(self.intel)
        intel.update(self._direct_metric("fs_home_btts_pct", 105, 101, "seasonBTTSPercentage_overall"))
        intel.update(self._direct_metric("fs_away_btts_pct", 53, 999, "seasonBTTSPercentage_overall"))
        fields = footystats_empirical_fields(self.fixture, intel)
        self.assertEqual(
            fields["FootyStats Pre-Match BTTS % (Empirical)"],
            "UNAVAILABLE: BOTH TEAM-SIDE VALUES REQUIRED",
        )

    def test_team_intelligence_fields_require_exact_team_and_pre_kickoff_provenance(self):
        intel = dict(self.intel)
        intel.update(self._direct_metric("fs_home_btts_pct", 47, 101, "seasonBTTSPercentage_overall"))
        intel.update(self._direct_metric("fs_away_btts_pct", 53, 202, "seasonBTTSPercentage_overall"))
        intel.update(self._direct_metric("fs_home_over15_pct", 74, 101, "seasonOver15Percentage_overall"))
        intel.update(self._direct_metric("fs_away_over15_pct", 70, 202, "seasonOver15Percentage_overall"))
        intel.update(self._direct_metric("fs_home_team_over15_pct", 65, 101, "teamOver15Percentage_overall"))
        intel["fs_home_team_over15_pct_status"] = "PROVIDER_FIELD_MISSING"
        intel["fs_home_team_over15_pct_missingness_reason"] = "DOCUMENTED_PROVIDER_FIELD_NOT_PRESENT_IN_CURRENT_RESPONSE"

        fields = footystats_team_intelligence_fields(self.fixture, intel)
        self.assertEqual(fields["FootyStats Home BTTS %"], 47.0)
        self.assertEqual(fields["FootyStats Away BTTS %"], 53.0)
        self.assertEqual(fields["FootyStats Home O1.5 Match %"], 74.0)
        self.assertEqual(fields["FootyStats Away O1.5 Match %"], 70.0)
        self.assertEqual(
            fields["FootyStats Home Team O1.5 %"],
            "UNAVAILABLE: DOCUMENTED_PROVIDER_FIELD_NOT_PRESENT_IN_CURRENT_RESPONSE",
        )

    def test_team_prediction_risk_remains_blocked_until_provider_semantics_are_verified(self):
        # Even an exact-team, pre-kickoff numeric value from the apparent `risk`
        # key is not a percentage until provider unit, range and direction are proven.
        intel = dict(self.intel)
        intel.update(self._direct_metric(
            "fs_home_prediction_risk_pct", 34.5, 101, "risk"
        ))
        intel.update(self._direct_metric(
            "fs_away_prediction_risk_pct", 67.0, 202, "risk"
        ))
        fields = footystats_team_intelligence_fields(self.fixture, intel)
        expected = "UNAVAILABLE: PROVIDER_RISK_UNIT_RANGE_AND_DIRECTION_NOT_VERIFIED"
        self.assertEqual(fields["FootyStats Home Prediction Risk %"], expected)
        self.assertEqual(fields["FootyStats Away Prediction Risk %"], expected)

    def test_team_prediction_risk_rejects_bad_scale_source_key_or_chronology(self):
        intel = dict(self.intel)
        intel.update(self._direct_metric(
            "fs_home_prediction_risk_pct", 101.0, 101, "risk"
        ))
        intel.update(self._direct_metric(
            "fs_away_prediction_risk_pct", 67.0, 999, "risk"
        ))
        fields = footystats_team_intelligence_fields(self.fixture, intel)
        self.assertTrue(str(fields["FootyStats Home Prediction Risk %"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["FootyStats Away Prediction Risk %"]).startswith("UNAVAILABLE:"))

        intel = dict(self.intel)
        intel.update(self._direct_metric(
            "fs_home_prediction_risk_pct", 34.5, 101, "wrong_risk_key"
        ))
        intel.update(self._direct_metric(
            "fs_away_prediction_risk_pct", 67.0, 202, "risk"
        ))
        intel["fs_away_prediction_risk_pct_snapshot_retrieved_utc"] = "2026-12-04T09:30:00+00:00"
        fields = footystats_team_intelligence_fields(self.fixture, intel)
        self.assertTrue(str(fields["FootyStats Home Prediction Risk %"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["FootyStats Away Prediction Risk %"]).startswith("UNAVAILABLE:"))

    def test_team_intelligence_fields_reject_post_kickoff_and_wrong_side_id(self):
        intel = dict(self.intel)
        intel.update(self._direct_metric("fs_home_btts_pct", 47, 101, "seasonBTTSPercentage_overall"))
        intel.update(self._direct_metric("fs_away_btts_pct", 53, 999, "seasonBTTSPercentage_overall"))
        intel["fs_home_btts_pct_snapshot_retrieved_utc"] = "2026-12-04T09:30:00+00:00"
        fields = footystats_team_intelligence_fields(self.fixture, intel)
        self.assertTrue(str(fields["FootyStats Home BTTS %"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["FootyStats Away BTTS %"]).startswith("UNAVAILABLE:"))

    def test_team_season_xg_is_descriptive_and_research_only_when_pit_passes(self):
        intel = dict(self.intel)
        for side, team_id, value in (("home", 101, 1.67), ("away", 202, 1.70)):
            intel.update(self._direct_metric(f"fs_{side}_xg_for_avg", value, team_id, "xg_for_avg_overall"))
            intel.update(self._direct_metric(f"fs_{side}_xg_against_avg", value - 0.2, team_id, "xg_against_avg_overall"))
        fields = footystats_provider_xg_fields(self.fixture, intel)
        self.assertEqual(fields["FootyStats Home xG For AVG (Provider)"], 1.67)
        self.assertEqual(fields["FootyStats Away xG For AVG (Provider)"], 1.70)
        self.assertEqual(fields["FootyStats xG Temporal Provenance Status"], "VERIFIED_PRE_KICKOFF_TEAM_SEASON_SNAPSHOT")
        self.assertEqual(fields["FootyStats xG Prediction Use Status"], "RESEARCH_ONLY_NOT_USED_IN_ORACLE_V1_6")
        self.assertEqual(fields["FootyStats xG Betting Eligibility"], "NO")

    def test_provider_xg_wrong_source_key_is_not_admitted(self):
        intel = dict(self.intel)
        for side, team_id, value in (("home", 101, 1.67), ("away", 202, 1.70)):
            intel.update(self._direct_metric(f"fs_{side}_xg_for_avg", value, team_id, "incorrect_xg_key"))
            intel.update(self._direct_metric(f"fs_{side}_xg_against_avg", value - 0.2, team_id, "xg_against_avg_overall"))
        fields = footystats_provider_xg_fields(self.fixture, intel)
        self.assertTrue(str(fields["FootyStats Home xG For AVG (Provider)"]).startswith("UNAVAILABLE:"))
        self.assertTrue(str(fields["FootyStats Away xG For AVG (Provider)"]).startswith("UNAVAILABLE:"))
        self.assertEqual(fields["FootyStats xG Temporal Provenance Status"],
                         "UNAVAILABLE_OR_UNVERIFIED_PROVIDER_XG")
        self.assertEqual(fields["FootyStats xG Prediction Use Status"],
                         "RESEARCH_ONLY_NOT_USED_IN_ORACLE_V1_6")
        self.assertEqual(fields["FootyStats xG Betting Eligibility"], "NO")

    def test_league_position_rejects_zero_and_post_kickoff_metric_timestamps(self):
        invalid_zero = dict(self.intel, fs_home_table_position="0")
        fields = current_summary_fields(self.fixture, invalid_zero, self.team)
        self.assertEqual(
            fields["Home League Position"],
            "UNAVAILABLE: PROVIDER_TABLE_POSITION_INVALID_OR_MISSING",
        )
        post_kickoff = dict(
            self.intel,
            fs_away_table_position_snapshot_retrieved_utc="2026-12-04T09:30:00+00:00",
        )
        fields = current_summary_fields(self.fixture, post_kickoff, self.team)
        self.assertEqual(
            fields["Away League Position"],
            "UNAVAILABLE: PROVIDER_TABLE_POSITION_INVALID_OR_MISSING",
        )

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
