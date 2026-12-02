import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class MasterOMIColumnContractTests(unittest.TestCase):
    def test_schema_is_264_columns_with_immutable_a_et(self):
        schema=json.loads((ROOT/"docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        self.assertEqual(schema["market_intelligence_columns"],264)
        self.assertEqual(schema["immutable_range"],"A:ET")
        self.assertEqual(schema["immutable_column_count"],150)
        self.assertEqual(len(schema["headers"]),264)
        self.assertTrue(all(isinstance(h,str) and h.strip() for h in schema["headers"]))
        # Canonical labels repeat at distinct governed positions. Preserve exact
        # positions; never impose dictionary-key uniqueness on the column contract.
        positions={}
        for index,heading in enumerate(schema["headers"],start=1):
            positions.setdefault(heading,[]).append(index)
        duplicates={heading:cols for heading,cols in positions.items() if len(cols)>1}
        self.assertEqual(duplicates,{
            "H2H Avg Total Goals":[31,64],
            "Historical Accuracy Status":[32,78],
            "A+ Setup Status":[37,79],
        })

    def test_four_match_potentials_are_append_only_after_jd_and_team_scores_are_existing(self):
        schema=json.loads((ROOT/"docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        extension=json.loads((ROOT/"docs/master_omi/CURRENT_MI_APPEND_V1.json").read_text())
        self.assertEqual(len(schema["headers"]),264)
        self.assertEqual(extension["base_columns"],264)
        self.assertEqual(extension["append_start_column"],"JE")
        self.assertEqual(extension["append_end_column"],"JH")
        self.assertEqual(extension["headers"],[
            "FootyStats BTTS Potential %",
            "FootyStats Over 1.5 Potential %",
            "FootyStats Over 2.5 Potential %",
            "FootyStats Under 4.5 Potential %",
        ])
        self.assertEqual(schema["headers"][253],"HOME_TEAM_SCORE")
        self.assertEqual(schema["headers"][254],"AWAY_TEAM_SCORE")
        builder=(ROOT/"scripts/build_master_omi_current.py").read_text()
        self.assertIn("footystats_match_potential_fields",builder)
        self.assertIn("team_strength_fields",builder)

    def test_later_if_to_jd_team_score_block_is_in_schema_and_builder(self):
        schema=json.loads((ROOT/"docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        expected=[
            "TEAM_STRENGTH_VERSION","TEAM_SCORE_WINDOW_DAYS","HOME_TEAM_SCORE","AWAY_TEAM_SCORE",
            "TEAM_SCORE_DIFFERENCE","HOME_ATTACK_SCORE","AWAY_ATTACK_SCORE",
            "HOME_DEFENCE_SCORE","AWAY_DEFENCE_SCORE","TEAM_SCORE_STATUS",
            "TEAM_SCORE_BACKTEST_NOTE","TEAM_SCORE_AS_OF","TEAM_SCORE_CONFIDENCE",
        ]
        for h in expected:
            self.assertIn(h,schema["headers"])
        builder=(ROOT/"scripts/build_master_omi_current.py").read_text()
        for h in expected:
            self.assertIn(f'"{h}"',builder)

    def test_legacy_239_column_template_is_not_the_current_contract(self):
        schema=json.loads((ROOT/"docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        self.assertEqual(schema["headers"][238],"FootyStats Data Quality Status")
        self.assertEqual(schema["headers"][239],"HOME_LAST_3_PPG")
        self.assertEqual(schema["headers"][-1],"TEAM_SCORE_CONFIDENCE")

if __name__=="__main__":
    unittest.main()
