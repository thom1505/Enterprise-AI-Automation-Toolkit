import unittest,tempfile,json
from pathlib import Path
from bridgewell_ml.data import *
from bridgewell_ml.model import *
from bridgewell_ml.study import execute,audit
def fake():
    rows=[{"countryiso3code":c,"date":str(y),"indicator":{"id":IND},"value":min(98,10+2*(y-2000)+i),"obs_status":""} for i,c in enumerate(COUNTRIES) for y in YEARS]
    return [{"sourceid":"2","pages":1,"page":1,"total":len(rows),"lastupdated":"fixture"},rows]
def encode(d):return json.dumps(d).encode()
class Engine:
    calls=[]
    def __init__(self,train,target):self.target=target;self.calls.append((max(r["target_year"] for r in train),min(r["target_year"] for r in target)))
    def predict(self,method):return [r["lag1"]+ (1.5 if method=="ridge" else 2) for r in self.target]
class Tests(unittest.TestCase):
    def test_grid(self):self.assertEqual(len(parse(encode(fake()))[0]),350)
    def test_wrong_indicator(self):
        d=fake();d[1][0]["indicator"]["id"]="wrong";self.assertRaises(ValueError,parse,encode(d))
    def test_duplicate(self):
        d=fake();d[1][1]=d[1][0];self.assertRaises(ValueError,parse,encode(d))
    def test_invalid_value(self):
        d=fake();d[1][0]["value"]=101;self.assertRaises(ValueError,parse,encode(d))
    def test_null_and_absent(self):
        d=fake();d[1][0]["value"]=None;d[1].pop(1);d[0]["total"]-=1
        r,_=parse(encode(d));self.assertIn("absent_row",{i["status"] for i in r});self.assertIn("reported_null",{i["status"] for i in r})
    def test_forecast(self):
        d=fake();d[1][0]["obs_status"]="F";r,_=parse(encode(d));self.assertIn("forecast_flag",{i["status"] for i in r})
    def test_zero(self):
        d=fake();d[1][0]["value"]=0;r,_=parse(encode(d));self.assertTrue(any(i["value"]==0 and i["status"]=="observed" for i in r))
    def test_lags(self):
        r,_=parse(encode(fake()));p,_=panel(r);self.assertEqual(p[0]["lag3"],10);self.assertEqual(p[0]["target"],16)
    def test_splits(self):
        r,_=parse(encode(fake()));p,_=panel(r);a=partitions(p);self.assertEqual([len(a[k]) for k in a],[224,42,42])
    def test_insufficient(self):self.assertRaises(ValueError,partitions,[])
    def test_gate(self):
        r,_=parse(encode(fake()));p,_=panel(r);e=partitions(p);Engine.calls=[];_,_,s=evaluate(e,Engine);self.assertEqual(Engine.calls,[(2018,2019),(2021,2022)]);self.assertEqual(s["selected_ml"],"rf")
    def test_clipping(self):self.assertEqual((clip(-1),clip(105)),(0,100))
    def test_pipeline_and_tamper(self):
        raw=encode(fake());_,m=parse(raw);src=receipt(raw,m,"fixture")
        with tempfile.TemporaryDirectory() as t:
            o=Path(t)/"out";execute(raw,src,o,Engine,"fixture");audit(o,True)
            self.assertRaises(ValueError,audit,o)
            p=o/"summary.json";a=json.loads(p.read_text());a["test"]["persistence"]["mae_pp"]=9;dump(p,a);self.assertRaises(ValueError,audit,o,True)
if __name__=="__main__":unittest.main()
