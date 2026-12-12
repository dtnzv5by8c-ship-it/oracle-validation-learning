import json
import unittest
from pathlib import Path

BUILDER = Path("scripts/build_master_omi_current.py")
VALIDATOR = Path("scripts/validate_master_omi_column_contract.py")

class MasterOMIAETHashContractTests(unittest.TestCase):
    def test_governed_hash_and_direct_validator_contract(self):
        builder_text = BUILDER.read_text(encoding="utf-8")
        validator_text = VALIDATOR.read_text(encoding="utf-8")
        self.assertIn("canonical_locked_sheet_value_payload", builder_text)
        self.assertIn("canonical_locked_sheet_value_sha256", builder_text)
        self.assertIn('HISTORICAL_A_ET_SERIALIZER_SHA256="b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564"', builder_text)
        self.assertIn("def cell_signature(cell):", validator_text)
        self.assertIn("cell.data_type", validator_text)
        self.assertIn("cell.number_format", validator_text)
        self.assertIn("cell.comment.text if", validator_text)
        self.assertIn("last_protected_column = cws.max_column", validator_text)
        self.assertIn("range(1,last_protected_column+1)", validator_text)
        self.assertIn("direct_full_protected_range_comparison", validator_text)
        self.assertIn('EXPECTED_AET = "b790145feea9a20f0d3d0070f76ace8c98c4a5f0911928a4335218beaf090564"', validator_text)

if __name__ == "__main__":
    unittest.main()
