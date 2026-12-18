import copy,tempfile,unittest
from hardened import *
from stress import oracle,malformed_probes
class Tests(unittest.TestCase):
    def setUp(self):self.c=strict_load(R5A/"catalog.json");self.s=strict_load(R5A/"scenarios.json")[0]
    def test_malformed_probes(self):self.assertEqual(len(malformed_probes(self.c,self.s)),22)
    def test_zero(self):self.assertEqual(assess(self.c,self.s,0)["plan"],[])
    def test_limits(self):
        for b in [0,120]:validate(self.c,self.s,b)
        for b in [121,-1,True,1.0]:
            with self.assertRaises(ValueError):validate(self.c,self.s,b)
    def test_default_gain(self):
        r=assess(self.c,self.s);self.assertEqual((r["greedy_priority_objective"],r["priority_objective"]),(42,49))
    def test_unknowns(self):
        for e in self.s["observations"]:e.update(level=None,evidence_ref=None)
        r=assess(self.c,self.s,2);self.assertEqual(r["totals"]["unknown"],18);self.assertEqual(r["priority_objective"],0);self.assertEqual(len(r["plan"]),2)
    def test_no_gaps(self):
        for e in self.s["observations"]:e.update(level=3,evidence_ref=f"FIXTURE-A-{e['control_id']}")
        self.assertEqual(assess(self.c,self.s)["plan"],[])
    def test_tie_low_cost(self):
        r=[dict(id="A",person_days=4,priority=7),dict(id="B",person_days=3,priority=7)]
        got=optimum(r,4);self.assertEqual([x["id"] for x in got[0]],["B"])
    def test_tie_rank(self):
        r=[dict(id="A",person_days=3,priority=7),dict(id="B",person_days=3,priority=7)]
        got=optimum(r,3);self.assertEqual([x["id"] for x in got[0]],["A"])
    def test_greedy_counterexample(self):
        r=[dict(id="A",person_days=5,priority=9),dict(id="B",person_days=3,priority=6),dict(id="C",person_days=2,priority=5)]
        got=optimum(r,5);self.assertEqual([x["id"] for x in got[0]],["B","C"])
    def test_duplicate_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"j.json";p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):strict_load(p)
    def test_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"j.json";p.write_text('{"a":NaN}')
            with self.assertRaises(ValueError):strict_load(p)
    def test_oversized_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"j.json";p.write_text(" "*2000001)
            with self.assertRaises(ValueError):strict_load(p)
    def test_baseline_controls_unchanged(self):
        a,b=baseline.assess(self.c,self.s),assess(self.c,self.s)
        for k in ["totals","functions","pillars","controls"]:self.assertEqual(a[k],b[k])
    def test_no_mutation(self):
        a,b=copy.deepcopy(self.c),copy.deepcopy(self.s);assess(self.c,self.s);self.assertEqual(self.c,a);self.assertEqual(self.s,b)
if __name__=="__main__":unittest.main(verbosity=2)
