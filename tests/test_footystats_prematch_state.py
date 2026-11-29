import unittest

from scripts.footystats_prematch_state import summarize_team_history


class FootyStatsPrematchStateTests(unittest.TestCase):
    def setUp(self):
        # Records intentionally arrive newest-first, as the provider query does.
        self.records = [
            {"timestamp": 500, "goals_for": 0, "goals_against": 1, "result": "L", "fixture_id": "F5","status":"complete"},
            {"timestamp": 400, "goals_for": 2, "goals_against": 0, "result": "W", "fixture_id": "F4","status":"complete"},
            {"timestamp": 300, "goals_for": 1, "goals_against": 1, "result": "D", "fixture_id": "F3","status":"complete"},
            {"timestamp": 200, "goals_for": 3, "goals_against": 2, "result": "W", "fixture_id": "F2","status":"complete"},
            {"timestamp": 100, "goals_for": 0, "goals_against": 2, "result": "L", "fixture_id": "F1","status":"complete"},
        ]

    def test_form_is_oldest_to_newest_and_last_character_is_latest(self):
        result = summarize_team_history(self.records, limit=5, kickoff_unix=600)
        self.assertTrue(result["complete"])
        self.assertEqual(result["form"], "L W D W L")
        self.assertEqual(result["source_fixture_ids"], "F1|F2|F3|F4|F5")
        self.assertEqual(result["sample"], 5)

    def test_equal_or_post_kickoff_match_is_excluded(self):
        result = summarize_team_history(self.records, limit=5, kickoff_unix=500)
        self.assertFalse(result["complete"])
        self.assertEqual(result["sample"], 4)
        self.assertEqual(result["form"], "UNAVAILABLE_INSUFFICIENT_SAMPLE")
        self.assertEqual(result["source_fixture_ids"], "F1|F2|F3|F4")

    def test_incomplete_sample_keeps_n_cutoff_and_ids_but_not_false_average(self):
        result = summarize_team_history(self.records[:3], limit=5, kickoff_unix=600)
        self.assertEqual(result["sample"], 3)
        self.assertEqual(result["source_fixture_ids"], "F3|F4|F5")
        self.assertEqual(result["ppg"], "UNAVAILABLE_INSUFFICIENT_SAMPLE")
        self.assertEqual(result["gf_m"], "UNAVAILABLE_INSUFFICIENT_SAMPLE")

    def test_statistics_are_calculated_from_the_same_five_source_fixture_ids(self):
        result = summarize_team_history(self.records, limit=5, kickoff_unix=600)
        self.assertEqual(result["points"], 7)
        self.assertAlmostEqual(result["ppg"], 1.4)
        self.assertAlmostEqual(result["gf_m"], 1.2)
        self.assertAlmostEqual(result["ga_m"], 1.2)
        self.assertAlmostEqual(result["btts"], 0.4)
        self.assertAlmostEqual(result["fts"], 0.4)
        self.assertAlmostEqual(result["cs"], 0.2)

    def test_empty_history_has_zero_n_and_no_cutoff(self):
        result = summarize_team_history([], limit=5, kickoff_unix=600)
        self.assertEqual(result["sample"], 0)
        self.assertEqual(result["cutoff"], "")
        self.assertFalse(result["complete"])


if __name__ == "__main__":
    unittest.main()
