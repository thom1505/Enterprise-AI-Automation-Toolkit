import copy,json,shutil,tempfile,unittest
from pathlib import Path
from bridgewell_core.integrity import *
from bridgewell_core.mission import validate,ROOT

class Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.bundle=self.root/"packet";shutil.copytree(ROOT/"results",self.bundle)
        self.config=load(ROOT/"data/mission.json");self.digest=verify(self.bundle)
    def tearDown(self):self.temp.cleanup()
    def invalid(self,fn):
        c=copy.deepcopy(self.config);fn(c)
        with self.assertRaises(ValueError):validate(c)
    def test_config(self):self.assertEqual(validate(self.config),self.config)
    def test_private(self):self.invalid(lambda x:x.update(classification="CLIENT_CONFIDENTIAL"))
    def test_country(self):self.invalid(lambda x:x.update(country="DOM"))
    def test_absence(self):self.invalid(lambda x:x["absent"].update(technical=[25]))
    def test_absence_duplicate(self):self.invalid(lambda x:x["absent"].update(technical=[0,0]))
    def test_cyclic(self):self.invalid(lambda x:x["tasks"][0]["deps"].append("HANDOVER"))
    def test_missing_gate(self):self.invalid(lambda x:x["tasks"][-1].update(deps=[]))
    def test_uncovered_track(self):self.invalid(lambda x:x["tasks"][10].update(deps=["AI_QA","CYBER_P","INNOV","STAKE_P"]))
    def test_invalid_duration(self):self.invalid(lambda x:x["tasks"][0].update(days=True))
    def test_duplicate_id(self):self.invalid(lambda x:x["tasks"][1].update(id="SCOPE"))
    def test_portfolio_limits(self):self.invalid(lambda x:x["innovation"].update(budget=-1))
    def test_manifest(self):self.assertEqual(verify(self.bundle,self.digest),self.digest)
    def test_external_digest(self):
        with self.assertRaises(ValueError):verify(self.bundle,"0"*64)
    def test_tamper(self):
        p=self.bundle/"REPORT.md";p.write_bytes(p.read_bytes()+b"change")
        with self.assertRaises(ValueError):verify(self.bundle)
    def test_extra(self):
        (self.bundle/"unlisted.txt").write_text("extra")
        with self.assertRaises(ValueError):verify(self.bundle)
    def test_missing(self):
        (self.bundle/"evidence.json").unlink()
        with self.assertRaises(ValueError):verify(self.bundle)
    def test_source_class(self):
        e=load(self.bundle/"evidence.json");e[0]["class"]="CLINICAL_VALIDATION"
        with self.assertRaises(ValueError):evidence_check(e)
    def test_duplicate_evidence(self):
        e=load(self.bundle/"evidence.json");e.append(e[0])
        with self.assertRaises(ValueError):evidence_check(e)
    def test_self_review(self):
        with self.assertRaises(ValueError):review(self.bundle,self.root/"review.json","demo_requester","APPROVED_DEMO_ONLY","fixture")
    def test_reject(self):
        p=self.root/"review.json";review(self.bundle,p,"TEST_REVIEWER","REJECTED","fixture rejection")
        with self.assertRaises(ValueError):release(self.bundle,p,self.root/"export",self.digest)
    def test_approved_demo(self):
        p=self.root/"review.json";review(self.bundle,p,"TEST_REVIEWER","APPROVED_DEMO_ONLY","fixture only")
        out=self.root/"export";self.assertEqual(release(self.bundle,p,out,self.digest),self.digest);self.assertEqual(verify(out),self.digest)
    def test_stale(self):
        p=self.root/"review.json";review(self.bundle,p,"TEST_REVIEWER","APPROVED_DEMO_ONLY","fixture")
        r=load(p);r["manifest_sha256"]="0"*64;write(p,r)
        with self.assertRaises(ValueError):release(self.bundle,p,self.root/"export",self.digest)
    def test_review_outside(self):
        with self.assertRaises(ValueError):review(self.bundle,self.bundle/"review.json","REVIEWER","APPROVED_DEMO_ONLY","fixture")
    def test_incomplete(self):
        (self.bundle/"manifest.json").unlink()
        s=load(self.bundle/"summary.json");s["mission_schedule"]["status"]="INFEASIBLE";write(self.bundle/"summary.json",s);seal(self.bundle)
        with self.assertRaises(ValueError):review(self.bundle,self.root/"review.json","REVIEWER","APPROVED_DEMO_ONLY","fixture")
    def test_source_pins_tampered(self):
        pins=load(ROOT/"data/source_pins.json");pins["sha256_lf"]={"file.txt":"0"*64,**dict(list(pins["sha256_lf"].items())[1:])}
        (self.root/"file.txt").write_text("wrong")
        with self.assertRaises(ValueError):source_snapshot(self.root,pins,self.root/"snapshot")
if __name__=="__main__":unittest.main()
