"""Execute the original published research modules on a pinned, isolated snapshot."""
import copy,importlib.util,sys,tempfile
from pathlib import Path
from .integrity import require,load,write,source_snapshot,seal,evidence_check

ROOT=Path(__file__).resolve().parents[1]
PINS=ROOT/"data/source_pins.json"
R="06_Research_Programme/"
I="02_Digital_Inclusion/R4a/"
C="03_Cybersecurity/R5d/"
N="04_Innovation_Ecosystems/R6a/"
ROLES={"governance","technical","coordination"}
TRACKS={"ai","inclusion","cyber","innovation","shared"}

def integer(x,a,b):return type(x) is int and a<=x<=b
def validate(c):
    require(type(c) is dict and set(c)=={"id","classification","country","requester","start","horizon","absent","innovation","tasks"},"Mission schema")
    require(c["classification"]=="PUBLIC_DATA_AND_SYNTHETIC_DEMONSTRATION" and c["country"] in {"TTO","JAM","BRB"},"Only frozen co-observed example countries; no private inputs")
    require(type(c["id"]) is str and c["id"].isascii() and 1<=len(c["id"])<=40 and all(x.isalnum() or x=="-" for x in c["id"]),"Mission ID")
    require(c["requester"]=="DEMO_REQUESTER","Demo requester only")
    require(type(c["start"]) is str and integer(c["horizon"],1,60),"Calendar limits")
    require(type(c["absent"]) is dict and set(c["absent"])==ROLES,"Absence schema")
    for days in c["absent"].values():require(type(days) is list and all(integer(v,0,c["horizon"]-1) for v in days) and len(days)==len(set(days)),"Invalid absence")
    i=c["innovation"]
    require(type(i) is dict and set(i)=={"budget","days","community_floor","profile"} and all(integer(i[k],0,150) for k in ("budget","days","community_floor")) and i["profile"] in {"balanced","commercialisation","inclusive_delivery"},"Invalid innovation constraints")
    ts=c["tasks"]
    require(type(ts) is list and 1<=len(ts)<=18,"Task count limit")
    ids=[]
    for t in ts:
        require(type(t) is dict and set(t)=={"id","label","workstream","role","days","deps"},"Task schema")
        require(type(t["id"]) is str and t["id"].isascii() and t["id"].replace("_","").isalnum() and 1<=len(t["id"])<=20 and t["id"] not in ids,"Invalid task ID")
        ids.append(t["id"]);require(type(t["label"]) is str and 0<len(t["label"])<=120 and t["workstream"] in TRACKS and t["role"] in ROLES and integer(t["days"],1,60),"Invalid task")
        require(type(t["deps"]) is list and all(type(v) is str for v in t["deps"]) and len(t["deps"])==len(set(t["deps"])),"Invalid dependencies")
    require({t["workstream"] for t in ts}==TRACKS,"All four tracks and shared review required")
    by={t["id"]:t for t in ts}
    require({"SCOPE","DRAFT","REVIEW","REVISE","HANDOVER"}<=set(by),"Mandatory integrated gates missing")
    for t in ts:
        require(set(t["deps"])<=set(by),"Unknown predecessor")
    def ancestors(k,chain):
        require(k not in chain,"Cyclic dependency")
        return set(by[k]["deps"])|set.union(set(),*(ancestors(v,chain|{k}) for v in by[k]["deps"]))
    for k in by:ancestors(k,set())
    require(set(by["DRAFT"]["deps"])|ancestors("DRAFT",set()) >= {t["id"] for t in ts if t["workstream"]!="shared"},"All four tracks must precede draft")
    for k,ancestor in (("DRAFT","SCOPE"),("REVIEW","DRAFT"),("REVISE","REVIEW"),("HANDOVER","REVISE")):
        require(ancestor in ancestors(k,set()),"Required gate ordering")
    return c

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def ev(id,workstream,cls,metric,value,unit,scope,source,boundary):
    return dict(id=id,workstream=workstream,**{"class":cls},metric=metric,value=value,unit=unit,scope=scope,source=source,boundary=boundary)
