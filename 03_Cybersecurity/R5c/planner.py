"""R5c: bounded, dependency-aware, resource-constrained robust portfolio planning."""
from pathlib import Path
import json,copy
import reference_r5b as r5b
ROOT=Path(__file__).resolve().parent
ROLES=("governance","technical","coordination")
RATES={"governance":500,"technical":650,"coordination":400} # authored illustrative USD/day, not market data
DEPS={"GV1":[],"GV2":["GV1"],"GV3":["GV1"],"ID1":["GV1"],"ID2":["ID1","GV2"],"ID3":["ID2"],"PR1":["ID1"],"PR2":["GV1"],"PR3":["ID1"],"DE1":["ID1"],"DE2":["DE1"],"DE3":["RS1"],"RS1":["GV1","ID2"],"RS2":["RS1"],"RS3":["RS1","DE2"],"RC1":["PR3","ID1"],"RC2":["RC1","RS2"],"RC3":["RC1","RS3"]}
ROLE={"GV1":"governance","GV2":"governance","GV3":"governance","ID1":"technical","ID2":"governance","ID3":"coordination","PR1":"technical","PR2":"coordination","PR3":"technical","DE1":"technical","DE2":"technical","DE3":"coordination","RS1":"coordination","RS2":"coordination","RS3":"coordination","RC1":"technical","RC2":"coordination","RC3":"coordination"}
PRESETS={
 "Lean":{"days":16,"usd":8000,"role_days":{"governance":7,"technical":7,"coordination":6}},
 "Standard":{"days":24,"usd":13500,"role_days":{"governance":10,"technical":12,"coordination":9}},
 "Expanded":{"days":40,"usd":22500,"role_days":{"governance":16,"technical":20,"coordination":16}},
}
# Three authored utility profiles; scale factors are tenths. No probabilities claimed.
PROFILES=("nominal","technical_delivery_stress","coordination_delivery_stress")
FACTOR={"governance":(10,9,7),"technical":(10,5,9),"coordination":(10,9,5)}

def require(ok,msg):
    if not ok:raise ValueError(msg)

def int_range(v,lo,hi,name):
    require(type(v) is int and lo<=v<=hi,f"Invalid {name}")

def validate_limits(limits):
    require(type(limits) is dict and set(limits)=={"days","usd","role_days"},"Invalid capacity schema")
    int_range(limits["days"],0,120,"total person-days")
    int_range(limits["usd"],0,250000,"financial ceiling")
    require(type(limits["role_days"]) is dict and set(limits["role_days"])==set(ROLES),"Invalid role capacities")
    for r in ROLES:int_range(limits["role_days"][r],0,120,f"{r} capacity")

def topo(ids,graph):
    require(type(graph) is dict and set(graph)==set(ids),"Dependency IDs must match controls")
    for k,ds in graph.items():
        require(type(ds) is list and all(type(x) is str and x in graph and x!=k for x in ds),"Invalid dependency")
        require(len(ds)==len(set(ds)),"Duplicate dependency")
    remaining=set(ids);order=[]
    while remaining:
        ready=sorted(x for x in remaining if set(graph[x]).issubset(set(order)))
        require(bool(ready),"Cyclic dependency graph")
        order.extend(ready);remaining.difference_update(ready)
    return order

