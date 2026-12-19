from copy import deepcopy
import tempfile
import unittest
from pathlib import Path
from prospective import (build_freeze, build_score, canonical, forecast, metric, parse, protocol, sha,
                         verify_freeze, verify_score, write_new)

BASE=Path(__file__).parent/"results/synthetic_run"
ANCHOR="synthetic-demo-not-registered"
AT="2029-12-18T12:01:00Z"

class R11Tests(unittest.TestCase):
    def setUp(self):
        self.p=parse((BASE/"inputs/protocol.json").read_bytes())
        self.h=parse((BASE/"inputs/history.json").read_bytes())
        self.o=parse((BASE/"inputs/outcomes.json").read_bytes())
        self.hraw=(BASE/"inputs/history.raw").read_bytes()
        self.oraw=(BASE/"inputs/outcomes.raw").read_bytes()
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)

    def freeze(self):
        return build_freeze(canonical(self.p),canonical(self.h),self.hraw)

    def setup_freeze(self):
        bundle=self.freeze()
        dest=self.root/"freeze"
        write_new(dest,bundle)
        return dest,sha(bundle["manifest.json"])

    def score(self, dest, expected, at=AT, anchor=ANCHOR):
        return build_score(dest,expected,anchor,at,canonical(self.o),self.oraw)

    def test_reference_replay(self):
        expected=(BASE/"anchor.txt").read_text().strip()
        self.assertEqual(self.freeze(),{f.name:f.read_bytes() for f in (BASE/"freeze").iterdir()})
        report=verify_score(BASE/"freeze",BASE/"score",expected)
        self.assertEqual(report["status"],"SYNTHETIC_WORKFLOW_DEMONSTRATION")
        self.assertEqual(report["coverage_gate"],"INSUFFICIENT")
        self.assertEqual(report["eligible_forecast"],4)
        self.assertEqual(report["matched_scored"],3)
        self.assertEqual(report["scored_country_revisions"],2)
        self.assertAlmostEqual(report["scores"]["first"]["local_drift"]["mae_pp"],2/3)
        self.assertAlmostEqual(report["scores"]["latest"]["local_drift"]["mae_pp"],5/3)

    def test_duplicate_json_key(self):
        with self.assertRaisesRegex(ValueError,"duplicate JSON key"):
            parse(b'{"a":1,"a":2}')

    def test_nonfinite_json(self):
        with self.assertRaisesRegex(ValueError,"nonfinite JSON"):
            parse(b'{"a":NaN}')

    def test_protocol_unsorted(self):
        self.p["countries"].reverse()
        with self.assertRaisesRegex(ValueError,"unique and sorted"): self.freeze()

    def test_duplicate_country(self):
        self.p["countries"].append(self.p["countries"][-1])
        with self.assertRaisesRegex(ValueError,"unique and sorted"): self.freeze()

    def test_wrong_indicator(self):
        self.p["indicator"]="unexpected"
        with self.assertRaisesRegex(ValueError,"unsupported indicator"): self.freeze()

    def test_locked_method_inventory(self):
        self.p["methods"].append("extra")
        with self.assertRaisesRegex(ValueError,"method inventory"): self.freeze()

    def test_wrong_issue_year(self):
        self.p["issue_at"]="2030-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"calendar year preceding target"): self.freeze()

    def test_naive_timestamp(self):
        self.p["issue_at"]="2029-12-18T12:00:00"
        with self.assertRaisesRegex(ValueError,"timestamps must be UTC"): self.freeze()

    def test_history_retrieved_after_issue(self):
        self.h["retrieved_at"]="2029-12-19T12:00:00Z"
        with self.assertRaisesRegex(ValueError,"retrieved after forecast issue"): self.freeze()

    def test_history_released_after_retrieval(self):
        self.h["observations"][0]["available_at"]="2029-12-18T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"history availability"): self.freeze()

    def test_history_released_before_period_end(self):
        self.h["observations"][0]["available_at"]="2026-06-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"history availability"): self.freeze()

    def test_target_observation_in_history(self):
        self.h["observations"][0]["year"]=2030
        with self.assertRaisesRegex(ValueError,"invalid history year"): self.freeze()

    def test_duplicate_history(self):
        self.h["observations"].append(deepcopy(self.h["observations"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate history"): self.freeze()

    def test_history_wrong_source(self):
        self.h["source_id"]="wrong"
        with self.assertRaisesRegex(ValueError,"source/mode/indicator mismatch"): self.freeze()

    def test_raw_history_hash(self):
        self.hraw+=b" "
        with self.assertRaisesRegex(ValueError,"raw digest mismatch"): self.freeze()

    def test_out_of_range(self):
        for bad in (-1,101,True,"0"):
            self.h["observations"][0]["value"]=bad
            with self.subTest(value=bad):
                with self.assertRaisesRegex(ValueError,"historical internet-use rate"): self.freeze()

    def test_zero_valid_and_negative_clipped(self):
        p=deepcopy(self.p);p["countries"]=["SYN-A"]
        results,elig=forecast(p,{("SYN-A",2026):10,("SYN-A",2027):7,("SYN-A",2028):0})
        self.assertTrue(elig[0]["eligible"])
        self.assertEqual([r["prediction_pp"] for r in results],[0,0,0])

    def test_high_clip(self):
        p=deepcopy(self.p);p["countries"]=["SYN-A"]
        results,elig=forecast(p,{("SYN-A",2026):80,("SYN-A",2027):90,("SYN-A",2028):99})
        self.assertEqual([r["prediction_pp"] for r in results],[99,100,100])

    def test_no_history(self):
        _,elig=forecast(self.p,{})
        self.assertTrue(all(r["reason"]=="no_observation" for r in elig))

    def test_stale_and_consecutive_lags(self):
        e={r["country"]:r for r in parse(self.freeze()["eligibility.json"])}
        self.assertEqual(e["SYN-D"]["reason"],"missing_consecutive_lag")
        self.assertEqual(e["SYN-E"]["reason"],"stale_observation")
        self.assertEqual(e["SYN-C"]["observation_horizon"],3)

    def test_freeze_existing_directory(self):
        folder=self.root/"already";folder.mkdir()
        (folder/"keep").write_text("unmodified")
        with self.assertRaises(FileExistsError): write_new(folder,self.freeze())
        self.assertEqual((folder/"keep").read_text(),"unmodified")

    def test_forged_expected_manifest(self):
        dest,expected=self.setup_freeze()
        with self.assertRaisesRegex(ValueError,"anchor mismatch"): verify_freeze(dest,"0"*64)

    def test_tampered_prediction(self):
        dest,expected=self.setup_freeze()
        (dest/"predictions.json").write_bytes((dest/"predictions.json").read_bytes()+b" ")
        with self.assertRaisesRegex(ValueError,"freeze differs"): verify_freeze(dest,expected)

    def test_tampered_manifest(self):
        dest,expected=self.setup_freeze()
        (dest/"manifest.json").write_bytes((dest/"manifest.json").read_bytes()+b" ")
        with self.assertRaisesRegex(ValueError,"anchor mismatch"): verify_freeze(dest,expected)

    def test_extra_bundle_file(self):
        dest,expected=self.setup_freeze()
        (dest/"junk").write_text("junk")
        with self.assertRaisesRegex(ValueError,"unexpected freeze inventory"): verify_freeze(dest,expected)

    def test_anchor_before_issue(self):
        dest,expected=self.setup_freeze()
        with self.assertRaisesRegex(ValueError,"anchor must follow issue"): self.score(dest,expected,"2029-12-18T11:59:59Z")

    def test_anchor_after_target_start(self):
        dest,expected=self.setup_freeze()
        with self.assertRaisesRegex(ValueError,"precede evaluation year"): self.score(dest,expected,"2030-01-01T00:00:00Z")

    def test_fake_demo_anchor(self):
        dest,expected=self.setup_freeze()
        with self.assertRaisesRegex(ValueError,"invalid synthetic anchor"): self.score(dest,expected,anchor="https://example.invalid")

    def test_outcome_early_release(self):
        dest,expected=self.setup_freeze()
        self.o["observations"][0]["released_at"]="2030-12-31T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"outcome release outside"): self.score(dest,expected)

    def test_outcome_retrieval_after_cutoff(self):
        dest,expected=self.setup_freeze()
        self.o["retrieved_at"]="2033-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"retrieval outside"): self.score(dest,expected)

    def test_outcome_release_after_retrieval(self):
        dest,expected=self.setup_freeze()
        self.o["observations"][0]["released_at"]="2032-12-20T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"release outside"): self.score(dest,expected)

    def test_unregistered_outcome_country(self):
        dest,expected=self.setup_freeze()
        self.o["observations"][0]["country"]="SYN-X"
        with self.assertRaisesRegex(ValueError,"outside locked target panel"): self.score(dest,expected)

    def test_duplicate_release(self):
        dest,expected=self.setup_freeze()
        self.o["observations"].append(deepcopy(self.o["observations"][0]))
        with self.assertRaisesRegex(ValueError,"duplicate country/outcome"): self.score(dest,expected)

    def test_revision_without_first(self):
        dest,expected=self.setup_freeze()
        self.o["observations"].pop(0)
        with self.assertRaisesRegex(ValueError,"first release missing"): self.score(dest,expected)

    def test_duplicate_first_label(self):
        dest,expected=self.setup_freeze()
        self.o["observations"][1]["vintage"]="first"
        with self.assertRaisesRegex(ValueError,"duplicate or out of order"): self.score(dest,expected)

    def test_outcome_hash_mismatch(self):
        dest,expected=self.setup_freeze()
        self.oraw += b" "
        with self.assertRaisesRegex(ValueError,"raw digest mismatch"): self.score(dest,expected)

    def test_no_scored_targets(self):
        dest,expected=self.setup_freeze()
        self.o["observations"]=[]
        _,r=self.score(dest,expected)
        self.assertEqual(r["coverage_gate"],"INSUFFICIENT")
        self.assertEqual(r["matched_scored"],0)
        self.assertIsNone(r["scores"]["first"]["local_drift"]["mae_pp"])
        self.assertIsNone(r["paired_revision_mean_abs_change_pp"])

    def test_matched_denominator(self):
        dest,expected=self.setup_freeze()
        files,r=self.score(dest,expected)
        self.assertEqual({x["n"] for vintage in r["scores"].values() for x in vintage.values()},{3})
        rows={x["country"]:x for x in parse(files["coverage.json"])}
        self.assertEqual(rows["SYN-D"]["score_status"],"forecast_ineligible")
        self.assertEqual(rows["SYN-F"]["score_status"],"outcome_unavailable")

    def test_score_replay_detects_mutation(self):
        dest,expected=self.setup_freeze()
        files,r=self.score(dest,expected)
        score_dir=self.root/"score";write_new(score_dir,files)
        self.assertEqual(verify_score(dest,score_dir,expected),r)
        (score_dir/"summary.json").write_bytes(files["summary.json"]+b" ")
        with self.assertRaisesRegex(ValueError,"score differs"): verify_score(dest,score_dir,expected)

    def test_no_claim_independent(self):
        dest,expected=self.setup_freeze()
        _,r=self.score(dest,expected)
        self.assertFalse(r["external_anchor_verified"])
        self.assertFalse(r["source_provenance_verified"])
        self.assertFalse(r["independent_human_review"])

    def test_real_candidate_label_is_not_verified(self):
        # Isolated fabricated unit-test values only. Never published as research results.
        mapping={c:chr(65+i)*3 for i,c in enumerate(self.p["countries"])}
        self.p["countries"]=sorted(mapping.values());self.p["mode"]="real_candidate"
        for snapshot in (self.h,self.o):
            snapshot["mode"]="real_candidate";snapshot["source_url"]="https://example.invalid/fixture"
            for x in snapshot["observations"]: x["country"]=mapping[x["country"]]
        dest,expected=self.setup_freeze()
        _,r=self.score(dest,expected,anchor="https://example.invalid/anchor")
        self.assertEqual(r["status"],"UNVERIFIED_PROSPECTIVE_CANDIDATE")
        self.assertFalse(r["external_anchor_verified"])

if __name__=="__main__": unittest.main()
