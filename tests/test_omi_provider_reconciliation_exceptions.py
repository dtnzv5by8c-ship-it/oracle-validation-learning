import unittest

from scripts.classify_provider_reconciliation_exceptions import build_blocked_summary


class ProviderReconciliationBlockedTests(unittest.TestCase):
    def test_565_vs_533_cohort_mismatch_is_a_block_not_false_duplicate_count(self):
        recon_ids=[str(x) for x in range(565)]
        spine_ids=[str(x) for x in range(533)]
        summary=build_blocked_summary(
            "BLOCKED_GOVERNED_FIXTURE_SET_MISMATCH",
            recon_ids,
            spine_ids,
            {"report_period_id":"OMI-2026-12-04_2026-12-16"},
        )
        self.assertEqual(summary["status"],"BLOCKED")
        self.assertEqual(summary["decision"],"BLOCKED")
        self.assertEqual(summary["reconciliation_fixture_rows"],565)
        self.assertEqual(summary["governed_spine_fixture_rows"],533)
        self.assertEqual(summary["reconciliation_ids_not_in_spine"],32)
        self.assertEqual(summary["spine_ids_not_in_reconciliation"],0)
        self.assertIsNone(summary["duplicate_excess_rows"])
        self.assertEqual(summary["provider_api_calls"],0)
        self.assertFalse(summary["master_omi_a_et_changed"])

    def test_missing_source_is_blocked_without_fabricating_counts(self):
        summary=build_blocked_summary("BLOCKED_MISSING_SOURCE:fixture.csv")
        self.assertEqual(summary["status"],"BLOCKED")
        self.assertEqual(summary["block_code"],"BLOCKED_MISSING_SOURCE")
        self.assertIsNone(summary["duplicate_excess_rows"])
        self.assertEqual(summary["reconciliation_fixture_rows"],0)
        self.assertEqual(summary["governed_spine_fixture_rows"],0)


if __name__=="__main__":
    unittest.main()
