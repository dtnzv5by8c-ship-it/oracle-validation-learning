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
        "kickoff_utc": "2026-12-04T23:00:00+00:00",
    }


def actual():
    return {
        "provider_fixture_id": "8581489",
        "date": "2026-12-04",
        "league_code": "Paraguay Primera Division",
        "home_team": "Guaraní",
        "away_team": "Sportivo Trinidense",
        "provider_status": "complete",
        "provider_kickoff_unix": "1796425200",
        "provider_kickoff_utc_date": "2026-12-04",
        "kickoff_chronology_status": "MATCH_DATE_CONFIRMED",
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

    def test_same_date_delayed_actual_kickoff_is_admitted_with_explicit_alignment_audit(self):
        delayed_fixture = {
            "fixture_id": "8558008",
            "date": "2026-12-05",
            "league_code": "England Premier League",
            "home_team": "Manchester United",
            "away_team": "Coventry City",
            "kickoff_utc": "2026-12-05T15:00:00+00:00",
        }
        source = {
            "provider_fixture_id": "8558008",
            "date": "2026-12-05",
            "league_code": "England Premier League",
            "home_team": "Manchester United",
            "away_team": "Coventry City",
            "provider_status": "complete",
            "provider_kickoff_unix": "1796488500",
            "provider_kickoff_utc_date": "2026-12-05",
            "kickoff_chronology_status": "MATCH_DATE_CONFIRMED",
            "actuals_status": "VERIFIED_ACTUALS",
            "home_goals_actual": "3",
            "away_goals_actual": "1",
            "total_goals_actual": "4",
            "btts_actual": "YES",
            "source": "FootyStats Match Details API",
            "retrieved_utc": "2026-12-05T18:54:10.606977+00:00",
        }
        result = verified_actuals_by_fixture(
            [delayed_fixture],
            [source],
            now_utc=datetime(2026, 12, 5, 20, 0, tzinfo=timezone.utc),
        )
        row = result["8558008"]
        self.assertEqual(row["Actual Home Goals"], 3)
        self.assertEqual(row["Actual Away Goals"], 1)
        self.assertEqual(row["_actuals_scheduled_kickoff_utc"], "2026-12-05T15:00:00+00:00")
        self.assertEqual(row["_actuals_provider_kickoff_utc"], "2026-12-05T16:35:00+00:00")
        self.assertEqual(row["_actuals_kickoff_alignment_status"], "SAME_UTC_DATE_DELAYED_KICKOFF_CONFIRMED")
        self.assertEqual(row["_actuals_kickoff_offset_seconds"], 5700)

    def test_same_date_status_does_not_admit_provider_kickoff_on_another_utc_date(self):
        delayed_fixture = {
            "fixture_id": "8558008",
            "date": "2026-12-05",
            "league_code": "England Premier League",
            "home_team": "Manchester United",
            "away_team": "Coventry City",
            "kickoff_utc": "2026-12-05T15:00:00+00:00",
        }
        source = {
            "provider_fixture_id": "8558008",
            "date": "2026-12-05",
            "league_code": "England Premier League",
            "home_team": "Manchester United",
            "away_team": "Coventry City",
            "provider_status": "complete",
            "provider_kickoff_unix": "1796574900",
            "provider_kickoff_utc_date": "2026-12-06",
            "kickoff_chronology_status": "MATCH_DATE_CONFIRMED",
            "actuals_status": "VERIFIED_ACTUALS",
            "home_goals_actual": "3",
            "away_goals_actual": "1",
            "total_goals_actual": "4",
            "btts_actual": "YES",
            "source": "FootyStats Match Details API",
            "retrieved_utc": "2026-12-06T18:54:10+00:00",
        }
        with self.assertRaisesRegex(ValueError, "KICKOFF_DATE_MISMATCH"):
            verified_actuals_by_fixture(
                [delayed_fixture], [source],
                now_utc=datetime(2026, 12, 6, 20, 0, tzinfo=timezone.utc),
            )

    def test_result_retrieved_after_scheduled_but_before_delayed_actual_kickoff_is_rejected(self):
        delayed_fixture = {
            "fixture_id": "8558008",
            "date": "2026-12-05",
            "league_code": "England Premier League",
            "home_team": "Manchester United",
            "away_team": "Coventry City",
            "kickoff_utc": "2026-12-05T15:00:00+00:00",
        }
        source = {
            "provider_fixture_id": "8558008",
            "date": "2026-12-05",
            "league_code": "England Premier League",
            "home_team": "Manchester United",
            "away_team": "Coventry City",
            "provider_status": "complete",
            "provider_kickoff_unix": "1796488500",
            "provider_kickoff_utc_date": "2026-12-05",
            "kickoff_chronology_status": "MATCH_DATE_CONFIRMED",
            "actuals_status": "VERIFIED_ACTUALS",
            "home_goals_actual": "3",
            "away_goals_actual": "1",
            "total_goals_actual": "4",
            "btts_actual": "YES",
            "source": "FootyStats Match Details API",
            "retrieved_utc": "2026-12-05T15:30:00+00:00",
        }
        with self.assertRaisesRegex(ValueError, "RETRIEVAL_CHRONOLOGY"):
            verified_actuals_by_fixture(
                [delayed_fixture], [source],
                now_utc=datetime(2026, 12, 5, 20, 0, tzinfo=timezone.utc),
            )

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

    def test_locked_period_source_admits_exact_verified_current_fixture_results(self):
        import csv
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        with (root / "data/fixtures/governed_50league_current.csv").open(newline="", encoding="utf-8-sig") as handle:
            spine_rows = list(csv.DictReader(handle))
        with (root / "recovery/fixtures/current/intelligence/fixture_actuals_integrity.csv").open(newline="", encoding="utf-8-sig") as handle:
            actual_rows = list(csv.DictReader(handle))

        admitted = verified_actuals_by_fixture(spine_rows, actual_rows)
        expected_baseline_ids = {
            "8411791", "8544946", "8546633", "8547820", "8548577", "8550432",
            "8550436", "8551484", "8551638", "8553111", "8553207", "8553277",
            "8553306", "8553317", "8557739", "8557810", "8557952", "8558008",
            "8558101", "8558377", "8558428", "8558436", "8558478", "8560465",
            "8560472", "8565749", "8565823", "8566159", "8566214", "8566215",
            "8566257", "8566265", "8566271", "8566281", "8566403", "8566405",
            "8566567", "8568420", "8568456", "8568610", "8570313", "8570487",
            "8572424", "8572449", "8572450", "8572485", "8572530", "8572725",
            "8572731", "8572742", "8573946", "8574006", "8578099", "8579572",
            "8581489", "8583457", "8583483", "8583626", "8584256", "8584262",
            "8597334", "8614420", "8614471", "8614486", "8614487", "8620653",
            "8620670", "8623350", "8623366", "8623373", "8623393", "8759778",
        }
        # The actuals ledger is append-only as additional current-cohort fixtures
        # finish. Preserve the originally verified 72-result baseline while allowing
        # further exact-ID rows that independently pass the same admission gate.
        self.assertTrue(expected_baseline_ids.issubset(set(admitted)))
        self.assertGreaterEqual(len(admitted), len(expected_baseline_ids))
        self.assertEqual(
            admitted["8558008"]["_actuals_kickoff_alignment_status"],
            "SAME_UTC_DATE_DELAYED_KICKOFF_CONFIRMED",
        )
        self.assertTrue(all(row["Actual Settlement Status"] == "SETTLED" for row in admitted.values()))
        self.assertTrue(all(row["_actuals_source_fixture_id"] == fixture_id for fixture_id, row in admitted.items()))


if __name__ == "__main__":
    unittest.main()
