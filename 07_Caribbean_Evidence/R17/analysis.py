"""R17 descriptive evidence audit, no individual inference. Python standard library."""
from pathlib import Path
from collections import Counter
import csv, json, hashlib, math, statistics, argparse

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SOURCE_COMMIT = "5de9df832f3be72c4330b5f0c653be238ed56c3f"
SCOPE = "ATG BHS BRB BLZ DMA GRD GUY HTI JAM KNA LCA VCT SUR TTO MSR".split()
INPUTS = ["R15/data/gdi.csv","R15/data/gii.csv","R15/data/local_evidence.csv",
          "R16/data/regional.csv","R16/data/national.csv"]
DIMENSIONS = ["income","schooling","labour","neet"]
LOCAL = {"composition":"ethnic_composition","ethnic_poverty":"ethnic_household_poverty",
         "gender_poverty":"household_head_sex_poverty","survey_discrimination":"survey_discrimination",
         "administrative_complaints":"equality_complaints"}
NATIONAL = {"GBV":"gbv","Disability inclusion":"disability","Social protection":"social_protection",
            "Youth and labour":"youth_labour","Migration inclusion":"migrant_respondents"}
FLAGS = list(LOCAL.values()) + list(NATIONAL.values())

def read_all(base=BASE):
    data, hashes = {}, {}
    for path in INPUTS:
        normalized = (base/path).read_text(encoding="utf-8-sig")
        hashes[path] = hashlib.sha256(normalized.encode()).hexdigest()
        data[path] = list(csv.DictReader(normalized.splitlines()))
        if not data[path] or any(r["iso3"] not in SCOPE for r in data[path]):
            raise ValueError(f"Unexpected scope: {path}")
    return data, hashes

def index(rows):
    d = {r["iso3"]: r for r in rows}
    if len(d) != len(rows) or set(d) != set(SCOPE):
        raise ValueError("Duplicate or missing regional country")
    return d

def number(s, low=0, high=None):
    if s in ("", None): return None
    x = float(s)
    if not math.isfinite(x) or x < low or (high is not None and x > high):
        raise ValueError(f"Invalid numeric value {s}")
    return x

def pair(row, f, m, high=None):
    a,b = number(row[f],high=high),number(row[m],high=high)
    return (a,b) if a is not None and b is not None else None

def analyze(data):
    gdi, gii, local, regional, national = [data[p] for p in INPUTS]
    gdi,gii,regional = map(index,(gdi,gii,regional))
    flags = {c:set() for c in SCOPE}
    for rows,key,mapping in [(local,"kind",LOCAL),(national,"domain",NATIONAL)]:
        for r in rows:
            if r[key] not in mapping: raise ValueError("Unknown evidence category")
            if number(r["value"]) is not None: flags[r["iso3"]].add(mapping[r[key]])
    coverage, pairs = [], []
    for c in SCOPE:
        a,b,d = gdi[c],gii[c],regional[c]
        income=pair(a,"gni_f","gni_m")
        school=pair(a,"mean_school_f","mean_school_m")
        labour=pair(b,"lfpr_f_2023","lfpr_m_2023",100)
        if "HOLD_LFPR" in b["quality_note"]: labour=None
        neet=pair(d,"neet_female","neet_male",100)
        if income and income[1] == 0: raise ValueError("Zero male income denominator")
        values=[income,school,labour,neet]
        row={"iso3":c,"country":a["country"]}
        row.update({k:int(v is not None) for k,v in zip(DIMENSIONS,values)})
        row["paired_streams"]=sum(row[k] for k in DIMENSIONS)
        row.update({k:int(k in flags[c]) for k in FLAGS})
        coverage.append(row)
        out={"iso3":c,"country":a["country"]}
        for k,v in zip(DIMENSIONS,values):
            out[k+"_f"]=None if v is None else v[0]
            out[k+"_m"]=None if v is None else v[1]
            out[k+"_metric"]=None if v is None else (100*v[0]/v[1] if k=="income" else v[0]-v[1])
        pairs.append(out)
    counts={k:sum(r[k] for r in coverage) for k in DIMENSIONS+FLAGS}
    metrics={}
    for k in DIMENSIONS:
        val=[r[k+"_metric"] for r in pairs if r[k+"_metric"] is not None]
        metrics[k]={"n":len(val),"median":statistics.median(val) if val else None,
                    "female_higher":sum(x> (100 if k=="income" else 0) for x in val),
                    "equal":sum(x== (100 if k=="income" else 0) for x in val)}
    return coverage,pairs,{"countries":len(SCOPE),"stream_counts":counts,
        "complete_four_streams":[r["iso3"] for r in coverage if r["paired_streams"]==4],
        "coverage_histogram":{str(i):sum(r["paired_streams"]==i for r in coverage) for i in range(5)},
        "any_national_type":sum(any(r[k] for k in FLAGS) for r in coverage),
        "regional_metrics":metrics,
        "income_schooling_joint":{"n":sum(r["income_metric"] is not None and r["schooling_metric"] is not None for r in pairs),
                                  "higher_female_schooling_lower_female_income":sum(r["income_metric"] is not None and r["schooling_metric"] is not None and r["income_metric"]<100 and r["schooling_metric"]>0 for r in pairs)},"national_records":{"R15":len(local),"R16":len(national)},
        "explicit_sex_by_ethnicity_outcome_tables_identified":0,
        "joint_outcome_scope":"Manual schema/content audit of these two frozen transcriptions only; not a claim about all available Caribbean data.",
        "status":"EXPLORATORY_SECONDARY_EVIDENCE_AUDIT","source_commit":SOURCE_COMMIT}

def write_csv(path, rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,default=HERE/"results")
    args=p.parse_args(); args.output.mkdir(parents=True,exist_ok=True)
    data,hashes=read_all(); cov,pairs,summary=analyze(data)
    summary["input_sha256_normalized_text"]=hashes
    write_csv(args.output/"coverage.csv",cov);write_csv(args.output/"paired_indicators.csv",pairs)
    (args.output/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
