import unittest
import run_research as r
class ResearchTests(unittest.TestCase):
    def test_split(self):
        c,q=r.load('corpus.json'),r.load('questions.json');r.validate(c,q)
        self.assertEqual((len(c),len(q)),(32,40)); self.assertEqual(sum(x['split']=='development' for x in q),25)
    def test_reserved_not_scored(self):
        c,q=r.load('corpus.json'),r.load('questions.json');rows,m=r.evaluate(c,q)
        self.assertEqual(len(rows),75);self.assertEqual(len(m),3)
        self.assertTrue({x['question_id'] for x in rows}.isdisjoint({x['id'] for x in q if x['split']=='reserved'}))
    def test_inclusion(self):
        x=r.inclusion(r.load('pilot_inputs.json')['inclusion']);self.assertEqual(x[0]['connectivity_rate'],.75);self.assertTrue(x[-1]['suppressed']);self.assertIsNone(x[-1]['device_rate'])
        with self.assertRaises(ValueError): r.pct(9,5)
    def test_cyber(self):
        x=r.cyber(r.load('pilot_inputs.json')['cyber']); self.assertEqual(x[0]['completion_rate'],.8);self.assertEqual(x[0]['mean_change_points'],25)
    def test_network(self):
        x=r.innovation(r.load('pilot_inputs.json')['innovation']); self.assertEqual(x['isolates'],['F']);self.assertEqual(x['degree']['E'],3);self.assertAlmostEqual(x['density'],1/3)
if __name__=='__main__':unittest.main()
