import tempfile
import unittest
from pathlib import Path
from assistant import retrieve, connect, create_draft, review, ROOT

class PrototypeTests(unittest.TestCase):
    def test_retrieval(self):
        hits = retrieve('procurement quotations', ROOT/'samples')
        self.assertEqual(hits[0]['source'], 'procurement.md')
        self.assertIn('three written quotations',hits[0]['excerpt'])
        self.assertEqual(len(hits[0]['source_sha256']),64)
    def test_no_match(self):
        self.assertEqual(retrieve('zebra astrophysics', ROOT/'samples'),[])
    def test_review_and_audit(self):
        with tempfile.TemporaryDirectory() as d:
            db = connect(Path(d)/'test.db')
            try:
                ident=create_draft(db,'procurement',retrieve('procurement', ROOT/'samples'))
                self.assertEqual(db.execute('SELECT status FROM drafts').fetchone()[0],'PENDING')
                review(db,ident,'APPROVED')
                self.assertEqual(db.execute('SELECT status FROM drafts').fetchone()[0],'APPROVED')
                with self.assertRaises(ValueError): review(db,ident,'REJECTED')
                self.assertEqual(db.execute('SELECT count(*) FROM events').fetchone()[0],2)
                self.assertIsNone(create_draft(db,'unknown',[]))
            finally: db.close()
    def test_rejection(self):
        db=connect(':memory:')
        try:
            ident=create_draft(db,'report',retrieve('report',ROOT/'samples'))
            review(db,ident,'REJECTED')
            self.assertEqual(db.execute('SELECT status FROM drafts').fetchone()[0],'REJECTED')
        finally: db.close()

if __name__=='__main__': unittest.main()
