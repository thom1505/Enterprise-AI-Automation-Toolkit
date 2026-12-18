"""R10: independent implementation of saved-prediction checks, not independent peer review.
Python standard library only. No network, refits, or modification of source artifacts.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import statistics as st
from collections import defaultdict
from pathlib import Path

BASE = "3a86bbcb593dd27b56d5fcfff112bfbbb0a3d607"
METHODS = set("persistence local_drift mean_change damped_drift nested_damped_drift logit_trend gompertz_trend fixed_ridge nested_scaled_ridge fixed_rf nested_rf".split())
DESIGNS = {"caribbean_rolling": "caribbean", "caribbean_loco": "caribbean", "pacific_transfer": "pacific"}
COUNTS = {"caribbean": 117, "pacific": 70}
COUNTRIES = {"caribbean": set("ATG BHS BLZ BRB DMA GRD GUY HTI JAM KNA LCA SUR TTO VCT".split()),
             "pacific": set("FSM FJI KIR MHL NRU PLW PNG WSM SLB TLS TON TUV VUT".split())}
MANIFEST_SHA = "111b9d6959524750c412c412855c51819b41c955fde540eae3b1074278bce998"
RAW_SHA = {"caribbean": "bdb516c37bed7739b2c80e810bc8bdd897dc732fe74d5f9ca2f25fdc25dbc0dc",
           "pacific": "f5dee7fe1d59f508fdd7ce0fce8e599c1451d123a8c0bb9e6f97fd9177362781"}
FILES = set("country_metrics.csv coverage.csv folds.csv metrics.csv nested_tuning.csv predictions.csv summary.json training_refit.csv uncertainty.csv year_metrics.csv".split())
TOL = 1e-8

def need(ok, message):
    if not ok:
        raise ValueError(message)

def near(x, y, label):
    x, y = float(x), float(y)
    need(math.isfinite(x) and math.isfinite(y) and abs(x-y)<=TOL, f"{label}: {x} != {y}")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        need(reader.fieldnames and len(set(reader.fieldnames))==len(reader.fieldnames), f"Duplicate or missing columns: {path}")
        result = list(reader)
    need(all(None not in row and None not in row.values() for row in result), f"Malformed CSV: {path}")
    return result

def group(rows, *fields):
    result = defaultdict(list)
    for row in rows:
        result[tuple(row[field] for field in fields)].append(row)
    return result

def unique(rows, *fields):
    result = group(rows, *fields)
    need(all(len(v)==1 for v in result.values()), f"Duplicate key: {fields}")
    return {key: value[0] for key, value in result.items()}

def match_keys(rows, fields, expected):
    indexed = unique(rows, *fields)
    need(set(indexed)==set(expected), f"Missing or extra keys: {fields}")
    return indexed

def verify_manifest(results):
    path = results/"output_manifest.json"
    need(sha(path)==MANIFEST_SHA, "Frozen manifest hash mismatch")
    entries = json.loads(path.read_text(encoding="utf-8-sig"))
    need(len(entries)==len(FILES) and {r["file"] for r in entries}==FILES, "Manifest inventory mismatch")
    for r in entries:
        p = results/r["file"]
        need(p.stat().st_size==r["bytes"] and sha(p)==r["sha256"], f"Manifest mismatch: {p.name}")
    return len(entries)

def read_grid(path, region):
    need(sha(path)==RAW_SHA[region], f"Frozen raw hash mismatch: {region}")
    _, rows = json.loads(path.read_text(encoding="utf-8-sig"))
    grid = {}
    for r in rows:
        key = (r["countryiso3code"], int(r["date"]))
        value = r["value"]
        need(key not in grid and r["indicator"]["id"]=="IT.NET.USER.ZS", f"Raw record mismatch: {key}")
        need(value is None or (isinstance(value, (int,float)) and math.isfinite(value) and 0<=value<=100), f"Raw value out of range: {key}")
        grid[key] = value
    need(set(grid)==set(itertools.product(COUNTRIES[region],range(2000,2025))), f"Raw grid mismatch: {region}")
    return grid

def eligible(grid):
    return {(c,y) for c,y in grid if 2016<=y<=2024 and all(grid.get((c,y-j)) is not None for j in range(4))}

def validate_predictions(rows, grids):
    expect = {region: eligible(grid) for region,grid in grids.items()}
    for region,keys in expect.items():
        need(len(keys)==COUNTS[region], f"Eligibility mismatch: {region}")
    keys = {(d,c,str(y),m) for d,region in DESIGNS.items() for c,y in expect[region] for m in METHODS}
    index = match_keys(rows, ("design","iso3","year","method"), keys)
    for (d,c,y,m),r in index.items():
        grid = grids[DESIGNS[d]]
        actual,pred = float(r["actual"]),float(r["prediction"])
        need(math.isfinite(pred) and 0<=pred<=100, "Prediction out of range")
        near(actual,grid[c,int(y)],"Actual versus raw target")
        near(r["error"],pred-actual,"Signed error")
        near(r["absolute_error"],abs(pred-actual),"Absolute error")
        if m=="persistence":
            near(pred,grid[c,int(y)-1],"Persistence")
        elif m=="local_drift":
            near(pred,max(0,min(100,2*grid[c,int(y)-1]-grid[c,int(y)-2])),"Local drift")
        r["actual"],r["prediction"],r["error"],r["absolute_error"]=actual,pred,pred-actual,abs(pred-actual)
        r["lag1"]=grid[c,int(y)-1]
    return expect

def quantile(values,q):
    items=sorted(values)
    position=(len(items)-1)*q
    i=int(position)
    return items[i]+(position-i)*(items[min(i+1,len(items)-1)]-items[i])

def performance(rows):
    abs_errors=[r["absolute_error"] for r in rows]
    by_country=group(rows,"iso3")
    country={c[0]:st.mean(r["absolute_error"] for r in rr) for c,rr in by_country.items()}
    return {"n":len(rows),"countries":len(country),"mae":st.mean(abs_errors),
            "rmse":math.sqrt(st.mean(e*e for e in abs_errors)),
            "bias":st.mean(r["error"] for r in rows),"p90_abs":quantile(abs_errors,.9),
            "max_abs":max(abs_errors),"macro_country_mae":st.mean(country.values())}, country

def threshold(rows,t):
    tp=sum(r["actual"]>=t and r["prediction"]>=t for r in rows)
    tn=sum(r["actual"]<t and r["prediction"]<t for r in rows)
    fp=sum(r["actual"]<t and r["prediction"]>=t for r in rows)
    fn=sum(r["actual"]>=t and r["prediction"]<t for r in rows)
    return dict(n=len(rows),tp=tp,tn=tn,fp=fp,fn=fn,misclassified=fp+fn,
                misclassification_rate=(fp+fn)/len(rows),actual_below=tn+fp,actual_at_or_above=tp+fn,
                false_above_rate=fp/(tn+fp) if tn+fp else None,false_below_rate=fn/(tp+fn) if tp+fn else None)

def compare(row, expected, label):
    for key,value in expected.items():
        if value is None:
            need(row[key]=="" or row[key].lower()=="nan",f"{label}/{key}: expected absent")
        elif isinstance(value,str):
            need(row[key]==value,f"{label}/{key}: string mismatch")
        else:
            near(row[key],value,f"{label}/{key}")

def regret_rows(costs):
    """Worst regret over w in [0,1], where loss(w) is affine in w.
    Regret is convex as the max of affine differences, so endpoints suffice.
    """
    low=min(a for a,b in costs.values())
    high=min(b for a,b in costs.values())
    return [{"method":m,"regret_equal_country":a-low,"regret_worst_country":b-high,
             "worst_regret":max(a-low,b-high)} for m,(a,b) in sorted(costs.items())]

def audit(repo):
    root=repo/"02_Digital_Inclusion"
    res=root/"R8_1/results"
    checked=verify_manifest(res)
    grids={"caribbean":read_grid(root/"R7c/r7b_snapshot/results/raw_wdi.json","caribbean"),
           "pacific":read_grid(root/"R8_1/source/external_raw_wdi.json","pacific")}
    rows=read_csv(res/"predictions.csv")
    expected=validate_predictions(rows,grids)
    cov=match_keys(read_csv(res/"coverage.csv"),("region","iso3","year"),
        {(region,c,str(y)) for region,g in grids.items() for c,y in g if 2016<=y<=2024})
    for (region,c,y),r in cov.items():
        need(r["eligible"]==str((c,int(y)) in expected[region]),"Eligibility flag mismatch")
        missing=[str(int(y)-j) for j in range(4) if grids[region].get((c,int(y)-j)) is None]
        # Compare exact missing-year set, independent of source list order.
        got=set(r["missing_years"].replace(","," ").replace(";"," ").split())
        need(got==set(missing),"Missing-year detail mismatch")
    groups=group(rows,"design","method")
    metrics=match_keys(read_csv(res/"metrics.csv"),("design","method"),groups)
    country_metrics={}
    band_metrics={}
    for key,rr in groups.items():
        perf,by_country=performance(rr)
        compare(metrics[key],perf,"Performance "+str(key))
        if key[0].startswith("caribbean"):
            country_metrics[key]=dict(countries=len(by_country),macro_mae=st.mean(by_country.values()),
                worst_country_mae=max(by_country.values()),median_country_mae=st.median(by_country.values()),
                micro_mae=perf["mae"],worst_country=",".join(sorted(c for c,v in by_country.items() if abs(v-max(by_country.values()))<=1e-12)))
            for label in ("Below 50%","50 to <80%","80% or above"):
                z=[r for r in rr if ("Below 50%" if r["lag1"]<50 else "50 to <80%" if r["lag1"]<80 else "80% or above")==label]
                need(z,"Unexpected empty historical access band")
                band_metrics[key+(label,)]=dict(n=len(z),countries=len({r["iso3"] for r in z}),
                    mae=st.mean(r["absolute_error"] for r in z),bias=st.mean(r["error"] for r in z),
                    large_error_rate=sum(r["absolute_error"]>5 for r in z)/len(z))
    policy=root/"R9"
    loss=match_keys(read_csv(policy/"asymmetric_loss.csv"),("design","method","over_cost","under_cost"),
        {k+(str(a),str(b)) for k in groups for a,b in [(1,1),(2,1),(5,1),(1,2),(1,5)]})
    for (d,m,a,b),r in loss.items():
        rr=groups[d,m]
        compare(r,dict(n=len(rr),mean_loss=st.mean(float(a)*max(x["error"],0)+float(b)*max(-x["error"],0) for x in rr)),"Asymmetric loss")
    exceed=match_keys(read_csv(policy/"error_exceedance.csv"),("design","method","tolerance_pp"),
        {k+(str(t),) for k in groups for t in [1,2,5,10]})
    for (d,m,t),r in exceed.items():
        rr=groups[d,m]
        n=sum(x["absolute_error"]>float(t) for x in rr)
        compare(r,dict(n=len(rr),exceed_count=n,exceed_rate=n/len(rr)),"Error exceedance")
    thresholds=match_keys(read_csv(policy/"threshold_disagreement.csv"),("design","method","threshold_pct"),
        {k+(str(t),) for k in groups for t in [70,80,90]})
    for (d,m,t),r in thresholds.items():
        compare(r,threshold(groups[d,m],float(t)),"Threshold")
    om=read_csv(policy/"cluster_omission.csv")
    by_design=group(rows,"design")
    omkeys={(d,axis,v) for (d,),rr in by_design.items() for axis in ("iso3","year") for v in {r[axis] for r in rr}}
    omitted=match_keys(om,("design","omitted_axis","omitted_value"),omkeys)
    for (d,axis,v),r in omitted.items():
        drift=[x["absolute_error"] for x in groups[d,"local_drift"] if x[axis]!=v]
        ridge=[x["absolute_error"] for x in groups[d,"fixed_ridge"] if x[axis]!=v]
        need(len(drift)==len(ridge)>0,"Omission coverage")
        compare(r,dict(remaining_country_years=len(drift),ridge_minus_drift_mae=st.mean(ridge)-st.mean(drift)),"Cluster omission")
    rr=root/"R9_2"
    cm=match_keys(read_csv(rr/"country_weight_metrics.csv"),("design","method"),country_metrics)
    for k,v in country_metrics.items():
        compare(cm[k],v,"Country-weight metrics")
    bm=match_keys(read_csv(rr/"prior_access_bands.csv"),("design","method","prior_band"),band_metrics)
    for k,v in band_metrics.items():
        compare(bm[k],v,"Prior-access band")
    ws=match_keys(read_csv(rr/"worst_country_weight_sensitivity.csv"),("design","method","worst_country_weight"),
        {k+(w,) for k in country_metrics for w in ["0.0","0.25","0.5","0.75","1.0"]})
    for (d,m,w),r in ws.items():
        a=float(w); q=country_metrics[d,m]
        compare(r,dict(score=(1-a)*q["macro_mae"]+a*q["worst_country_mae"]),"Country scenario")
    regrets=[]
    for d in ("caribbean_rolling","caribbean_loco"):
        costs={m:(v["macro_mae"],v["worst_country_mae"]) for (dd,m),v in country_metrics.items() if d==dd}
        for r in regret_rows(costs):
            regrets.append(dict(design=d,**r))
    report={"status":"PASS","source_commit":BASE,"scope":"Saved prediction, raw target, selected baseline and policy-table reconstruction; no model refit or human review.",
            "manifest_files_verified":checked,"raw_cells":{k:len(v) for k,v in grids.items()},
            "prediction_records":len(rows),"eligible_country_years":{k:len(v) for k,v in expected.items()},
            "metrics_rows":len(metrics),"coverage_rows":len(cov),
            "asymmetric_rows":len(loss),"exceedance_rows":len(exceed),"threshold_rows":len(thresholds),
            "cluster_omission_rows":len(omitted),"country_weight_rows":len(cm),"prior_band_rows":len(bm),
            "country_scenario_rows":len(ws),"regret_rows":len(regrets),"absolute_tolerance":TOL,
            "independent_human_review":False,"prospective_validation":False}
    return report,regrets

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path.cwd())
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    report,rows=audit(args.repo.resolve())
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"AUDIT.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    with (args.out/"decision_regret.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(rows)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
