import tempfile
import unittest
from pathlib import Path
import sys

from openpyxl import Workbook, load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_omi_rebuild import build


class TestOMIRebuild(unittest.TestCase):
    def test_field_qa_distinguishes_usable_values_from_unavailability(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source.xlsx"
            output = Path(tmp) / "rebuilt.xlsx"

            wb = Workbook()
            ws = wb.active
            ws.title = "Market Intelligence CURRENT"
            ws.append([
                "Fixture ID",
                "Complete Numeric",
                "Partial Numeric",
                "All Unavailable",
                "Pending Retrieval",
                "Unexplained Blank",
                "Valid Decision Status",
                "Actual Home Goals",
                "Actual Results Source",
                "Unexpected Actual Pending",
            ])
            ws.append([
                "FIX-1", 1, 1, "UNAVAILABLE: no sample", "PENDING: provider pull",
                "present", "NO_BET: model not eligible", "PENDING: FIXTURE_NOT_COMPLETED",
                "PENDING: FIXTURE_NOT_COMPLETED", "PENDING: provider pull",
            ])
            ws.append([
                "FIX-2", 0, "UNAVAILABLE: no source", "UNAVAILABLE: no sample",
                "valid", None, "NO_BET: model not eligible",
                "PENDING: VERIFIED_FINAL_RESULT_NOT_RECEIVED",
                "PENDING: VERIFIED_FINAL_RESULT_SOURCE_NOT_RECEIVED", "valid",
            ])
            wb.save(source)

            result = build(source, output)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["rows"], 2)

            built = load_workbook(output, data_only=False, read_only=True)
            src = built["Market Intelligence CURRENT"]
            rebuild = built["OMI REBUILD"]
            qa = built["OMI REBUILD QA"]

            self.assertEqual(rebuild.max_row, src.max_row)
            self.assertEqual(rebuild.max_column, src.max_column + 1)
            # Column A is the validated Fixture ID primary key, stored as a
            # value; data columns B onward are exact-ID lookup formulas.
            self.assertEqual(rebuild["A2"].value, "FIX-1")
            self.assertEqual(rebuild["A3"].value, "FIX-2")
            self.assertFalse(str(rebuild["A2"].value).startswith("="))
            self.assertTrue(str(rebuild["B2"].value).startswith("=IFERROR(INDEX("))

            # QA status is column K; a zero is a usable numeric value, not missing.
            statuses = {
                qa.cell(row, 2).value: qa.cell(row, 11).value
                for row in range(2, qa.max_row + 1)
            }
            self.assertEqual(statuses["Complete Numeric"], "COMPLETE")
            self.assertEqual(statuses["Partial Numeric"], "COMPLETE_WITH_EXCEPTIONS")
            self.assertEqual(statuses["All Unavailable"], "ALL_UNAVAILABLE")
            self.assertEqual(statuses["Pending Retrieval"], "PENDING_RETRIEVAL")
            self.assertEqual(statuses["Unexplained Blank"], "INCOMPLETE")
            self.assertEqual(statuses["Valid Decision Status"], "COMPLETE")
            # Exact approved actual-results lifecycle statuses are expected
            # post-match pending states, not provider retrieval failures.
            self.assertEqual(statuses["Actual Home Goals"], "COMPLETE_WITH_EXCEPTIONS")
            self.assertEqual(statuses["Actual Results Source"], "COMPLETE_WITH_EXCEPTIONS")
            # A generic pending provider pull remains a hard QA blocker even
            # when it appears under an actual-results-looking heading.
            self.assertEqual(statuses["Unexpected Actual Pending"], "PENDING_RETRIEVAL")

            actual_home_row = next(
                row for row in range(2, qa.max_row + 1)
                if qa.cell(row, 2).value == "Actual Home Goals"
            )
            self.assertEqual(qa.cell(actual_home_row, 5).value, 0)   # usable coverage stays 0%
            self.assertEqual(qa.cell(actual_home_row, 7).value, 0)   # no retrieval debt
            self.assertEqual(qa.cell(actual_home_row, 8).value, 0)   # no unexplained blanks
            self.assertEqual(qa.cell(actual_home_row, 9).value, 0)
            self.assertEqual(qa.cell(actual_home_row, 10).value, 100) # fully accounted
            self.assertEqual(qa.cell(actual_home_row, 11).value, "COMPLETE_WITH_EXCEPTIONS")
            self.assertEqual(qa.cell(actual_home_row, 13).value, 2)  # expected pending count

            complete_numeric_row = next(
                row for row in range(2, qa.max_row + 1)
                if qa.cell(row, 2).value == "Complete Numeric"
            )
            self.assertEqual(qa.cell(complete_numeric_row, 5).value, 2)
            self.assertEqual(qa.cell(complete_numeric_row, 6).value, 0)
            self.assertEqual(qa.cell(complete_numeric_row, 8).value, 0)

    def test_rebuild_is_fixture_id_keyed_for_workflow_workbook(self):
        candidate = Path("Master_OMI_Report_CURRENT.xlsx")
        if not candidate.exists():
            self.skipTest("workflow workbook not present in source checkout")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "rebuild.xlsx"
            result = build(candidate, out)
            self.assertEqual(result["status"], "PASS")
            wb = load_workbook(out, data_only=False, read_only=True)
            src = wb["Market Intelligence CURRENT"]
            rebuild = wb["OMI REBUILD"]
            qa = wb["OMI REBUILD QA"]
            self.assertEqual(rebuild.max_row, src.max_row)
            self.assertEqual(rebuild.max_column, src.max_column + 1)
            self.assertEqual(qa.max_row, src.max_column + 1)
            fixture_id_col = [
                src.cell(1, col).value for col in range(1, src.max_column + 1)
            ].index("Fixture ID") + 1
            self.assertEqual(rebuild.cell(2,1).value, src.cell(2,fixture_id_col).value)
            self.assertFalse(str(rebuild.cell(2,1).value).startswith("="))
            self.assertTrue(str(rebuild["B2"].value).startswith("=IFERROR(INDEX("))
            statuses = {row[10] for row in qa.iter_rows(min_row=2, values_only=True)}
            self.assertNotIn("READY", statuses)
            self.assertTrue(statuses.issubset({
                "COMPLETE",
                "COMPLETE_WITH_EXCEPTIONS",
                "ALL_UNAVAILABLE",
                "PENDING_RETRIEVAL",
                "INCOMPLETE",
            }))

    
    def test_formula_caches_are_populated_by_exact_fixture_id_without_touching_source(self):
        from zipfile import ZipFile
        from scripts.master_omi_ooxml import xlsx_sheet_part
        from scripts.cache_omi_rebuild_formula_values import populate_formula_caches

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cache-test.xlsx"
            wb = Workbook()
            src = wb.active
            src.title = "Market Intelligence CURRENT"
            src.append(["Fixture ID", "Numeric", "Text", "Blank"])
            src.append(["FIX-1", 3.5, "Alpha & Beta", None])
            src.append(["FIX-2", 0, "UNAVAILABLE: no source", 7])
            rb = wb.create_sheet("OMI REBUILD")
            rb.append(["Fixture ID", "Numeric", "Text", "Blank"])
            for row, fid in ((2, "FIX-1"), (3, "FIX-2")):
                rb.append([
                    fid,
                    f'=IFERROR(INDEX(\'Market Intelligence CURRENT\'!$B:$B,MATCH($A{row},\'Market Intelligence CURRENT\'!$A:$A,0)),"N/A")',
                    f'=IFERROR(INDEX(\'Market Intelligence CURRENT\'!$C:$C,MATCH($A{row},\'Market Intelligence CURRENT\'!$A:$A,0)),"N/A")',
                    f'=IFERROR(INDEX(\'Market Intelligence CURRENT\'!$D:$D,MATCH($A{row},\'Market Intelligence CURRENT\'!$A:$A,0)),"N/A")',
                ])
            wb.save(path)

            with ZipFile(path) as archive:
                source_part = xlsx_sheet_part(archive, "Market Intelligence CURRENT")
                before_source = archive.read(source_part)
            result = populate_formula_caches(path)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["formula_cells"], 6)
            self.assertEqual(result["cached_formula_values"], 6)
            self.assertFalse(result["protected_source_sheet_modified"])

            with ZipFile(path) as archive:
                self.assertEqual(archive.read(source_part), before_source)
            formulas = load_workbook(path, data_only=False, read_only=True)
            values = load_workbook(path, data_only=True, read_only=True)
            self.assertTrue(formulas["OMI REBUILD"]["B2"].value.startswith("=IFERROR(INDEX("))
            self.assertEqual(values["OMI REBUILD"]["B2"].value, 3.5)
            self.assertEqual(values["OMI REBUILD"]["C2"].value, "Alpha & Beta")
            self.assertEqual(values["OMI REBUILD"]["D2"].value, 0)
            self.assertEqual(values["OMI REBUILD"]["B3"].value, 0)
            self.assertEqual(values["OMI REBUILD"]["C3"].value, "UNAVAILABLE: no source")
            self.assertEqual(values["OMI REBUILD"]["D3"].value, 7)

    def test_formula_cache_builder_fails_closed_on_unmatched_fixture_id(self):
        from scripts.cache_omi_rebuild_formula_values import populate_formula_caches
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing-id.xlsx"
            wb = Workbook()
            src = wb.active
            src.title = "Market Intelligence CURRENT"
            src.append(["Fixture ID", "Value"])
            src.append(["FIX-1", 1])
            rb = wb.create_sheet("OMI REBUILD")
            rb.append(["Fixture ID", "Value"])
            rb.append([
                "FIX-2",
                '=IFERROR(INDEX(\'Market Intelligence CURRENT\'!$B:$B,MATCH($A2,\'Market Intelligence CURRENT\'!$A:$A,0)),"N/A")',
            ])
            wb.save(path)
            with self.assertRaisesRegex(ValueError, "FIXTURE_ID_NOT_IN_CURRENT_MI"):
                populate_formula_caches(path)


if __name__ == "__main__":
    unittest.main()
