"""R5d seeded calendar feasibility benchmark; no client data."""
import argparse,copy,csv,itertools,json,platform,random,statistics,time
from pathlib import Path
from scheduler import *
ROOT=Path(__file__).resolve().parent
N=1500;ORACLE_N=150;SEED=261219
LIMIT=3000

def independent_oracle(tasks,spec):
    # Exhaustively enumerate absolute start dates, independent of MRV and bit masks.
    spaces=[range(t["release"],t["deadline"]-t["days"]+2) for t in tasks]
    for starts in itertools.product(*spaces):
        starts_by={t["id"]:a for t,a in zip(tasks,starts)}
        ends_by={t["id"]:a+t["days"]-1 for t,a in zip(tasks,starts)}
        if any(ends_by[d]>=starts_by[t["id"]] for t in tasks for d in t["deps"]):continue
        used={r:set() for r in ROLES};valid=True
        for t,a in zip(tasks,starts):
            occupied=set(range(a,a+t["days"]));role=t["role"]
            if occupied&used[role] or occupied&set(spec["absent"][role]):valid=False;break
            used[role].update(occupied)
        if valid:return True
    return False

def random_case(rng,small=False):
    horizon=rng.randint(3,5 if small else 15);n=rng.randint(1,5 if small else 10)
    spec={"start":"2027-01-11","business_days":horizon,"absent":{r:[i for i in range(horizon) if rng.random()<.13] for r in ROLES}}
    tasks=[]
    for i in range(n):
        release=rng.randint(0,min(3,horizon-1))
        deadline=rng.randint(release,horizon-1) if rng.random()<.65 else horizon-1
        deps=sorted(rng.sample([t["id"] for t in tasks],rng.randint(0,min(i,2)))) if i and rng.random()<.35 else []
        tasks.append(dict(id=f"T{i:02}",role=rng.choice(ROLES),days=rng.randint(1,3),deps=deps,release=release,deadline=deadline))
    return tasks,spec

def validate_result(tasks,spec,r):
    for branch in ("list","r5d"):
        x=r[branch]
        if x["status"]=="FEASIBLE":
            if verify_schedule(tasks,spec,x["assignments"]):raise AssertionError("Invalid schedule")
        elif x["assignments"] or x["makespan_business_days"] is not None:raise AssertionError("Improper partial schedule")
    if r["list"]["status"]=="FEASIBLE" and r["r5d"]["status"]!="FEASIBLE":raise AssertionError("Lost feasible baseline")

def diagnostics(tasks,spec):
    dates,_=calendar(spec)
    loads={r:sum(t["days"] for t in tasks if t["role"]==r) for r in ROLES}
    available={r:len(dates)-len(spec["absent"][r]) for r in ROLES}
    return dict(role_load=loads,role_available=available,overloaded=[r for r in ROLES if loads[r]>available[r]],
        impossible_window=[t["id"] for t in tasks if t["days"]>t["deadline"]-t["release"]+1])

def fixed_cases():
    prior=json.loads((ROOT.parent/"R5c/results/summary.json").read_text(encoding="utf-8"))
    plans=[]
    for p in prior["plans"]:
        for variant in ("Normal","Compressed deadline","Technical absence"):
            base={"Lean":12,"Standard":16,"Expanded":22}[p["preset"]]
            horizon={"Lean":7,"Standard":10,"Expanded":14}[p["preset"]] if variant=="Compressed deadline" else base
            absent={r:[] for r in ROLES}
            if variant=="Technical absence":absent["technical"]=list(range(2,min(horizon,7)))
            spec=dict(start="2027-01-11",business_days=horizon,absent=absent)
            tasks=[dict(id=t["id"],role=t["role"],days=t["days"],deps=t["deps"],release=0,deadline=min(4,horizon-1) if t["kind"]=="Evidence collection" else horizon-1) for t in p["selected"]]
            r=schedule(tasks,spec,LIMIT);validate_result(tasks,spec,r);unpruned=schedule(tasks,spec,LIMIT,False);validate_result(tasks,spec,unpruned)
            extension=None
            if r["r5d"]["status"]!="FEASIBLE":
                extended=copy.deepcopy(spec);extended["business_days"]+=5
                evidence_ids={t["id"] for t in p["selected"] if t["kind"]=="Evidence collection"}
                etasks=[dict(t,deadline=t["deadline"] if t["id"] in evidence_ids else extended["business_days"]-1) for t in tasks]
                er=schedule(etasks,extended,LIMIT);validate_result(etasks,extended,er)
                extension=dict(extra_business_days=5,calendar=extended,tasks=etasks,dates=calendar(extended)[0],**er["r5d"])
            plans.append(dict(scenario=p["scenario"],name=p["name"],preset=p["preset"],variant=variant,spec=spec,dates=calendar(spec)[0],extension=extension,
                unpruned_status=unpruned["r5d"]["status"],unpruned_nodes=unpruned["r5d"]["nodes"],tasks=tasks,details=p["selected"],financial_usd=p["metrics"]["usd"],portfolio_days=p["metrics"]["days"],diagnostics=diagnostics(tasks,spec),**r))
    return plans

