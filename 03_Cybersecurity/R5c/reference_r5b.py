"""R5b: strict synthetic-input validation and exact bounded capacity planning."""
import json,re
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
R5A=ROOT.parent/"R5a"
sys.path.insert(0,str(R5A))
import assessment as baseline

FUNCTIONS=baseline.FUNCTIONS
PILLARS=baseline.PILLARS
PREFIX={"GV":"Govern","ID":"Identify","PR":"Protect","DE":"Detect","RS":"Respond","RC":"Recover"}
IDS={p+str(i) for p in PREFIX for i in (1,2,3)}
MAX_BUDGET=120
CAT_KEYS=set("id function title pillar owner impact person_days target action".split())
SCEN_KEYS=set("id name classification observations".split())
OBS_KEYS=set("control_id level evidence_ref evidence_note".split())

def require(ok,msg):
    if not ok:raise ValueError(msg)

def strict_load(path):
    """Reject duplicate keys and nonstandard numeric constants at input boundary."""
    def pairs(items):
        result={}
        for k,v in items:
            require(k not in result,f"Duplicate JSON field: {k}")
            result[k]=v
        return result
    def constant(v):
        raise ValueError(f"Non-finite JSON constant: {v}")
    p=Path(path)
    require(p.stat().st_size<=2_000_000,"Input file exceeds size limit")
    return json.loads(p.read_text(encoding="utf-8-sig"),object_pairs_hook=pairs,parse_constant=constant)

def schema(x,keys,kind):
    require(type(x) is dict and set(x)==keys,f"Invalid {kind} schema")

def text(x,kind,limit=500):
    require(type(x) is str and 0<len(x.strip())<=limit and len(x)<=limit,f"Invalid {kind} text")
    require(not any(ord(c)<32 or ord(c)==127 for c in x),f"Control characters in {kind}")
    require(not x.lstrip().startswith(("=","+","-","@")),f"Spreadsheet formula prefix in {kind}")

def integer(x,a,b,kind):
    require(type(x) is int and a<=x<=b,f"Invalid {kind}")

def validate(catalog,scenario,budget):
    integer(budget,0,MAX_BUDGET,"budget")
    require(type(catalog) is list and len(catalog)==18,"Invalid catalog size")
    seen=set()
    for c in catalog:
        schema(c,CAT_KEYS,"catalog record")
        require(type(c["id"]) is str and c["id"] in IDS and c["id"] not in seen,"Invalid or duplicate control ID")
        seen.add(c["id"])
        require(c["function"]==PREFIX[c["id"][:2]],"Control function mismatch")
        require(type(c["pillar"]) is str and c["pillar"] in PILLARS,"Invalid pillar")
        for k in ("title","owner","action"):text(c[k],k)
        integer(c["impact"],1,5,"impact")
        integer(c["person_days"],1,MAX_BUDGET,"effort")
        integer(c["target"],3,3,"target")
    schema(scenario,SCEN_KEYS,"scenario")
    require(scenario["classification"]=="SYNTHETIC","Only synthetic demonstration inputs permitted")
    require(type(scenario["id"]) is str and re.fullmatch(r"[A-Z][A-Z0-9_-]{0,23}",scenario["id"]) is not None,"Invalid scenario ID")
    text(scenario["name"],"scenario name",120)
    obs=scenario["observations"]
    require(type(obs) is list and len(obs)==18,"Invalid observation count")
    seen=set()
    for r in obs:
        schema(r,OBS_KEYS,"observation")
        k=r["control_id"]
        require(type(k) is str and k in IDS and k not in seen,"Invalid or duplicate observation ID")
        seen.add(k)
        text(r["evidence_note"],"evidence note")
        if r["level"] is None:
            require(r["evidence_ref"] is None,"Unknown evidence must not carry a scored reference")
        else:
            integer(r["level"],0,3,"level")
            require(r["evidence_ref"]==f"FIXTURE-{scenario['id']}-{k}","Evidence reference does not match scenario/control")
    return True

def rank(rows):
    unknown=sorted([r for r in rows if r["status"]=="Unknown"],key=lambda r:(-r["impact"],r["id"]))
    gaps=sorted([r for r in rows if r["status"]=="Gap"],key=lambda r:(-r["priority"],-r["impact"],r["id"]))
    return unknown,gaps

def optimum(gaps,capacity):
    """0/1 DP. Maximize sum(priority), then minimize used days, then favor earlier-ranked controls."""
    n=len(gaps)
    dp=[None]*(capacity+1);dp[0]=(0,0)
    for i,r in enumerate(gaps):
        d=r["person_days"];score=r["priority"];bit=1<<(n-1-i)
        for used in range(capacity,d-1,-1):
            prior=dp[used-d]
            if prior is None:continue
            candidate=(prior[0]+score,prior[1]|bit)
            if dp[used] is None or candidate>dp[used]:dp[used]=candidate
    used,entry=max(((u,e) for u,e in enumerate(dp) if e is not None),key=lambda x:(x[1][0],-x[0],x[1][1]))
    return [r for i,r in enumerate(gaps) if entry[1]&(1<<(n-1-i))],entry[0],used

def assess(catalog,scenario,budget=24):
    validate(catalog,scenario,budget)
    # Preserve assessed-control and aggregate definitions from the immutable R5a baseline.
    old=baseline.assess(catalog,scenario,budget)
    rows=old["controls"];unknown,gaps=rank(rows)
    chosen_unknown=unknown[:budget]
    capacity=budget-len(chosen_unknown)
    selected,score,cost=optimum(gaps,capacity)
    plan=[dict(id=r["id"],kind="Evidence collection",person_days=1,owner=r["owner"],action="Obtain and review authorized evidence; do not infer absence.") for r in chosen_unknown]
    plan.extend(dict(id=r["id"],kind="Gap remediation",person_days=r["person_days"],owner=r["owner"],action=r["action"]) for r in selected)
    idset={r["id"] for r in plan}
    old_ids={r["id"] for r in old["plan"]}
    old_score=sum(r["priority"] for r in gaps if r["id"] in old_ids)
    require(score>=old_score,"Exact optimizer produced lower objective than baseline")
    old.update(plan=plan,allocated_person_days=len(chosen_unknown)+cost,unallocated_person_days=capacity-cost,
               unscheduled=[r["id"] for r in unknown+gaps if r["id"] not in idset],
               planner="exact_01_knapsack_after_evidence_reservation",priority_objective=score,
               greedy_priority_objective=old_score,priority_gain=score-old_score)
    return old
