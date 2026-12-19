"""Evidence checklist, not an official UNDP assessment or deployment approval."""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE=Path(__file__).resolve().parent
FEATURES=("dpi","ai","agentic","personal","consequential","identity","payment","exchange","engineering")
DIMENSIONS=("Infrastructure","Governance","Capacity","Finance","Trust")
PHASES=("Discovery","Design","Validation","Handover")
STATUSES=("unknown","gap","documented","tested")
LEVELS={"documented":1,"tested":2}
RECORD_KEYS={"status","evidence_ref","reviewer_role","note"}
INPUT_KEYS={"case_id","title","mode","scope","assessments"}
def require(condition, message):
    if not condition:
        raise ValueError(message)
def unique_object(pairs):
    obj={}
    for k,v in pairs:
        require(k not in obj, f"Duplicate JSON key: {k}")
        obj[k]=v
    return obj
def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"),object_pairs_hook=unique_object,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError("Invalid numeric constant: "+x)))
def canonical(value):
    return (json.dumps(value,indent=2,ensure_ascii=False,sort_keys=True,allow_nan=False)+"\n").encode("utf-8")
def digest(val):
    return hashlib.sha256(canonical(val)).hexdigest()
def nonblank(s):
    return isinstance(s,str) and bool(s.strip()) and len(s)<=2000
def get_catalog():
    return load(HERE/"catalog.json")
def validate_scope(scope):
    require(isinstance(scope,dict) and set(scope)==set(FEATURES),"Scope must explicitly declare all nine Boolean features")
    require(all(type(v) is bool for v in scope.values()),"Scope flags must be Boolean")
    require(not scope["agentic"] or scope["ai"],"Agentic automation requires AI scope")
    require(not scope["identity"] or scope["personal"],"Individual identity requires personal-data scope")
    return scope
def applicable(catalog,scope):
    validate_scope(scope)
    return [c for c in catalog["controls"] if c["applies_when"]=="all" or scope[c["applies_when"]]]
def blank_record():
    return dict(status="unknown",evidence_ref="",reviewer_role="",note="")
def create_blank(case_id,title,mode,scope,catalog):
    require(mode in ("synthetic","client_candidate"),"Invalid case mode")
    cfg=dict(case_id=case_id,title=title,mode=mode,scope=scope,
             assessments={c["id"]:blank_record() for c in applicable(catalog,scope)})
    evaluate(cfg,catalog)
    return cfg
def evaluate(case,catalog):
    require(isinstance(case,dict) and set(case)==INPUT_KEYS,"Unexpected or missing assessment keys")
    require(isinstance(case["case_id"],str) and re.fullmatch(r"[A-Za-z0-9_-]{1,50}",case["case_id"]),"Invalid case ID")
    require(nonblank(case["title"]),"Case title required")
    require(case["mode"] in ("synthetic","client_candidate"),"Invalid case mode")
    controls=applicable(catalog,case["scope"])
    byid={c["id"]:c for c in controls}
    roster=case["assessments"]
    require(isinstance(roster,dict) and set(roster)==set(byid),"Evidence roster must exactly match applicable controls; controls cannot be omitted")
    results=[]
    for c in controls:
        r=roster[c["id"]]
        require(isinstance(r,dict) and set(r)==RECORD_KEYS,"Invalid evidence fields: "+c["id"])
        st=r["status"]
        require(isinstance(st,str) and st in STATUSES,"Invalid status: "+c["id"])
        require(all(isinstance(r[k],str) and len(r[k])<=2000 for k in RECORD_KEYS-{"status"}),"Invalid evidence text")
        if st in LEVELS:
            require(nonblank(r["evidence_ref"]) and nonblank(r["reviewer_role"]),"Evidence reference and reviewer role required: "+c["id"])
        elif st=="gap":
            require(nonblank(r["note"]),"Known gap needs an explanation: "+c["id"])
        required="tested" if c["phase"] in ("Validation","Handover") else "documented"
        meets=LEVELS.get(st,0)>=LEVELS[required]
        results.append(dict(c,required_level=required,status=st,record=r,meets_declared_evidence=meets,
                            action_required=not meets))
    blocking=[r for r in results if r["blocking"] and r["action_required"]]
    gate="BLOCKED_KNOWN_GAP" if any(r["status"]=="gap" for r in blocking) else "EVIDENCE_INCOMPLETE" if blocking else "HUMAN_REVIEW_REQUIRED"
    def count(rs):
        return {"applicable":len(rs),"declared_requirements_met":sum(r["meets_declared_evidence"] for r in rs),
                "unresolved_blockers":sum(r["blocking"] and r["action_required"] for r in rs),
                **{s:sum(r["status"]==s for r in rs) for s in STATUSES}}
    return {"version":catalog["version"],"case_id":case["case_id"],"title":case["title"],"mode":case["mode"],
            "scope":case["scope"],"catalog_sha256":digest(catalog),"input_sha256":digest(case),
            "gate":gate,"counts":count(results),"dimensions":{d:count([r for r in results if r["dimension"]==d]) for d in DIMENSIONS},
            "controls":results,"actions":[{k:r[k] for k in ("id","title","phase","owner","blocking","status","required_level","action","evidence")} for r in sorted(results,key=lambda r:(not r["blocking"],r["status"]!="gap",PHASES.index(r["phase"]),r["id"])) if r["action_required"]],
            "authorization_granted":False,"evidence_authenticated":False,"independent_review_completed":False,
            "limitations":"Checklist of declared evidence only; not a maturity score, legal determination, scientific validation, production approval or official UNDP/ITU assessment. Scope and evidence require independent verification."}
def write_new(path,obj):
    with path.open("xb") as f:f.write(canonical(obj))
def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest="command",required=True)
    a=s.add_parser("init");a.add_argument("--id",required=True);a.add_argument("--title",required=True);a.add_argument("--mode",choices=["synthetic","client_candidate"],required=True)
    a.add_argument("--scope",type=Path,required=True,help="JSON object containing all nine Boolean features");a.add_argument("--out",type=Path,required=True)
    b=s.add_parser("score");b.add_argument("--case",type=Path,required=True);b.add_argument("--out",type=Path,required=True)
    c=s.add_parser("verify");c.add_argument("--case",type=Path,required=True);c.add_argument("--result",type=Path,required=True)
    args=p.parse_args();cat=get_catalog()
    if args.command=="init":
        write_new(args.out,create_blank(args.id,args.title,args.mode,load(args.scope),cat))
    elif args.command=="score":
        report=evaluate(load(args.case),cat);write_new(args.out,report);print(report["gate"],report["counts"])
    else:
        require(args.result.read_bytes()==canonical(evaluate(load(args.case),cat)),"Result byte parity failed")
        print("ASSESSMENT REPLAY: PASS; evidence authenticity not verified")
if __name__=="__main__":
    main()
