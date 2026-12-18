import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from audit_r10 import audit, eligible, near, read_csv, read_grid, regret_rows, threshold, validate_predictions, verify_manifest, match_keys

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/"02_Digital_Inclusion"
RES=DATA/"R8_1/results"

class R10Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=read_csv(RES/"predictions.csv")
        cls.grids={"caribbean":read_grid(DATA/"R7c/r7b_snapshot/results/raw_wdi.json","caribbean"),
                   "pacific":read_grid(DATA/"R8_1/source/external_raw_wdi.json","pacific")}
    def test_full_audit(self):
        result,regret=audit(ROOT)
        self.assertEqual(result["status"],"PASS")
        self.assertEqual(result["prediction_records"],3344)
        self.assertEqual(len(regret),22)
        for d in ("caribbean_rolling","caribbean_loco"):
            best=min((x for x in regret if x["design"]==d),key=lambda x:x["worst_regret"])
            self.assertEqual(best["method"],"gompertz_trend")
    def test_tampered_manifest(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"output_manifest.json"
            p.write_bytes((RES/p.name).read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"Frozen manifest"):
                verify_manifest(Path(t))
    def test_tampered_file(self):
        with tempfile.TemporaryDirectory() as t:
            r=Path(t)/"results"
            shutil.copytree(RES,r)
            (r/"predictions.csv").write_bytes((r/"predictions.csv").read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"Manifest mismatch"):
                verify_manifest(r)
    def test_duplicate_prediction(self):
        with self.assertRaisesRegex(ValueError,"Duplicate key"):
            validate_predictions(self.p+[self.p[0]],self.grids)
    def test_missing_prediction(self):
        with self.assertRaisesRegex(ValueError,"Missing or extra keys"):
            validate_predictions(self.p[1:],self.grids)
    def test_bad_value(self):
        for value in ["nan","inf","101","-1"]:
            with self.subTest(value=value):
                p=copy.deepcopy(self.p);p[0]["prediction"]=value
                with self.assertRaisesRegex(ValueError,"out of range"):
                    validate_predictions(p,self.grids)
    def test_changed_actual(self):
        p=copy.deepcopy(self.p);p[0]["actual"]="0"
        with self.assertRaisesRegex(ValueError,"Actual versus raw target"):
            validate_predictions(p,self.grids)
    def test_changed_error(self):
        p=copy.deepcopy(self.p);p[0]["error"]="999"
        with self.assertRaisesRegex(ValueError,"Signed error"):
            validate_predictions(p,self.grids)
    def test_baseline_shift(self):
        p=copy.deepcopy(self.p);actual=float(p[0]["actual"]);pred=float(p[0]["prediction"])+1
        p[0].update(prediction=str(pred),error=str(pred-actual),absolute_error=str(abs(pred-actual)))
        with self.assertRaisesRegex(ValueError,"Persistence"):
            validate_predictions(p,self.grids)
    def test_zero_is_observation(self):
        self.assertIn(("ABC",2016),eligible({("ABC",2013):0,("ABC",2014):0,("ABC",2015):0,("ABC",2016):0}))
    def test_missing_lag_excludes(self):
        self.assertNotIn(("ABC",2016),eligible({("ABC",2013):0,("ABC",2014):None,("ABC",2015):0,("ABC",2016):0}))
    def test_threshold_equality(self):
        r=threshold([{"actual":80,"prediction":80},{"actual":79,"prediction":80},{"actual":80,"prediction":79}],80)
        self.assertEqual((r["tp"],r["fp"],r["fn"]),(1,1,1))
        self.assertEqual(r["false_above_rate"],1)
        self.assertEqual(r["false_below_rate"],.5)
    def test_threshold_undefined_denominator(self):
        r=threshold([{"actual":80,"prediction":80}],80)
        self.assertIsNone(r["false_above_rate"])
    def test_regret_endpoint_theorem(self):
        costs={"a":(0,4),"b":(4,0),"c":(2,2)}
        results=regret_rows(costs)
        self.assertEqual({r["method"]:r["worst_regret"] for r in results},{"a":4,"b":4,"c":2})
        for k in range(101):
            w=k/100; scores={m:(1-w)*a+w*b for m,(a,b) in costs.items()}
            for r in results:
                self.assertLessEqual(scores[r["method"]]-min(scores.values()),r["worst_regret"]+1e-10)
    def test_nonfinite_comparison_fails(self):
        with self.assertRaises(ValueError): near(float("nan"),float("nan"),"NaN")
    def test_duplicate_policy_keys(self):
        with self.assertRaisesRegex(ValueError,"Duplicate key"):
            match_keys([{"method":"a"},{"method":"a"}],("method",),{("a",)})
if __name__=="__main__": unittest.main()
