import unittest,copy
from scheduler import *
from stress import independent_oracle,probes
class Tests(unittest.TestCase):
    def setUp(self):
        self.spec=dict(start="2027-01-11",business_days=4,absent={r:[] for r in ROLES})
        self.tasks=[dict(id="A",role="technical",days=2,deps=[],release=0,deadline=3),dict(id="B",role="technical",days=2,deps=[],release=0,deadline=1)]
    def test_business_days(self):
        self.spec["start"]="2027-01-09";self.assertEqual(calendar(self.spec)[0],["2027-01-11","2027-01-12","2027-01-13","2027-01-14"])
    def test_recover_list_failure(self):
        r=schedule(self.tasks,self.spec);self.assertEqual(r["list"]["status"],"HEURISTIC_FAILED");self.assertEqual(r["r5d"]["assignments"],[{"id":"B","start":0,"finish":1},{"id":"A","start":2,"finish":3}])
    def test_cutoff(self):
        r=exact_schedule(self.tasks,self.spec,1);self.assertEqual(r["status"],"SEARCH_LIMIT");self.assertEqual(r["assignments"],[])
    def test_proven_infeasible(self):
        self.spec["absent"]["technical"]=[0];self.assertEqual(exact_schedule(self.tasks,self.spec)["status"],"INFEASIBLE")
    def test_insufficient_duration_window(self):
        self.tasks[0]["deadline"]=0;self.assertEqual(exact_schedule(self.tasks,self.spec)["status"],"INFEASIBLE")
    def test_precedence(self):
        self.tasks[1].update(deps=["A"],deadline=3);r=exact_schedule(self.tasks,self.spec);self.assertEqual(r["status"],"FEASIBLE");self.assertEqual(r["assignments"][1]["start"],2)
    def test_parallel_roles(self):
        self.tasks[1]["role"]="governance";r=exact_schedule(self.tasks,self.spec);self.assertEqual(r["makespan_business_days"],2)
    def test_nonpreemptive_absence(self):
        self.tasks=self.tasks[:1];self.spec["absent"]["technical"]=[1,3];self.assertEqual(exact_schedule(self.tasks,self.spec)["status"],"INFEASIBLE")
    def test_overlap_rejected(self):
        self.assertTrue(any("overlap" in e for e in verify_schedule(self.tasks,self.spec,[dict(id="A",start=0,finish=1),dict(id="B",start=0,finish=1)])))
    def test_missing_task_rejected(self):
        self.assertIn("Missing tasks",verify_schedule(self.tasks,self.spec,[]))
    def test_absence_violation_rejected(self):
        self.spec["absent"]["technical"]=[0];self.assertTrue(any("absent" in e for e in verify_schedule(self.tasks,self.spec,[dict(id="A",start=2,finish=3),dict(id="B",start=0,finish=1)])))
    def test_deadline_violation_rejected(self):
        self.assertTrue(any("window" in e for e in verify_schedule(self.tasks,self.spec,[dict(id="A",start=0,finish=1),dict(id="B",start=2,finish=3)])))
    def test_dependency_violation_rejected(self):
        self.tasks[1].update(deps=["A"],deadline=3);self.assertTrue(any("Prerequisite" in e for e in verify_schedule(self.tasks,self.spec,[dict(id="A",start=2,finish=3),dict(id="B",start=0,finish=1)])))
    def test_empty_portfolio(self):
        r=exact_schedule([],self.spec);self.assertEqual((r["status"],r["makespan_business_days"]),("FEASIBLE",0))
    def test_oracle(self):self.assertEqual(independent_oracle(self.tasks,self.spec),exact_schedule(self.tasks,self.spec)["status"]=="FEASIBLE")
    def test_unpruned_parity(self):self.assertEqual(exact_schedule(self.tasks,self.spec,use_bounds=False)["status"],exact_schedule(self.tasks,self.spec)["status"])
    def test_no_mutation(self):
        t,s=copy.deepcopy(self.tasks),copy.deepcopy(self.spec);schedule(self.tasks,self.spec);self.assertEqual((self.tasks,self.spec),(t,s))
    def test_invalid_probes(self):self.assertEqual(len(probes()),18)
    def test_role_interval_prune(self):
        self.tasks[0]["deadline"]=1
        r=exact_schedule(self.tasks,self.spec);self.assertEqual(r["status"],"INFEASIBLE");self.assertEqual(r["nodes"],1)
    def test_determinism(self):self.assertEqual(schedule(self.tasks,self.spec),schedule(self.tasks,self.spec))
if __name__=="__main__":unittest.main(verbosity=2)
