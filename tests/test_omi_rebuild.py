import tempfile
import unittest
from pathlib import Path
from openpyxl import load_workbook
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_omi_rebuild import build

class TestOMIRebuild(unittest.TestCase):
    def test_rebuild_is_fixture_id_keyed_and_complete(self):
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
            self.assertTrue(str(rebuild["B2"].value).startswith("=IFERROR(INDEX("))
            statuses = {row[8] for row in qa.iter_rows(min_row=2, values_only=True)}
            self.assertEqual(statuses, {"READY"})

if __name__ == "__main__":
    unittest.main()
