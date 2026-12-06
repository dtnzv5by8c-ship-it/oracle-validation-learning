import json
import unittest
from pathlib import Path
from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]

from scripts.validate_master_omi_numeric_types import audit_current_worksheet, load_contract


class MasterOMINumericTypeTests(unittest.TestCase):
    def setUp(self):
        self.contract = load_contract()
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = "Market Intelligence CURRENT"
        self.headers = (
            self.contract["numeric_headers"]
            + self.contract["text_identifier_headers"]
        )
        self.ws.append(self.headers)
        integer_headers = set(self.contract["integer_headers"])
        for heading in self.headers:
            if heading in self.contract["text_identifier_headers"]:
                self.ws.cell(2, self.headers.index(heading) + 1).value = "000123"
            else:
                value = 2 if heading in integer_headers else 2.5
                self.ws.cell(2, self.headers.index(heading) + 1).value = value

    def _col(self, heading):
        return self.headers.index(heading) + 1

    def test_numeric_type_contract_has_h2h_n_and_research_total_goals(self):
        numeric = set(self.contract["numeric_headers"])
        integer = set(self.contract["integer_headers"])
        identifiers = set(self.contract["text_identifier_headers"])
        self.assertIn("H2H N", numeric)
        self.assertIn("H2H N", integer)
        self.assertIn("Research Predicted Total Goals", numeric)
        self.assertIn("Research Predicted Total Goals", integer)
        self.assertTrue(integer.issubset(numeric))
        self.assertTrue(identifiers.isdisjoint(numeric))

    def test_numeric_registry_matches_current_schema_and_extension(self):
        schema = json.loads((ROOT / "docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        extension = json.loads((ROOT / "docs/master_omi/CURRENT_MI_APPEND_V1.json").read_text())
        current_headers = set(schema["headers"] + extension["headers"])
        self.assertTrue(set(self.contract["numeric_headers"]).issubset(current_headers))
        self.assertTrue(set(self.contract["integer_headers"]).issubset(current_headers))
        self.assertTrue(set(self.contract["text_identifier_headers"]).issubset(current_headers))

    def test_builder_uses_contract_and_rebuilds_report_configuration(self):
        builder = (ROOT / "scripts/build_master_omi_current.py").read_text()
        self.assertIn("MASTER_OMI_NUMERIC_TYPE_CONTRACT_V1.json", builder)
        self.assertIn("excel_typed_value(h,row_data[h])", builder.replace(" ", ""))
        self.assertIn('configuration_ws = wb["Report Configuration"]', builder)
        self.assertIn("source_manifest_sha256", builder)
        self.assertIn("fixture_id_set_sha256", builder)
        self.assertIn('("protected_canonical_range", "A:ET")', builder)
        self.assertNotIn(".github/workflows/oracle-selected50-market-intelligence-repair.yml", builder)
        self.assertNotIn("A:CE", builder)
        self.assertNotIn("A:CS", builder)

    def test_native_numeric_cells_pass_and_ids_remain_text(self):
        result = audit_current_worksheet(self.ws, self.contract)
        self.assertEqual(result["status"], "PASS", result["errors"])
        self.assertEqual(result["totals"]["invalid_cells"], 0)
        self.assertEqual(result["identifier_text_cells"]["Fixture ID"], 1)

    def test_numeric_looking_text_is_rejected(self):
        self.ws.cell(2, self._col("H2H N")).value = "5"
        result = audit_current_worksheet(self.ws, self.contract)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any(
            error["code"] == "NUMERIC_LOOKING_TEXT" and error["heading"] == "H2H N"
            for error in result["errors"]
        ))

    def test_explicit_unavailable_status_is_not_converted_to_zero(self):
        self.ws.cell(2, self._col("H2H N")).value = "UNAVAILABLE: NO_VERIFIED_SAMPLE"
        result = audit_current_worksheet(self.ws, self.contract)
        self.assertEqual(result["status"], "PASS", result["errors"])
        self.assertEqual(
            result["field_summary"]["H2H N"]["accepted_status_cells"], 1
        )

    def test_fractional_count_is_rejected(self):
        self.ws.cell(2, self._col("H2H N")).value = 2.5
        result = audit_current_worksheet(self.ws, self.contract)
        self.assertTrue(any(
            error["code"] == "NON_INTEGER_VALUE_IN_INTEGER_FIELD"
            and error["heading"] == "H2H N"
            for error in result["errors"]
        ))

    def test_numeric_cell_with_text_format_is_rejected(self):
        cell = self.ws.cell(2, self._col("H2H N"))
        cell.number_format = "@"
        result = audit_current_worksheet(self.ws, self.contract)
        self.assertTrue(any(
            error["code"] == "NUMERIC_CELL_WITH_TEXT_NUMBER_FORMAT"
            and error["heading"] == "H2H N"
            for error in result["errors"]
        ))

    def test_identifier_numeric_cell_is_rejected(self):
        self.ws.cell(2, self._col("Fixture ID")).value = 123
        result = audit_current_worksheet(self.ws, self.contract)
        self.assertTrue(any(
            error["code"] == "IDENTIFIER_NOT_STORED_AS_TEXT"
            and error["heading"] == "Fixture ID"
            for error in result["errors"]
        ))


if __name__ == "__main__":
    unittest.main()
