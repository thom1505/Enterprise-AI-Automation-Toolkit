"""Deterministic data and navigation checks. Run from root: python platform/validate.py."""
import csv,json,hashlib,subprocess,sys
from collections import Counter
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/"docs"
P=ROOT/"platform"
def assert_(test,message):
    if not test:raise AssertionError(message)
data=json.loads((DOC/"assets/intelligence.json").read_text())
sources=data["sources"]
keys={s["key"] for s in sources};summary=data["summary"]
assert_(len(keys)==len(sources)==summary["sources"],"Unique source keys")
assert_(len({(s["country"],s["url"]) for s in sources})==len(sources),"Unique country+URL")
assert_(sum(len(s["provenance"]) for s in sources)==summary["registry_records"],"All source records retained")
assert_(all(s["url"].startswith("https://") and s["title"] and s["publisher"] and s["provenance"] for s in sources),"Source metadata")
assert_(len(data["countries"])==15 and len(data["dimension_matrix"])==180,"Country dimensions")
assert_(all(n==12 for n in Counter(r["iso3"] for r in data["dimension_matrix"]).values()),"12 dimensions per CARICOM profile")
assert_(all(r["located"]+r["discovery"]+r["pending"]==r["document_slots"] for r in data["dimension_matrix"]),"Document coverage status sums")
assert_(len(data["inventory"])==630,"R13 checklist completeness")
assert_(all(r["iso3"] in data["countries"] for r in data["inventory"]),"Inventory country codes")
assert_(all(r["source_key"] in keys for k in ("observations","macro","projects") for r in data[k]),"Observation and project source references")
assert_(all(r["source"] in keys and (r["value"] is None or 0 <= r["value"] <= 100) for r in data["internet"].values()),"Internet comparison reference and range")
assert_(all(k in keys for r in data["alignment"] for k in r["source_keys"]),"Policy references")
assert_(len({r["id"] for r in data["opportunities"]})==summary["opportunities"],"Unique opportunity IDs")
assert_(all(r["url"].startswith("https://www.caribank.org/") and r["deadline"] for r in data["opportunities"]),"Opportunity link / deadline")
assert_(len(data["projects"])==summary["projects"],"Financing counts")
cat=json.loads((ROOT/"catalog/research_catalog.json").read_text())
assert_(sum(bool(r["dashboard"]) for r in cat["entries"])==summary["dashboard_count"],"Dashboard count")
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.paths=[];self.references=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:self.ids.append(a["id"])
        if tag in {"a","link","script","img"}:
            for k in {"href","src"}:
                if k in a:self.paths.append(a[k])
        if tag=="label" and "for" in a:self.references.append(a["for"])
pages=["index.html","development-intelligence.html","research.html","client-engagement.html","governance.html","jewel-ali.html"]
parsed={}
for rel in pages:
    f=DOC/rel;parser=Page();parser.feed(f.read_text())
    parsed[rel]=parser
    assert_(len(parser.ids)==len(set(parser.ids)),f"Duplicate ids: {rel}")
    assert_(set(parser.references)<=set(parser.ids),f"Label references: {rel}")
for rel,p in parsed.items():
    for target in p.paths:
        link=urlsplit(target)
        if link.scheme or link.netloc:continue
        if link.path:
            path=DOC/unquote(link.path)
            if path.is_dir():path=path/"index.html"
            assert_(path.exists(),f"{rel}: broken path {target}")
        if link.fragment:
            dest=link.path or rel
            if dest in parsed:assert_(link.fragment in parsed[dest].ids,f"{rel}: broken anchor {target}")
assert_((DOC/"assets/bridgewell-logo.png").stat().st_size>0,"Original published logo exists")
# Verify repeat generation byte-for-byte; compare only generated platform artifacts.
generated=[DOC/"assets/intelligence.json",DOC/"client-platform.html",P/"profiles/Jewel_Ali_Public_Profile.md"]+[DOC/p for p in pages if p!="research.html"]
profile=json.loads((P/"profiles/jewel-ali.json").read_text())
assert_(len(profile["expertise"])==8 and len(profile["highlights"])==4,"Founder profile scope")
assert_("jewel-ali.html" in (DOC/"index.html").read_text() and "jewel-ali.html" in (DOC/"client-platform.html").read_text(),"Founder profile links")
old={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in generated}
subprocess.run([sys.executable,str(P/"build.py")],check=True)
subprocess.run([sys.executable,str(P/"generate_pages.py")],check=True)
assert_(all(hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in old.items()),"Deterministic regeneration")
print("PASS: platform data, source traceability, 15 x 12 diagnostic cells, opportunity metadata, page links and deterministic regeneration.")
