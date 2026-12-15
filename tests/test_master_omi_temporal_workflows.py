from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def read(name):
    return (WORKFLOWS / name).read_text(encoding="utf-8")


class MasterOMIMixedTemporalWorkflowTests(unittest.TestCase):
    def test_producer_writes_one_exact_id_cohort_and_keeps_lanes_separate(self):
        source = read("oracle-50league-upcoming-mi-build.yml")
        self.assertIn("governed_50league_reporting_cohort.csv", source)
        self.assertIn("HISTORICAL_ACTUALS_ONLY", source)
        self.assertIn("PREMATCH_CAPTURED_BEFORE_KICKOFF", source)
        self.assertIn("unavailable_lane_row(", source)
        self.assertIn("post_kickoff_data_used_as_prematch", source)
        self.assertIn("set(mi_by)!=set(str(row.get(\"fixture_id\") or \"\") for row in full_spine)", source)
        self.assertIn("set(team_state_by_id)!=set(str(row.get(\"fixture_id\") or \"\") for row in full_spine)", source)
        self.assertIn("persisted upcoming spine contains past/non-future kickoff", source)

    def test_actuals_stage_follows_reconciliation_and_precedes_feature_consumers(self):
        source = read("oracle-public-current-cohort-pipeline.yml")
        reconciliation = source.index('("oracle-public-fixture-reconciliation.yml"')
        actuals = source.index('("oracle-public-fixture-actuals-integrity.yml"')
        potentials = source.index('("oracle-public-current-footystats-fixture-intelligence.yml"')
        self.assertLess(reconciliation, actuals)
        self.assertLess(actuals, potentials)

    def test_actuals_workflow_skips_future_and_unreconciled_provider_calls(self):
        source = read("oracle-public-fixture-actuals-integrity.yml")
        future_gate = source.index("if kickoff_dt>now_utc:")
        reconciliation_gate = source.index('if reconciliation_status!="MATCHED_EXACT_PROVIDER_FIXTURE_ID":')
        provider_call = source.index("d=get(mid)", reconciliation_gate)
        self.assertLess(future_gate, reconciliation_gate)
        self.assertLess(reconciliation_gate, provider_call)
        self.assertIn("ACTUALS_IDENTITY_OR_KICKOFF_MISMATCH", source)
        self.assertIn("provider_kickoff_utc==str(r.get(\"kickoff_utc\") or \"\")", source)
        self.assertIn('pre_match_home_ppg=""', source)
        self.assertIn('pre_match_away_ppg=""', source)
        self.assertIn("NOT_RECONSTRUCTED_FROM_POSTKICKOFF_MATCH_DETAILS", source)

    def test_match_potential_enrichment_does_not_call_provider_for_historical_lane(self):
        source = (ROOT / "scripts" / "footystats_match_potential_enrichment.py").read_text(encoding="utf-8")
        lane = source.index('if norm(fixture.get("temporal_data_lane")) == "HISTORICAL_ACTUALS_ONLY":')
        append = source.index("output_rows.append(row)", lane)
        leave = source.index("continue", append)
        request = source.index("fetch_match_details(api_key, fixture_id, budget_client)")
        self.assertLess(lane, request)
        self.assertLess(append, leave)
        self.assertIn("NOT_REQUESTED_POST_KICKOFF", source)
        self.assertIn("NO_PREMATCH_CAPTURE_AFTER_KICKOFF", source)
        self.assertIn('if norm(output_row.get("fs_match_potential_status")) != "VERIFIED_PRE_KICKOFF":', source)

    def test_match_potential_audits_accept_only_explicit_historical_unavailability(self):
        source = read("oracle-public-current-footystats-fixture-intelligence.yml")
        self.assertIn('if norm(fixture.get("temporal_data_lane"))=="HISTORICAL_ACTUALS_ONLY":', source)
        self.assertIn("HISTORICAL_FIELD_NOT_EXPLICITLY_UNAVAILABLE", source)
        self.assertIn('"intelligence_status":"HISTORICAL_ACTUALS_ONLY"', source)
        self.assertIn('"pre_match_status":"HISTORICAL_ACTUALS_ONLY"', source)
        self.assertIn('"post_kickoff_data_used_as_prematch":False', source)

    def test_recent_form_and_h2h_audits_keep_historical_rows_but_do_not_score_them(self):
        recent = read("oracle-public-recent-form-intelligence.yml")
        h2h = read("oracle-public-h2h-intelligence.yml")
        self.assertIn('norm(f.get("temporal_data_lane"))=="HISTORICAL_ACTUALS_ONLY"', recent)
        self.assertIn('"sample_status":"HISTORICAL_ACTUALS_ONLY"', recent)
        self.assertIn('norm(f.get("temporal_data_lane"))=="HISTORICAL_ACTUALS_ONLY"', h2h)
        self.assertIn('"sample_status":"HISTORICAL_ACTUALS_ONLY"', h2h)
        self.assertIn('"post_kickoff_data_used_as_prematch":False', recent)
        self.assertIn('"post_kickoff_data_used_as_prematch":False', h2h)


if __name__ == "__main__":
    unittest.main()
