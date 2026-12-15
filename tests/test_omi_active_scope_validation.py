import unittest
from pathlib import Path

from scripts.validate_omi_active_scope import validate_active_scope


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def locked_control():
    return {
        "status": "LOCKED",
        "provider": "FootyStats",
        "timezone": "UTC",
        "period_id": "OMI-2026-12-11_2026-12-23",
        "governed_leagues": 50,
        "provider_selected_leagues": 48,
        "provider_selection_mode": "chosen_leagues_only",
        "deferred_provider_league_slots": 2,
    }


def manifest():
    return {
        "provider": "FootyStats",
        "report_period_id": "OMI-2026-12-11_2026-12-23",
        "governed_leagues": 50,
        "provider_selected_leagues": 48,
        "provider_selection_mode": "chosen_leagues_only",
        "deferred_provider_league_slots": 2,
        "selected_league_names": [f"League {i:02d}" for i in range(1, 49)],
        "selected_league_catalogue_sha256": "a" * 64,
    }


class OMIActiveScopeValidationTests(unittest.TestCase):
    def test_exact_48_selected_scope_passes_with_50_league_governance_ceiling(self):
        result = validate_active_scope(manifest(), locked_control())
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["governed_leagues"], 50)
        self.assertEqual(result["provider_selected_leagues"], 48)
        self.assertEqual(result["deferred_provider_league_slots"], 2)

    def test_50_league_fixture_claim_is_rejected_when_only_48_are_authorized(self):
        bad = manifest()
        bad["provider_selected_leagues"] = 50
        with self.assertRaisesRegex(ValueError, "ACTIVE_SCOPE_MANIFEST_MISMATCH:provider_selected_leagues"):
            validate_active_scope(bad, locked_control())

    def test_old_or_different_report_period_is_rejected(self):
        bad = manifest()
        bad["report_period_id"] = "OMI-2026-12-04_2026-12-16"
        with self.assertRaisesRegex(ValueError, "ACTIVE_SCOPE_REPORT_PERIOD_MISMATCH"):
            validate_active_scope(bad, locked_control())

    def test_full_catalogue_mode_is_rejected(self):
        bad = manifest()
        bad["provider_selection_mode"] = "all_leagues"
        with self.assertRaisesRegex(ValueError, "ACTIVE_SCOPE_MANIFEST_MISMATCH:provider_selection_mode"):
            validate_active_scope(bad, locked_control())

    def test_deferred_slots_must_reconcile_to_the_governance_ceiling(self):
        bad_control = locked_control()
        bad_control["deferred_provider_league_slots"] = 1
        with self.assertRaisesRegex(ValueError, "ACTIVE_SCOPE_CONTROL_MISMATCH:deferred_provider_league_slots"):
            validate_active_scope(manifest(), bad_control)

    def test_selected_league_catalogue_must_have_exactly_48_unique_names(self):
        bad = manifest()
        bad["selected_league_names"][-1] = bad["selected_league_names"][0]
        with self.assertRaisesRegex(ValueError, "ACTIVE_SCOPE_SELECTED_LEAGUE_NAMES_INVALID"):
            validate_active_scope(bad, locked_control())

    def test_selected_league_catalogue_hash_is_required(self):
        bad = manifest()
        bad["selected_league_catalogue_sha256"] = "not-a-hash"
        with self.assertRaisesRegex(ValueError, "ACTIVE_SCOPE_CATALOGUE_HASH_INVALID"):
            validate_active_scope(bad, locked_control())

    def test_producer_and_downstream_consumers_share_the_same_scope_validator(self):
        producer = (WORKFLOWS / "oracle-50league-upcoming-mi-build.yml").read_text(encoding="utf-8")
        potential_script = (ROOT / "scripts" / "footystats_match_potential_enrichment.py").read_text(encoding="utf-8")
        self.assertIn('chosen_leagues_only":"true"', producer)
        self.assertIn('expected_selected_count=int(period.get("provider_selected_leagues") or 0)', producer)
        self.assertIn("validate_active_scope(manifest)", potential_script)

        expected = {
            "oracle-public-fixture-reconciliation.yml": "validate_active_scope(manifest)",
            "oracle-public-fixture-actuals-integrity.yml": "validate_active_scope_files()",
            "oracle-public-current-footystats-fixture-intelligence.yml": "validate_active_scope(manifest)",
            "oracle-public-recent-form-intelligence.yml": "validate_active_scope(manifest)",
            "oracle-public-h2h-intelligence.yml": "validate_active_scope(manifest)",
            "oracle-public-final-gate-audit.yml": "validate_active_scope(manifest)",
            "oracle-master-omi-excel.yml": "validate_active_scope(m)",
            "oracle-public-v1-6-fixture-integration-v2.yml": "validate_active_scope(current_manifest)",
            "oracle-public-risk-coverage-reconciliation.yml": "validate_active_scope(s)",
            "oracle-public-omi-export-resume.yml": "validate_active_scope(manifest)",
        }
        for filename, marker in expected.items():
            source = (WORKFLOWS / filename).read_text(encoding="utf-8")
            self.assertIn("from scripts.validate_omi_active_scope import validate_active_scope", source, filename)
            self.assertIn(marker, source, filename)


if __name__ == "__main__":
    unittest.main()
