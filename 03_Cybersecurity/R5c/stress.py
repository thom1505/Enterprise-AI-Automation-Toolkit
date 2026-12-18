"""Deterministic synthetic R5c experiment with independent subset oracle."""
import argparse,copy,csv,itertools,json,platform,random,statistics,time
from planner import *
SEED=261218
N=2000
ORACLE_N=150

def check(plan):
    t=plan["tasks"];limits=plan["limits"];selected=[x["id"] for x in plan["selected"]]
    proof=feasibility(t,selected,limits)
    if not proof["feasible"] or proof!=plan["metrics"]:raise AssertionError("Infeasible or inconsistent plan")
    if proof["key"]<plan["heuristic"]["metrics"]["key"]:raise AssertionError("Worse than feasible heuristic")
    if set(selected)&set(plan["unscheduled"]) or set(selected)|set(plan["unscheduled"])!={r["id"] for r in t}:raise AssertionError("Task partition failure")
    position={x:i for i,x in enumerate(selected)}
    if any(position[d]>=position[r["id"]] for r in plan["selected"] for d in r["deps"]):raise AssertionError("Incorrect work sequence")
    if set(plan["blocked"])&set(selected):raise AssertionError("Blocked task selected")

def exhaustive_oracle(tasks,limits):
    """Enumerate all combinations with independently recomputed capacities and objective."""
    n=len(tasks);best=None;chosen=[]
    for bits in itertools.product((0,1),repeat=n):
        chosen_rows=[t for t,b in zip(tasks,bits) if b]
        ids={t["id"] for t in chosen_rows}
        if any(any(d not in ids for d in t["deps"]) for t in chosen_rows):continue
        effort=sum(t["days"] for t in chosen_rows);cash=sum(t["usd"] for t in chosen_rows)
        if effort>limits["days"] or cash>limits["usd"]:continue
        if any(sum(t["days"] for t in chosen_rows if t["role"]==role)>limits["role_days"][role] for role in ROLES):continue
        utilities=[sum(t["utility"][k] for t in chosen_rows) for k in range(3)]
        k=(sum(t["review_impact"] for t in chosen_rows),sum(t["kind"]=="Evidence collection" for t in chosen_rows),min(utilities),utilities[0],-cash,-effort,sum(b*2**(n-i-1) for i,b in enumerate(bits)))
        if best is None or k>best:best=k;chosen=[t["id"] for t in chosen_rows]
    return chosen,best

def random_case(rng,c,i,sparse=False):
    catalog=copy.deepcopy(c)
    for ct in catalog:ct["impact"]=rng.randint(1,5);ct["person_days"]=rng.randint(1,8)
    sid=f"C{i}";obs=[];active=0
    for ct in catalog:
        lv=rng.choice([None,0,1,2,3,3])
        if sparse and lv!=3:
            active+=1
            if active>10:lv=3
        obs.append(dict(control_id=ct["id"],level=lv,evidence_ref=None if lv is None else f"FIXTURE-{sid}-{ct['id']}",evidence_note="Seeded synthetic stress case"))
    scenario=dict(id=sid,name="Synthetic programme",classification="SYNTHETIC",observations=obs)
    limits=dict(days=rng.randint(0,45),usd=rng.randint(0,260)*100,role_days={r:rng.randint(0,25) for r in ROLES})
    if i%2:
        order=[ct["id"] for ct in catalog];rng.shuffle(order)
        graph={k:sorted(rng.sample(order[:j],rng.randint(0,min(2,j)))) for j,k in enumerate(order)}
    else:graph=DEPS
    return catalog,scenario,limits,graph

