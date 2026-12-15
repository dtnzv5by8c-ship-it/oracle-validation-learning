import unittest
from datetime import datetime, timezone

from scripts.master_omi_actuals import verified_actuals_by_fixture, pending_actuals_fields


NOW = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)


def fixture():
    return {
        "fixture_id": "8581489",
        "date": "2026-12-04",
        "league_code": "Paraguay Primera Division",
        "home_team": "Guaraní",
        "away_team": "Sportivo Trinidense",
        "league_season_id": "17099",
        "provider_home_id": "6672",
        "provider_away_id": "6684",
        "kickoff_utc": "2026-12-04T23:00:00+00:00",
    }


def actual():
    return {
        "provider_fixture_id": "8581489",
        "date": "2026-12-04",
        "league_code": "Paraguay Primera Division",
        "home_team": "Guaraní",
        "away_team": "Sportivo Trinidense",
        "league_season_id": "17099",
        "provider_home_id": "6672",
        "provider_away_id": "6684",
        "provider_competition_id": "17099",
        "provider_status": "complete",
        "provider_kickoff_unix": "1796425200",
        "provider_kickoff_utc": "2026-12-04T23:00:00+00:00",
        "kickoff_chronology_status": "EXACT_KICKOFF_CONFIRMED",
        "actuals_status": "VERIFIED_ACTUALS",
        "home_goals_actual": "1",
        "away_goals_actual": "1",
        "total_goals_actual": "2",
        "btts_actual": "YES",
        "source": "FootyStats Match Details API",
        "retrieved_utc": "2026-12-05T09:43:17+00:00",
    }


