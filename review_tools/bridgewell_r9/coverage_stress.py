"""Exploratory coverage and country-weight sensitivity; no refit or equity claim."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

METHODS=["persistence","local_drift","mean_change","damped_drift","nested_damped_drift","logit_trend","gompertz_trend","fixed_ridge","nested_scaled_ridge","fixed_rf","nested_rf"]
CAR="ATG BHS BLZ BRB DMA GRD GUY HTI JAM KNA LCA SUR TTO VCT".split()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def load(results,raw):
    expected=set("country_metrics.csv coverage.csv folds.csv metrics.csv nested_tuning.csv predictions.csv summary.json training_refit.csv uncertainty.csv year_metrics.csv".split())
    manifest=read(results/"output_manifest.json")
    need(len(manifest)==10 and {e["file"] for e in manifest}==expected,"Manifest inventory")
    for e in manifest:
        f=results/e["file"]
        need(f.stat().st_size==e["bytes"] and sha(f)==e["sha256"],"Manifest mismatch: "+e["file"])
    need(sha(raw)=="bdb516c37bed7739b2c80e810bc8bdd897dc732fe74d5f9ca2f25fdc25dbc0dc","Unexpected frozen raw source")
    meta,rows=read(raw);grid={(r["countryiso3code"],int(r["date"])):r["value"] for r in rows}
    need(len(grid)==len(rows)==350 and set(grid)=={(c,y) for c in CAR for y in range(2000,2025)} and all(r["indicator"]["id"]=="IT.NET.USER.ZS" for r in rows),"Raw grid mismatch")
    eligible={(c,y) for c in CAR for y in range(2016,2025) if all(grid[(c,y-k)] is not None for k in range(4))}
    p=pd.read_csv(results/"predictions.csv");m=pd.read_csv(results/"metrics.csv")
    need(len(p)==2574 and len(eligible)==117 and set(p.design)=={"caribbean_rolling","caribbean_loco"} and not p.duplicated(["design","iso3","year","method"]).any(),"Prediction inventory")
    need(np.allclose(p.prediction-p.actual,p.error,rtol=0,atol=1e-9) and np.allclose(abs(p.error),p.absolute_error,rtol=0,atol=1e-9),"Error arithmetic")
    for d,g in p.groupby("design"):
        need(set(g.method)==set(METHODS) and set(zip(g.iso3,g.year))==eligible and g.groupby(["iso3","year"]).size().eq(11).all(),"Matched coverage")
    for r in p.itertuples():
        need(abs(r.actual-grid[r.iso3,r.year])<1e-9,"Raw target mismatch")
    p["lag1"]=[grid[c,y-1] for c,y in zip(p.iso3,p.year)]
    # Band definition uses the preceding observed rate: available input, not the target.
    p["prior_band"]=pd.cut(p.lag1,[-np.inf,50,80,np.inf],right=False,labels=["Below 50%","50 to <80%","80% or above"])
    need(p.prior_band.notna().all(),"Prior band missing")
    return p,m,grid
def analyze(p,m,grid):
    C=p.groupby(["design","method","iso3"],as_index=False).agg(n=("error","size"),mae=("absolute_error","mean"),max_abs=("absolute_error","max"),bias=("error","mean"))
    Q=C.groupby(["design","method"],as_index=False).agg(countries=("iso3","size"),macro_mae=("mae","mean"),worst_country_mae=("mae","max"),median_country_mae=("mae","median"))
    Q=Q.merge(m[["design","method","mae"]],validate="one_to_one").rename(columns={"mae":"micro_mae"})
    old=Q.merge(m[["design","method","macro_country_mae"]],validate="one_to_one")
    need(np.allclose(old.macro_mae,old.macro_country_mae,rtol=0,atol=1e-10),"Macro MAE parity")
    Q["worst_country"]=[",".join(sorted(C[(C.design==r.design)&(C.method==r.method)&np.isclose(C.mae,r.worst_country_mae,rtol=0,atol=1e-12)].iso3)) for r in Q.itertuples()]
    W=[]
    for d,g in C.groupby("design"):
        pivot=g.pivot(index="iso3",columns="method",values="mae")
        for method in METHODS:
            z=pivot[method]-pivot.local_drift
            W.append(dict(design=d,method=method,countries=len(z),wins=int((z<-1e-10).sum()),ties=int((abs(z)<=1e-10).sum()),losses=int((z>1e-10).sum()),best_country_delta=z.min(),worst_country_delta=z.max()))
    W=pd.DataFrame(W)
    S=p.groupby(["design","method","prior_band"],observed=True,as_index=False).agg(n=("error","size"),countries=("iso3","nunique"),mae=("absolute_error","mean"),bias=("error","mean"),large_error_rate=("absolute_error",lambda x: float((x>5).mean())))
    V=[]
    for c in CAR:
        n=sum(all(grid[c,y-j] is not None for j in range(4)) for y in range(2016,2025))
        V.append(dict(iso3=c,scheduled=9,eligible=n,missing=9-n,coverage=n/9))
    V=pd.DataFrame(V)
    need(V.eligible.sum()==117 and V.scheduled.sum()==126,"Coverage counts")
    # Convex mixture between equal-country and worst-country MAE; analytical stress scenario, not an actual policy weight.
    R=[]
    for r in Q.itertuples():
        for a in [0,.25,.5,.75,1]:
            R.append(dict(design=r.design,method=r.method,worst_country_weight=a,score=(1-a)*r.macro_mae+a*r.worst_country_mae))
    R=pd.DataFrame(R)
    need(W[["wins","ties","losses"]].sum(axis=1).eq(W.countries).all(),"Country comparison counts")
    need(S.groupby(["design","method"]).n.sum().eq(117).all(),"Band counts")
    need((Q.worst_country_mae>=Q.macro_mae-1e-12).all(),"Invalid worst-country error")
    return C,Q,W,S,V,R
def envelope(Q):
    """Find exact lower-envelope intervals across every affine score."""
    rows=[]
    for d,g in Q.groupby("design"):
        lines=list(g.itertuples())
        edges={0.,1.}
        for a in lines:
            for b in lines:
                den=(a.worst_country_mae-a.macro_mae)-(b.worst_country_mae-b.macro_mae)
                if abs(den)>1e-12:
                    x=(b.macro_mae-a.macro_mae)/den
                    if 0<x<1:edges.add(x)
        edges=sorted(edges);groups=[]
        for lo,hi in zip(edges,edges[1:]):
            x=(lo+hi)/2
            scores=(1-x)*g.macro_mae+x*g.worst_country_mae
            winner=";".join(sorted(g.loc[np.isclose(scores,scores.min(),atol=1e-12,rtol=0),"method"]))
            if groups and groups[-1][2]==winner:
                groups[-1]=(groups[-1][0],hi,winner)
            else:groups.append((lo,hi,winner))
        for lo,hi,winner in groups:rows.append(dict(design=d,weight_from=lo,weight_to=hi,interior_minimizer=winner))
    return pd.DataFrame(rows)
def main(results,raw,out):
    p,m,grid=load(results,raw);C,Q,W,S,V,R=analyze(p,m,grid)
    out.mkdir(parents=True,exist_ok=False)
    for f,n in [(C,"country_errors"),(Q,"country_weight_metrics"),(W,"country_paired_comparison"),(S,"prior_access_bands"),(V,"coverage_by_country"),(R,"worst_country_weight_sensitivity")]:f.to_csv(out/(n+".csv"),index=False)
    E=envelope(Q);E.to_csv(out/"exact_weight_envelope.csv",index=False)
    choices=["local_drift","damped_drift","fixed_ridge","fixed_rf","persistence"]
    labels={"local_drift":"Local drift","damped_drift":"Fixed damped drift","fixed_ridge":"Fixed ridge","fixed_rf":"Fixed forest","persistence":"Persistence"}
    colors=["#087e82","#687a3a","#416b96","#9d6d42","#8d7ca0"]
    plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.labelcolor":"#15334b","text.color":"#15334b"})
    fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout="constrained")
    for ax,d in zip(axes,["caribbean_rolling","caribbean_loco"]):
        g=R[R.design==d]
        for meth,col in zip(choices,colors):
            z=g[g.method==meth];ax.plot(z.worst_country_weight,z.score,marker="o",label=labels[meth],color=col)
        ax.set(title="Rolling origin" if d.endswith("rolling") else "Country holdout",xlabel="Weight on worst-country MAE",ylabel="Illustrative loss (percentage points)",xticks=[0,.25,.5,.75,1]);ax.grid(alpha=.2)
    axes[-1].legend(frameon=False,fontsize=9);fig.savefig(out/"country_weight_sensitivity.png",dpi=170);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout="constrained",sharey=True)
    for ax,d in zip(axes,["caribbean_rolling","caribbean_loco"]):
        for i,(meth,col) in enumerate(zip(choices,colors)):
            z=S[(S.design==d)&(S.method==meth)];ax.bar(np.arange(len(z))+(i-2)*.16,z.mae,width=.15,label=labels[meth],color=col)
        z=S[(S.design==d)&(S.method=="local_drift")]
        ax.set(title="Rolling origin" if d.endswith("rolling") else "Country holdout",xticks=np.arange(len(z)),xticklabels=[str(a)+"\n(n="+str(n)+")" for a,n in zip(z.prior_band,z.n)],ylabel="MAE (percentage points)",xlabel="Previous-year internet-use band");ax.grid(axis="y",alpha=.2)
    axes[-1].legend(frameon=False,fontsize=9);fig.savefig(out/"prior_access_bands.png",dpi=170);plt.close(fig)
    summary={"status":"EXPLORATORY_CARIBBEAN_ONLY","prediction_records":len(p),"eligible_country_years_per_design":117,"scheduled_country_years_per_design":126,"coverage":117/126,"country_comparisons":len(W),"weight_scenarios":len(R),"band_comparisons":len(S),"source_manifest_sha256":sha(results/"output_manifest.json"),"limitations":"Existing matched retrospective errors, post-hoc scenarios, no population weighting, no household or subgroup equity measure, no independent Pacific evidence."}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(Q.sort_values(["design","macro_mae"]).to_string(index=False))
    print("Winners by weight:")
    print(R.sort_values("score").groupby(["design","worst_country_weight"],as_index=False).first().to_string(index=False))
    print("Band sample counts",S[S.method=="local_drift"][["design","prior_band","n","countries"]].to_string(index=False))
    print(json.dumps(summary,indent=2))
if __name__=="__main__":
    a=argparse.ArgumentParser()
    for x in ("results","raw","out"):a.add_argument("--"+x,type=Path,required=True)
    v=a.parse_args();main(v.results,v.raw,v.out)