def probes():
    spec=dict(start="2027-01-11",business_days=8,absent={r:[] for r in ROLES})
    tasks=[dict(id="A",role="technical",days=2,deps=[],release=0,deadline=7),dict(id="B",role="governance",days=2,deps=["A"],release=0,deadline=7)]
    mutations=[
        ("bad_date",lambda t,s:s.update(start="2027-02-30")),
        ("horizon_zero",lambda t,s:s.update(business_days=0)),
        ("horizon_large",lambda t,s:s.update(business_days=61)),
        ("boolean_duration",lambda t,s:t[0].update(days=True)),
        ("duration_zero",lambda t,s:t[0].update(days=0)),
        ("negative_release",lambda t,s:t[0].update(release=-1)),
        ("deadline_outside",lambda t,s:t[0].update(deadline=8)),
        ("release_after_deadline",lambda t,s:t[0].update(release=5,deadline=4)),
        ("duplicate_task",lambda t,s:t[1].update(id="A")),
        ("unknown_role",lambda t,s:t[0].update(role="external")),
        ("missing_dep",lambda t,s:t[0].update(deps=["X"])),
        ("self_dep",lambda t,s:t[0].update(deps=["A"])),
        ("cycle",lambda t,s:t[0].update(deps=["B"])),
        ("duplicate_dep",lambda t,s:t[1].update(deps=["A","A"])),
        ("absence_outside",lambda t,s:s["absent"]["technical"].append(8)),
        ("duplicate_absence",lambda t,s:s["absent"]["technical"].extend([1,1])),
        ("missing_role_calendar",lambda t,s:s["absent"].pop("technical")),
        ("extra_field",lambda t,s:t[0].update(extra="x"))]
    outcomes=[]
    for name,fn in mutations:
        t,s=copy.deepcopy(tasks),copy.deepcopy(spec);fn(t,s)
        try:schedule(t,s)
        except ValueError:outcomes.append(dict(probe=name,outcome="CONTROLLED_REJECTION"));continue
        raise AssertionError("Accepted malformed case "+name)
    return outcomes