class VerifiedActualsTests(unittest.TestCase):
    def test_exact_fixture_identity_and_post_kickoff_timing_are_required(self):
        result = verified_actuals_by_fixture([fixture()], [actual()], now_utc=NOW)
        row = result["8581489"]
        self.assertEqual(row["Actual Home Goals"], 1)
        self.assertEqual(row["Actual Away Goals"], 1)
        self.assertEqual(row["Actual Total Goals"], 2)
        self.assertEqual(row["Actual Match Result"], "DRAW")
        self.assertEqual(row["Actual BTTS"], "YES")
        self.assertEqual(row["Actual Over 1.5"], "YES")
        self.assertEqual(row["Actual Over 2.5"], "NO")
        self.assertEqual(row["Actual Under 4.5"], "YES")
        self.assertEqual(row["Actual Settlement Status"], "SETTLED")

    def test_verified_rows_outside_cohort_are_ignored(self):
        row = actual()
        row["provider_fixture_id"] = "other-id"
        self.assertEqual(verified_actuals_by_fixture([fixture()], [row], now_utc=NOW), {})

    def test_unverified_rows_are_not_admitted(self):
        row = actual()
        row["actuals_status"] = "PENDING"
        self.assertEqual(verified_actuals_by_fixture([fixture()], [row], now_utc=NOW), {})

    def test_team_identity_mismatch_fails_closed(self):
        row = actual()
        row["away_team"] = "Different team"
        with self.assertRaisesRegex(ValueError, "IDENTITY_MISMATCH"):
            verified_actuals_by_fixture([fixture()], [row], now_utc=NOW)

    def test_result_must_be_retrieved_after_kickoff_and_not_in_future(self):
        row = actual()
        row["retrieved_utc"] = "2026-12-04T22:59:59+00:00"
        with self.assertRaisesRegex(ValueError, "RETRIEVAL_CHRONOLOGY"):
            verified_actuals_by_fixture([fixture()], [row], now_utc=NOW)
        row = actual()
        row["retrieved_utc"] = "2026-12-05T13:00:00+00:00"
        with self.assertRaisesRegex(ValueError, "RETRIEVAL_CHRONOLOGY"):
            verified_actuals_by_fixture([fixture()], [row], now_utc=NOW)

    def test_same_day_provider_reschedule_is_rejected_until_spine_is_reconciled(self):
        source = actual()
        provider_kickoff = datetime(2026, 12, 4, 16, 35, tzinfo=timezone.utc)
        source["provider_kickoff_unix"] = str(int(provider_kickoff.timestamp()))
        source["provider_kickoff_utc"] = provider_kickoff.isoformat()
        source["retrieved_utc"] = "2026-12-04T18:00:00+00:00"
        with self.assertRaisesRegex(ValueError, "PROVIDER_KICKOFF_MISMATCH"):
            verified_actuals_by_fixture([fixture()], [source], now_utc=NOW)

    def test_exact_ordered_provider_team_ids_and_season_are_required(self):
        for field in ("provider_home_id", "provider_away_id", "league_season_id", "provider_competition_id"):
            with self.subTest(field=field):
                source = actual()
                source[field] = "999999"
                with self.assertRaisesRegex(ValueError, "IDENTITY_MISMATCH"):
                    verified_actuals_by_fixture([fixture()], [source], now_utc=NOW)

    def test_kickoff_chronology_cannot_be_only_same_utc_date(self):
        source = actual()
        source["provider_kickoff_unix"] = str(1796425200 + 60)
        source["provider_kickoff_utc"] = "2026-12-04T23:01:00+00:00"
        with self.assertRaisesRegex(ValueError, "PROVIDER_KICKOFF_MISMATCH"):
            verified_actuals_by_fixture([fixture()], [source], now_utc=NOW)





    def test_unsettled_future_fixture_actual_columns_are_pending_not_unavailable(self):
        future = dict(fixture(), kickoff_utc="2026-12-06T12:00:00+00:00")
        result = pending_actuals_fields(
            future,
            now_utc=datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc),
        )
        for heading in (
            "Actual Home Goals", "Actual Away Goals", "Actual Total Goals",
            "Actual Match Result", "Actual BTTS", "Actual Over 1.5",
            "Actual Over 2.5", "Actual Under 4.5",
        ):
            self.assertEqual(result[heading], "PENDING: FIXTURE_NOT_COMPLETED")
        self.assertEqual(result["Actual Settlement Status"], "AWAITING_FIXTURE_COMPLETION")
        self.assertEqual(result["Actual Results Source"], "PENDING: FIXTURE_NOT_COMPLETED")

    def test_past_fixture_without_verified_final_score_stays_pending(self):
        result = pending_actuals_fields(
            fixture(),
            now_utc=datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc),
        )
        self.assertEqual(result["Actual Home Goals"], "PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED")
        self.assertEqual(result["Actual Settlement Status"], "AWAITING_VERIFIED_FINAL_RESULT")
        self.assertNotEqual(result["Actual Home Goals"], 0)

    def test_locked_period_source_admits_verified_results_and_same_day_reschedules(self):
        import csv
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        with (root / "data/fixtures/governed_50league_current.csv").open(newline="", encoding="utf-8-sig") as handle:
            spine_rows = list(csv.DictReader(handle))
        with (root / "recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv").open(newline="", encoding="utf-8-sig") as handle:
            actual_rows = list(csv.DictReader(handle))

        admitted = verified_actuals_by_fixture(spine_rows, actual_rows)
        self.assertGreaterEqual(len(admitted), 200)
        self.assertIn("8558008", admitted)
        self.assertIn("8767819", admitted)
        self.assertTrue(all(row["Actual Settlement Status"] == "SETTLED" for row in admitted.values()))
        self.assertTrue(all(row["_actuals_source_fixture_id"] == fixture_id for fixture_id, row in admitted.items()))
        self.assertTrue(all(row["_actuals_provider_kickoff_utc"] for row in admitted.values()))


    def test_report_as_of_timestamp_is_pinned_and_drives_past_future_lifecycle(self):
        from scripts.master_omi_actuals import resolve_report_as_of_utc
        as_of = resolve_report_as_of_utc("2026-12-12T06:56:00+02:00")
        self.assertEqual(as_of.isoformat(), "2026-12-12T04:56:00+00:00")

        past = dict(fixture(), kickoff_utc="2026-12-11T20:00:00+00:00")
        future = dict(fixture(), kickoff_utc="2026-12-12T05:00:00+00:00")
        past_fields = pending_actuals_fields(past, now_utc=as_of)
        future_fields = pending_actuals_fields(future, now_utc=as_of)
        self.assertEqual(past_fields["Actual Settlement Status"], "AWAITING_VERIFIED_FINAL_RESULT")
        self.assertEqual(past_fields["Actual Home Goals"], "PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED")
        self.assertEqual(future_fields["Actual Settlement Status"], "AWAITING_FIXTURE_COMPLETION")
        self.assertEqual(future_fields["Actual Home Goals"], "PENDING: FIXTURE_NOT_COMPLETED")

    def test_builder_actuals_lifecycle_uses_current_spine_row_not_stale_loop_variable(self):
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]
        source=(root/"scripts/build_master_omi_current.py").read_text(encoding="utf-8")
        start=source.index('    kickoff_dt=parse_ts(srow.get("kickoff_utc"))')
        end=source.index("    # Descriptive evidence summary only",start)
        lifecycle=source[start:end]
        self.assertIn('pending_actuals_fields(srow, now_utc=now_utc)',lifecycle)
        self.assertNotIn('parse_ts(r.get("kickoff_utc"))',lifecycle)
        self.assertNotIn('pending_actuals_fields(r, now_utc=now_utc)',lifecycle)

    def test_report_as_of_rejects_naive_timestamp(self):
        from scripts.master_omi_actuals import resolve_report_as_of_utc
        with self.assertRaisesRegex(ValueError, "REPORT_AS_OF_TIMEZONE_NAIVE"):
            resolve_report_as_of_utc("2026-12-12T06:56:00")

    def test_report_as_of_fallback_is_timezone_aware(self):
        from scripts.master_omi_actuals import resolve_report_as_of_utc
        fallback = datetime(2026, 12, 12, 4, 56, tzinfo=timezone.utc)
        self.assertEqual(resolve_report_as_of_utc("", fallback).isoformat(), "2026-12-12T04:56:00+00:00")


if __name__ == "__main__":
    unittest.main()
