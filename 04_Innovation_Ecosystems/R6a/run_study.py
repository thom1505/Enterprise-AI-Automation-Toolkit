"""Run deterministic R6a study. No internet needed; all inputs frozen."""
import argparse,copy,csv,itertools,json,random,statistics
from pathlib import Path
from bridgewell_innovation import *
from bridgewell_innovation.model import score
ROOT=Path(__file__).resolve().parent

def oracle(d,w,budget,days,minimum):
    # Independent combination enumeration; directly sum fields and compare explicit tie-breaks.
    best=None;key=None
    for size in range(len(d["items"])+1):
        for batch in itertools.combinations(d["items"],size):
            ids=sorted(x["id"] for x in batch)
            if any(dep not in ids for x in batch for dep in x["requires"]):continue
            c=sum(x["cost"] for x in batch);t=sum(x["days"] for x in batch);v=[sum(x["low"][k] for x in batch) for k in range(7)]
            if c>budget or t>days or v[5]<minimum:continue
            k=(-sum(v[j]*w[j] for j in range(7)),c,t,ids)
            if key is None or k<key:key=k;best=ids
    return best

def study(out):
    d=load_portfolio(ROOT/"data/portfolio.json")
    ranks=read_rankings(ROOT/"data/gii2026.csv");stake=read_stakeholders(ROOT/"data/stakeholders.csv")
    plans=enumerate_plans(d)
    rng=random.Random(260618);rows=[]
    for i in range(1000):
        # Each trial changes resource/score assumptions, not observed organizations.
        case=copy.deepcopy(d)
        for x in case["items"]:
            x["cost"]=max(1,x["cost"]+rng.randint(-5,5))
            x["days"]=max(1,x["days"]+rng.randint(-3,3))
            x["low"]=[max(0,v+rng.randint(-1,1)) for v in x["low"]]
            x["central"]=[max(l,c+rng.randint(-1,1)) for l,c in zip(x["low"],x["central"])]
        w=list(d["profiles"].values())[rng.randrange(3)]
        budget=rng.randrange(20,141);days=rng.randrange(12,71);floor=rng.choice([0,0,2,4,6])
        combos=enumerate_plans(case)
        best=choose(combos,w,budget,days,floor);g=greedy(case,w,budget,days,floor)
        central=choose(combos,w,budget,days,floor,"central")
        l=score(best,w,"low") if best is not None else None
        gl=score(g,w,"low") if g is not None else None
        cl=score(central,w,"low") if central is not None else None
        if g is not None:assert best is not None and l>=gl
        if central is not None:assert best is not None and l>=cl
        if i<100:assert (best["ids"] if best is not None else None)==oracle(case,w,budget,days,floor)
        rows.append({"case":i+1,"budget":budget,"days":days,"community_floor":floor,"exact_low":l,"greedy_low":gl,"central_choice_low":cl})
    feasible=[r for r in rows if r["exact_low"] is not None]
    both=[r for r in feasible if r["greedy_low"] is not None]
    stats={"trials":len(rows),"exact_feasible":len(feasible),"exact_infeasible":len(rows)-len(feasible),"greedy_feasible":len(both),"recovered_by_exact":len(feasible)-len(both),"both_improved":sum(r["exact_low"]>r["greedy_low"] for r in both),"both_tied":sum(r["exact_low"]==r["greedy_low"] for r in both),"both_lower":sum(r["exact_low"]<r["greedy_low"] for r in both),"mean_gain_both":round(statistics.mean(r["exact_low"]-r["greedy_low"] for r in both),4),"max_gain_both":max(r["exact_low"]-r["greedy_low"] for r in both),"robust_strict_gain_vs_central":sum(r["exact_low"]>r["central_choice_low"] for r in feasible),"oracle_checks":100}
    vectors=[]
    for profile,w in d["profiles"].items():
        for budget in (0,40,70,100,140):
            for days in (0,24,36,60):
                for floor in (0,3,6):
                    for objective in ("low","central"):
                        x=choose(plans,w,budget,days,floor,objective)
                        vectors.append({"profile":profile,"budget":budget,"days":days,"floor":floor,"objective":objective,"ids":None if x is None else x["ids"]})
    default=choose(plans,d["profiles"]["balanced"],70,36,3)
    summary={"status":"PUBLIC_DESK_RESEARCH_PLUS_SYNTHETIC_EXERCISE","seed":260618,"rankings":ranks,"stakeholders":stake,"profiles":d["profiles"],"dimensions":d["dimensions"],"items":d["items"],"plans":plans,"statistics":stats,"default":default,"parity_vectors":vectors}
    out.mkdir(parents=True,exist_ok=True)
    (out/"summary.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    with (out/"randomized_cases.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n");w.writeheader();w.writerows(rows)
    report="# R6a | Evidence-aware innovation ecosystem research\n\n## Published WIPO GII 2026 selected Caribbean observations\n\n"
    report+="| Economy | Overall | Inputs | Outputs | Output minus input rank |\n|---|---:|---:|---:|---:|\n"
    for x in ranks:report+=f'| {x["economy"]} | {x["overall"]} | {x["input"]} | {x["output"]} | {x["rank_difference"]:+d} |\n'
    report+="\nRank differences are ordinal descriptive comparisons, not efficiency or causal estimates. Four selected economies, not a complete region. Six desk-identified candidates cover six stakeholder groups; none contacted.\n\n## Synthetic portfolio software study\n\n"
    report+=f'- {len(plans)} dependency-closed portfolios of the 1,024 subsets of ten fictional interventions.\n'
    for k,v in stats.items():report+=f"- {k.replace('_',' ')}: {v}\n"
    report+=f'- Default (70 illustrative USD thousands, 36 staff-days, community floor 3): {", ".join(default["ids"])}; cost {default["cost"]}; days {default["days"]}; lower utility {score(default,d["profiles"]["balanced"],"low")}.\n'
    report+="\nExact enumeration maximizes additive lower-bound planning points at fixed weights, under the model constraints. It cannot establish true returns or effects; uncertainty intervals are authored, not statistical. Greedy is a deliberately simple feasible sequential comparator. No evidence that the toy scores describe actual institutions. No interviews, country-profile validation or live deployment completed. See PROTOCOL.md and data/SOURCES.md.\n"
    (out/"REPORT.md").write_text(report,encoding="utf-8")
    print(report)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=ROOT/"results");a=p.parse_args();study(a.output)
