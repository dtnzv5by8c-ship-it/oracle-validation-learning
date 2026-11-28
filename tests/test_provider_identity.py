import unittest
from scripts.provider_identity import collapse_exact_provider_id_candidates

class ProviderIdentityDedupTests(unittest.TestCase):
    def row(self):
        return {'id':'8581510','date_unix':'1795910400','homeID':'6696','awayID':'6676','home_name':'2 de Mayo','away_name':'Nacional Asunción','competition_id':'16533','season':'2026'}
    def test_identical_duplicate_rows_are_exact(self):
        r=self.row(); selected,status,reason=collapse_exact_provider_id_candidates([r,dict(r)])
        self.assertEqual(selected,r); self.assertEqual(status,'MATCHED_EXACT_PROVIDER_FIXTURE_ID'); self.assertIn('identical',reason)
    def test_conflicting_duplicate_rows_remain_ambiguous(self):
        r=self.row(); selected,status,reason=collapse_exact_provider_id_candidates([r,dict(r,awayID='999999')])
        self.assertIsNone(selected); self.assertEqual(status,'AMBIGUOUS_PROVIDER_FIXTURE_ID'); self.assertIn('disagree',reason)
    def test_single_candidate_is_exact(self):
        r=self.row(); selected,status,_=collapse_exact_provider_id_candidates([r])
        self.assertEqual(selected,r); self.assertEqual(status,'MATCHED_EXACT_PROVIDER_FIXTURE_ID')