def run(out):
    if __debug__ is False:raise RuntimeError("Run without optimized assertions")
    fixed=fixed_cases();invalid=probes();rng=random.Random(SEED)
    counts={s:0 for s in ("FEASIBLE","INFEASIBLE","SEARCH_LIMIT")};list_feasible=rescue=0;rows=[];times=[];maxnodes=0;unpruned_counts={s:0 for s in counts};unpruned_maxnodes=0
    for i in range(N):
        tasks,spec=random_case(rng);begin=time.perf_counter_ns();res=schedule(tasks,spec,LIMIT);times.append((time.perf_counter_ns()-begin)/1e6)
        validate_result(tasks,spec,res)
        unpruned=schedule(tasks,spec,LIMIT,False);validate_result(tasks,spec,unpruned);u=unpruned["r5d"]
        unpruned_counts[u["status"]]+=1;unpruned_maxnodes=max(unpruned_maxnodes,u["nodes"])
        if u["status"]!="SEARCH_LIMIT" and res["r5d"]["status"]!="SEARCH_LIMIT" and u["status"]!=res["r5d"]["status"]:raise AssertionError("Pruning contradicted unpruned search")
        a,b=res["list"],res["r5d"];counts[b["status"]]+=1;list_feasible+=a["status"]=="FEASIBLE"
        rescue+=a["status"]!="FEASIBLE" and b["status"]=="FEASIBLE";maxnodes=max(maxnodes,b["nodes"])
        rows.append(dict(case=i,tasks=len(tasks),business_days=spec["business_days"],list_status=a["status"],exact_status=b["status"],makespan=b["makespan_business_days"],nodes=b["nodes"],unpruned_status=u["status"],unpruned_nodes=u["nodes"]))
    for i in range(ORACLE_N):
        tasks,spec=random_case(rng,True);actual=exact_schedule(tasks,spec,MAX_NODES)
        expected=independent_oracle(tasks,spec)
        if actual["status"]=="SEARCH_LIMIT" or (actual["status"]=="FEASIBLE")!=expected:raise AssertionError("Independent oracle mismatch")
        if actual["status"]=="FEASIBLE" and verify_schedule(tasks,spec,actual["assignments"]):raise AssertionError("Oracle case invalid")
    # Full task boundary: three separate specialists, 18 independent one-day tasks.
    spec=dict(start="2027-01-11",business_days=6,absent={r:[] for r in ROLES})
    tasks=[dict(id=f"B{i:02}",role=ROLES[i%3],days=1,deps=[],release=0,deadline=5) for i in range(18)]
    full=exact_schedule(tasks,spec)
    if full["status"]!="FEASIBLE" or len(full["assignments"])!=18 or full["makespan_business_days"]!=6:raise AssertionError("Full task boundary failed")
    cutoff=exact_schedule(tasks,spec,1)
    if cutoff["status"]!="SEARCH_LIMIT":raise AssertionError("Node-limit classification failed")
    # Deliberate counterexample: alphabetic list puts A in B's only deadline slot.
    spec2=dict(start="2027-01-11",business_days=4,absent={r:[] for r in ROLES})
    t2=[dict(id="A",role="technical",days=2,deps=[],release=0,deadline=3),dict(id="B",role="technical",days=2,deps=[],release=0,deadline=1)]
    counter=schedule(t2,spec2)
    if counter["list"]["status"]!="HEURISTIC_FAILED" or counter["r5d"]["status"]!="FEASIBLE":raise AssertionError("Recovery counterexample failed")
    d=dict(phase="R5d",classification="SYNTHETIC_CALENDAR_SCHEDULING",seed=SEED,cases=N,node_limit=LIMIT,list_feasible=list_feasible,rescued=rescue,outcomes=counts,unpruned_outcomes=unpruned_counts,max_search_nodes=maxnodes,unpruned_max_search_nodes=unpruned_maxnodes,
        independent_oracle_cases=ORACLE_N,malformed_probes=len(invalid),full_task_boundary=full,explicit_cutoff=cutoff,counterexample=counter,
        fixed_cases=fixed,fixed_outcomes={s:sum(p["r5d"]["status"]==s for p in fixed) for s in counts},fixed_unpruned_outcomes={s:sum(p["unpruned_status"]==s for p in fixed) for s in counts},extension_outcomes={s:sum(p["extension"] is not None and p["extension"]["status"]==s for p in fixed) for s in counts},
        limitations="Synthetic business-day dates, one specialist per role, nonpreemptive work blocks; deadlines and absences authored. Fixed R5c portfolio is not reoptimized. No actual holiday calendar, client data, time measurement or makespan-optimality claim.")
    out.mkdir(parents=True,exist_ok=True)
    (out/"summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    for file,data in [("randomized_cases.csv",rows),("malformed_probes.csv",invalid)]:
        with (out/file).open("w",encoding="utf-8",newline="") as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    (out/"runtime.json").write_text(json.dumps(dict(python=platform.python_version(),system=platform.system(),median_ms=statistics.median(times),p95_ms=sorted(times)[int(.95*N)-1]),indent=2)+"\n",encoding="utf-8")
    lines=["# R5d | Calendar-based programme scheduling","","Synthetic software validation only; no real project scheduling data.","",
        f"- {N:,} seeded calendars; topological list heuristic found {list_feasible:,} feasible schedules.",
        f"- Bounded R5d planner found {counts['FEASIBLE']:,} verified feasible schedules, including {rescue:,} recovered list failures; {counts['INFEASIBLE']:,} definitively infeasible under the model and {counts['SEARCH_LIMIT']:,} unresolved.",
        f"- Necessary time-window and specialist-capacity pruning reduced randomized unresolved cases from {unpruned_counts['SEARCH_LIMIT']} to {counts['SEARCH_LIMIT']}; maximum observed search nodes from {unpruned_maxnodes:,} to {maxnodes:,}.",
        f"- {ORACLE_N} independent exhaustive-start oracle cases agreed; {len(invalid)} malformed calendar/task probes rejected.",
        "- 18-task boundary: verified 6-business-day schedule using three roles. Deliberate one-node cutoff correctly reported unresolved, not infeasible.",
        f"- 27 precomputed R5c portfolio/calendar variants: {d['fixed_outcomes']['FEASIBLE']} feasible, {d['fixed_outcomes']['INFEASIBLE']} infeasible, {d['fixed_outcomes']['SEARCH_LIMIT']} unresolved.",
        f"- A separately labeled five-business-day extension, retaining evidence-review deadlines and recorded absences, made {d['extension_outcomes']['FEASIBLE']} of the non-feasible fixed variants feasible. This is not a minimum-extension result.",
        "","## Standard capacity preset","","| Scenario | Calendar condition | Outcome | Completion business days |","|---|---|---|---:|"]
    for p in fixed:
        if p["preset"]=="Standard":lines.append(f"| {p['scenario']} | {p['variant']} | {p['r5d']['status']} | {p['r5d']['makespan_business_days'] if p['r5d']['makespan_business_days'] is not None else 'N/A'} |")
    lines+=["","R5c selected portfolios are fixed and never silently reduced. One specialist per role works at most one task per business day; weekends are excluded. Role-specific absences can interrupt availability, and each task requires consecutive business-day slots. All assigned dependencies finish before the successor starts. Unknown-review evidence policy is inherited from R5c.","","The search proves infeasibility only when all branches are exhausted; a node-limit cutoff is unresolved. A verified feasible schedule need not be minimum makespan. Calendar dates, durations, staffing and deadlines are illustrative only. No actual holidays, production deployment or client effectiveness tested.",""]
    (out/"REPORT.md").write_text("\n".join(lines),encoding="utf-8");print("\n".join(lines))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();run(a.output)
