import unittest, tempfile, copy
from pathlib import Path
import workflow as w
class Tests(unittest.TestCase):
    def setUp(self):
        self.db=w.connect(':memory:'); self.catalog=w.read(w.HERE/'catalog.json'); self.brief=w.read(w.HERE/'demo_briefs.json')[0]; self.job=w.create(self.db,self.brief,self.catalog); self.h=self.db.execute('SELECT hash FROM jobs').fetchone()[0]
    def tearDown(self): self.db.close()
    def test_coverage(self): self.assertEqual(len(w.plan(self.brief,self.catalog)['requirements_matrix']),5)
    def test_idempotency(self): self.assertEqual(w.create(self.db,self.brief,self.catalog),self.job);self.assertEqual(w.verify(self.db),1)
    def test_conflict(self):
        b=copy.deepcopy(self.brief); b['inputs'].append('different')
        with self.assertRaises(ValueError): w.create(self.db,b,self.catalog)
    def test_unlisted(self):
        b=copy.deepcopy(self.brief);b['requirements']=['SEND_EMAIL']
        with self.assertRaises(ValueError):w.plan(b,self.catalog)
    def test_private(self):
        b=copy.deepcopy(self.brief);b['classification']='CONFIDENTIAL'
        with self.assertRaises(ValueError):w.plan(b,self.catalog)
    def test_premature(self):
        with self.assertRaises(ValueError):w.release(self.db,self.job)
    def test_self_review(self):
        with self.assertRaises(ValueError):w.review(self.db,self.job,' demo_requester ','APPROVED',self.h)
    def test_stale(self):
        with self.assertRaises(ValueError):w.review(self.db,self.job,'reviewer','APPROVED','invalid')
    def test_reject(self):
        w.review(self.db,self.job,'reviewer','REJECTED',self.h)
        with self.assertRaises(ValueError):w.release(self.db,self.job)
        self.assertEqual(w.verify(self.db),2)
    def test_approve_release(self):
        w.review(self.db,self.job,'reviewer','APPROVED',self.h);self.assertEqual(w.release(self.db,self.job),w.release(self.db,self.job));self.assertEqual(w.verify(self.db),3)
        with self.assertRaises(ValueError):w.review(self.db,self.job,'reviewer','APPROVED',self.h)
    def test_tamper_audit(self):
        self.db.execute("UPDATE events SET actor='tampered'"); self.db.commit()
        with self.assertRaises(ValueError):w.verify(self.db)
    def test_tamper_state(self):
        self.db.execute("UPDATE jobs SET state='APPROVED'");self.db.commit()
        with self.assertRaises(ValueError):w.release(self.db,self.job)
    def test_tamper_draft(self):
        self.db.execute("UPDATE jobs SET draft='{}'");self.db.commit()
        with self.assertRaises(ValueError):w.verify(self.db)
    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'run';w.demo(p);s=w.read(p/'summary.json');self.assertEqual(s['local_releases'],3);self.assertEqual(s['audit_events'],11);self.assertFalse((p/'CYBER-01.json').exists())
if __name__=='__main__':unittest.main()
