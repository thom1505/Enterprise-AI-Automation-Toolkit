import copy,json,tempfile,unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent/"examples"))
from generate import all_cases
from assess import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.cat=get_catalog()
        self.scope={f:False for f in FEATURES}
        self.blank=create_blank("test","Fictional test","synthetic",self.scope,self.cat)
    def assess(self,case=None):
        return evaluate(self.blank if case is None else case,self.cat)
    def test_catalog_unique(self):
        ids=[c["id"] for c in self.cat["controls"]];self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(ids),28)
    def test_catalog_sources(self):
        self.assertTrue(all(set(c["source_keys"])<=set(self.cat["sources"]) for c in self.cat["controls"]))
    def test_dimensions(self):
        self.assertEqual(set(DIMENSIONS),{c["dimension"] for c in self.cat["controls"]})
    def test_all_controls_covered(self):
        scopes=set().union(*(c["assessments"].keys() for c in all_cases()));self.assertEqual(scopes,{c["id"] for c in self.cat["controls"]})
    def test_blank_unknown(self):
        r=self.assess();self.assertEqual(r["gate"],"EVIDENCE_INCOMPLETE");self.assertEqual(r["counts"]["unknown"],r["counts"]["applicable"])
    def test_no_auto_approval(self):
        for r in self.blank["assessments"].values():r.update(status="tested",evidence_ref="fiction",reviewer_role="test")
        r=self.assess();self.assertEqual(r["gate"],"HUMAN_REVIEW_REQUIRED");self.assertFalse(r["authorization_granted"]);self.assertFalse(r["evidence_authenticated"])
    def test_candidate_not_certified(self):
        self.blank["mode"]="client_candidate";self.assertFalse(self.assess()["independent_review_completed"])
    def test_known_blocking_gap(self):
        self.blank["assessments"]["G01"].update(status="gap",note="missing")
        self.assertEqual(self.assess()["gate"],"BLOCKED_KNOWN_GAP")
    def test_optional_gap(self):
        for r in self.blank["assessments"].values():r.update(status="tested",evidence_ref="fiction",reviewer_role="test")
        self.blank["assessments"]["C02"].update(status="gap",note="missing")
        self.assertEqual(self.assess()["gate"],"HUMAN_REVIEW_REQUIRED")
        self.assertTrue(any(r["id"]=="C02" for r in self.assess()["actions"]))
    def test_documented_not_tested(self):
        self.blank["assessments"]["T02"].update(status="documented",evidence_ref="fiction",reviewer_role="test")
        self.assertFalse(next(r for r in self.assess()["controls"] if r["id"]=="T02")["meets_declared_evidence"])
    def test_documented_discovery(self):
        self.blank["assessments"]["G01"].update(status="documented",evidence_ref="fiction",reviewer_role="test")
        self.assertTrue(next(r for r in self.assess()["controls"] if r["id"]=="G01")["meets_declared_evidence"])
    def test_missing_record(self):
        del self.blank["assessments"]["G01"]
        with self.assertRaises(ValueError):self.assess()
    def test_extra_record(self):
        self.blank["assessments"]["fake"]=blank_record()
        with self.assertRaises(ValueError):self.assess()
    def test_no_unjustified_na(self):
        self.blank["assessments"]["G01"]["status"]="not_applicable"
        with self.assertRaises(ValueError):self.assess()
    def test_reference_required(self):
        self.blank["assessments"]["G01"].update(status="tested",reviewer_role="x")
        with self.assertRaises(ValueError):self.assess()
    def test_reviewer_required(self):
        self.blank["assessments"]["G01"].update(status="tested",evidence_ref="x")
        with self.assertRaises(ValueError):self.assess()
    def test_gap_note_required(self):
        self.blank["assessments"]["G01"]["status"]="gap"
        with self.assertRaises(ValueError):self.assess()
    def test_scope_incomplete(self):
        del self.blank["scope"]["ai"]
        with self.assertRaises(ValueError):self.assess()
    def test_scope_type(self):
        self.blank["scope"]["ai"]="false"
        with self.assertRaises(ValueError):self.assess()
    def test_agent_requires_ai(self):
        self.blank["scope"]["agentic"]=True
        with self.assertRaises(ValueError):self.assess()
    def test_identity_requires_personal(self):
        self.blank["scope"]["identity"]=True
        with self.assertRaises(ValueError):self.assess()
    def test_ai_scope(self):
        self.scope["ai"]=True
        c=create_blank("test","test","synthetic",self.scope,self.cat)
        self.assertIn("T04",c["assessments"]);self.assertNotIn("T05",c["assessments"])
    def test_payment_not_automatically_dpi(self):
        self.scope["payment"]=True
        c=create_blank("test","test","synthetic",self.scope,self.cat)
        self.assertIn("I05",c["assessments"]);self.assertNotIn("G04",c["assessments"])
    def test_dimension_counts(self):
        for c in all_cases():
            r=self.assess(c);self.assertEqual(sum(d["applicable"] for d in r["dimensions"].values()),r["counts"]["applicable"])
            self.assertEqual(r["counts"]["applicable"],sum(r["counts"][s] for s in STATUSES))
    def test_action_counts(self):
        r=self.assess();self.assertEqual(len(r["actions"]),r["counts"]["applicable"]-r["counts"]["declared_requirements_met"])
    def test_replay(self):
        for case in all_cases():
            path=HERE/"results"/(case["case_id"]+".json")
            # Compare fixture evaluator as well as the archived input.
            self.assertEqual(path.read_bytes(),canonical(self.assess(case)))
            self.assertEqual(path.read_bytes(),canonical(self.assess(load(HERE/"examples"/(case["case_id"]+".json")))))
    def test_digest_change(self):
        before=self.assess()["input_sha256"]; self.blank["title"]="Changed"
        self.assertNotEqual(before,self.assess()["input_sha256"])
    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):json.loads('{"a":1,"a":2}',object_pairs_hook=unique_object)
    def test_create_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"existing.json";write_new(p,self.blank)
            with self.assertRaises(FileExistsError):write_new(p,self.blank)
    def test_hidden_field_not_accepted(self):
        self.blank["assessments"]["G01"]["approved"]=True
        with self.assertRaises(ValueError):self.assess()
    def test_invalid_case_id(self):
        self.blank["case_id"]="../unsafe"
        with self.assertRaises(ValueError):self.assess()
    def test_deterministic(self):
        self.assertEqual(canonical(self.assess()),canonical(self.assess(copy.deepcopy(self.blank))))
if __name__=="__main__":unittest.main()
