import unittest

from scripts.master_omi_field_mapping import (
    footystats_match_potential_fields,
    team_strength_fields,
)

PERIOD="OMI-2026-12-04_2026-12-16"
KICKOFF="2026-12-04T12:00:00+00:00"
CAPTURE="2026-12-03T10:00:00+00:00"


def team_state():
    base={
        "state_pit_cutoff_utc":CAPTURE,
        "state_max_time_utc":"2026-12-03T09:55:00+00:00",
        "history_retrieved_utc":CAPTURE,
    }
    for side in ("home","away"):
        ids5="|".join(f"{side}{i}" for i in range(1,6))
        ids3="|".join(f"{side}{i}" for i in range(1,4))
        venue_ids="|".join(f"{side}v{i}" for i in range(1,6))
        base.update({
            f"{side}_last3_n":3,
            f"{side}_last3_ppg":2.67 if side=="home" else 0.67,
            f"{side}_last3_source_fixture_ids":ids3,
            f"{side}_last5_n":5,
            f"{side}_last5_ppg":2.4 if side=="home" else 1.2,
            f"{side}_last5_gf_m":2.0 if side=="home" else 1.0,
            f"{side}_last5_ga_m":0.8 if side=="home" else 1.6,
            f"{side}_last5_source_fixture_ids":ids5,
            f"{side}_last5_cutoff_utc":CAPTURE,
            f"{side}_venue_sample":5,
            f"{side}_venue_ppg":2.6 if side=="home" else 0.8,
            f"{side}_venue_source_fixture_ids":venue_ids,
            f"{side}_venue_cutoff_utc":CAPTURE,
        })
    return base


def fixture():
    return {
        "fixture_id":"9001",
        "provider_home_id":"11",
        "provider_away_id":"22",
        "league_season_id":"333",
        "kickoff_utc":KICKOFF,
        "report_period_id":PERIOD,
        "rolling_spine_sha256":"spine-hash",
        "fixture_id_set_sha256":"fixture-set-hash",
    }


def intelligence():
    return {
        "h2h_sample_n":5,
        "h2h_home_wins":4,
        "h2h_draws":1,
        "h2h_away_wins":0,
        "h2h_status":"VERIFIED_PRE_KICKOFF",
        "h2h_source_fixture_ids":"h1|h2|h3|h4|h5",
        "h2h_last_meeting_utc":"2026-09-01T10:00:00+00:00",
        "footystats_matches_retrieved_utc":CAPTURE,
    }