def execution(snapshot,config,pins):
    # Import from verified temporary snapshot, never from an untrusted working folder.
    rr=module(snapshot/(R+"run_research.py"),"bw_r1")
    corpus=load(snapshot/(R+"corpus.json"));questions=load(snapshot/(R+"questions.json"))
    rows,metrics=rr.evaluate(corpus,questions)
    dev={x["id"] for x in questions if x["split"]=="development"}
    require(len(dev)==25 and len(rows)==75 and {r["question_id"] for r in rows}==dev and len({(r["method"],r["question_id"]) for r in rows})==75,"R1 development replay scope")
    bm=next(m for m in metrics if m["method"]=="BM25")
    archived=load(snapshot/(R+"results_R2c/summary.json"))
    dense=next(m for m in archived["metrics"] if m["method"]=="Pretrained dense gated 0.35")
    archived_bm=next(m for m in archived["metrics"] if m["method"]=="BM25")
    require(all(abs(bm[k]-archived_bm[k])<1e-12 for k in bm if k!="method"),"Lexical baseline parity mismatch")
    inc=module(snapshot/(I+"inclusion.py"),"bw_inclusion")
    obs=inc.load_snapshot(snapshot/(I+"data/internet_use_snapshot.csv"));regional=inc.summarize(obs)
    published=load(snapshot/(I+"results/summary.json"))
    require({**regional,"snapshot_sha256_normalized_lf":pins["sha256_lf"][I+"data/internet_use_snapshot.csv"]}==published,"R4a published parity mismatch")
    country=next(x for x in obs if x["iso3"]==config["country"] and x["year"]==2024)
    sched=module(snapshot/(C+"scheduler.py"),"bw_scheduler")
    historical=load(snapshot/(C+"results/summary.json"))
    old=next(x for x in historical["fixed_cases"] if x["scenario"]=="A" and x["preset"]=="Lean" and x["variant"]=="Normal")
    rerun=sched.schedule(old["tasks"],old["spec"])
    require(rerun["r5d"]["status"]==old["r5d"]["status"] and rerun["r5d"]["assignments"]==old["r5d"]["assignments"],"R5d archived case parity mismatch")
    n=module(snapshot/(N+"bridgewell_innovation/model.py"),"bw_innovation")
    rankings=n.read_rankings(snapshot/(N+"data/gii2026.csv"));ranking=next(x for x in rankings if x["code"]==config["country"])
    stakeholders=n.read_stakeholders(snapshot/(N+"data/stakeholders.csv"))
    data=n.load_portfolio(snapshot/(N+"data/portfolio.json"));opts=n.enumerate_plans(data)
    limits=config["innovation"];weights=data["profiles"][limits["profile"]]
    plan=n.choose(opts,weights,limits["budget"],limits["days"],limits["community_floor"])
    if plan is not None: plan={**plan,"lower_points":n.score(plan,weights,"low"),"central_points":n.score(plan,weights,"central"),"items":[{"id":x["id"],"name":x["name"]} for x in data["items"] if x["id"] in plan["ids"]]}
    # R3b templates: use all four actual requirement catalogues, no scripted approval.
    w=module(snapshot/(R+"R3b_Workflows/workflow.py"),"bw_workflow")
    catalog=load(snapshot/(R+"R3b_Workflows/catalog.json"));briefs=load(snapshot/(R+"R3b_Workflows/demo_briefs.json"))
    matrix=[w.plan(x,catalog) for x in briefs]
    require(len(matrix)==4 and sum(len(x["requirements_matrix"]) for x in matrix)==16,"R3b delivery matrix parity")
    config=copy.deepcopy(config)
    def run_calendar(horizon,absent):
        spec={"start":config["start"],"business_days":horizon,"absent":absent}
        tasks=[{k:t[k] for k in ("id","role","days","deps")} | {"release":0,"deadline":horizon-1} for t in config["tasks"]]
        # R5d validator requires each task duration to be <= horizon. A longer
        # individual task is a direct proof of calendar infeasibility.
        if any(t["days"]>horizon for t in tasks): return {"status":"INFEASIBLE","assignments":[],"dates":[],"reason":"Task duration exceeds horizon","nodes":0}
        result=sched.schedule(tasks,spec,max_nodes=5000)["r5d"]
        if result["status"]=="FEASIBLE":require(not sched.verify_schedule(tasks,spec,result["assignments"]),"Invalid shared calendar")
        return {**result,"dates":sched.calendar(spec)[0]}
    calendar=run_calendar(config["horizon"],config["absent"])
    alternatives=[]
    for horizon in (12,16,20,25,30):
        for absent in (0,3,6):
            unavailable={"governance":[],"technical":list(range(absent)),"coordination":[]}
            ans=run_calendar(horizon,unavailable)
            alternatives.append({"horizon":horizon,"technical_absence":absent,"status":ans["status"],"nodes":ans["nodes"]})
    evidence=[
      ev("AI1","ai","SYNTHETIC_REPLAY","BM25 Recall@3",round(100*bm["recall_at_3"],4),"%","15 answerable development queries",R+"run_research.py","Fictional passages and labels; not model generation"),
      ev("AI2","ai","SYNTHETIC_REPLAY","BM25 unsupported abstention",round(100*bm["unsupported_abstention"],4),"%","10 unsupported development queries",R+"run_research.py","Empty retrieval, not factual answer validation"),
      ev("AI3","ai","ARCHIVED_SYNTHETIC","MiniLM gated Recall@3",round(100*dense["recall_at_3"],4),"%","Archived R2c; 15 answerable queries",R+"results_R2c/summary.json","Historical pretrained-model experiment; not re-executed here"),
      ev("INC1","inclusion","PUBLISHED_DESCRIPTIVE","Internet use",country["internet_use_pct"],"%",country["country"]+" 2024",I+"data/internet_use_snapshot.csv","Rounded display observation; not multidimensional inclusion"),
      ev("INC2","inclusion","PUBLISHED_DESCRIPTIVE","Country mean internet use",regional["mean_pct"],"%","13/14 selected countries, 2024",I+"results/summary.json","Unweighted mean, excludes Suriname 2023"),
      ev("CY1","cyber","SYNTHETIC_REPLAY","Cyber case calendar",rerun["r5d"]["status"],"status","R5d scenario A / Lean / Normal",C+"results/summary.json","Fictional institutions and authored tasks"),
      ev("CY2","cyber","ARCHIVED_SYNTHETIC","R5d feasible cases",historical["outcomes"]["FEASIBLE"],"cases","1,500 synthetic randomized runs",C+"results/summary.json","Historical aggregate; not re-executed here"),
      ev("IN1","innovation","PUBLISHED_DESCRIPTIVE","WIPO GII overall rank",ranking["overall"],"ordinal rank",ranking["economy"]+" GII 2026, 139 economies",N+"data/gii2026.csv","Rank is not performance magnitude or causal effect"),
      ev("IN2","innovation","PUBLISHED_DESCRIPTIVE","WIPO GII input rank",ranking["input"],"ordinal rank",ranking["economy"]+" GII 2026",N+"data/gii2026.csv","No causal inference"),
      ev("IN3","innovation","PUBLISHED_DESCRIPTIVE","WIPO GII output rank",ranking["output"],"ordinal rank",ranking["economy"]+" GII 2026",N+"data/gii2026.csv","No causal inference"),
      ev("IN4","innovation","PUBLISHED_DESCRIPTIVE","Desk candidate groups",len(stakeholders),"groups","Trinidad and Tobago desk register",N+"data/stakeholders.csv","No interviews or participation"),
      ev("IN5","innovation","SYNTHETIC_REPLAY","Portfolio feasibility","FEASIBLE" if plan else "INFEASIBLE","status","Fictional cost, days and score assumptions",N+"data/portfolio.json","Not a country-specific budget"),
      ev("SH1","shared","PROPOSED_PLAN","Delivery requirements",sum(len(x["requirements_matrix"]) for x in matrix),"requirements","Four R3b synthetic template plans",R+"R3b_Workflows/catalog.json","Proposed, not delivered"),
      ev("SH2","shared","PROPOSED_PLAN","Integrated calendar",calendar["status"],"status",f"{config['horizon']} illustrative business days",C+"scheduler.py","One specialist per role; no holidays or real resource commitments")
    ]
    evidence_check(evidence);require(all(x["source"] in pins["sha256_lf"] for x in evidence),"Unpinned evidence")
    summary={"mission_id":config["id"],"requester":config["requester"],"classification":config["classification"],"country":country,"ranking":ranking,"source_commit":pins["commit"],"pinned_files":len(pins["sha256_lf"]),"replay":{"lexical_evaluations":len(rows),"reserved_unscored":len(questions)-len(dev),"bm25":bm,"r4a_parity":True,"r5d_case_parity":True,"r3b_requirements":16,"innovation_closed_portfolios":len(opts),"dense_reexecuted":False,"live_data_acquired":False,"interviews_conducted":0},"innovation_limits":limits,"innovation_plan":plan,"mission_tasks":config["tasks"],"mission_calendar_spec":{"start":config["start"],"business_days":config["horizon"],"absent":config["absent"]},"mission_schedule":calendar,"alternatives":alternatives,"approval_status":"NOT_REVIEWED","external_actions":0,"limitations":["No LLM generation or live pretrained neural replay","R4b full-precision/live collection outstanding","Public country ranks and internet use have different years and units","No composite readiness score, extrapolation or actual client delivery","Scripted task durations, hypothetical calendar capacity, no public holidays","No interviews, ethics-approved field research or measured outcomes"]}
    return summary,evidence,matrix

