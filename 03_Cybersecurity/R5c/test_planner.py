import unittest,copy
from planner import *
from stress import exhaustive_oracle,malformed
class Tests(unittest.TestCase):
    def setUp(self):
        self.c=r5b.strict_load(r5b.R5A/"catalog.json");self.s=r5b.strict_load(r5b.R5A/"scenarios.json")[0];self.l=copy.deepcopy(PRESETS["Standard"])
    def result(self):return plan(self.c,self.s,self.l)
    def setlevel(self,k,level):
        e=next(e for e in self.s["observations"] if e["control_id"]==k)
        e.update(level=level,evidence_ref=None if level is None else f"FIXTURE-{self.s['id']}-{k}")
    def test_zero(self):
        self.l["days"]=0
        self.assertEqual(self.result()["selected"],[])
    def test_zero_finance(self):
        self.l["usd"]=0
        self.assertEqual(self.result()["selected"],[])
    def test_specialist_zero(self):
        self.l["role_days"]["technical"]=0
        self.assertTrue(all(r["role"]!="technical" for r in self.result()["selected"]))
    def test_capacity(self):
        r=self.result();m=r["metrics"]
        self.assertTrue(m["feasible"]);self.assertLessEqual(m["usd"],self.l["usd"]);self.assertLessEqual(m["days"],self.l["days"])
    def test_unknown_blocks_dependency(self):
        self.setlevel("ID1",None);r=self.result()
        self.assertIn("PR1",r["blocked"]);self.assertIn("RC1",r["blocked"])
        self.assertNotIn("PR1",{t["id"] for t in r["selected"]})
    def test_review_is_not_remediation(self):
        self.setlevel("ID1",None);r=self.result()
        t=next(t for t in r["tasks"] if t["id"]=="ID1");self.assertEqual(t["kind"],"Evidence collection");self.assertEqual(t["utility"],[0,0,0])
    def test_target_met_satisfies(self):
        self.setlevel("ID1",3);r=self.result()
        self.assertNotIn("PR1",r["blocked"]);self.assertNotIn("ID1",next(t for t in r["tasks"] if t["id"]=="PR1")["deps"])
    def test_cycle(self):
        g=copy.deepcopy(DEPS);g["GV1"]=["GV2"]
        with self.assertRaises(ValueError):prepare(self.c,self.s,self.l,g)
    def test_full_target(self):
        for id in DEPS:self.setlevel(id,3)
        r=self.result();self.assertEqual(r["tasks"],[]);self.assertEqual(r["metrics"]["utility"],[0,0,0])
    def test_all_unknown(self):
        for id in DEPS:self.setlevel(id,None)
        r=self.result();self.assertEqual(r["metrics"]["utility"],[0,0,0]);self.assertTrue(all(t["kind"]=="Evidence collection" for t in r["selected"]))
    def test_independent_oracle(self):
        tasks,_,_=prepare(self.c,self.s,self.l)
        got,m,_=exact(tasks,self.l);wanted,key=exhaustive_oracle(tasks,self.l)
        self.assertEqual((got,m["key"]),(wanted,key))
    def test_heuristic_comparison(self):
        r=self.result();self.assertGreaterEqual(r["metrics"]["key"],r["heuristic"]["metrics"]["key"])
    def test_deterministic(self):self.assertEqual(self.result(),self.result())
    def test_baseline_full_cost_audit(self):
        r=self.result();base=r5b.assess(self.c,self.s,self.l["days"])
        want=sum(x["person_days"]*RATES[ROLE[x["id"]]]+(100 if x["kind"]=="Gap remediation" else 0) for x in base["plan"])
        self.assertEqual(r["r5b"]["metrics"]["usd"],want)
    def test_no_mutation(self):
        c,s,l=copy.deepcopy(self.c),copy.deepcopy(self.s),copy.deepcopy(self.l);self.result()
        self.assertEqual((c,s,l),(self.c,self.s,self.l))
    def test_malformed(self):self.assertEqual(len(malformed(self.c,self.s)),18)
    def test_sensitivity_to_financial_limit(self):
        r=self.result();self.l["usd"]=1000;r2=self.result();self.assertLessEqual(r2["metrics"]["key"],r["metrics"]["key"])
    def test_robust_portfolio_tradeoff(self):
        # Two individual options have equal nominal value but different stress utility;
        # complementarity is determined on portfolio total, not per-task worst utility.
        def t(id,v):return dict(id=id,role="technical",days=1,usd=1,deps=[],utility=v,review_impact=0,kind="Gap remediation")
        l=dict(days=2,usd=2,role_days={r:2 for r in ROLES})
        tasks=[t("A",[10,9,1]),t("B",[10,1,9]),t("C",[10,4,4])]
        chosen,m,_=exact(tasks,l)
        self.assertEqual(chosen,["A","B"]);self.assertEqual(min(m["utility"]),10)
if __name__=="__main__":unittest.main(verbosity=2)