class FootyStatsMatchPotentialTests(unittest.TestCase):
    def test_exact_match_prematch_values_are_admitted_including_zero(self):
        f=fixture()
        row={
            "fs_match_potential_match_id":"9001",
            "fs_match_potential_home_id":"11",
            "fs_match_potential_away_id":"22",
            "fs_match_potential_season_id":"333",
            "fs_match_potential_report_period_id":PERIOD,
            "fs_match_potential_spine_sha256":"spine-hash",
            "fs_match_potential_fixture_id_set_sha256":"fixture-set-hash",
            "fs_match_potential_provider_no_home_away":0,
            "fs_match_potential_kickoff_utc":KICKOFF,
            "fs_match_potential_retrieved_utc":CAPTURE,
            "fs_match_potential_status":"VERIFIED_PRE_KICKOFF",
            "fs_match_potential_provider_match_status":"incomplete",
            "fs_btts_potential":0,
            "fs_o15_potential":78.5,
            "fs_o25_potential":62,
            "fs_u45_potential":95,
            "fs_btts_potential_status":"DIRECT_PROVIDER",
            "fs_o15_potential_status":"DIRECT_PROVIDER",
            "fs_o25_potential_status":"DIRECT_PROVIDER",
            "fs_u45_potential_status":"DIRECT_PROVIDER",
            "fs_btts_potential_source_key":"btts_potential",
            "fs_o15_potential_source_key":"o15_potential",
            "fs_o25_potential_source_key":"o25_potential",
            "fs_u45_potential_source_key":"u45_potential",
        }
        result=footystats_match_potential_fields(f,row)
        self.assertEqual(result["FootyStats BTTS Potential %"],0.0)
        self.assertEqual(result["FootyStats Over 1.5 Potential %"],78.5)
        self.assertEqual(result["FootyStats Over 2.5 Potential %"],62.0)
        self.assertEqual(result["FootyStats Under 4.5 Potential %"],95.0)

    def test_prior_cohort_capture_is_admitted_after_exact_current_revalidation(self):
        f=fixture()
        row={
            "fs_match_potential_match_id":"9001",
            "fs_match_potential_home_id":"11",
            "fs_match_potential_away_id":"22",
            "fs_match_potential_season_id":"333",
            "fs_match_potential_report_period_id":PERIOD,
            # Original source-generation hashes are deliberately from the older cohort.
            "fs_match_potential_spine_sha256":"older-source-spine",
            "fs_match_potential_fixture_id_set_sha256":"older-source-fixture-set",
            "fs_match_potential_revalidation_spine_sha256":"spine-hash",
            "fs_match_potential_revalidation_fixture_id_set_sha256":"fixture-set-hash",
            "fs_match_potential_revalidation_report_period_id":PERIOD,
            "fs_match_potential_revalidation_status":"VERIFIED_IDENTITY_AND_PRE_KICKOFF",
            "fs_match_potential_provider_no_home_away":0,
            "fs_match_potential_kickoff_utc":KICKOFF,
            "fs_match_potential_retrieved_utc":CAPTURE,
            "fs_match_potential_status":"VERIFIED_PRE_KICKOFF",
            "fs_match_potential_provider_match_status":"incomplete",
            "fs_btts_potential":0,
            "fs_o15_potential":78.5,
            "fs_o25_potential":62,
            "fs_u45_potential":95,
            "fs_btts_potential_status":"DIRECT_PROVIDER",
            "fs_o15_potential_status":"DIRECT_PROVIDER",
            "fs_o25_potential_status":"DIRECT_PROVIDER",
            "fs_u45_potential_status":"DIRECT_PROVIDER",
            "fs_btts_potential_source_key":"btts_potential",
            "fs_o15_potential_source_key":"o15_potential",
            "fs_o25_potential_source_key":"o25_potential",
            "fs_u45_potential_source_key":"u45_potential",
        }
        result=footystats_match_potential_fields(f,row)
        self.assertEqual(result["FootyStats BTTS Potential %"],0.0)
        self.assertEqual(result["FootyStats Over 1.5 Potential %"],78.5)
        self.assertEqual(result["FootyStats Over 2.5 Potential %"],62.0)
        self.assertEqual(result["FootyStats Under 4.5 Potential %"],95.0)
        self.assertEqual(row["fs_match_potential_spine_sha256"],"older-source-spine")

    def test_changed_kickoff_is_rejected_even_when_cohort_hashes_match(self):
        f=fixture()
        f["kickoff_utc"]="2026-12-05T12:00:00+00:00"
        row={
            "fs_match_potential_match_id":"9001",
            "fs_match_potential_home_id":"11",
            "fs_match_potential_away_id":"22",
            "fs_match_potential_season_id":"333",
            "fs_match_potential_revalidation_spine_sha256":"spine-hash",
            "fs_match_potential_revalidation_fixture_id_set_sha256":"fixture-set-hash",
            "fs_match_potential_revalidation_report_period_id":PERIOD,
            "fs_match_potential_revalidation_status":"VERIFIED_IDENTITY_AND_PRE_KICKOFF",
            "fs_match_potential_kickoff_utc":KICKOFF,
            "fs_match_potential_retrieved_utc":CAPTURE,
            "fs_match_potential_status":"VERIFIED_PRE_KICKOFF",
            "fs_match_potential_provider_match_status":"incomplete",
            "fs_match_potential_provider_no_home_away":0,
            "fs_btts_potential":50,
            "fs_btts_potential_status":"DIRECT_PROVIDER",
            "fs_btts_potential_source_key":"btts_potential",
        }
        self.assertEqual(
            footystats_match_potential_fields(f,row)["FootyStats BTTS Potential %"],
            "UNAVAILABLE: FIXTURE_KICKOFF_CHANGED_AFTER_FOOTYSTATS_CAPTURE",
        )

    def test_post_kickoff_capture_is_rejected(self):
        f=fixture()
        row={
            "fs_match_potential_match_id":"9001",
            "fs_match_potential_home_id":"11",
            "fs_match_potential_away_id":"22",
            "fs_match_potential_season_id":"333",
            "fs_match_potential_report_period_id":PERIOD,
            "fs_match_potential_spine_sha256":"spine-hash",
            "fs_match_potential_fixture_id_set_sha256":"fixture-set-hash",
            "fs_match_potential_provider_no_home_away":0,
            "fs_match_potential_kickoff_utc":KICKOFF,
            "fs_match_potential_retrieved_utc":"2026-12-04T12:00:01+00:00",
            "fs_match_potential_status":"VERIFIED_PRE_KICKOFF",
            "fs_match_potential_provider_match_status":"incomplete",
            "fs_btts_potential":50,
            "fs_btts_potential_status":"DIRECT_PROVIDER",
        }
        self.assertTrue(
            footystats_match_potential_fields(f,row)["FootyStats BTTS Potential %"]
            .startswith("UNAVAILABLE:")
        )

    def test_match_details_request_failure_reason_is_preserved(self):
        f=fixture()
        row={
            "fs_match_potential_match_id":"9001",
            "fs_match_potential_home_id":"11",
            "fs_match_potential_away_id":"22",
            "fs_match_potential_season_id":"333",
            "fs_match_potential_report_period_id":PERIOD,
            "fs_match_potential_spine_sha256":"spine-hash",
            "fs_match_potential_fixture_id_set_sha256":"fixture-set-hash",
            "fs_match_potential_provider_no_home_away":"UNAVAILABLE",
            "fs_match_potential_kickoff_utc":KICKOFF,
            "fs_match_potential_retrieved_utc":CAPTURE,
            "fs_match_potential_status":"UNAVAILABLE",
            "fs_match_potential_provider_match_status":"UNAVAILABLE",
            "fs_btts_potential":"UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED",
            "fs_o15_potential":"UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED",
            "fs_o25_potential":"UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED",
            "fs_u45_potential":"UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED",
            "fs_btts_potential_status":"UNAVAILABLE",
            "fs_o15_potential_status":"UNAVAILABLE",
            "fs_o25_potential_status":"UNAVAILABLE",
            "fs_u45_potential_status":"UNAVAILABLE",
            "fs_btts_potential_source_key":"btts_potential",
            "fs_o15_potential_source_key":"o15_potential",
            "fs_o25_potential_source_key":"o25_potential",
            "fs_u45_potential_source_key":"u45_potential",
        }
        result=footystats_match_potential_fields(f,row)
        self.assertEqual(
            result["FootyStats BTTS Potential %"],
            "UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED",
        )
        self.assertEqual(
            result["FootyStats Under 4.5 Potential %"],
            "UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED",
        )


