"""Generate the integrated public metadata/diagnostic snapshot from versioned evidence.
Run from any directory: python platform/build.py. No network or dependencies.
"""
import csv,json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/"platform"
def j(path):return json.loads((ROOT/path).read_text(encoding="utf-8"))
def rows(path):
    with (ROOT/path).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
R13="07_Caribbean_Evidence/R13";R14="07_Caribbean_Evidence/R14";E="08_Economic_Intelligence"
country_rows=j(R13+"/data/countries.json")
countries={x["iso3"]:x["name"] for x in country_rows}
categories={}
for k in "CENSUS MICS SLC HBS LFS CPA ABSTRACT ACCOUNTS AGCENSUS DHS BUSINESS TIMEUSE VITAL MIGRATION MPI OFFICE".split():categories[k]="Statistics & surveys"
for k in "NDS MTDP".split():categories[k]="National strategy & policy"
for k in "CCA CIP UNDP CDB WB IDB IMF".split():categories[k]="UN & donor strategy"
for k in "UNRESULT EVAL".split():categories[k]="UN reports & evaluations"
for k in "NDC NAP ENV".split():categories[k]="Climate & infrastructure"
for k in "BUDGET PSIP".split():categories[k]="Budget & fiscal policy"
categories["ICT"]="Digital development"
sources=[];idmap={}
def add(release,id,country,category,title,publisher,url,kind,period,notes,checked,access="Public source link; respect publisher rights"):
    if not url or not url.startswith("https://"):return
    # Exact URL + country deduplication only. Keep original source identifiers and conflicting metadata visible through provenance.
    match=next((r for r in sources if r["country"]==country and r["url"]==url),None)
    provenance={"release":release,"id":id,"checked":checked}
    if match:
        match["provenance"].append(provenance)
    else:
        match=dict(key=release+":"+id,country=country,category=category,title=title,publisher=publisher,url=url,kind=kind,period=period or "",note=notes or "",checked=checked or "",access=access,provenance=[provenance])
        sources.append(match)
    idmap[release+":"+id]=match["key"]
for r in j(R13+"/data/sources.json"):
    add("R13",r["id"],r["country"],categories.get(r["document_type"],"Other evidence"),r["title"],r["publisher"],r["url"],{"portal":"Discovery portal","restricted_catalog":"Restricted catalogue","report":"Publication","dataset_summary":"Data summary","notice":"Notice","archive":"Archived data"}.get(r["kind"],r["kind"]),str(r.get("reference_period") or r.get("publication_year") or ""),r["notes"],r["verified_on"],r["access"])
domain={"Fiscal":"Budget & fiscal policy","Macro":"Economy & trade","Household":"Statistics & surveys","Monetary":"Economy & trade","Commercial":"Economy & trade","Development":"UN & donor strategy","Trade":"Economy & trade","Procurement":"Procurement & grants","Sector":"Budget & fiscal policy"}
for r in rows(E+"/data/source_registry.csv"):
    kind=r["kind"]
    add("E01",r["id"],r["country"],domain.get(r["domain"],"Other evidence"),r["title"],r["publisher"],r["url"],kind,"",r["notes"],r["verified_on"],r["access"])
for r in rows(E+"/E02/data/sources.csv"):
    add("E02",r["source_id"],r["country"],"Budget & fiscal policy",r["title"],"Official source; see linked publication",r["url"],"Fiscal source table",r["vintage"],r["locator"]+"; "+r["scope"]+"; "+r["note"],"2026-12-21")
for r in rows(E+"/E03/data/sources.csv"):
    cat={"Financing project":"Development financing","Award notice":"Procurement & grants","Reported trade":"Economy & trade","Survey":"Statistics & surveys","Portal only":"Procurement & grants","Methods":"Statistics & surveys"}.get(r["kind"],"Budget & fiscal policy")
    add("E03",r["id"],r["country"],cat,r["title"],r["publisher"],r["url"],r["kind"],"",r["locator"],r["checked"])
for r in j("platform/supplemental_sources.json"):
    add("P01",r["id"],r["country"],r["category"],r["title"],r["publisher"],r["url"],r["kind"],r["period"],r["note"],"2026-12-21")
# Source identifiers in alignment are resolved from original registries.
def lookup(id):
    for rel in ["P01","R13","E03","E01","E02"]:
        if rel+":"+id in idmap:return idmap[rel+":"+id]
    raise ValueError("Unknown source "+id)
alignment=j("platform/alignment.json")
for r in alignment:r["source_keys"]=[lookup(x) for x in r.pop("sources")]
# Use published inventory statuses and missing values without imputation.
inventory=rows(R13+"/results/document_inventory.csv")
dims=rows(R14+"/results/dimension_matrix.csv")
for r in dims:
    for k in ["document_slots","located","discovery","pending","report_observations"]:r[k]=int(r[k])
    r["dimension"]=int(r["dimension"])
internet={}
for r in rows(R13+"/results/archived_internet_use.csv"):
    if r["year"]=="2024":
        internet[r["iso3"]]=dict(value=float(r["value"]) if r["value"] else None,year=2024,status=r["status"],footnote=r["footnote"],source=lookup("REG-WDI-INTERNET"),vintage=r["provider_lastupdated"])
obs=rows(R13+"/results/selected_report_observations.csv")
for r in obs:r["source_key"]=lookup(r["source_id"])
macro=[r for r in rows(E+"/data/macro_snapshot.csv") if r["country"] in countries]
for r in macro:r["source_key"]=lookup(r["source_id"])
projects=rows(E+"/E03/data/projects.csv")
for r in projects:r["source_key"]=idmap["E03:"+r["source"]]
opps=j("platform/opportunities.json")
catalog=j("catalog/research_catalog.json")
r14=j(R14+"/results/summary.json")
summary=dict(country_profiles=len(countries),sources=len(sources),registry_records=sum(len(s["provenance"]) for s in sources),dashboard_count=sum(bool(e["dashboard"]) for e in catalog["entries"]),release_count=len(catalog["entries"]),dimension_cells=len(dims),opportunities=len(opps),projects=len(projects),as_of="2026-12-21")
# Keep country names and source record metadata separate from actual measured indicators.
payload=dict(summary=summary,countries=countries,sources=sources,dimension_matrix=dims,inventory=inventory,internet=internet,observations=obs,macro=macro,projects=projects,opportunities=opps,alignment=alignment,benchmark=r14["benchmark"],source_commit="83d11e4cb414c3f39864eca0fd899ba0f72ea149")
out=ROOT/"docs/assets/intelligence.json";out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(payload,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
print(json.dumps(summary,indent=2))
