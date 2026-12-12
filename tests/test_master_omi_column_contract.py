import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class MasterOMIColumnContractTests(unittest.TestCase):
    def test_schema_is_264_columns_with_dynamic_full_width_protection(self):
        schema=json.loads((ROOT/"docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        self.assertEqual(schema["market_intelligence_columns"],264)
        # A:ET remains a historical subrange in the schema, but live sheet
        # protection is measured dynamically through all 264 canonical columns.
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
        self.assertEqual(extension["append_end_column"],"JN")
        self.assertEqual(extension["headers"][:4],[
            "FootyStats BTTS Potential %",
            "FootyStats Over 1.5 Potential %",
            "FootyStats Over 2.5 Potential %",
            "FootyStats Under 4.5 Potential %",
        ])
        # The original JE:JH fields retain their order; six new research-only
        # forecasts are appended after them, without changing the 264-column base.
        self.assertEqual(extension["headers"][4:],[
            "Research Predicted Total Goals",
            "Research Total Goals Probability %",
            "Research Predicted Match Outcome",
            "Research Match Outcome Probability %",
            "Research Scoring Profile",
            "Research Scoring Profile Probability %",
        ])
        self.assertEqual(len(extension["headers"]),10)
        self.assertEqual(schema["headers"][253],"HOME_TEAM_SCORE")
        self.assertEqual(schema["headers"][254],"AWAY_TEAM_SCORE")
        builder=(ROOT/"scripts/build_master_omi_current.py").read_text()
        self.assertIn("footystats_match_potential_fields",builder)
        self.assertIn("research_six_field_fields",builder)
        self.assertIn("team_strength_fields",builder)

    def test_current_mi_supplemental_v2_is_append_only_after_jn(self):
        extension=json.loads((ROOT/"docs/master_omi/CURRENT_MI_APPEND_V2.json").read_text())
        self.assertEqual(extension["extension_version"],"CURRENT_MI_APPEND_V2.0")
        self.assertEqual(extension["base_columns"],274)
        self.assertTrue(extension["append_only"])
        self.assertEqual(extension["append_start_column"],"JO")
        self.assertEqual(extension["append_end_column"],"KB")
        self.assertEqual(len(extension["headers"]),14)
        self.assertEqual(
            extension["headers"],
            [
                "TFSI Home Research Score (0-100)",
                "TFSI Away Research Score (0-100)",
                "TFSI Research Difference",
                "TFSI Research Status",
                "TFSI Evidence Weight Coverage (0-100)",
                "TFSI Research Version",
                "TFSI Research As Of UTC",
                "Fixture Evidence Risk Profile %",
                "Fixture Evidence Risk Failed Checks",
                "Market-Implied Home % (No-Vig)",
                "Market-Implied Draw % (No-Vig)",
                "Market-Implied Away % (No-Vig)",
                "Market-Implied 1X2 Status",
                "Market-Implied Source Retrieved UTC",
            ],
        )
        self.assertEqual(set(item["heading"] for item in extension["fields"]),set(extension["headers"]))
        builder=(ROOT/"scripts/build_master_omi_current.py").read_text()
        self.assertIn("CURRENT_MI_APPEND_V2.json",builder)
        self.assertIn("build_market_implied_rows",builder)
        self.assertIn("market_implied_by_fixture[fid]",builder)
        self.assertIn("row_data.update(legacy_evidence_fields)",builder)
        self.assertNotIn('row_data["Home Evidence Risk"]="UNAVAILABLE: NO_APPROVED_EVIDENCE_RISK_FORMULA"',builder)
        self.assertNotIn('row_data["Away Evidence Risk"]="UNAVAILABLE: NO_APPROVED_EVIDENCE_RISK_FORMULA"',builder)
        self.assertIn('"Fixture Evidence Risk Profile %": legacy_evidence_qa.get("Risk Profile %")',builder)
        self.assertIn('"Market-Implied 1X2 Status": market_status',builder)

    def test_evidence_risk_output_uses_recovered_run85_method(self):
        builder=(ROOT/"scripts/build_master_omi_current.py").read_text()
        decision=(ROOT/"docs/master_omi/P1_P2_P3_APPROVED_DECISIONS_2026-12-05.md").read_text()
        self.assertIn("row_data.update(legacy_evidence_fields)",builder)
        self.assertIn("recovered Run 85 outputs",builder)
        self.assertIn("public builder and separate Evidence Risk QA worksheet now implement those recovered rules",decision)
        self.assertNotIn("NO_APPROVED_EVIDENCE_RISK_FORMULA",builder)

    def test_independent_validator_accepts_ten_append_fields_through_jn(self):
        extension=json.loads((ROOT/"docs/master_omi/CURRENT_MI_APPEND_V1.json").read_text())
        validator=(ROOT/"scripts/validate_master_omi_column_contract.py").read_text()
        self.assertEqual(extension["extension_version"],"CURRENT_MI_APPEND_V1.1")
        self.assertEqual(len(extension["headers"]),10)
        self.assertEqual(extension["append_start_column"],"JE")
        self.assertEqual(extension["append_end_column"],"JN")
        self.assertEqual(extension["research_fields_start_column"],"JI")
        self.assertEqual(extension["research_fields_end_column"],"JN")
        self.assertIn('len(append_headers) != 10',validator)
        self.assertIn('extension.get("append_end_column") != "JN"',validator)
        self.assertIn('last_protected_column = cws.max_column',validator)
        self.assertIn('range(1,last_protected_column+1)',validator)
        self.assertIn('"direct_full_protected_range_comparison":"PASS"',validator)
        self.assertNotIn('len(append_headers)!=4',validator)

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

    def test_experimental_tfsi_is_separate_from_legacy_ltss_fields(self):
        builder=(ROOT/"scripts/build_master_omi_current.py").read_text()
        # TFSI 0-100 values must never overwrite the locked LTSS 50-150 slots.
        self.assertIn('"TFSI Research"',builder)
        self.assertIn('"Home TFSI (0-100)"',builder)
        self.assertIn('"Evidence Weight Coverage (0-100)"',builder)
        self.assertIn('"Backtest Status"',builder)
        self.assertIn('"Oracle V1.6 Use"',builder)
        self.assertIn('"Betting Eligibility"',builder)
        self.assertIn("TFSI_V1_0_0_100_NOT_ADMISSIBLE_IN_LTSS_50_150_FIELD",builder)
        self.assertIn("BLOCKED_SEMANTIC_CONFLICT_TFSI_V1_0_VS_LTSS_V1_1",builder)
        self.assertNotIn("row_data.update(team_strength_fields(srow,irow,ts))",builder)
        self.assertIn("tfsi_research_rows.append",builder)

    def test_legacy_239_column_template_is_not_the_current_contract(self):
        schema=json.loads((ROOT/"docs/master_omi/CANONICAL_V2_1_1_SCHEMA.json").read_text())
        self.assertEqual(schema["headers"][238],"FootyStats Data Quality Status")
        self.assertEqual(schema["headers"][239],"HOME_LAST_3_PPG")
        self.assertEqual(schema["headers"][-1],"TEAM_SCORE_CONFIDENCE")

if __name__=="__main__":
    unittest.main()
