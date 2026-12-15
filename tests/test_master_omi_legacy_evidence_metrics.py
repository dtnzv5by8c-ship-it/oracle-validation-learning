import unittest

from openpyxl import Workbook

from scripts.master_omi_legacy_evidence_metrics import (
    build_legacy_evidence_metrics,
    write_evidence_risk_qa_sheet,
)


KICKOFF = "2026-12-10T18:00:00+00:00"


def fixture():
    return {
        "fixture_id": "F-1",
        "date": "2026-12-10",
        "kickoff_utc": KICKOFF,
        "league_season_id": "SEASON-1",
        "league_code": "Test League",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "provider_home_id": "100",
        "provider_away_id": "200",
    }


def intelligence():
    return {
        "fixture_id": "F-1",
        "date": "2026-12-10",
        "kickoff_utc": KICKOFF,
        "league_season_id": "SEASON-1",
        "league_code": "Test League",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "provider_home_id": "100",
        "provider_away_id": "200",
        "provider": "FootyStats",
        "pre_fixture_league_goal_avg": "2.5",
        "latest_season_league_total_avg": "2.5",
        "latest_season_league_sample_n": "10",
        "latest_season_source_fixture_ids": "|".join(f"L{i}" for i in range(10)),
        "footystats_max_time_utc": "2026-12-10T17:00:00+00:00",
        "footystats_matches_retrieved_utc": "2026-12-10T17:15:00+00:00",
        "h2h_sample_n": "1",
        "h2h_status": "VERIFIED_PRE_KICKOFF",
        "h2h_source_fixture_ids": "H2H-1",
        "h2h_last_meeting_utc": "2026-10-10T12:00:00+00:00",
    }


def team_state():
    return {
        "fixture_id": "F-1",
        "kickoff_utc": KICKOFF,
        "league_code": "Test League",
        "league_season_id": "SEASON-1",
        "provider_home_id": "100",
        "provider_away_id": "200",
        "home_team": "Home FC",
        "away_team": "Away FC",
        "home_history_status": "VERIFIED",
        "away_history_status": "VERIFIED",
        "home_last5_n": "5",
        "home_last5_gf_m": "2.0",
        "home_last5_ga_m": "1.0",
        "home_last5_source_fixture_ids": "H1|H2|H3|H4|H5",
        "away_last5_n": "5",
        "away_last5_gf_m": "1.0",
        "away_last5_ga_m": "2.5",
        "away_last5_source_fixture_ids": "A1|A2|A3|A4|A5",
        "home_last5_cutoff_utc": "2026-12-09T18:00:00+00:00",
        "away_last5_cutoff_utc": "2026-12-09T17:00:00+00:00",
        "history_retrieved_utc": "2026-12-10T16:00:00+00:00",
        "source_provider": "FootyStats",
        "source_scope": "FootyStats league-matches exact team IDs",
    }


