"""Strict data loading, constrained portfolio enumeration and deterministic baselines."""
import csv
import itertools
import json
from pathlib import Path
from urllib.parse import urlparse

DIMS=("strategy","infrastructure","talent","capital","markets","community","policy")
GROUPS={"Public sector","Private sector","Academia","Finance","Entrepreneurs","Entrepreneurial support network"}

def require(ok,msg):
    if not ok: raise ValueError(msg)
def integer(x,lo,hi):
    return type(x) is int and lo<=x<=hi
def unique_object(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,"Duplicate JSON key: "+k)
        out[k]=v
    return out
def load_portfolio(path):
    raw=Path(path).read_bytes()
    require(len(raw)<=100000,"Input too large")
    return validate(json.loads(raw,object_pairs_hook=unique_object,parse_constant=lambda x: (_ for _ in ()).throw(ValueError("Nonfinite number"))))
def validate(d):
    require(isinstance(d,dict) and set(d)=={"status","unit","dimensions","profiles","items"},"Portfolio schema")
    require(d["status"]=="SYNTHETIC_EXERCISE_ONLY" and d["unit"]=="illustrative USD 1,000","Only synthetic planning supported")
    require(d["dimensions"]==list(DIMS),"Dimension mismatch")
    require(isinstance(d["profiles"],dict) and 1<=len(d["profiles"])<=10,"Profiles")
    for k,w in d["profiles"].items():
        require(isinstance(k,str) and len(k)<=50 and k and isinstance(w,list) and len(w)==7 and all(integer(v,0,10) for v in w) and sum(w)>0,"Invalid weights")
    items=d["items"]
    require(isinstance(items,list) and 1<=len(items)<=16,"Maximum sixteen items")
    ids=[]
    for x in items:
        require(isinstance(x,dict) and set(x)=={"id","name","cost","days","low","central","requires"},"Item schema")
        require(isinstance(x["id"],str) and x["id"].isascii() and x["id"].isalnum() and len(x["id"])<=12 and x["id"] not in ids,"Invalid/duplicate ID")
        ids.append(x["id"])
        require(isinstance(x["name"],str) and 0<len(x["name"])<=150,"Name")
        require(integer(x["cost"],1,100000) and integer(x["days"],1,100000),"Invalid cost/days")
        for field in ("low","central"):
            require(isinstance(x[field],list) and len(x[field])==7 and all(integer(v,0,100) for v in x[field]),"Invalid score")
        require(all(l<=c for l,c in zip(x["low"],x["central"])),"Lower exceeds central")
        require(isinstance(x["requires"],list) and all(isinstance(v,str) for v in x["requires"]) and len(set(x["requires"]))==len(x["requires"]),"Prerequisites")
    by={x["id"]:x for x in items}
    def visit(k,chain):
        require(k in by and k not in chain,"Unknown or cyclic dependency")
        for dep in by[k]["requires"]:visit(dep,chain|{k})
    for k in ids:visit(k,set())
    return d

def enumerate_plans(d):
    """Return all dependency-closed subsets (including empty), up to 2^16."""
    validate(d); items=sorted(d["items"],key=lambda x:x["id"]); n=len(items)
    bits={x["id"]:1<<i for i,x in enumerate(items)}
    deps=[sum(bits[q] for q in x["requires"]) for x in items]
    out=[]
    for m in range(1<<n):
        if any(m&(1<<i) and (m&deps[i])!=deps[i] for i in range(n)):continue
        xs=[x for i,x in enumerate(items) if m&(1<<i)]
        out.append({"ids":[x["id"] for x in xs],"cost":sum(x["cost"] for x in xs),"days":sum(x["days"] for x in xs),
                    "low":[sum(x["low"][j] for x in xs) for j in range(7)],"central":[sum(x["central"][j] for x in xs) for j in range(7)]})
    return out
def score(x,w,field):return sum(a*b for a,b in zip(x[field],w))
def choose(plans,w,budget,days,minimum=0,objective="low"):
    require(all(integer(v,0,1000000) for v in (budget,days,minimum)),"Invalid limits")
    require(len(w)==7 and all(integer(x,0,10) for x in w) and sum(w)>0,"Invalid weights")
    require(objective in {"low","central"},"Invalid objective")
    feasible=[x for x in plans if x["cost"]<=budget and x["days"]<=days and x["low"][5]>=minimum]
    if not feasible:return None
    # Max weighted objective, then least cost, least days, lexicographic IDs.
    return min(feasible,key=lambda x:(-score(x,w,objective),x["cost"],x["days"],tuple(x["ids"])))
def greedy(d,w,budget,days,minimum=0):
    """Naive sequential density heuristic, honors dependencies and both capacities."""
    items=sorted(d["items"],key=lambda x:x["id"])
    chosen=set(); used_c=used_d=0
    while True:
        candidates=[x for x in items if x["id"] not in chosen and set(x["requires"])<=chosen and x["cost"]+used_c<=budget and x["days"]+used_d<=days and score(x,w,"low")>0]
        if not candidates:break
        x=min(candidates,key=lambda y:(-score(y,w,"low")/y["cost"],y["id"]))
        chosen.add(x["id"]);used_c+=x["cost"];used_d+=x["days"]
    xs=[x for x in items if x["id"] in chosen]
    result={"ids":sorted(chosen),"cost":used_c,"days":used_d,"low":[sum(x["low"][j] for x in xs) for j in range(7)],"central":[sum(x["central"][j] for x in xs) for j in range(7)]}
    return result if result["low"][5]>=minimum else None
def https(url):
    x=urlparse(url);return x.scheme=="https" and bool(x.netloc) and not x.username and not x.password
def read_rankings(path):
    with open(path,encoding="utf-8",newline="") as f:rows=list(csv.DictReader(f))
    require(len(rows)==4,"Expected four selected economies")
    require({x["code"] for x in rows}=={"JAM","BRB","DOM","TTO"},"Unexpected economy scope")
    seen=set()
    for x in rows:
        require(set(x)=={"economy","code","year","overall","input","output","region_rank","denominator","source"},"Ranking schema")
        for k in ("year","overall","input","output","region_rank","denominator"):x[k]=int(x[k])
        require(x["year"]==2026 and x["denominator"]==139 and all(1<=x[k]<=139 for k in ("overall","input","output")) and 1<=x["region_rank"]<=21,"Rank range")
        require(x["overall"] not in seen and https(x["source"]),"Duplicate overall rank or source")
        seen.add(x["overall"])
        x["rank_difference"]=x["output"]-x["input"]
    return sorted(rows,key=lambda x:x["overall"])
def read_stakeholders(path):
    with open(path,encoding="utf-8",newline="") as f:rows=list(csv.DictReader(f))
    require(len(rows)==6 and {x["group"] for x in rows}==GROUPS and len({x["id"] for x in rows})==6,"Stakeholder coverage")
    for x in rows:
        require(set(x)=={"id","group","name","desk_evidence","source","interview_focus"} and all(v for v in x.values()) and https(x["source"]),"Stakeholder schema")
        x["interview_status"]="NOT_CONTACTED"
    return rows
