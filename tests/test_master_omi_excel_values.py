import unittest
from datetime import datetime

from scripts.master_omi_excel_values import (
    excel_typed_value,
    integer_headers,
    numeric_headers,
)


class MasterOMIExcelValueTests(unittest.TestCase):
    def test_fixture_date_is_an_excel_date_value(self):
        value=excel_typed_value("Fixture Date","2026-12-02")
        self.assertIsInstance(value,datetime)
        self.assertEqual(value.date().isoformat(),"2026-12-02")

    def test_numeric_market_and_empirical_values_are_real_numbers(self):
        self.assertEqual(excel_typed_value("BTTS Yes","0.643"),0.643)
        self.assertEqual(excel_typed_value("FootyStats Pre-Match O1.5 % (Empirical)","74.25"),74.25)
        self.assertEqual(excel_typed_value("FootyStats Home Venue PPG","1.6"),1.6)

    def test_sample_sizes_are_integers(self):
        self.assertEqual(excel_typed_value("FootyStats League Sample N (2Y)","128"),128)
        self.assertEqual(excel_typed_value("Home Last-5 N","5"),5)
        self.assertIsInstance(excel_typed_value("Home Last-5 N","5"),int)

    def test_unavailable_statuses_remain_text(self):
        self.assertEqual(
            excel_typed_value("FootyStats Pre-Match O1.5 % (Empirical)","UNAVAILABLE: NO VERIFIED MATCHES IN WINDOW"),
            "UNAVAILABLE: NO VERIFIED MATCHES IN WINDOW"
        )
        self.assertEqual(excel_typed_value("M-1UP Home","NO BET: EVENT TRUTH NOT CURRENT"),
                         "NO BET: EVENT TRUTH NOT CURRENT")

    def test_unexplained_text_in_numeric_field_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"NON_NUMERIC_VALUE_IN_NUMERIC_FIELD"):
            excel_typed_value("FootyStats Home Venue PPG","wrong team value")

    def test_non_integer_counts_fail_closed(self):
        with self.assertRaisesRegex(ValueError,"NON_INTEGER_VALUE_IN_COUNT_FIELD"):
            excel_typed_value("FootyStats League Sample N (2Y)","18.5")

    def test_schema_critical_fields_are_in_numeric_contract(self):
        expected={
            "BTTS Yes","Home 1X","Away X2","Over 1.5","Over 2.5","Under 4.5",
            "FootyStats Home Last 5 PPG","FootyStats Home Last 5 GF/M",
            "FootyStats Home Venue PPG","FootyStats Home BTTS %",
            "FootyStats Pre-Match Avg Goals (Empirical)",
            "FootyStats League Avg Total Goals (2Y)",
            "Latest Season League Total Avg Goals","Actual Total Goals"
        }
        self.assertTrue(expected.issubset(numeric_headers))
        self.assertTrue({"FootyStats League Sample N (2Y)","Home Last-5 N"}.issubset(integer_headers))


if __name__=="__main__":
    unittest.main()
