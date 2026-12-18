import copy,json,tempfile,unittest
from pathlib import Path
from bridgewell_innovation import *
from bridgewell_innovation.model import score
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
    def setUp(self):
        self.d=load_portfolio(ROOT/"data/portfolio.json")
        self.plans=enumerate_plans(self.d)
    def invalid(self,fn):
        x=copy.deepcopy(self.d);fn(x)
        with self.assertRaises(ValueError):validate(x)
    def test_countries(self):
        x=read_rankings(ROOT/"data/gii2026.csv");self.assertEqual([(i["code"],i["rank_difference"]) for i in x],[("JAM",-3),("BRB",13),("DOM",23),("TTO",25)])
    def test_groups(self):
        self.assertEqual(len(read_stakeholders(ROOT/"data/stakeholders.csv")),6)
    def test_all_closed(self):
        by={x["id"]:x for x in self.d["items"]}
        for x in self.plans:
            self.assertTrue(all(set(by[i]["requires"])<=set(x["ids"]) for i in x["ids"]))
    def test_empty(self):self.assertEqual(choose(self.plans,[1]*7,0,0)["ids"],[])
    def test_infeasible(self):self.assertIsNone(choose(self.plans,[1]*7,0,0,1))
    def test_bounds(self):
        x=choose(self.plans,[1]*7,70,36,3)
        self.assertLessEqual(x["cost"],70);self.assertLessEqual(x["days"],36);self.assertGreaterEqual(x["low"][5],3)
    def test_greedy(self):
        for b in range(0,151,10):
            x=choose(self.plans,[1]*7,b,45);y=greedy(self.d,[1]*7,b,45)
            self.assertGreaterEqual(score(x,[1]*7,"low"),score(y,[1]*7,"low"))
    def test_input_unchanged(self):
        old=copy.deepcopy(self.d);enumerate_plans(self.d);self.assertEqual(old,self.d)
    def test_cycle(self):self.invalid(lambda d:d["items"][0]["requires"].append("B"))
    def test_missing_dependency(self):self.invalid(lambda d:d["items"][0]["requires"].append("Z"))
    def test_duplicate(self):self.invalid(lambda d:d["items"].append(d["items"][0]))
    def test_bool(self):self.invalid(lambda d:d["items"][0].update(cost=True))
    def test_negative(self):self.invalid(lambda d:d["items"][0].update(days=-1))
    def test_inverted(self):self.invalid(lambda d:d["items"][0]["low"].__setitem__(0,99))
    def test_weights(self):self.invalid(lambda d:d["profiles"].update(bad=[0]*7))
    def test_bad_limits(self):
        with self.assertRaises(ValueError):choose(self.plans,[1]*7,-1,10)
    def test_tie(self):
        x={"ids":["A"],"cost":2,"days":2,"low":[1]*7,"central":[1]*7}
        y={**x,"ids":["B"]}
        self.assertEqual(choose([y,x],[1]*7,2,2),x)
    def test_central(self):
        x=choose(self.plans,[1]*7,80,40,0,"central")
        y=choose(self.plans,[1]*7,80,40,0,"low")
        self.assertGreaterEqual(score(y,[1]*7,"low"),score(x,[1]*7,"low"))
    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad";p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):load_portfolio(p)
