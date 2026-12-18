"""Optional acquisition of official WDI 2020–2024 records. Network required.
The bundled rounded snapshot remains unchanged. Raw responses are retained.
No imputation, no silent latest-year substitution, no secrets required.
"""
import argparse
import csv
import datetime
import hashlib
import json
import math
from pathlib import Path
from urllib.request import Request, urlopen
from inclusion import COUNTRIES

INDICATORS={
 "IT.NET.USER.ZS":"Internet use (% of population)",
 "IT.NET.USER.FE.ZS":"Female internet use (% of female population)",
 "IT.NET.USER.MA.ZS":"Male internet use (% of male population)",
 "IT.NET.BBND.P2":"Fixed broadband subscriptions per 100 people",
}
YEARS=tuple(range(2020,2025))
def parse_response(doc, indicator):
    if not isinstance(doc,list) or len(doc)!=2 or not isinstance(doc[0],dict) or not isinstance(doc[1],list):
        raise ValueError("Unexpected WDI response payload")
    meta,records=doc
    if int(meta.get("pages",0))!=1 or int(meta.get("page",0))!=1 or int(meta.get("total",-1))!=len(records):
        raise ValueError("Incomplete or paginated response")
    seen={}
    for r in records:
        key=(r["countryiso3code"],int(r["date"]))
        if key[0] not in COUNTRIES or key[1] not in YEARS or r["indicator"]["id"]!=indicator:
            raise ValueError("Unexpected country/year/indicator")
        if key in seen: raise ValueError("Duplicate country-year")
        value=r["value"]
        if value is not None:
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<0:
                raise ValueError("Invalid numeric observation")
            if indicator!="IT.NET.BBND.P2" and value>100:
                raise ValueError("Rate exceeds 100")
            if r.get("obs_status")=="F":
                raise ValueError("Forecast observation in historical series")
        seen[key]=(value,r.get("obs_status",""),r.get("footnote",""))
    return [{"iso3":c,"year":y,"indicator":indicator,"value":seen.get((c,y),(None,"",""))[0],
        "status":"absent_row" if (c,y) not in seen else "reported_null" if seen[(c,y)][0] is None else "observed",
        "obs_status":seen.get((c,y),(None,"",""))[1],"footnote":seen.get((c,y),(None,"",""))[2]}
        for c in COUNTRIES for y in YEARS]

def derive(rows):
    lookup={(r["iso3"],r["year"],r["indicator"]):r["value"] for r in rows}
    gaps=[]
    for c in COUNTRIES:
        for y in YEARS:
            f=lookup.get((c,y,"IT.NET.USER.FE.ZS")); m=lookup.get((c,y,"IT.NET.USER.MA.ZS"))
            gaps.append({"iso3":c,"year":y,"female_pct":f,"male_pct":m,
                         "female_minus_male_pp":None if f is None or m is None else f-m})
    coverage=[{"indicator":i,"year":y,"observed":sum(r["indicator"]==i and r["year"]==y and r["value"] is not None for r in rows),
               "cohort":len(COUNTRIES)} for i in INDICATORS for y in YEARS]
    trends=[]
    for c in COUNTRIES:
        v0=lookup.get((c,2020,"IT.NET.USER.ZS")); v1=lookup.get((c,2024,"IT.NET.USER.ZS"))
        trends.append({"iso3":c,"internet_use_2020":v0,"internet_use_2024":v1,
                       "change_pp":None if v0 is None or v1 is None else v1-v0})
    return gaps,coverage,trends

def write_csv(path, rows):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True,help="New output directory outside public repo")
    a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    rows=[]; sources=[]
    for i in INDICATORS:
        url=f"https://api.worldbank.org/v2/country/{';'.join(COUNTRIES)}/indicator/{i}?source=2&date=2020:2024&format=json&per_page=1000&footnote=y"
        with urlopen(Request(url,headers={"User-Agent":"Bridgewell-R4a-research/1.0","Accept":"application/json"}),timeout=60) as response:
            raw=response.read(10_000_001)
        if len(raw)>10_000_000: raise ValueError("Response too large")
        doc=json.loads(raw); parsed=parse_response(doc,i)
        path=a.output/(i+".json"); path.write_bytes(raw)
        sources.append({"indicator":i,"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"source_updated":doc[0].get("lastupdated")})
        rows.extend(parsed)
    gaps,coverage,trends=derive(rows)
    write_csv(a.output/"observations.csv",rows)
    write_csv(a.output/"coverage.csv",coverage)
    write_csv(a.output/"gender_gaps.csv",gaps)
    write_csv(a.output/"internet_use_change.csv",trends)
    (a.output/"manifest.json").write_text(json.dumps({"status":"complete","retrieved_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "source":"World Bank WDI / ITU","expected_grid":len(COUNTRIES)*len(YEARS)*len(INDICATORS),
        "observed":sum(r["value"] is not None for r in rows),"sources":sources},indent=2)+"\n",encoding="utf-8")
    print("WDI ACQUISITION COMPLETE; inspect manifest, missingness and source revisions before publishing")
if __name__=="__main__":
    main()