def malformed(c,s):
    L=PRESETS["Standard"];probes=[]
    def add(name,fn):
        try:fn()
        except ValueError:probes.append(dict(probe=name,outcome="CONTROLLED_REJECTION"));return
        raise AssertionError("Accepted malformed input: "+name)
    for name,mutation in [
        ("negative_cash",lambda x:x.update(usd=-1)),("boolean_cash",lambda x:x.update(usd=True)),
        ("fractional_cash",lambda x:x.update(usd=12.5)),("unbounded_cash",lambda x:x.update(usd=250001)),
        ("extra_limit_field",lambda x:x.update(extra=1)),("missing_role",lambda x:x["role_days"].pop("technical")),
        ("invalid_role_capacity",lambda x:x["role_days"].update(technical=-1)),("unbounded_days",lambda x:x.update(days=121)),
        ("role_boolean",lambda x:x["role_days"].update(governance=True)),("null_roles",lambda x:x.update(role_days=None))]:
        l=copy.deepcopy(L);mutation(l);add(name,lambda l=l:prepare(c,s,l))
    for name,mutation in [
        ("unknown_dependency",lambda g:g["GV1"].append("BOGUS")),("self_dependency",lambda g:g["GV1"].append("GV1")),
        ("cycle",lambda g:g["GV1"].append("GV2")),("duplicate_dependency",lambda g:g["GV2"].append("GV1")),
        ("missing_control_dependency_record",lambda g:g.pop("GV1")),("nonlist_dependencies",lambda g:g.update(GV1=None))]:
        g=copy.deepcopy(DEPS);mutation(g);add(name,lambda g=g:prepare(c,s,L,g))
    roles=copy.deepcopy(ROLE);roles["GV1"]="external"
    add("invalid_role_map",lambda:prepare(c,s,L,roles=roles))
    rates=copy.deepcopy(RATES);rates["technical"]=-1
    add("invalid_daily_rate",lambda:prepare(c,s,L,rates=rates))
    return probes

