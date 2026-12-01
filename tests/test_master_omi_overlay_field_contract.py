import ast
from copy import copy
from datetime import datetime
from pathlib import Path
import unittest
from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "build_master_omi_current.py"

class MasterOMIOverlayFieldContractTest(unittest.TestCase):
    def test_overlay_runtime_symbols_are_defined_before_use(self):
        source = SCRIPT.read_text(encoding="utf-8")
        tree = ast.parse(source)
        assigned = set()
        referenced = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                targets = []
                if isinstance(node, ast.AugAssign):
                    targets = [node.target]
                elif isinstance(node, ast.Assign):
                    targets = node.targets
                else:
                    targets = [node.target]
                for target in targets:
                    if isinstance(target, ast.Name):
                        assigned.add(target.id)
                    elif isinstance(target, (ast.Tuple, ast.List)):
                        assigned.update(x.id for x in target.elts if isinstance(x, ast.Name))
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                referenced.append(node.id)
        undefined = sorted(
            name for name in set(referenced)
            if name in {"alias", "mandatory", "blocked_fields"} and name not in assigned
        )
        self.assertEqual(undefined, [], f"overlay runtime symbols undefined: {undefined}")

    def test_builder_copies_style_arrays_to_protect_canonical_surface(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertNotIn("cell._style=src._style", source)
        self.assertEqual(source.count("cell._style=copy_style(src._style)"), 2)

        # Reproduce the failure mode: assigning a datetime to a current-sheet
        # cell must not mutate the locked canonical cell's number format.
        wb = Workbook()
        locked = wb.active
        locked["A2"] = "2026-11-06T00:30:00+00:00"
        locked["A2"].number_format = "General"
        current = wb.create_sheet("Market Intelligence CURRENT")
        current["A2"]._style = copy(locked["A2"]._style)
        current["A2"] = datetime(2026, 11, 6, 0, 30)
        self.assertEqual(locked["A2"].number_format, "General")
        self.assertNotEqual(current["A2"].number_format, "General")

    def test_report_metadata_and_market_coverage_refresh_from_current_generation(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn('metadata = wb["Report Metadata"]', source)
        self.assertIn('Market Intelligence CURRENT', source)
        self.assertIn('coverage_ws = wb["Market Data Coverage"]', source)
        self.assertIn('coverage_ws.cell(coverage_row, 2).value = len(spine_ids)', source)
        self.assertIn('footystats_current_fixture_intelligence_summary.json', source)
        self.assertIn('MASTER_OMI_BLOCKED_FOOTYSTATS_SUMMARY_LINEAGE_MISMATCH', source)

    def test_required_contracts_exist(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("alias = {", source)
        self.assertIn("mandatory = {", source)
        self.assertIn("blocked_fields = []", source)
        self.assertIn("MASTER_OMI_BLOCKED_MANDATORY_INPUTS_MISSING", source)

if __name__ == "__main__":
    unittest.main()
