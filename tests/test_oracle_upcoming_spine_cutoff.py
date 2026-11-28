import unittest
from datetime import datetime, timezone

from scripts.oracle_upcoming_spine import filter_future_spine


class UpcomingSpineCutoffTests(unittest.TestCase):
    def setUp(self):
        self.cutoff = datetime(2026, 11, 28, 16, 30, 10, tzinfo=timezone.utc)

    def test_excludes_kickoff_before_cutoff(self):
        rows = [{"fixture_id": "before", "kickoff_utc": "2026-11-28T16:30:09+00:00"}]
        kept, excluded = filter_future_spine(rows, self.cutoff)
        self.assertEqual(kept, [])
        self.assertEqual([r["fixture_id"] for r in excluded], ["before"])

    def test_excludes_kickoff_equal_to_cutoff(self):
        rows = [{"fixture_id": "equal", "kickoff_utc": "2026-11-28T16:30:10Z"}]
        kept, excluded = filter_future_spine(rows, self.cutoff)
        self.assertEqual(kept, [])
        self.assertEqual([r["fixture_id"] for r in excluded], ["equal"])

    def test_keeps_kickoff_after_cutoff(self):
        rows = [{"fixture_id": "after", "kickoff_utc": "2026-11-28T16:30:11+00:00"}]
        kept, excluded = filter_future_spine(rows, self.cutoff)
        self.assertEqual([r["fixture_id"] for r in kept], ["after"])
        self.assertEqual(excluded, [])

    def test_mixed_rows_keep_exactly_future_ids(self):
        rows = [
            {"fixture_id": "a", "kickoff_utc": "2026-11-28T16:29:59Z"},
            {"fixture_id": "b", "kickoff_utc": "2026-11-28T16:30:10Z"},
            {"fixture_id": "c", "kickoff_utc": "2026-11-28T16:31:00Z"},
        ]
        kept, excluded = filter_future_spine(rows, self.cutoff)
        self.assertEqual([r["fixture_id"] for r in kept], ["c"])
        self.assertEqual([r["fixture_id"] for r in excluded], ["a", "b"])

    def test_naive_cutoff_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            filter_future_spine([], datetime(2026, 11, 28, 16, 30, 10))

    def test_invalid_or_naive_kickoff_fails_closed(self):
        for value in ("not-a-date", "2026-11-28T16:30:11"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    filter_future_spine([{"fixture_id": "bad", "kickoff_utc": value}], self.cutoff)


if __name__ == "__main__":
    unittest.main()
