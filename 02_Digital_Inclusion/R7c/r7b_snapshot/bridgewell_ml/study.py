"""Live/replay study and independent evidence audit. No synthetic publishing entrypoint."""
import argparse,collections,csv,json,math,platform,sys
from importlib.metadata import distributions,version
from pathlib import Path
from .data import *
from .model import *
PRED_FIELDS=["iso3","target_year","split","method","actual","raw_prediction","prediction"]
OBS_FIELDS=["iso3","year","value","status","obs_status","footnote"]
PANEL_FIELDS=["iso3","target_year","split",*FEATURES[:3],"target"]
COV_FIELDS=["iso3","target_year","split","eligible","missing_years"]
def summary_for(obs,parts,val,test,comparison,source,engine):
    return {"classification":"RETROSPECTIVE_ONE_STEP_EXPLORATORY","engine":engine,"source":source,
            "observations":dict(collections.Counter(r["status"] for r in obs)),
            "splits":{s:{"n":len(rows),"countries":len({r["iso3"] for r in rows}),"years":sorted({r["target_year"] for r in rows})} for s,rows in parts.items()},
            "features":list(FEATURES),"model_parameters":PARAMS,"seed":SEED,
            **comparison,
            "country_test":{c:ranking([r for r in test if r["iso3"]==c],list(comparison["test"])) for c in sorted({r["iso3"] for r in test})},
            "year_test":{str(y):ranking([r for r in test if r["target_year"]==y],list(comparison["test"])) for y in sorted({r["target_year"] for r in test})},
            "clipping":{s:{m:sum(r["method"]==m and r["prediction"]!=r["raw_prediction"] for r in p) for m in methods} for s,p,methods in [("validation",val,MODELS),("test",test,comparison["test"])]}}
def execute(raw,source,out,engine_factory=PyCaretEngine,engine="PyCaret 3.3.2"):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    obs,meta=parse(raw);rows,cov=panel(obs)
    (out/"raw_wdi.json").write_bytes(raw);dump(out/"source_receipt.json",source)
    write_csv(out/"observations.csv",obs,OBS_FIELDS);write_csv(out/"model_panel.csv",rows,PANEL_FIELDS);write_csv(out/"coverage.csv",cov,COV_FIELDS)
    parts=partitions(rows)
    val,test,comparison=evaluate(parts,engine_factory)
    write_csv(out/"validation_predictions.csv",val,PRED_FIELDS);write_csv(out/"test_predictions.csv",test,PRED_FIELDS)
    summary=summary_for(obs,parts,val,test,comparison,source,engine);dump(out/"summary.json",summary)
    return summary
def read_preds(path):
    with Path(path).open(encoding="utf-8",newline="") as f:
        rd=csv.DictReader(f);require(rd.fieldnames==PRED_FIELDS,"Prediction schema mismatch")
        return [{**r,"target_year":int(r["target_year"]),"actual":float(r["actual"]),"raw_prediction":float(r["raw_prediction"]),"prediction":float(r["prediction"])} for r in rd]
def audit(out,allow_fixture=False):
    out=Path(out);raw=(out/"raw_wdi.json").read_bytes();src=decode((out/"source_receipt.json").read_bytes())
    require(src["sha256"]==sha(raw) and src["source_url"]==URL and src["indicator"]==IND,"Raw receipt mismatch")
    obs,meta=parse(raw);require(all(src[k]==v for k,v in meta.items()),"Source metadata mismatch")
    rows,cov=panel(obs);parts=partitions(rows)
    # Verify normalized tabular exports byte for byte against independently reconstructed rows.
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        for fname,data,fields in [("observations.csv",obs,OBS_FIELDS),("model_panel.csv",rows,PANEL_FIELDS),("coverage.csv",cov,COV_FIELDS)]:
            p=Path(t)/fname;write_csv(p,data,fields);require(p.read_bytes()==(out/fname).read_bytes(),"Derived table changed: "+fname)
    val=read_preds(out/"validation_predictions.csv");test=read_preds(out/"test_predictions.csv")
    def check(preds,split,methods):
        target={(r["iso3"],r["target_year"]):r for r in parts[split]}
        require(len(preds)==len(target)*len(methods),"Unexpected prediction count")
        keys=set()
        for r in preds:
            k=(r["iso3"],r["target_year"]);m=r["method"]
            require(k in target and m in methods and r["split"]==split and (k,m) not in keys,"Incorrect/duplicate prediction key")
            keys.add((k,m));require(r["actual"]==float(target[k]["target"]) and r["prediction"]==clip(r["raw_prediction"]),"Prediction integrity failed")
            if m in MODELS[:2]:require(r["raw_prediction"]==baseline([target[k]],m)[0],"Baseline mismatch")
    check(val,"validation",MODELS);vm=ranking(val,MODELS);chosen=select(vm,MODELS[2:]);winner=select(vm,MODELS)
    check(test,"test",[*MODELS[:2],chosen]);tm=ranking(test,[*MODELS[:2],chosen])
    comp={"validation":vm,"selected_ml":chosen,"selected_overall_validation":winner,"test":tm,"test_ml_minus_persistence_mae_pp":tm[chosen]["mae_pp"]-tm["persistence"]["mae_pp"]}
    stored=decode((out/"summary.json").read_bytes())
    require(allow_fixture or (stored["engine"]=="PyCaret 3.3.2" and src["acquisition"]=="live_WDI_API"),"Fixture or unverified acquisition forbidden")
    require(stored==summary_for(obs,parts,val,test,comp,src,stored["engine"]),"Metric/selection summary mismatch")
    return stored,val,test
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);p.add_argument("--audit",action="store_true");p.add_argument("--replay",type=Path);a=p.parse_args()
    if a.audit:
        audit(a.out);print("R7B DATA, BASELINES, METRICS AND SPLIT AUDIT: PASS");return
    require(version("pycaret")=="3.3.2","PyCaret version mismatch")
    if a.replay:
        audit(a.replay);raw=(a.replay/"raw_wdi.json").read_bytes();source=decode((a.replay/"source_receipt.json").read_bytes())
    else:
        raw,_,meta=fetch();source=receipt(raw,meta,"live_WDI_API")
    execute(raw,source,a.out);audit(a.out)
    dump(a.out/"environment.json",{"python":platform.python_version(),"platform":platform.system(),"machine":platform.machine(),"packages":dict(sorted((d.metadata["Name"],d.version) for d in distributions() if d.metadata["Name"]))})
    if a.replay:
        for f in ["observations.csv","model_panel.csv","coverage.csv","validation_predictions.csv","test_predictions.csv","summary.json"]:
            require((a.replay/f).read_bytes()==(a.out/f).read_bytes(),"Frozen input replay mismatch: "+f)
        print("R7B FROZEN INPUT EXACT NUMERICAL REPLAY: PASS")
    print(json.dumps(decode((a.out/"summary.json").read_bytes())["test"],indent=2))
if __name__=="__main__":main()
