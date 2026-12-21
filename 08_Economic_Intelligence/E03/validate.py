from pathlib import Path
import csv,json,re,math
from urllib.parse import urlsplit
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def read(k):
    with (HERE/"data"/(k+".csv")).open(encoding="utf-8") as f:return list(csv.DictReader(f))
keys=["sector","trade","enterprise","projects","awards","sources"]
data={k:read(k) for k in keys}
summary=json.loads((HERE/"data/summary.json").read_text())
sources={r["id"]:r for r in data["sources"]}
assert len(sources)==len(data["sources"])
assert all(urlsplit(r["url"]).scheme=="https" for r in sources.values())
for k in keys:
    assert summary[k]==len(data[k])
    if k!="sources":
        assert all(r["source"] in sources for r in data[k])
    assert len({tuple(r.items()) for r in data[k]})==len(data[k])
for r in data["sector"]:
    assert r["country"] in summary["countries"]
    assert math.isclose(float(r["amount_million"]),float(r["raw"])*{"dollars":1e-6,"thousand":.001,"million":1,"billion":1000}[r["raw_unit"]])
    assert r["status"] and r["vintage"] and r["scope"]
assert len({(r["country"],r["source"],r["period"],r["status"],r["sector"]) for r in data["sector"]})==len(data["sector"])
for c in summary["countries"]:
    for f in ("Exports (FOB)","Imports (CIF)"):
        rows=[r for r in data["trade"] if r["country"]==c and r["flow"]==f]
        for cat,n in [("Total",1),("Top partners",5),("Top HS6 products (abbreviated)",5),("Processing stage",4)]:
            assert len([r for r in rows if r["category"]==cat])==n
        assert all(math.isclose(float(r["usd_million"]),float(r["raw"])/(1000 if r["raw_unit"]=="USD thousand" else 1)) for r in rows)
assert len({r["project_id"] for r in data["projects"]})==len(data["projects"])
assert all(r["approval_date"] and float(r["original_approved_amount"])>0 for r in data["projects"])
assert all(r["date_type"] and r["currency"] and float(r["amount"])>0 for r in data["awards"])
html=(ROOT/"docs/sector-commercial/index.html").read_text()
payload=json.loads(re.search(r'<script id="payload" type="application/json">(.*?)</script>',html,re.S).group(1))
assert payload["summary"]==summary
for k in keys:
    assert len(payload[k])==len(data[k])
    # CSV preserves all fields, including missing (null/empty).
    for a,b in zip(payload[k],data[k]):
        assert {x:"" if y is None else str(y) for x,y in a.items()}==b
assert not re.search(r"__E03_PAYLOAD__",html)
print("PASS: all datasets unique, source-linked, unit-normalized and consistent with embedded dashboard payload.")
print(summary)
