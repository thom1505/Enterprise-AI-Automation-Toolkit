import unittest
import numpy as np
import run_research as r
import semantic_study as s

class SemanticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c=r.load('corpus.json'); cls.q=r.load('questions.json'); cls.rows,cls.metrics=s.score(cls.c,cls.q)
    def test_no_reserved(self):
        self.assertEqual(len(self.rows),200)
        self.assertEqual({x['question_id'] for x in self.rows},{q['id'] for q in self.q if q['split']=='development'})
    def test_bm25_parity(self):
        from collections import Counter
        i=s.Index(self.c); p=[(x['id'],Counter(r.tokens(x['text']))) for x in self.c]
        for q in self.q:
            if q['split']=='development':
                for g in (0,.5): self.assertEqual(i.bm25(q['question'],g)[:3],r.bm25(q['question'],p,g))
    def test_zero_vectors(self):
        i=s.Index(self.c)
        self.assertEqual(i.lsa('zzzzqqqqxxx'),[])
        self.assertTrue(np.all(s.norm([0,0])==0))
    def test_rank_and_fusion(self):
        self.assertEqual(s.rank(['b','a','c'],[.5,.5,0]),['a','b'])
        self.assertEqual(s.fuse(['a','b'],['b','c'])[0],'b')
        with self.assertRaises(ValueError): s.rank(['a'],[float('nan')])
    def test_metrics_valid(self):
        for x in self.metrics:
            for k in ('returned_precision','precision_at_3','recall_at_3','mrr_at_3','unsupported_abstention','answerable_abstention'):
                self.assertTrue(0<=x[k]<=1)
    def test_top_k_unique(self):
        for x in self.rows:
            hits=x['retrieved'].split(';') if x['retrieved'] else []
            self.assertLessEqual(len(hits),3);self.assertEqual(len(hits),len(set(hits)))
            self.assertTrue(set(hits)<={p['id'] for p in self.c})
if __name__=='__main__':unittest.main()
