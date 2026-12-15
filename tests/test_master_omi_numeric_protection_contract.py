import ast
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.master_omi_excel_values import excel_integer_value
from scripts.master_omi_sheet_protection import protect_xlsx_sheets

ROOT = Path(__file__).resolve().parents[1]


class MasterOMINumericAndProtectionContractTests(unittest.TestCase):
    def test_h2h_n_is_declared_numeric_and_integer(self):
        tree = ast.parse((ROOT / "scripts/build_master_omi_current.py").read_text(encoding="utf-8"))
        assignments = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in {"numeric_headers", "integer_headers"}:
                        assignments[target.id] = set(ast.literal_eval(node.value))
        self.assertIn("H2H N", assignments["numeric_headers"])
        self.assertIn("H2H N", assignments["integer_headers"])

    def test_h2h_integer_values_are_written_as_native_integers(self):
        self.assertEqual(excel_integer_value("4.0", "H2H N"), 4)
        self.assertEqual(excel_integer_value("0", "H2H N"), 0)
        self.assertEqual(excel_integer_value(7.0, "H2H N"), 7)

    def test_fractional_values_are_rejected_for_integer_sample_counts(self):
        with self.assertRaises(ValueError):
            excel_integer_value("4.5", "H2H N")

    def test_non_numeric_values_are_rejected_for_integer_sample_counts(self):
        with self.assertRaises(ValueError):
            excel_integer_value("four", "H2H N")

    def test_all_worksheet_parts_are_protected_idempotently(self):
        sheet_xml = (
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            b'<sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>keep-me</t></is></c></row></sheetData>'
            b'</worksheet>'
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.xlsx"
            with ZipFile(path, "w") as archive:
                archive.writestr("xl/worksheets/sheet1.xml", sheet_xml)
                already_protected_xml = sheet_xml.replace(
                    b"</sheetData>",
                    b'</sheetData><sheetProtection sheet="0" objects="1"/>',
                )
                archive.writestr("xl/worksheets/sheet2.xml", already_protected_xml)
            first = protect_xlsx_sheets(path)
            second = protect_xlsx_sheets(path)
            self.assertEqual(first["protected_parts"], 2)
            self.assertEqual(first["newly_protected_parts"], 2)
            self.assertEqual(second["newly_protected_parts"], 0)
            with ZipFile(path) as archive:
                for part in ("xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml"):
                    payload = archive.read(part)
                    self.assertEqual(payload.count(b"<sheetProtection"), 1)
                    self.assertIn(b'sheet="1"', payload)
                    self.assertNotIn(b'sheet="0"', payload)
                    self.assertIn(b"keep-me", payload)

    def test_excel_exporter_fails_closed_without_sheet_protection(self):
        exporter = (ROOT / ".github/workflows/oracle-master-omi-excel.yml").read_text(encoding="utf-8")
        self.assertIn("if not sheet.protection.sheet:", exporter)
        self.assertIn("last_populated_column", exporter)
        self.assertIn('"protected":bool(sheet.protection.sheet)', exporter)


if __name__ == "__main__":
    unittest.main()
