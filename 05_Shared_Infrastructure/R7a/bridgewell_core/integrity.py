"""Integrity and local review gate. Not a cryptographic signature or identity system."""
import hashlib,json,math,shutil
from pathlib import Path
CLASSES={"SYNTHETIC_REPLAY","PUBLISHED_DESCRIPTIVE","ARCHIVED_SYNTHETIC","PROPOSED_PLAN"}
FILES={"summary.json","evidence.json","delivery_matrix.json","REPORT.md"}

def require(ok,msg):
    if not ok:raise ValueError(msg)
def unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,"Duplicate JSON key")
        out[k]=v
    return out
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),object_pairs_hook=unique,parse_constant=lambda s:(_ for _ in ()).throw(ValueError("Nonfinite JSON")))
def write(path,obj):Path(path).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode())
def hash_bytes(b):return hashlib.sha256(b).hexdigest()
def digest(path):return hash_bytes(Path(path).read_bytes())
def normalize(b):return b.replace(b"\r\n",b"\n")
def evidence_check(rows):
    require(type(rows) is list and len(rows)>0,"Evidence records absent")
    ids=[]
    for r in rows:
        require(type(r) is dict and set(r)=={"id","workstream","class","metric","value","unit","scope","source","boundary"},"Evidence schema")
        require(r["id"] not in ids and all(type(r[k]) is str and r[k].strip() for k in ("id","workstream","metric","unit","scope","source","boundary")),"Evidence ID/text")
        ids.append(r["id"])
        require(r["workstream"] in {"ai","inclusion","cyber","innovation","shared"} and r["class"] in CLASSES,"Unknown workstream or evidence class")
        require(type(r["value"]) in (int,float,str) and (type(r["value"]) is not float or math.isfinite(r["value"])),"Nonfinite or invalid value")
        require(".." not in Path(r["source"]).parts and not Path(r["source"]).is_absolute(),"Unsafe source path")
    return rows
def source_snapshot(repo,pins,dest):
    repo=Path(repo).resolve();dest=Path(dest)
    require(set(pins)=={"commit","sha256_lf"} and len(pins["sha256_lf"])==19,"Pin inventory mismatch")
    for name,h in pins["sha256_lf"].items():
        source=(repo/name).resolve()
        require(source.is_relative_to(repo) and source.is_file(),"Missing/unsafe source: "+name)
        raw=normalize(source.read_bytes())
        require(hash_bytes(raw)==h,"Source changed since pinned release: "+name)
        target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    return len(pins["sha256_lf"])
def seal(bundle):
    bundle=Path(bundle)
    require({p.name for p in bundle.iterdir()}==FILES and all(p.is_file() and not p.is_symlink() for p in bundle.iterdir()),"Unexpected packet inventory")
    evidence_check(load(bundle/"evidence.json"))
    summary=load(bundle/"summary.json")
    require(summary["classification"]=="PUBLIC_DATA_AND_SYNTHETIC_DEMONSTRATION","Invalid packet classification")
    manifest={"classification":summary["classification"],"requester":summary["requester"],"mission_id":summary["mission_id"],"source_commit":summary["source_commit"],"files":{n:digest(bundle/n) for n in sorted(FILES)}}
    write(bundle/"manifest.json",manifest)
    return digest(bundle/"manifest.json")
def verify(bundle,expected=None):
    bundle=Path(bundle);require(bundle.is_dir(),"Packet not present")
    require({p.name for p in bundle.iterdir()}==FILES|{"manifest.json"} and all(p.is_file() and not p.is_symlink() for p in bundle.iterdir()),"Unexpected packet inventory")
    m=load(bundle/"manifest.json")
    require(set(m)=={"classification","requester","mission_id","source_commit","files"} and m["classification"]=="PUBLIC_DATA_AND_SYNTHETIC_DEMONSTRATION" and set(m["files"])==FILES,"Manifest schema")
    for n,h in m["files"].items():require(digest(bundle/n)==h,"Packet content changed: "+n)
    s=load(bundle/"summary.json");evidence_check(load(bundle/"evidence.json"))
    require(s["classification"]==m["classification"] and s["requester"]==m["requester"] and s["mission_id"]==m["mission_id"] and s["source_commit"]==m["source_commit"],"Manifest context mismatch")
    d=digest(bundle/"manifest.json")
    if expected is not None:require(d==expected,"Unexpected manifest digest")
    return d
def review(bundle,record,reviewer,decision,reason):
    bundle=Path(bundle);record=Path(record)
    d=verify(bundle);m=load(bundle/"manifest.json")
    require(type(reviewer) is str and reviewer.strip() and reviewer.strip().casefold()!=m["requester"].strip().casefold(),"Independent reviewer identifier required")
    require(decision in {"APPROVED_DEMO_ONLY","REJECTED"} and type(reason) is str and reason.strip(),"Review reason required")
    require(not record.resolve().is_relative_to(bundle.resolve()),"Review belongs outside immutable packet")
    require(not record.exists(),"Review file already exists; choose new filename")
    if decision=="APPROVED_DEMO_ONLY":
        s=load(bundle/"summary.json")
        require(s["mission_schedule"]["status"]=="FEASIBLE" and s["innovation_plan"] is not None,"Cannot approve incomplete proposed plan")
    r={"manifest_sha256":d,"reviewer":reviewer.strip(),"decision":decision,"reason":reason.strip(),"scope":"LOCAL_DEMO_ONLY_NOT_CLIENT_APPROVAL"}
    write(record,r);return r
def release(bundle,record,out,expected):
    bundle=Path(bundle);out=Path(out)
    require(type(expected) is str and len(expected)==64,"Expected manifest digest required")
    d=verify(bundle,expected)
    r=load(record);m=load(bundle/"manifest.json")
    require(set(r)=={"manifest_sha256","reviewer","decision","reason","scope"} and r["decision"]=="APPROVED_DEMO_ONLY" and r["manifest_sha256"]==d and r["scope"]=="LOCAL_DEMO_ONLY_NOT_CLIENT_APPROVAL","Review blocked or stale")
    require(type(r["reviewer"]) is str and r["reviewer"].strip() and r["reviewer"].strip().casefold()!=m["requester"].strip().casefold() and type(r["reason"]) is str and r["reason"].strip(),"Invalid review fields")
    s=load(bundle/"summary.json")
    require(s["mission_schedule"]["status"]=="FEASIBLE" and s["innovation_plan"] is not None,"Incomplete proposed plan")
    receipt=out.parent/(out.name+".review.json")
    require(not out.exists() and not receipt.exists() and not out.resolve().is_relative_to(bundle.resolve()),"Output or review receipt exists, or inside packet")
    # Copy exact locally reviewed bytes; no external calls, no client authorization.
    shutil.copytree(bundle,out);verify(out,d)
    write(receipt,r)
    return d