def run(out):
    c=r5b.strict_load(r5b.R5A/"catalog.json");ss=r5b.strict_load(r5b.R5A/"scenarios.json")
    probes=malformed(c,ss[0]);fixed=[]
    for s in ss:
        for label,limits in PRESETS.items():
            p=plan(c,s,limits);check(p);p["preset"]=label;fixed.append(p)
    rng=random.Random(SEED);stats=dict(randomized_cases=N,control_records=N*18,exact_feasible=0,heuristic_feasible=0,baseline_feasible=0,baseline_infeasible=0,lex_substantive_improved=0,lex_substantive_equal=0,lex_worse=0,
        equal_review_cases=0,robust_improved_equal_review=0,evidence_priority_improved=0,max_search_nodes=0)
    violations={};times=[];rows=[]
    for i in range(N):
        cc,s,l,g=random_case(rng,c,i);start=time.perf_counter_ns();p=plan(cc,s,l,g)
        times.append((time.perf_counter_ns()-start)/1e6);check(p)
        a,h,b=p["metrics"],p["heuristic"]["metrics"],p["r5b"]["metrics"]
        stats["exact_feasible"]+=a["feasible"];stats["heuristic_feasible"]+=h["feasible"]
        stats["baseline_feasible"]+=b["feasible"];stats["baseline_infeasible"]+=not b["feasible"]
        for v in b["violations"]:violations[v]=violations.get(v,0)+1
        stats["lex_substantive_improved"]+=a["key"][:-1]>h["key"][:-1];stats["lex_substantive_equal"]+=a["key"][:-1]==h["key"][:-1]
        stats["lex_worse"]+=a["key"]<h["key"]
        if a["key"][:2]==h["key"][:2]:
            stats["equal_review_cases"]+=1;stats["robust_improved_equal_review"]+=a["key"][2]>h["key"][2]
        else:stats["evidence_priority_improved"]+=a["key"][:2]>h["key"][:2]
        stats["max_search_nodes"]=max(stats["max_search_nodes"],p["search"]["nodes"])
        rows.append(dict(case=s["id"],days_cap=l["days"],usd_cap=l["usd"],selected=len(p["selected"]),blocked=len(p["blocked"]),used_days=a["days"],used_usd=a["usd"],reviews=a["reviews"],review_impact=a["review_impact"],nominal_tenths=a["utility"][0],worst_case_tenths=min(a["utility"]),heuristic_worst_case_tenths=min(h["utility"]),same_review_objective=a["key"][:2]==h["key"][:2],baseline_feasible=b["feasible"],baseline_violations=";".join(b["violations"]),nodes=p["search"]["nodes"]))
    for i in range(ORACLE_N):
        cc,s,l,g=random_case(rng,c,N+i,True);tasks,_,_=prepare(cc,s,l,g)
        selected,proof,_=exact(tasks,l);oid,okey=exhaustive_oracle(tasks,l)
        if selected!=oid or proof["key"]!=okey:raise AssertionError("Independent oracle mismatch")
    # Deliberately enumerate the maximum 18 independent tasks with non-binding ceilings.
    dense=copy.deepcopy(ss[0])
    for e in dense["observations"]:e.update(level=0,evidence_ref=f"FIXTURE-{dense['id']}-{e['control_id']}")
    cap=dict(days=120,usd=250000,role_days={r:120 for r in ROLES});tasks,_,_=prepare(c,dense,cap,{k:[] for k in DEPS})
    selected,proof,search=exact(tasks,cap)
    if len(selected)!=18 or search["feasible_subsets"]!=2**18:raise AssertionError("Full-subset boundary failed")
    result=dict(phase="R5c",classification="SYNTHETIC_CONSTRAINED_PLANNING_STRESS",seed=SEED,stress=stats,malformed_probes=len(probes),malformed_rejected=len(probes),oracle_cases=ORACLE_N,full_subset_boundary=search,baseline_violation_counts=violations,
                presets=PRESETS,roles=list(ROLES),rates=RATES,profiles=list(PROFILES),plans=fixed,limitations="Authored illustrative dependencies, costs, role capacities and utility profiles. Synthetic software comparisons only; no empirical benefit, actual costs, probabilistic risk, calendar scheduling or deployment claims.")
    out.mkdir(parents=True,exist_ok=True)
    (out/"summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    for file,data in [("randomized_cases.csv",rows),("malformed_probes.csv",probes)]:
        with (out/file).open("w",encoding="utf-8",newline="") as f:w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    runtime=dict(python=platform.python_version(),system=platform.system(),cases=N,median_ms=statistics.median(times),p95_ms=sorted(times)[int(.95*N)-1],total_measured_ms=sum(times))
    (out/"runtime.json").write_text(json.dumps(runtime,indent=2)+"\n",encoding="utf-8")
    lines=["# R5c | Constraint-aware robust programme planning","","Synthetic software experiment; no institutional or attack data.","",
        f"- {N:,} seeded scenarios ({N*18:,} authored scenario-control records); all {stats['exact_feasible']:,} R5c plans feasible.",
        f"- R5b day-only baseline violated at least one additional modeled constraint in {stats['baseline_infeasible']:,} cases; {stats['baseline_feasible']:,} feasible. Constraint model was absent in R5b, not an R5b correctness failure.",
        f"- Exact planner improved substantive lexicographic objective over the feasible heuristic in {stats['lex_substantive_improved']:,} cases; tied in {stats['lex_substantive_equal']:,}; never lower.",
        f"- Among {stats['equal_review_cases']:,} cases with equal primary evidence-review objectives, the exact planner increased worst-profile utility in {stats['robust_improved_equal_review']:,}.",
        f"- {stats['evidence_priority_improved']:,} cases improved the primary evidence-review objective. Utility comparisons across unequal review objectives are not interpreted as improvement.",
        f"- {len(probes)} malformed constraint probes rejected; {ORACLE_N} independent exhaustive subset oracle checks matched.",
        f"- Full boundary: {search['feasible_subsets']:,} feasible portfolios (18 independent tasks), {search['nodes']:,} search nodes; all tasks selected.",
        "","## Standard planning preset (24 days)","","| Synthetic scenario | Days used | Illustrative USD used | Reviews | Worst-profile utility points | Day-only R5b feasible? |","|---|---:|---:|---:|---:|---|"]
    for r in fixed:
        if r["preset"]=="Standard":
            m=r["metrics"];lines.append(f"| {r['scenario']} | {m['days']} | {m['usd']} | {m['reviews']} | {min(m['utility'])/10:.1f} | {'Yes' if r['r5b']['metrics']['feasible'] else 'No'} |")
    lines+=["","Objective: first maximize evidence review impact and count, then maximize the minimum of three authored utility totals, then nominal utility, then minimize cost and effort, then deterministic rank. Unknown evidence cannot satisfy a gap prerequisite. Financial estimates and stress-profile factors are design assumptions, not empirical costs or risks. Sequential dependency order is not a calendar schedule.","","Runtime measurements vary by computer and do not participate in deterministic parity.",""]
    (out/"REPORT.md").write_text("\n".join(lines),encoding="utf-8");print("\n".join(lines))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();run(a.output)
