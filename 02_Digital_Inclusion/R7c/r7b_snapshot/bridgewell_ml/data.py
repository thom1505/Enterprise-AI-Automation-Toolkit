"""Strict WDI acquisition, explicit missingness and leakage-aware feature construction."""
import csv,hashlib,json,math,time,urllib.request,urllib.error
from datetime import datetime,timezone
from pathlib import Path
COUNTRIES="ATG BHS BRB BLZ DMA GRD GUY HTI JAM KNA LCA VCT SUR TTO".split()
YEARS=tuple(range(2000,2025))
IND="IT.NET.USER.ZS"
URL=f"https://api.worldbank.org/v2/country/{';'.join(COUNTRIES)}/indicator/{IND}?source=2&date=2000:2024&format=json&per_page=1000&footnote=y"
GRID={(c,y) for c in COUNTRIES for y in YEARS}
FEATURES=("lag1","lag2","lag3","target_year")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"Duplicate JSON key");d[k]=v
    return d
def decode(raw):
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda s:(_ for _ in ()).throw(ValueError("Nonfinite JSON")))
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,obj):Path(path).write_bytes((json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode())
def write_csv(path,rows,fields):
    with Path(path).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(rows)
def fetch():
    for n in range(3):
        try:
            req=urllib.request.Request(URL,headers={"User-Agent":"Bridgewell-R7b-research/0.7.1","Accept":"application/json"})
            with urllib.request.urlopen(req,timeout=35) as response:
                require(response.geturl().startswith("https://api.worldbank.org/"),"Unexpected API redirect")
                raw=response.read(5_000_001)
            require(len(raw)<=5_000_000,"API response exceeds size guard")
            rows,meta=parse(raw)
            return raw,rows,meta
        except (OSError,urllib.error.URLError,ValueError) as exc:
            print(f"WDI acquisition attempt {n+1}/3: {type(exc).__name__}: {exc}",flush=True)
            if n<2:time.sleep(3*(n+1))
    raise RuntimeError("WDI acquisition failed. No live-data result may be published.")
def parse(raw):
    doc=decode(raw)
    require(type(doc) is list and len(doc)==2 and type(doc[0]) is dict and type(doc[1]) is list,"Unexpected API response")
    meta,data=doc
    require(str(meta.get("sourceid"))=="2","Unexpected API dataset; expected WDI source 2")
    require(int(meta.get("page",0))==int(meta.get("pages",0))==1 and int(meta.get("total",-1))==len(data),"Incomplete or paginated API response")
    require(0<len(data)<=len(GRID),"Invalid record count")
    rows={}
    for r in data:
        require(type(r) is dict and type(r.get("indicator")) is dict and r["indicator"].get("id")==IND,"Unexpected indicator")
        try:k=(r["countryiso3code"],int(r["date"]))
        except (KeyError,TypeError,ValueError) as exc:raise ValueError("Invalid observation key") from exc
        require(k in GRID and k not in rows,"Unknown or duplicate observation")
        require("value" in r,"Missing value field")
        v=r["value"];status=r.get("obs_status") or ""
        require(type(status) is str,"Unexpected observation status")
        require(v is None or (type(v) in (int,float) and math.isfinite(v) and 0<=v<=100),"Invalid percentage")
        # Exclude explicitly designated forecasts; never convert blanks to zero.
        classification="forecast_flag" if status.upper()=="F" else "reported_null" if v is None else "observed"
        rows[k]={"iso3":k[0],"year":k[1],"value":v,"status":classification,"obs_status":status,"footnote":r.get("footnote") or ""}
    for c,y in GRID-rows.keys():rows[c,y]={"iso3":c,"year":y,"value":None,"status":"absent_row","obs_status":"","footnote":""}
    return [rows[k] for k in sorted(rows)],{"source_updated":meta.get("lastupdated"),"api_records":len(data),"expected_grid":len(GRID)}
def split_name(y):
    if y<=2018:return "train"
    if y<=2021:return "validation"
    return "test"
def panel(rows):
    require(len(rows)==len(GRID) and {(r["iso3"],r["year"]) for r in rows}==GRID,"Grid mismatch")
    v={(r["iso3"],r["year"]):r["value"] for r in rows if r["status"]=="observed"}
    out=[];coverage=[]
    for c in COUNTRIES:
        for y in range(2003,2025):
            missing=[t for t in [y-3,y-2,y-1,y] if (c,t) not in v]
            s=split_name(y);coverage.append({"iso3":c,"target_year":y,"split":s,"eligible":not missing,"missing_years":";".join(map(str,missing))})
            if not missing:
                out.append({"iso3":c,"target_year":y,"split":s,"lag1":v[c,y-1],"lag2":v[c,y-2],"lag3":v[c,y-3],"target":v[c,y]})
    return out,coverage
def partitions(rows,check=True):
    parts={s:[r for r in rows if r["split"]==s] for s in ("train","validation","test")}
    require(len({(r["iso3"],r["target_year"]) for r in rows})==len(rows),"Duplicate model row")
    if check:
        for s,n in [("train",70),("validation",20),("test",20)]:
            require(len(parts[s])>=n and len({r["iso3"] for r in parts[s]})>=8,"Insufficient eligible observations or countries: "+s)
        require({r["target_year"] for r in parts["validation"]}=={2019,2020,2021} and {r["target_year"] for r in parts["test"]}=={2022,2023,2024},"Missing validation/test target year")
        require(max(r["target_year"] for r in parts["train"])<min(r["target_year"] for r in parts["validation"]) and max(r["target_year"] for r in parts["validation"])<min(r["target_year"] for r in parts["test"]),"Temporal split overlap")
    return parts
def receipt(raw,meta,kind):
    return {"source_url":URL,"indicator":IND,"license":"CC BY 4.0 (WDI web indicator terms; attribute ITU)","retrieved_utc":datetime.now(timezone.utc).isoformat(),"sha256":sha(raw),"acquisition":kind,**meta}