class TeamStrengthIndexTests(unittest.TestCase):
    def test_stronger_recent_home_side_scores_higher(self):
        result=team_strength_fields(fixture(),intelligence(),team_state())
        self.assertGreater(result["HOME_TEAM_SCORE"],result["AWAY_TEAM_SCORE"])
        self.assertGreater(result["TEAM_SCORE_DIFFERENCE"],0)
        self.assertEqual(result["TEAM_STRENGTH_VERSION"],"TFSI_V1.0")
        self.assertEqual(result["TEAM_SCORE_STATUS"],"CALCULATED_FULL_EVIDENCE")
        self.assertEqual(result["TEAM_SCORE_CONFIDENCE"],100.0)
        self.assertIn("BACKTESTED RESEARCH ONLY", result["TEAM_SCORE_BACKTEST_NOTE"])
        self.assertNotIn("NOT BACKTESTED", result["TEAM_SCORE_BACKTEST_NOTE"])

    def test_missing_small_h2h_is_excluded_and_weights_renormalised(self):
        mi=intelligence()
        mi.update({
            "h2h_sample_n":2,
            "h2h_home_wins":1,
            "h2h_draws":0,
            "h2h_away_wins":1,
            "h2h_source_fixture_ids":"h1|h2",
        })
        result=team_strength_fields(fixture(),mi,team_state())
        self.assertIsInstance(result["HOME_TEAM_SCORE"],float)
        self.assertEqual(result["TEAM_SCORE_CONFIDENCE"],90.0)
        self.assertEqual(result["TEAM_SCORE_STATUS"],"CALCULATED_PARTIAL_EVIDENCE")

    def test_post_kickoff_form_cutoff_fails_closed(self):
        state=team_state()
        state["home_last5_cutoff_utc"]="2026-12-04T12:00:00+00:00"
        state["home_last3_source_fixture_ids"]=""
        result=team_strength_fields(fixture(),intelligence(),state)
        self.assertTrue(str(result["HOME_TEAM_SCORE"]).startswith("UNAVAILABLE:"))
        self.assertEqual(result["TEAM_SCORE_STATUS"],"INSUFFICIENT_VERIFIED_RECENT_FORM")

    def test_score_stays_on_zero_to_one_hundred_scale(self):
        result=team_strength_fields(fixture(),intelligence(),team_state())
        for key in ("HOME_TEAM_SCORE","AWAY_TEAM_SCORE","TEAM_SCORE_CONFIDENCE"):
            self.assertGreaterEqual(result[key],0)
            self.assertLessEqual(result[key],100)


if __name__=="__main__":
    unittest.main()
