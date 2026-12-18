import copy,unittest
from assessment import *
class Tests(unittest.TestCase):
    def setUp(self):self.c=load(ROOT/"catalog.json");self.s=load(ROOT/"scenarios.json")[0]
    def go(self,b=24):return assess(self.c,self.s,b)
    def test_counts(self):
        t=self.go()["totals"];self.assertEqual(t["known"]+t["unknown"],18);self.assertEqual(t["target_met"]+t["gaps"],t["known"])
    def test_unknown(self):
        r=next(r for r in self.go()["controls"] if r["level"] is None);self.assertIsNone(r["gap"]);self.assertIsNone(r["priority"])
    def test_zero(self):
        r=next(r for r in self.go()["controls"] if r["level"]==0);self.assertEqual(r["priority"],3*r["impact"])
    def test_budget(self):
        for b in range(55):
            r=self.go(b);self.assertLessEqual(sum(p["person_days"] for p in r["plan"]),b);self.assertEqual(r["allocated_person_days"]+r["unallocated_person_days"],b)
    def test_zero_budget(self):self.assertEqual(self.go(0)["plan"],[])
    def test_reproducible(self):self.assertEqual(self.go(),self.go())
    def test_duplicate(self):
        self.s["observations"][1]=copy.deepcopy(self.s["observations"][0])
        with self.assertRaises(ValueError):self.go()
    def test_invalid_level(self):
        self.s["observations"][0]["level"]=True
        with self.assertRaises(ValueError):self.go()
    def test_invalid_budget(self):
        with self.assertRaises(ValueError):self.go(-1)
    def test_missing_evidence(self):
        self.s["observations"][0]["evidence_ref"]=None
        with self.assertRaises(ValueError):self.go()
    def test_public_guard(self):
        self.s["classification"]="REAL"
        with self.assertRaises(ValueError):self.go()
    def test_fully_unknown(self):
        for e in self.s["observations"]:e.update(level=None,evidence_ref=None)
        t=self.go()["totals"];self.assertIsNone(t["ordinal_mean"]);self.assertEqual(t["unknown"],18)
    def test_all_targets(self):
        for e in self.s["observations"]:e.update(level=3,evidence_ref="FIXTURE-test")
        r=self.go();self.assertEqual(r["totals"]["target_met"],18);self.assertEqual(r["plan"],[])
    def test_plan_partition(self):
        r=self.go();a={p["id"] for p in r["plan"]};b=set(r["unscheduled"])
        self.assertFalse(a&b);self.assertEqual(a|b,{x["id"] for x in r["controls"] if x["status"]!="Target met"})
    def test_function_reconciliation(self):
        r=self.go();self.assertEqual(sum(f["known"] for f in r["functions"].values()),r["totals"]["known"])
    def test_pillar_reconciliation(self):
        r=self.go();self.assertEqual(sum(f["unknown"] for f in r["pillars"].values()),r["totals"]["unknown"])
if __name__=="__main__":unittest.main(verbosity=2)