def report(s,e):
    lines=["# R7a | Integrated research execution packet","","**Independent Bridgewell demonstration — not a commissioned assessment or approved client plan.**","",f"Mission: {s['mission_id']} | Published input commit: {s['source_commit']} | Pinned files: {s['pinned_files']}","","## Non-combinable evidence register","","| Workstream | Evidence class | Measure | Value | Scope |","|---|---|---|---:|---|"]
    for r in e:lines.append(f"| {r['workstream']} | {r['class']} | {r['metric']} | {r['value']} {r['unit']} | {r['scope']} |")
    result=s["mission_schedule"];lines+=["","## Integrated programme calendar (proposed)",f"Status: **{result['status']}**; {len(s['mission_tasks'])} fictional tasks, one named role slot per specialist. No actual deliverables approved.","","| Task | Workstream | Start | Finish |","|---|---|---|---|"]
    by={x["id"]:x for x in s["mission_tasks"]}
    for a in result.get("assignments",[]):lines.append(f"| {by[a['id']]['label']} | {by[a['id']]['workstream']} | {result['dates'][a['start']]} | {result['dates'][a['finish']]} |")
    lines+=["","## Evidence boundaries"]+["- "+x for x in s["limitations"]]+["","Evidence records and all deliverable matrices are in the packet. Local review is not a signature, authentication or external release.",""]
    return "\n".join(lines)
def run(repo,config,out):
    config=validate(config);pins=load(PINS);out=Path(out)
    require(not out.exists(),"Output already exists; preserve previous runs")
    with tempfile.TemporaryDirectory() as tmp:
        snap=Path(tmp)/"snapshot";source_snapshot(repo,pins,snap)
        # Protect library callers from a pre-existing unrelated assistant module.
        old_path=sys.path[:];old_assistant=sys.modules.get("assistant")
        try:
            sys.modules["assistant"]=module(snap/"assistant.py","assistant")
            s,e,m=execution(snap,config,pins)
        finally:
            sys.path[:]=old_path
            if old_assistant is None:sys.modules.pop("assistant",None)
            else:sys.modules["assistant"]=old_assistant
    out.mkdir(parents=True);write(out/"summary.json",s);write(out/"evidence.json",e);write(out/"delivery_matrix.json",m)
    (out/"REPORT.md").write_bytes(report(s,e).encode("utf-8"))
    return seal(out)
