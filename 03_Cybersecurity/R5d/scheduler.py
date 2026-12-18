"""R5d: bounded exact feasibility search for a fixed R5c work portfolio.
Synthetic single-specialist-per-role, nonpreemptive business-day scheduling.
"""
from datetime import date,timedelta
import re
ROLES=("governance","technical","coordination")
MAX_TASKS=18;MAX_HORIZON=60;MAX_NODES=50000
TASK_KEYS={"id","role","days","deps","release","deadline"}
CAL_KEYS={"start","business_days","absent"}

def require(ok,msg):
    if not ok:raise ValueError(msg)

def integer(value,a,b,name):
    require(type(value) is int and a<=value<=b,f"Invalid {name}")

def calendar(spec):
    require(type(spec) is dict and set(spec)==CAL_KEYS,"Invalid calendar schema")
    require(type(spec["start"]) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}",spec["start"]) is not None,"Invalid start date")
    try:start=date.fromisoformat(spec["start"])
    except ValueError:raise ValueError("Invalid start date")
    require(1900<=start.year<=2100,"Calendar year outside model range")
    integer(spec["business_days"],1,MAX_HORIZON,"business-day horizon")
    require(type(spec["absent"]) is dict and set(spec["absent"])==set(ROLES),"Invalid specialist absence map")
    days=[];d=start
    while len(days)<spec["business_days"]:
        if d.weekday()<5:days.append(d.isoformat())
        d+=timedelta(days=1)
    blocked={}
    for role,v in spec["absent"].items():
        require(type(v) is list,"Absence list required")
        for i in v:integer(i,0,len(days)-1,"absence index")
        require(len(v)==len(set(v)),"Duplicate absence date")
        blocked[role]=sum(1<<i for i in v)
    return days,blocked

def validate(tasks,spec,max_nodes):
    dates,blocked=calendar(spec)
    integer(max_nodes,1,MAX_NODES,"node limit")
    require(type(tasks) is list and len(tasks)<=MAX_TASKS,"Task limit")
    ids=set()
    for r in tasks:
        require(type(r) is dict and set(r)==TASK_KEYS,"Invalid task schema")
        require(type(r["id"]) is str and re.fullmatch(r"[A-Z][A-Z0-9_]{0,23}",r["id"]) is not None and r["id"] not in ids,"Invalid or duplicate task ID")
        ids.add(r["id"])
        require(type(r["role"]) is str and r["role"] in ROLES,"Invalid task role")
        integer(r["days"],1,MAX_HORIZON,"duration");integer(r["release"],0,len(dates)-1,"release")
        integer(r["deadline"],0,len(dates)-1,"deadline")
        require(r["release"]<=r["deadline"],"Release after deadline")
        require(type(r["deps"]) is list and all(type(x) is str for x in r["deps"]),"Invalid prerequisite list")
        require(len(r["deps"])==len(set(r["deps"])),"Duplicate prerequisite")
    for r in tasks:require(set(r["deps"])<=ids and r["id"] not in r["deps"],"Missing or self prerequisite")
    # Reject cyclic prerequisite graphs, even if otherwise infeasible.
    pending={r["id"]:set(r["deps"]) for r in tasks};order=[]
    while pending:
        ready=sorted(k for k,d in pending.items() if d<=set(order))
        require(bool(ready),"Dependency cycle")
        order.extend(ready)
        for k in ready:pending.pop(k)
    return dates,blocked,order

def slots(row,assigned,occupied):
    release=max([row["release"]]+[assigned[d][1]+1 for d in row["deps"]])
    duration=row["days"];mask=(1<<duration)-1
    return [i for i in range(release,row["deadline"]-duration+2) if not occupied[row["role"]]&(mask<<i)]

def verify_schedule(tasks,spec,assignments):
    """Independent direct calendar check, without scheduling bit masks."""
    dates,_,_=validate(tasks,spec,1);rows={r["id"]:r for r in tasks};found={};errors=[];used={r:set() for r in ROLES}
    if type(assignments) is not list:return ["Invalid schedule container"]
    for item in assignments:
        if type(item) is not dict or set(item)!={"id","start","finish"}:errors.append("Invalid schedule row");continue
        k=item["id"]
        if type(k) is not str or k not in rows or k in found:errors.append("Unknown or duplicate task");continue
        a,b=item["start"],item["finish"];r=rows[k]
        if type(a) is not int or type(b) is not int or not 0<=a<=b<len(dates):errors.append("Invalid date indices");continue
        found[k]=(a,b)
        if b-a+1!=r["days"] or a<r["release"] or b>r["deadline"]:errors.append(f"Duration or window violation: {k}")
        days=set(range(a,b+1))
        if days&set(spec["absent"][r["role"]]):errors.append(f"Specialist absent: {k}")
        if days&used[r["role"]]:errors.append(f"Specialist overlap: {k}")
        used[r["role"]].update(days)
    if set(found)!=set(rows):errors.append("Missing tasks")
    for k,(a,b) in found.items():
        if any(d not in found or found[d][1]>=a for d in rows[k]["deps"]):errors.append(f"Prerequisite violation: {k}")
    return errors