def prepare(catalog,scenario,limits,graph=None,roles=None,rates=None):
    graph=DEPS if graph is None else graph
    roles=ROLE if roles is None else roles
    rates=RATES if rates is None else rates
    validate_limits(limits)
    r5b.validate(catalog,scenario,limits["days"])
    ids={x["id"] for x in catalog}
    order=topo(ids,graph)
    require(type(roles) is dict and set(roles)==ids and all(type(x) is str and x in ROLES for x in roles.values()),"Invalid role map")
    require(type(rates) is dict and set(rates)==set(ROLES),"Invalid rate map")
    for v in rates.values():int_range(v,0,10000,"illustrative daily rate")
    byid={x["id"]:x for x in catalog};levels={x["control_id"]:x["level"] for x in scenario["observations"]}
    tasks=[];blocked={};eligible=set()
    # Direct dependencies of target-met controls are not re-opened. Unknowns are evidence-review
    # tasks only and cannot satisfy a downstream implementation dependency in this run.
    for id in order:
        c=byid[id];level=levels[id];role=roles[id]
        if level==3:continue
        if level is None:
            tasks.append(dict(id=id,kind="Evidence collection",owner=c["owner"],role=role,days=1,usd=rates[role],deps=[],review_impact=c["impact"],utility=[0,0,0],
                action="Collect and review authorized evidence; rerun assessment after review."))
            continue
        unresolved=[d for d in graph[id] if levels[d] is None or d in blocked]
        if unresolved:
            blocked[id]=unresolved
            continue
        deps=[d for d in graph[id] if levels[d]!=3]
        require(all(d in eligible for d in deps),"Internal dependency order failure")
        priority=c["impact"]*(3-level);days=c["person_days"]
        tasks.append(dict(id=id,kind="Gap remediation",owner=c["owner"],role=role,days=days,usd=days*rates[role]+100,
            deps=deps,review_impact=0,utility=[priority*f for f in FACTOR[role]],action=c["action"]))
        eligible.add(id)
    return tasks,blocked,order

def feasibility(tasks,selected,limits):
    validate_limits(limits)
    lookup={r["id"]:r for r in tasks};selected=list(selected)
    violations=[]
    if len(selected)!=len(set(selected)):violations.append("duplicates")
    if any(x not in lookup for x in selected):violations.append("blocked_or_unknown_task")
    rows=[lookup[x] for x in dict.fromkeys(selected) if x in lookup]
    ids=set(selected)
    if any(not set(r["deps"])<=ids for r in rows):violations.append("prerequisite")
    days=sum(r["days"] for r in rows);usd=sum(r["usd"] for r in rows)
    role_days={k:sum(r["days"] for r in rows if r["role"]==k) for k in ROLES}
    if days>limits["days"]:violations.append("person_days")
    if usd>limits["usd"]:violations.append("financial")
    if any(role_days[k]>limits["role_days"][k] for k in ROLES):violations.append("specialist_capacity")
    utility=[sum(r["utility"][i] for r in rows) for i in range(3)]
    evidence=sum(r["review_impact"] for r in rows);reviews=sum(r["review_impact"]>0 for r in rows)
    mask=sum(1<<(len(tasks)-1-i) for i,r in enumerate(tasks) if r["id"] in ids)
    # Exact lexicographic objective: review importance, count, worst-case total utility,
    # nominal utility, lower cost, lower work, earlier deterministic topological IDs.
    key=(evidence,reviews,min(utility),utility[0],-usd,-days,mask)
    return dict(feasible=not violations,violations=violations,days=days,usd=usd,role_days=role_days,utility=utility,review_impact=evidence,reviews=reviews,key=key)

def exact(tasks,limits):
    """Enumerate only dependency-closed feasible subsets by topological traversal.
    At most 18 tasks and 2^18 possible subsets. No approximate solution or time-limited claim.
    """
    validate_limits(limits);n=len(tasks)
    require(n<=18,"Too many tasks for bounded exact solver")
    idx={r["id"]:i for i,r in enumerate(tasks)}
    require(len(idx)==n,"Duplicate tasks")
    ready=[]
    for i,r in enumerate(tasks):
        require(all(d in idx and idx[d]<i for d in r["deps"]),"Tasks not topologically ordered")
        ready.append(sum(1<<(n-1-idx[d]) for d in r["deps"]))
    roles=[ROLES.index(r["role"]) for r in tasks]
    caps=[limits["role_days"][k] for k in ROLES]
    rused=[0,0,0];values=[0,0,0];best=None;chosen=0;nodes=0;leaves=0
    def dfs(i,mask,dollars,days,evidence,reviews):
        nonlocal best,chosen,nodes,leaves
        nodes+=1
        if i==n:
            leaves+=1
            k=(evidence,reviews,min(values),values[0],-dollars,-days,mask)
            if best is None or k>best:best=k;chosen=mask
            return
        row=tasks[i];role=roles[i];d=row["days"];cost=row["usd"];bit=1<<(n-1-i)
        # Include then exclude; all state restored even for branches with no selection.
        if mask&ready[i]==ready[i] and days+d<=limits["days"] and dollars+cost<=limits["usd"] and rused[role]+d<=caps[role]:
            rused[role]+=d
            for j in range(3):values[j]+=row["utility"][j]
            dfs(i+1,mask|bit,dollars+cost,days+d,evidence+row["review_impact"],reviews+(row["review_impact"]>0))
            for j in range(3):values[j]-=row["utility"][j]
            rused[role]-=d
        dfs(i+1,mask,dollars,days,evidence,reviews)
    dfs(0,0,0,0,0,0)
    selected=[r["id"] for i,r in enumerate(tasks) if chosen&(1<<(n-1-i))]
    proof=feasibility(tasks,selected,limits)
    if not proof["feasible"] or proof["key"]!=best:raise RuntimeError("Solver/result mismatch")
    return selected,proof,dict(nodes=nodes,feasible_subsets=leaves)

