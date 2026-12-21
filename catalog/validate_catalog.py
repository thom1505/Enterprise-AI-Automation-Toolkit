"""Check research catalogue coverage and static navigation integrity.

Run from any directory: python catalog/validate_catalog.py
Only the Python standard library is required. No network requests are made.
"""
from pathlib import Path
from html.parser import HTMLParser
import json
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REPO = "https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/"
SITE = "https://thom1505.github.io/Enterprise-AI-Automation-Toolkit/"

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.cards = 0
        self.ids = []
    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            self.ids.append(props["id"])
        if tag == "a" and "href" in props:
            self.hrefs.append(props["href"])
        if tag == "article" and props.get("class") == "card":
            self.cards += 1

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def repo_path(href, base):
    if href.startswith(REPO + "blob/main/"):
        return ROOT / unquote(href[len(REPO + "blob/main/"):])
    if href.startswith(REPO + "tree/main/"):
        return ROOT / unquote(href[len(REPO + "tree/main/"):])
    if href.startswith(SITE):
        return DOCS / unquote(urlsplit(href[len(SITE):]).path)
    parsed = urlsplit(href)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    return base / unquote(parsed.path)

def main():
    data = json.loads((ROOT / "catalog/research_catalog.json").read_text(encoding="utf-8"))
    groups = {g["key"] for g in data["groups"]}
    entries = data["entries"]
    require(len(groups) == len(data["groups"]), "Duplicate group keys")
    require(len({e["release"] for e in entries}) == len(entries), "Duplicate release ids")
    require(all(e["discipline"] in groups for e in entries), "Unknown discipline")
    require(all(e["status"] in {"current", "supporting", "archive"} for e in entries), "Unknown release status")
    dashboards = [e["dashboard"] for e in entries if e["dashboard"]]
    require(len(dashboards) == len(set(dashboards)), "Duplicate dashboard path")
    reading = [r["path"] for e in entries for r in e["reading"]]
    require(len(reading) == len(set(reading)), "Duplicate selected literature path")
    for path in dashboards + reading + [e["folder"] for e in entries] + [g["folder"] for g in data["groups"]]:
        require((ROOT / path).exists(), f"Unresolved catalogue path: {path}")
    existing = {p.relative_to(ROOT).as_posix() for p in DOCS.rglob("*.html")}
    exempt = {"docs/index.html", "docs/research.html", "docs/client-platform.html", "docs/development-intelligence.html", "docs/client-engagement.html", "docs/governance.html", "docs/jewel-ali.html"}
    require(existing == (set(dashboards) | {p for p in reading if p.startswith("docs/") and p.endswith(".html")} | exempt), "Public HTML inventory does not match catalogue")
    parser = Links()
    parser.feed((DOCS / "research.html").read_text(encoding="utf-8"))
    require(parser.cards == len(entries), "Landing page release count differs from catalogue")
    require(len(parser.ids) == len(set(parser.ids)), "Duplicate HTML element id")
    destinations = set()
    for href in parser.hrefs:
        if href.startswith("#"):
            require(href[1:] in parser.ids, f"Broken fragment: {href}")
            continue
        path = repo_path(href, DOCS)
        if path is not None:
            require(path.exists(), f"Broken landing link: {href}")
            destinations.add(path.resolve())
    for path in dashboards + reading:
        require((ROOT / path).resolve() in destinations, f"Missing landing page resource: {path}")
    for rel in ["README.md", "catalog/README.md", "catalog/LITERATURE.md"]:
        file = ROOT / rel
        for href in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
            path = repo_path(href, file.parent)
            if path is not None:
                require(path.exists(), f"Broken Markdown link in {rel}: {href}")
    print(f"PASS: {len(entries)} release groups, {len(dashboards)} unique dashboards, {len(reading)} selected reading resources; all public HTML pages catalogued and static links resolved.")

if __name__ == "__main__":
    main()