def result(status,assigned,dates,nodes,reason):
    rows=[dict(id=k,start=a,finish=b) for k,(a,b) in sorted(assigned.items(),key=lambda kv:(kv[1][0],kv[0]))] if status=="FEASIBLE" else []
    return dict(status=status,assignments=rows,makespan_business_days=None if status!="FEASIBLE" else (max((r["finish"] for r in rows),default=-1)+1),nodes=nodes,reason=reason)

def list_schedule(tasks,spec):
    dates,occupied,order=validate(tasks,spec,1);rows={r["id"]:r for r in tasks};assigned={}
    for id in order:
        r=rows[id];possible=slots(r,assigned,occupied)
        if not possible:return result("HEURISTIC_FAILED",{},dates,0,"No slot in deterministic topological list order")
        a=possible[0];b=a+r["days"]-1;assigned[id]=(a,b);occupied[r["role"]]|=((1<<r["days"])-1)<<a
    res=result("FEASIBLE",assigned,dates,0,"Topological earliest-slot heuristic")
    if verify_schedule(tasks,spec,res["assignments"]):raise RuntimeError("Invalid list schedule")
    return res

def exact_schedule(tasks,spec,max_nodes=MAX_NODES,use_bounds=True):
    """Complete finite search unless explicit node limit reached.
    Choose a ready task with fewest currently feasible starts, then branch over every start.
    This remains complete because every full schedule assigns one of those starts.
    """
    dates,occupied,order=validate(tasks,spec,max_nodes);rows={r["id"]:r for r in tasks}
    assigned={};nodes=0;cutoff=False
    def search():
        nonlocal nodes,cutoff
        if nodes>=max_nodes:cutoff=True;return False
        nodes+=1
        if len(assigned)==len(tasks):return True
        if use_bounds:
            # Necessary lower and upper time bounds computed in a relaxed problem:
            # unassigned tasks may overlap one another, but not fixed assignments or absences.
            early={k:v[1] for k,v in assigned.items()}
            earliest={}
            for id in order:
                if id in assigned:continue
                r=rows[id]
                lower=max([r["release"]]+[early[d]+1 for d in r["deps"]])
                mask=(1<<r["days"])-1
                possible=[i for i in range(lower,r["deadline"]-r["days"]+2) if not occupied[r["role"]]&(mask<<i)]
                if not possible:return False
                earliest[id]=possible[0];early[id]=possible[0]+r["days"]-1
            latest={};successors={k:[] for k in rows}
            for k,r in rows.items():
                for dep in r["deps"]:successors[dep].append(k)
            for id in reversed(order):
                if id in assigned:continue
                r=rows[id]
                upper=min([r["deadline"]]+[latest[d]-1 for d in successors[id] if d not in assigned])
                mask=(1<<r["days"])-1
                possible=[i for i in range(earliest[id],upper-r["days"]+2) if not occupied[r["role"]]&(mask<<i)]
                if not possible:return False
                latest[id]=possible[-1]
            # An interval can host only its free specialist-days. If tasks that must
            # stay inside it need more capacity than that, the branch is impossible.
            for role in ROLES:
                group=[id for id in earliest if rows[id]["role"]==role]
                starts={earliest[id] for id in group}
                ends={latest[id]+rows[id]["days"]-1 for id in group}
                for a in starts:
                    for b in ends:
                        if b<a:continue
                        required=sum(rows[id]["days"] for id in group if earliest[id]>=a and latest[id]+rows[id]["days"]-1<=b)
                        span=((1<<(b-a+1))-1)<<a
                        available=b-a+1-(occupied[role]&span).bit_count()
                        if required>available:return False
            ready=[]
            for id in order:
                if id in assigned:continue
                r=rows[id]
                if all(d in assigned for d in r["deps"]):
                    possible=[a for a in slots(r,assigned,occupied) if earliest[id]<=a<=latest[id]]
                    if not possible:return False
                    ready.append((len(possible),r["deadline"],id,possible))
        else:
            ready=[]
            for id in order:
                if id in assigned:continue
                r=rows[id]
                if all(d in assigned for d in r["deps"]):
                    possible=slots(r,assigned,occupied)
                    if not possible:return False
                    ready.append((len(possible),r["deadline"],id,possible))
        if not ready:raise RuntimeError("Unexpected empty ready set")
        _,_,id,possible=min(ready);r=rows[id];role=r["role"]
        for a in possible:
            mask=((1<<r["days"])-1)<<a
            occupied[role]|=mask;assigned[id]=(a,a+r["days"]-1)
            if search():return True
            assigned.pop(id);occupied[role]^=mask
            if cutoff:return False
        return False
    if search():
        res=result("FEASIBLE",assigned,dates,nodes,"Complete schedule found")
        if verify_schedule(tasks,spec,res["assignments"]):raise RuntimeError("Search produced invalid schedule")
        return res
    return result("SEARCH_LIMIT" if cutoff else "INFEASIBLE",{},dates,nodes,"Node limit reached; feasibility unresolved" if cutoff else "Exhaustive search found no feasible assignment")

def schedule(tasks,spec,max_nodes=MAX_NODES,use_bounds=True):
    # Retain a known feasible list schedule, then search only if the heuristic fails.
    old=list_schedule(tasks,spec)
    if old["status"]=="FEASIBLE":
        new=dict(old);new["reason"]="Verified feasible list schedule; exact search unnecessary"
    else:new=exact_schedule(tasks,spec,max_nodes,use_bounds)
    return {"list":old,"r5d":new}
