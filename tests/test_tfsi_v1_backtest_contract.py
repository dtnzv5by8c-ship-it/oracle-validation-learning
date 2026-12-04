import unittest
from research.six_field_forecasting.run_tfsi_v1_historical_backtest import score_team, build_tfsi_rows


def stat(gf, ga):
    return {"gf": gf, "ga": ga, "ppg": 3 if gf > ga else 1 if gf == ga else 0}


class TFSIBacktestContractTests(unittest.TestCase):
    def test_all_components_at_full_strength_return_100(self):
        last5=[stat(2,0) for _ in range(5)]
        last3=last5[-3:]
        venue=last5[:3]
        score, coverage=score_team(last5,last3,venue,1.0,5)
        self.assertEqual(score,100.0)
        self.assertEqual(coverage,100.0)

    def test_h2h_uses_half_point_for_draws(self):
        last5=[stat(1,1) for _ in range(5)]
        last3=last5[-3:]
        venue=last5[:3]
        score_home,_=score_team(last5,last3,venue,1.0,3)
        score_even,_=score_team(last5,last3,venue,0.5,3)
        self.assertGreater(score_home,score_even)

    def test_core_last3_and_last5_are_required(self):
        score,coverage=score_team([stat(1,0)]*4,[stat(1,0)]*2,[stat(1,0)]*3,None,0)
        self.assertIsNone(score)
        self.assertEqual(coverage,0.0)

    def test_same_date_matches_do_not_leak_into_each_other(self):
        clean=[
            {"date":"2025-01-01","league":"L1","home":"A","away":"B","hg":2,"ag":0},
            {"date":"2025-01-01","league":"L1","home":"A","away":"C","hg":2,"ag":0},
            {"date":"2025-01-01","league":"L1","home":"A","away":"D","hg":2,"ag":0},
            {"date":"2025-01-01","league":"L1","home":"A","away":"E","hg":2,"ag":0},
            {"date":"2025-01-01","league":"L1","home":"A","away":"F","hg":2,"ag":0},
        ]
        rows=build_tfsi_rows(clean)
        self.assertTrue(all(r["home_tfsi"] is None for r in rows))
        self.assertTrue(all(r["away_tfsi"] is None for r in rows))


if __name__ == "__main__":
    unittest.main()
