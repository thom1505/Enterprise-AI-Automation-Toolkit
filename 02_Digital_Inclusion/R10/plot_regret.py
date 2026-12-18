"""Render the selected-method figure from the complete decision_regret.csv."""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

def plot(source,out):
    with source.open(newline="",encoding="utf-8") as f:
        rows={(r["design"],r["method"]):float(r["worst_regret"]) for r in csv.DictReader(f)}
    ds=["caribbean_rolling","caribbean_loco"]
    methods=["gompertz_trend","local_drift","fixed_ridge"]
    labels=["Gompertz trend","Local drift","Fixed ridge"]
    fig,ax=plt.subplots(figsize=(8,3.8),layout="constrained")
    colors=["#087e82","#557896"]
    for i,d in enumerate(ds):
        y=[k+(i-.5)*.32 for k in range(3)]
        vals=[rows[d,m] for m in methods]
        bars=ax.barh(y,vals,height=.29,color=colors[i],label=["Rolling origin","Country holdout"][i])
        ax.bar_label(bars,fmt="%.3f",padding=4,fontsize=10)
    ax.set_yticks(range(3),labels)
    ax.invert_yaxis()
    ax.set_xlim(0,.53)
    ax.xaxis.set_major_locator(MultipleLocator(.1))
    ax.grid(axis="x",alpha=.2)
    ax.set_axisbelow(True)
    ax.set_xlabel("Maximum regret across all country-risk weights (percentage points)")
    ax.legend(loc="upper right",frameon=False,ncol=2,fontsize=9)
    for side in ("top","right","left"): ax.spines[side].set_visible(False)
    ax.tick_params(axis="y",length=0)
    fig.savefig(out,dpi=160,facecolor="white")
    plt.close(fig)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    plot(a.source,a.out)
