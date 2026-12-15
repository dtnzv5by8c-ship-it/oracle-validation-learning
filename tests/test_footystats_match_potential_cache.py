import json
import unittest

from scripts.footystats_match_potential_enrichment import (
    cache_record_key,
    identity_key,
    same_generation_reusable,
)

CURRENT_SPINE="current-spine"
CURRENT_SET="current-fixture-set"
PERIOD="OMI-2026-12-04_2026-12-16"
OLD_SPINE="old-spine"
OLD_SET="old-fixture-set"
OLD_PERIOD="OMI-2026-12-01_2026-12-16"
KICKOFF="2026-12-12T15:30:00+00:00"
CAPTURE="2026-12-10T12:00:00+00:00"


def fixture():
    return {
        "fixture_id":"8603883",
        "provider_home_id":"1001",
        "provider_away_id":"1002",
        "league_season_id":"200",
        "kickoff_utc":KICKOFF,
        "home_team":"Home Club",
        "away_team":"Away Club",
    }


def cache_row():
    row={
        **fixture(),
        "fs_match_potential_match_id":"8603883",
        "fs_match_potential_home_id":"1001",
        "fs_match_potential_away_id":"1002",
        "fs_match_potential_season_id":"200",
        "fs_match_potential_kickoff_utc":KICKOFF,
        "fs_match_potential_retrieved_utc":CAPTURE,
        "fs_match_potential_status":"VERIFIED_PRE_KICKOFF",
        "fs_match_potential_provider_match_status":"incomplete",
        "fs_match_potential_provider_no_home_away":0,
        "fs_match_potential_spine_sha256":OLD_SPINE,
        "fs_match_potential_fixture_id_set_sha256":OLD_SET,
        "fs_match_potential_report_period_id":OLD_PERIOD,
    }
    fields={
        "fs_btts_potential":("btts_potential",55.0),
        "fs_o15_potential":("o15_potential",78.0),
        "fs_o25_potential":("o25_potential",61.0),
        "fs_u45_potential":("u45_potential",92.0),
    }
    for field,(source,value) in fields.items():
        row[field]=value
        row[field+"_status"]="DIRECT_PROVIDER"
        row[field+"_source_key"]=source
    return row


class FootyStatsPersistentCacheTests(unittest.TestCase):
    def test_valid_prior_generation_row_is_reusable_for_exact_current_fixture(self):
        row=cache_row()
        self.assertTrue(
            same_generation_reusable(
                row,fixture(),CURRENT_SPINE,CURRENT_SET,PERIOD,
                {(OLD_SPINE,OLD_SET,OLD_PERIOD)},
            )
        )
        self.assertEqual(row["fs_match_potential_spine_sha256"],OLD_SPINE)

    def test_changed_kickoff_is_not_reusable(self):
        row=cache_row()
        changed=fixture()
        changed["kickoff_utc"]="2026-12-12T19:00:00+00:00"
        self.assertFalse(
            same_generation_reusable(
                row,changed,CURRENT_SPINE,CURRENT_SET,PERIOD,
                {(OLD_SPINE,OLD_SET,OLD_PERIOD)},
            )
        )

    def test_changed_provider_team_identity_is_not_reusable(self):
        row=cache_row()
        changed=fixture()
        changed["provider_away_id"]="9999"
        self.assertFalse(
            same_generation_reusable(
                row,changed,CURRENT_SPINE,CURRENT_SET,PERIOD,
                {(OLD_SPINE,OLD_SET,OLD_PERIOD)},
            )
        )

    def test_changed_team_label_is_not_reusable(self):
        row=cache_row()
        changed=fixture()
        changed["home_team"]="Renamed Home Club"
        self.assertFalse(
            same_generation_reusable(
                row,changed,CURRENT_SPINE,CURRENT_SET,PERIOD,
                {(OLD_SPINE,OLD_SET,OLD_PERIOD)},
            )
        )

    def test_post_kickoff_capture_is_not_reusable(self):
        row=cache_row()
        row["fs_match_potential_retrieved_utc"]="2026-12-12T15:30:01+00:00"
        self.assertFalse(
            same_generation_reusable(
                row,fixture(),CURRENT_SPINE,CURRENT_SET,PERIOD,
                {(OLD_SPINE,OLD_SET,OLD_PERIOD)},
            )
        )

    def test_provider_request_failure_is_not_silently_reused(self):
        row=cache_row()
        row["fs_match_potential_status"]="UNAVAILABLE"
        row["fs_btts_potential"]="UNAVAILABLE: MATCH_DETAILS_REQUEST_FAILED"
        row["fs_btts_potential_status"]="UNAVAILABLE"
        self.assertFalse(
            same_generation_reusable(
                row,fixture(),CURRENT_SPINE,CURRENT_SET,PERIOD,
                {(OLD_SPINE,OLD_SET,OLD_PERIOD)},
            )
        )

    def test_current_report_disables_match_details_calls_after_documented_500_outage(self):
        root = __import__("pathlib").Path(__file__).resolve().parents[1]
        control = json.loads((root / "config" / "master_omi_reporting_period.json").read_text(encoding="utf-8"))
        source = (root / "scripts" / "footystats_match_potential_enrichment.py").read_text(encoding="utf-8")
        self.assertIs(control["match_potential_live_fetch_allowed"], False)
        self.assertEqual(control["match_potential_outage_evidence"]["failed_attempts"], 260)
        self.assertIn('["git","rev-parse",f"HEAD:{cache_git_path}"]', source)
        self.assertIn("if not allow_live_fetch:", source)
        self.assertIn("NOT_REQUESTED_HTTP_500_OUTAGE_GUARD", source)
        self.assertIn("MATCH_DETAILS_ENDPOINT_HTTP_500_NO_REQUERY", source)
        self.assertIn('"live_match_details_fetch_skipped": live_fetch_skipped', source)

    def test_current_intelligence_inline_audit_adds_repository_root_before_project_import(self):
        root = __import__("pathlib").Path(__file__).resolve().parents[1]
        workflow = (root / ".github" / "workflows" / "oracle-public-current-footystats-fixture-intelligence.yml").read_text(encoding="utf-8")
        section = workflow.split("Audit persisted producer FootyStats intelligence by exact Fixture and Team IDs", 1)[1]
        path_setup = section.index("sys.path.insert(0, str(Path.cwd()))")
        project_import = section.index("from scripts.validate_omi_active_scope import validate_active_scope")
        self.assertLess(path_setup, project_import)
        self.assertIn("validate_active_scope(manifest)", section)

    def test_record_key_preserves_distinct_source_generations(self):
        first=cache_row()
        second=dict(first)
        second["fs_match_potential_spine_sha256"]="newer-source-spine"
        second["fs_match_potential_fixture_id_set_sha256"]="newer-source-set"
        self.assertEqual(identity_key(first),identity_key(second))
        self.assertNotEqual(cache_record_key(first),cache_record_key(second))


if __name__=="__main__":
    unittest.main()