def heuristic(tasks,limits):
    """Same feasible set and lex priorities, but one-pass review then best ready utility."""
    selected=[];remaining={r["id"]:r for r in tasks}
    for r in sorted([r for r in tasks if r["review_impact"]],key=lambda r:(-r["review_impact"],r["usd"],r["id"])):
        if feasibility(tasks,selected+[r["id"]],limits)["feasible"]:selected.append(r["id"])
        remaining.pop(r["id"])
    while True:
        ready=[r for r in remaining.values() if set(r["deps"])<=set(selected) and feasibility(tasks,selected+[r["id"]],limits)["feasible"]]
        if not ready:break
        chosen=min(ready,key=lambda r:(-min(r["utility"]),-r["utility"][0],r["usd"],r["id"]))
        selected.append(chosen["id"]);remaining.pop(chosen["id"])
    return selected,feasibility(tasks,selected,limits)

def baseline_audit(baseline,scenario,limits,blocked,graph,roles,rates):
    """Audit every day-only baseline action, even actions inadmissible in R5c."""
    graph=DEPS if graph is None else graph
    roles=ROLE if roles is None else roles
    rates=RATES if rates is None else rates
    levels={r["control_id"]:r["level"] for r in scenario["observations"]}
    rows=baseline["plan"];ids=[r["id"] for r in rows]
    remediation={r["id"] for r in rows if r["kind"]=="Gap remediation"}
    violations=[]
    if len(ids)!=len(set(ids)):violations.append("duplicates")
    if any(r["id"] in blocked for r in rows):violations.append("blocked_prerequisite")
    if any(any(levels[d]!=3 and d not in remediation for d in graph[id]) for id in remediation):
        violations.append("prerequisite")
    days=sum(r["person_days"] for r in rows)
    cash=sum(r["person_days"]*rates[roles[r["id"]]]+(100 if r["kind"]=="Gap remediation" else 0) for r in rows)
    role_days={role:sum(r["person_days"] for r in rows if roles[r["id"]]==role) for role in ROLES}
    if days>limits["days"]:violations.append("person_days")
    if cash>limits["usd"]:violations.append("financial")
    if any(role_days[k]>limits["role_days"][k] for k in ROLES):violations.append("specialist_capacity")
    return dict(feasible=not violations,violations=violations,days=days,usd=cash,role_days=role_days)

def plan(catalog,scenario,limits,graph=None,roles=None,rates=None):
    tasks,blocked,order=prepare(catalog,scenario,limits,graph,roles,rates)
    selected,proof,stats=exact(tasks,limits)
    hids,h=heuristic(tasks,limits)
    baseline=r5b.assess(catalog,scenario,limits["days"])
    baseids=[p["id"] for p in baseline["plan"]]
    b=baseline_audit(baseline,scenario,limits,blocked,graph,roles,rates)
    if proof["key"]<h["key"]:raise RuntimeError("Exact planner worse than feasible heuristic")
    rows=[t for t in tasks if t["id"] in selected] # topological sequence, not calendar schedule
    return dict(scenario=scenario["id"],name=scenario["name"],limits=copy.deepcopy(limits),selected=rows,metrics=proof,
                blocked=blocked,unscheduled=[t["id"] for t in tasks if t["id"] not in selected],tasks=tasks,
                heuristic={"ids":hids,"metrics":h},r5b={"ids":baseids,"metrics":b},search=stats)
