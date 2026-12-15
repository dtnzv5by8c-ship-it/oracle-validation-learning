import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

from scripts.master_omi_historical_results import (
    RESULT_FIELDS,
    load_and_validate_historical_results,
    write_historical_results_sheets,
)


def build_bundle(root: Path, results=None, release_ready=True):
    history = root / "recovery/fixtures/current/historical"
    history.mkdir(parents=True)
    period = {
        "status": "LOCKED",
        "period_id": "OMI-2026-12-11_2026-12-23",
        "report_start_date": "2026-12-11",
        "report_end_date": "2026-12-23",
        "governed_leagues": 50,
        "provider": "FootyStats",
    }
    candidate = {
        "fixture_id": "9001", "date": "2026-12-12", "kickoff_utc": "2026-12-12T15:00:00Z",
        "home_team": "Home FC", "away_team": "Away FC", "league_season_id": "16571",
        "league_code": "League A", "provider_home_id": "101", "provider_away_id": "202",
        "provider_status": "complete", "provider": "FootyStats",
        "identity_status": "EXACT_PROVIDER_FIXTURE_ID",
        "candidate_status": "PAST_FIXTURE_PENDING_DETAIL_VERIFICATION",
    }
    candidates_path = history / "period_historical_fixture_candidates.csv"
    with candidates_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(candidate))
        writer.writeheader()
        writer.writerow(candidate)
    candidate_manifest = {
        "status": "CANDIDATES_CAPTURED",
        "report_period_id": period["period_id"],
        "window_start": period["report_start_date"],
        "window_end": period["report_end_date"],
        "as_of_utc": "2026-12-15T11:00:00Z",
        "governed_leagues": 50,
        "provider": "FootyStats",
        "candidate_rows": 1,
        "unique_fixture_ids": 1,
        "fixture_id_set_sha256": hashlib.sha256(b"9001").hexdigest(),
        "candidate_csv_sha256": hashlib.sha256(candidates_path.read_bytes()).hexdigest(),
        "pre_match_features_included": False,
        "results_verified": False,
        "exact_fixture_id_required": True,
        "home_away_order_preserved": True,
        "season_id_required": True,
        "kickoff_utc_required": True,
    }
    candidate_manifest_path = history / "period_historical_fixture_candidates_manifest.json"
    candidate_manifest_path.write_text(json.dumps(candidate_manifest))
    if results is None:
        results = [{
            "fixture_id": "9001", "date": "2026-12-12", "kickoff_utc": "2026-12-12T15:00:00Z",
            "league_code": "League A", "league_season_id": "16571", "home_team": "Home FC",
            "away_team": "Away FC", "provider_home_id": "101", "provider_away_id": "202",
            "provider_status": "complete", "provider_kickoff_unix": "1797087600",
            "retrieved_utc": "2026-12-12T17:00:00Z",
            "identity_verification": "EXACT_FIXTURE_HOME_AWAY_SEASON_KICKOFF_MATCH",
            "actuals_status": "VERIFIED_ACTUALS", "home_goals_actual": "2", "away_goals_actual": "1",
            "total_goals_actual": "3", "match_result_actual": "HOME", "btts_actual": "YES",
            "source": "FootyStats Match Details API", "pre_match_features_used": "False",
            "production_prediction_eligible": "False", "reason": "",
        }]
    results_path = history / "period_historical_results.csv"
    with results_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=RESULT_FIELDS)
        writer.writeheader()
        writer.writerows(results)
    statuses = {}
    for row in results:
        statuses[row["actuals_status"]] = statuses.get(row["actuals_status"], 0) + 1
    result_manifest = {
        "status": "RESULTS_CAPTURED",
        "report_period_id": period["period_id"],
        "window_start": period["report_start_date"],
        "window_end": period["report_end_date"],
        "governed_leagues": 50,
        "provider": "FootyStats",
        "candidate_fixture_rows": 1,
        "candidate_manifest_sha256": hashlib.sha256(candidate_manifest_path.read_bytes()).hexdigest(),
        "candidate_csv_sha256": candidate_manifest["candidate_csv_sha256"],
        "result_csv_sha256": hashlib.sha256(results_path.read_bytes()).hexdigest(),
        "pre_match_features_included": False,
        "pre_match_features_used": False,
        "production_prediction_eligible": False,
        "release_ready": release_ready,
        "result_rows": len(results),
        "unique_fixture_ids": len(set(row["fixture_id"] for row in results)),
        "fixture_id_set_sha256": hashlib.sha256(b"9001").hexdigest(),
        "status_counts": statuses,
        "verified_actuals": statuses.get("VERIFIED_ACTUALS", 0),
        "not_completed": statuses.get("NOT_COMPLETED", 0),
        "provider_attempts": 1,
    }
    result_manifest_path = history / "period_historical_results_manifest.json"
    result_manifest_path.write_text(json.dumps(result_manifest))
    (root / "config").mkdir(exist_ok=True)
    (root / "config/master_omi_reporting_period.json").write_text(json.dumps(period))
    return history


class MasterOMIHistoricalResultsWorkbookTests(unittest.TestCase):
    def test_exact_id_historical_bundle_passes_and_writes_two_sheets(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            build_bundle(root)
            rows, qa = load_and_validate_historical_results(root)
            self.assertEqual(qa["status"], "PASS")
            self.assertEqual(qa["verified_actuals"], 1)
            wb = Workbook()
            write_historical_results_sheets(wb, root)
            self.assertIn("Historical Results", wb.sheetnames)
            self.assertIn("Historical Results QA", wb.sheetnames)
            history = wb["Historical Results"]
            self.assertEqual(history["A2"].value, "9001")
            self.assertEqual(history["O2"].value, 2)
            self.assertIsInstance(history["O2"].value, int)
            self.assertFalse(history["U2"].value)
            self.assertFalse(history["V2"].value)

    def test_candidate_result_fixture_id_mismatch_blocks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            rows = [{
                "fixture_id": "9999", "date": "2026-12-12", "kickoff_utc": "2026-12-12T15:00:00Z",
                "league_code": "League A", "league_season_id": "16571", "home_team": "Home FC",
                "away_team": "Away FC", "provider_home_id": "101", "provider_away_id": "202",
                "provider_status": "complete", "provider_kickoff_unix": "1797087600",
                "retrieved_utc": "2026-12-12T17:00:00Z",
                "identity_verification": "EXACT_FIXTURE_HOME_AWAY_SEASON_KICKOFF_MATCH",
                "actuals_status": "VERIFIED_ACTUALS", "home_goals_actual": "2", "away_goals_actual": "1",
                "total_goals_actual": "3", "match_result_actual": "HOME", "btts_actual": "YES",
                "source": "FootyStats Match Details API", "pre_match_features_used": "False",
                "production_prediction_eligible": "False", "reason": "",
            }]
            build_bundle(root, results=rows)
            with self.assertRaisesRegex(ValueError, "RESULT_FIXTURE_ID_PARITY"):
                load_and_validate_historical_results(root)

    def test_unresolved_actuals_block_workbook_export(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            build_bundle(root, release_ready=False)
            with self.assertRaisesRegex(ValueError, "NOT_RELEASE_READY"):
                load_and_validate_historical_results(root)


if __name__ == "__main__":
    unittest.main()
