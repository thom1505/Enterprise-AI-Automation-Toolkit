import copy, unittest
from analysis import *
class EvidenceTests(unittest.TestCase):
    def setUp(self): self.data,self.hashes=read_all()
    def test_scope_and_coverage(self):
        cov,pairs,s=analyze(self.data)
        self.assertEqual(len(cov),15); self.assertEqual(len(pairs),15)
        self.assertEqual(s["stream_counts"]["income"],11)
        self.assertEqual(s["stream_counts"]["schooling"],14)
        self.assertEqual(s["stream_counts"]["labour"],10)
        self.assertEqual(s["stream_counts"]["neet"],10)
    def test_hold(self):
        cov,pairs,s=analyze(self.data)
        self.assertEqual(next(r for r in cov if r["iso3"]=="BHS")["labour"],0)
    def test_no_missing_imputation(self):
        cov,pairs,s=analyze(self.data)
        self.assertEqual(next(r for r in cov if r["iso3"]=="MSR")["paired_streams"],0)
        self.assertIsNone(next(r for r in pairs if r["iso3"]=="MSR")["neet_metric"])
    def test_duplicates(self):
        self.data[INPUTS[0]].append(self.data[INPUTS[0]][0])
        with self.assertRaises(ValueError): analyze(self.data)
    def test_absent_country(self):
        self.data[INPUTS[1]].pop()
        with self.assertRaises(ValueError): analyze(self.data)
    def test_zero_preserved(self):
        self.assertEqual(pair({"f":"0","m":"5"},"f","m"),(0,5))
    def test_invalid(self):
        for x in ["nan","-1","101"]:
            with self.assertRaises(ValueError): number(x,high=100)
    def test_not_inferred_joint(self):
        _,_,s=analyze(self.data)
        self.assertEqual(s["explicit_sex_by_ethnicity_outcome_tables_identified"],0)
    def test_national_inventory(self):
        cov,_,s=analyze(self.data)
        self.assertEqual(s["national_records"],{"R15":45,"R16":65})
        self.assertEqual(s["any_national_type"],6)
    def test_joint_country_pattern(self):
        _,_,s=analyze(self.data)
        self.assertEqual(s["income_schooling_joint"],{"n":11,"higher_female_schooling_lower_female_income":9})
    def test_zero_denominator(self):
        self.data[INPUTS[0]][0]["gni_m"]="0"
        with self.assertRaises(ValueError): analyze(self.data)
if __name__=="__main__": unittest.main()
