import unittest
import run_research as r
import threshold_study as s
class ThresholdTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q=r.load('questions.json');cls.rows,cls.metrics=s.study(r.load('corpus.json'),cls.q)
    def test_counts(self):
        self.assertEqual(len(self.rows),275);self.assertEqual(len(self.metrics),11)
    def test_no_reserved(self):
        self.assertTrue({x['question_id'] for x in self.rows}.isdisjoint({q['id'] for q in self.q if q['split']=='reserved'}))
    def test_r1_parity(self):
        _,m=r.evaluate(r.load('corpus.json'),self.q)
        for a,b in [(self.metrics[0],m[1]),(self.metrics[5],m[2])]:
            for key in ['returned_precision','unsupported_abstention','answerable_abstention']:self.assertAlmostEqual(a[key],b[key])
            self.assertAlmostEqual(a['recall'],b['recall_at_3'])
    def test_abstention_monotonic(self):
        for k in ['unsupported_abstention','answerable_abstention']:
            v=[x[k] for x in self.metrics];self.assertEqual(v,sorted(v))
    def test_valid_rates(self):
        for m in self.metrics:
            for k in ['returned_precision','recall','unsupported_abstention','answerable_abstention']:self.assertTrue(0<=m[k]<=1)
if __name__=='__main__':unittest.main()
