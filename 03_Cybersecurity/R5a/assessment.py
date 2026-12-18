"""Bridgewell R5a: illustrative, evidence-aware programme assessment."""
import argparse
import csv
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
FUNCTIONS=("Govern","Identify","Protect","Detect","Respond","Recover")
PILLARS=("Legal","Technical","Organizational","Capacity development","Cooperation")
LEVELS={0:"Absent in supplied evidence",1:"Designed or planned",2:"Partially implemented",3:"Implemented with test evidence",None:"Unknown / not reviewed"}

def require(condition,message):
    if not condition: raise ValueError(message)

def load(path): return json.loads(Path(path).read_text(encoding="utf-8-sig"))

def assess(catalog,scenario,budget=24):
    require(type(budget) is int and budget>=0,"Invalid person-day capacity")
    require(scenario.get("classification")=="SYNTHETIC","Public demonstrator accepts synthetic cases only")
    require(len(catalog)==18 and len({c["id"] for c in catalog})==18,"Catalog must contain 18 unique controls")
    require(all(sum(c["function"]==f for c in catalog)==3 for f in FUNCTIONS),"Catalog function coverage")
    for c in catalog:
        require(c["pillar"] in PILLARS and type(c["impact"]) is int and 1<=c["impact"]<=5 and type(c["person_days"]) is int and c["person_days"]>0 and c["target"]==3,"Invalid catalog")
    entries=scenario["observations"]
    require(len(entries)==18 and {e["control_id"] for e in entries}=={c["id"] for c in catalog},"Missing or duplicate assessments")
    entries={e["control_id"]:e for e in entries}
    rows=[]
    for c in catalog:
        e=entries[c["id"]];level=e["level"]
        require(level is None or (type(level) is int and 0<=level<=3),"Invalid ordinal level")
        require(isinstance(e["evidence_note"],str) and bool(e["evidence_note"].strip()),"Evidence note required")
        require((level is None and e["evidence_ref"] is None) or (level is not None and isinstance(e["evidence_ref"],str) and e["evidence_ref"].startswith("FIXTURE-")),"Fictional evidence reference required for scored rows")
        gap=None if level is None else c["target"]-level
        priority=None if gap is None else gap*c["impact"]
        rows.append(dict(**c,level=level,status="Unknown" if level is None else "Target met" if gap==0 else "Gap",gap=gap,priority=priority,evidence_ref=e["evidence_ref"],evidence_note=e["evidence_note"]))
    known=[r for r in rows if r["level"] is not None]
    gaps=[r for r in rows if r["status"]=="Gap"]
    unknown=sorted([r for r in rows if r["status"]=="Unknown"],key=lambda r:(-r["impact"],r["id"]))
    ranked=sorted(gaps,key=lambda r:(-r["priority"],-r["impact"],r["id"]))
    # Transparent greedy scenario; reserve one person-day for each unknown first.
    remaining=budget;plan=[]
    for r in unknown:
        if remaining>=1:
            plan.append(dict(id=r["id"],kind="Evidence collection",person_days=1,owner=r["owner"],action="Obtain and review authorized evidence; do not infer absence."))
            remaining-=1
    for r in ranked:
        d=r["person_days"]
        if d<=remaining:
            plan.append(dict(id=r["id"],kind="Gap remediation",person_days=d,owner=r["owner"],action=r["action"]))
            remaining-=d
    def summary(rs):
        k=[r for r in rs if r["level"] is not None]
        return dict(controls=len(rs),known=len(k),unknown=len(rs)-len(k),target_met=sum(r["status"]=="Target met" for r in rs),gaps=sum(r["status"]=="Gap" for r in rs),ordinal_mean=None if not k else round(sum(r["level"] for r in k)/len(k),6))
    return dict(id=scenario["id"],name=scenario["name"],classification="SYNTHETIC",budget_person_days=budget,totals=summary(rows),
        functions={f:summary([r for r in rows if r["function"]==f]) for f in FUNCTIONS},
        pillars={p:summary([r for r in rows if r["pillar"]==p]) for p in PILLARS},
        controls=rows,plan=plan,allocated_person_days=budget-remaining,unallocated_person_days=remaining,
        unscheduled=[r["id"] for r in unknown+ranked if r["id"] not in {p["id"] for p in plan}])

def run(output):
    catalog,scenarios=load(ROOT/"catalog.json"),load(ROOT/"scenarios.json")
    result=dict(phase="R5a",classification="SYNTHETIC_SOFTWARE_DEMONSTRATION",method="Bridgewell authored ordinal rubric; no official NIST or ITU rating",scenarios=[assess(catalog,s) for s in scenarios])
    output.mkdir(parents=True,exist_ok=True)
    (output/"summary.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    with (output/"action_plan.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["scenario","id","kind","person_days","owner","action"]);w.writeheader()
        for s in result["scenarios"]:
            for p in s["plan"]:w.writerow(dict(scenario=s["id"],**p))
    lines=["# R5a | Cybersecurity programme assessment","",
        "Three fictional institutional scenarios, each with 18 controls. No actual cybersecurity assessments or certification claims.","",
        "| Scenario | Known | Unknown | Target met | Gaps | Assigned planning days / 24 | Unscheduled items |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for s in result["scenarios"]:
        t=s["totals"];lines.append(f"| {s['id']} | {t['known']} | {t['unknown']} | {t['target_met']} | {t['gaps']} | {s['allocated_person_days']} | {len(s['unscheduled'])} |")
    lines+=["","Unknowns stay unscored. The ordinal mean is a descriptive arithmetic summary of known fixture levels, not a validated maturity score. Priority = impact (1–5) × gap (0–3). A greedy illustrative capacity allocation reserves one day per unknown when possible, then schedules gaps by priority. It is not an optimized, costed, sequenced or approved implementation plan.","","See PROTOCOL.md and CONSULTANCY_TOOLKIT.md for validation and delivery conditions.",""]
    (output/"REPORT.md").write_text("\n".join(lines),encoding="utf-8")
    print("\n".join(lines))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();run(a.output)
