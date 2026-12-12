import unittest

from openpyxl import Workbook

from scripts.master_omi_data_currency import build_data_currency_map


class MasterOmiDataCurrencyTests(unittest.TestCase):
    def test_each_tab_is_classified_by_exact_current_fixture_id_overlap(self):
        wb = Workbook()
        current = wb.active
        current.title = "Market Intelligence CURRENT"
        current.append(["Fixture ID", "Fixture Date", "Value"])
        current.append(["100", "2026-12-04", 1])
        current.append(["200", "2026-12-05", 2])

        historical = wb.create_sheet("Actual Results")
        historical.append(["Fixture ID", "Date", "Actual Home Goals"])
        historical.append(["OLD-1", "2026-11-08", 1])
        historical.append(["OLD-2", "2026-11-09", 0])

        tfsi = wb.create_sheet("TFSI Research")
        tfsi.append(["Fixture ID", "Date", "Home TFSI"])
        tfsi.append(["100", "2026-12-04", 52.0])
        tfsi.append(["200", "2026-12-05", 54.0])

        partial = wb.create_sheet("Mixed Snapshot")
        partial.append(["fixture_id", "date", "metric"])
        partial.append(["100", "2026-12-04", 1])
        partial.append(["OLD-3", "2026-11-10", 2])

        odds = wb.create_sheet("Market-Implied 1X2")
        odds.append(["Fixture ID", "Status"])
        odds.append(["100", "VERIFIED"])
        odds.append(["200", "UNAVAILABLE"])

        goal_qa = wb.create_sheet("League Goal Environment QA")
        goal_qa.append(["Fixture ID", "Status"])
        goal_qa.append(["100", "VERIFIED"])
        goal_qa.append(["200", "VERIFIED"])

        league_form_qa = wb.create_sheet("League Form Cohort QA")
        league_form_qa.append(["Fixture ID", "Status"])
        league_form_qa.append(["100", "BLOCKED"])
        league_form_qa.append(["200", "BLOCKED"])

        team_o15_qa = wb.create_sheet("Team O1.5 Derivation QA")
        team_o15_qa.append(["Fixture ID", "Status"])
        team_o15_qa.append(["100", "BLOCKED"])
        team_o15_qa.append(["200", "BLOCKED"])

        reference = wb.create_sheet("LLM Data Dictionary")
        reference.append(["Field", "Definition"])
        reference.append(["PPG", "Points per match"])

        result = build_data_currency_map(
            wb,
            ["100", "200"],
            "OMI-2026-12-04_2026-12-16",
            "2026-12-04",
            "2026-12-16",
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["mapped_worksheets"], 9)

        sheet = wb["Data Currency & Coverage"]
        mapped = {
            sheet.cell(row, 1).value: {
                "classification": sheet.cell(row, 2).value,
                "status": sheet.cell(row, 3).value,
                "rows": sheet.cell(row, 4).value,
                "distinct_ids": sheet.cell(row, 5).value,
                "current_matches": sheet.cell(row, 6).value,
                "overlap": sheet.cell(row, 7).value,
                "min_date": sheet.cell(row, 8).value,
                "max_date": sheet.cell(row, 9).value,
            }
            for row in range(2, sheet.max_row + 1)
        }
        self.assertEqual(mapped["Market Intelligence CURRENT"]["status"], "EXACT_CURRENT_FIXTURE_ID_SET")
        self.assertEqual(mapped["Market Intelligence CURRENT"]["overlap"], 100)
        self.assertEqual(mapped["TFSI Research"]["classification"], "CURRENT RESEARCH ONLY")
        self.assertEqual(mapped["Actual Results"]["status"], "HISTORICAL_OR_NON_CURRENT_SET")
        self.assertEqual(mapped["Actual Results"]["overlap"], 0)
        self.assertEqual(mapped["Mixed Snapshot"]["status"], "PARTIAL_CURRENT_OVERLAP")
        self.assertEqual(mapped["Mixed Snapshot"]["current_matches"], 1)
        self.assertEqual(mapped["LLM Data Dictionary"]["status"], "REFERENCE_OR_METADATA")
        self.assertEqual(mapped["Market-Implied 1X2"]["status"], "EXACT_CURRENT_FIXTURE_ID_SET")
        self.assertEqual(mapped["League Goal Environment QA"]["status"], "EXACT_CURRENT_FIXTURE_ID_SET")
        self.assertEqual(mapped["League Form Cohort QA"]["status"], "EXACT_CURRENT_FIXTURE_ID_SET")
        self.assertEqual(mapped["Team O1.5 Derivation QA"]["status"], "EXACT_CURRENT_FIXTURE_ID_SET")
        self.assertEqual(mapped["Market Intelligence CURRENT"]["min_date"], "2026-12-04")
        self.assertEqual(mapped["Market Intelligence CURRENT"]["max_date"], "2026-12-05")

    def test_interim_mode_labels_fixture_sheets_as_stale(self):
        wb = Workbook()
        current = wb.active
        current.title = "Market Intelligence CURRENT"
        current.append(["Fixture ID", "Fixture Date"])
        current.append(["100", "2026-12-04"])
        result = build_data_currency_map(
            wb,
            ["100"],
            "OMI-2026-12-04_2026-12-16",
            "2026-12-04",
            "2026-12-16",
            stale_interim=True,
            freshness_note="Pre-match source generated 2026-12-04T22:31:22Z; actuals source retrieved through 2026-12-09T06:07:56Z.",
        )
        sheet = wb["Data Currency & Coverage"]
        current_row = next(
            row for row in range(2, sheet.max_row + 1)
            if sheet.cell(row, 1).value == "Market Intelligence CURRENT"
        )
        self.assertTrue(sheet.cell(current_row, 3).value.startswith("STALE_SOURCE_SNAPSHOT"))
        self.assertIn("2026-12-04T22:31:22Z", sheet.cell(current_row, 10).value)
        self.assertTrue(result["stale_interim"])
        self.assertIn("2026-12-09T06:07:56Z", result["freshness_note"])

    def test_map_is_rebuilt_not_duplicated(self):
        wb = Workbook()
        src = wb.active
        src.title = "Market Intelligence CURRENT"
        src.append(["Fixture ID"])
        src.append(["100"])
        build_data_currency_map(wb, ["100"], "OMI-X", "2026-12-04", "2026-12-04")
        build_data_currency_map(wb, ["100"], "OMI-X", "2026-12-04", "2026-12-04")
        self.assertEqual(wb.sheetnames.count("Data Currency & Coverage"), 1)


if __name__ == "__main__":
    unittest.main()