class LegacyEvidenceMetricTests(unittest.TestCase):
    def test_recovers_run85_attack_defence_total_and_low_risk(self):
        fields, qa = build_legacy_evidence_metrics(
            fixture(), intelligence(), team_state(),
            home_position="4", away_position="9",
        )
        # 2.5 total goals per match / 2 teams = 1.25 goals per team-match.
        self.assertEqual(fields["Attacking Index"], "80.0 vs 40.0")
        self.assertEqual(fields["Defensive Index"], "62.5 vs 25.0")
        self.assertEqual(fields["TOTAL Index"], "142.50 vs 65.00")
        self.assertEqual(fields["Home Evidence Risk"], "LOW EVIDENCE RISK")
        self.assertEqual(fields["Away Evidence Risk"], "LOW EVIDENCE RISK")
        self.assertIn("DERIVED_LAST5_VS_LEAGUE_BASELINE", fields["Home Risk Rationale"])
        self.assertEqual(qa["Risk Profile %"], 0.0)
        self.assertEqual(qa["Status"], "VERIFIED")

    def test_risk_thresholds_match_run85_definitions(self):
        ts = team_state()
        ts["home_last5_n"] = "4"
        ts["home_last5_source_fixture_ids"] = "H1|H2|H3|H4"
        fields, _ = build_legacy_evidence_metrics(
            fixture(), intelligence(), ts,
            home_position="4", away_position="9",
        )
        self.assertEqual(fields["Home Evidence Risk"], "MODERATE EVIDENCE RISK")
        self.assertEqual(fields["Away Evidence Risk"], "LOW EVIDENCE RISK")

        ts = team_state()
        ts["home_last5_n"] = "2"
        ts["home_last5_source_fixture_ids"] = "H1|H2"
        fields, _ = build_legacy_evidence_metrics(
            fixture(), intelligence(), ts,
            home_position="4", away_position="9",
        )
        self.assertEqual(fields["Home Evidence Risk"], "HIGH EVIDENCE RISK")
        self.assertTrue(fields["Attacking Index"].startswith("UNAVAILABLE vs"))

    def test_invalid_table_position_escalates_side_to_moderate(self):
        fields, qa = build_legacy_evidence_metrics(
            fixture(), intelligence(), team_state(),
            home_position="UNAVAILABLE: NO_TABLE_POSITION",
            away_position="9",
        )
        self.assertEqual(fields["Home Evidence Risk"], "MODERATE EVIDENCE RISK")
        self.assertEqual(fields["Away Evidence Risk"], "LOW EVIDENCE RISK")
        self.assertIn("both_league_positions", qa["Failed Evidence Checks"])

    def test_missing_h2h_increases_fixture_evidence_risk_but_not_team_side_risk(self):
        intel = intelligence()
        intel["h2h_sample_n"] = "0"
        intel["h2h_status"] = "UNAVAILABLE_NO_H2H"
        intel["h2h_source_fixture_ids"] = ""
        intel["h2h_last_meeting_utc"] = ""
        fields, qa = build_legacy_evidence_metrics(
            fixture(), intel, team_state(),
            home_position="4", away_position="9",
        )
        self.assertEqual(fields["Home Evidence Risk"], "LOW EVIDENCE RISK")
        self.assertEqual(fields["Away Evidence Risk"], "LOW EVIDENCE RISK")
        self.assertEqual(qa["Risk Profile %"], 16.7)
        self.assertIn("at_least_one_verified_h2h", qa["Failed Evidence Checks"])

    def test_invalid_point_in_time_baseline_blocks_indices(self):
        intel = intelligence()
        intel["footystats_matches_retrieved_utc"] = "2026-12-10T18:00:00+00:00"
        fields, qa = build_legacy_evidence_metrics(
            fixture(), intel, team_state(),
            home_position="4", away_position="9",
        )
        self.assertTrue(fields["Attacking Index"].startswith("UNAVAILABLE"))
        self.assertEqual(fields["Home Evidence Risk"], "HIGH EVIDENCE RISK")
        self.assertEqual(qa["Status"], "BLOCKED")

    def test_identity_mismatch_fails_closed(self):
        state = team_state()
        state["provider_home_id"] = "WRONG"
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            build_legacy_evidence_metrics(
                fixture(), intelligence(), state,
                home_position="4", away_position="9",
            )

    def test_historical_only_fixture_has_no_derived_risk_or_zero_sample(self):
        historic = dict(fixture(), temporal_data_lane="HISTORICAL_ACTUALS_ONLY")
        fields, qa = build_legacy_evidence_metrics(
            historic, intelligence(), team_state(),
            home_position="4", away_position="9",
        )
        unavailable = "UNAVAILABLE: NO_PREMATCH_CAPTURE_AFTER_KICKOFF"
        self.assertEqual(fields["Attacking Index"], unavailable)
        self.assertEqual(fields["Defensive Index"], unavailable)
        self.assertEqual(fields["TOTAL Index"], unavailable)
        self.assertEqual(fields["Home Evidence Risk"], "HISTORICAL_ACTUALS_ONLY")
        self.assertEqual(fields["Away Evidence Risk"], "HISTORICAL_ACTUALS_ONLY")
        self.assertEqual(qa["Home Last-5 N"], unavailable)
        self.assertEqual(qa["Away Last-5 N"], unavailable)
        self.assertEqual(qa["H2H Sample N"], unavailable)
        self.assertEqual(qa["Risk Profile %"], unavailable)
        self.assertEqual(qa["Status"], "HISTORICAL_ACTUALS_ONLY")

    def test_qa_sheet_is_created_with_one_row_per_fixture(self):
        wb = Workbook()
        _, qa = build_legacy_evidence_metrics(
            fixture(), intelligence(), team_state(),
            home_position="4", away_position="9",
        )
        write_evidence_risk_qa_sheet(wb, [qa])
        ws = wb["Evidence Risk QA"]
        self.assertEqual(ws.max_row, 2)
        self.assertEqual(ws["A2"].value, "F-1")
        self.assertEqual(ws["T2"].value, 0.0)


if __name__ == "__main__":
    unittest.main()
