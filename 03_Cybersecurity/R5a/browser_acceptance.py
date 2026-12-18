"""Optional development test: pip install playwright; playwright install chromium."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
from assessment import ROOT,load,assess
import csv,io
page_path=ROOT.parent.parent/"docs/cybersecurity.html"
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True, executable_path=os.environ.get("BRIDGEWELL_CHROMIUM") or shutil.which("chromium") or None)
    for width in (1440,390):
        page=browser.new_page(viewport={"width":width,"height":900},accept_downloads=True)
        errors=[];page.on("pageerror",lambda exc:errors.append(str(exc)))
        page.goto(page_path.as_uri())
        assert page.locator("#register tr").count()==18
        for s in load(ROOT/"scenarios.json"):
            page.select_option("#scenario",s["id"])
            for budget in (0,24,41):
                page.locator("#budget").fill(str(budget))
                expected=assess(load(ROOT/"catalog.json"),s,budget)
                got=page.evaluate("current")
                assert got["plan"]==expected["plan"],(s["id"],budget)
                assert got["pending"]==expected["unscheduled"]
        page.select_option("#scenario","A")
        page.select_option("#status","Unknown")
        assert page.locator("#register tr").count()==3
        page.fill("#search","unlikely-deliberate-no-match")
        assert page.locator("#register").inner_text()=="No controls match these filters."
        page.fill("#search","")
        page.select_option("#status","")
        page.select_option("#function","Govern")
        assert page.locator("#register tr").count()==3
        page.fill("#budget","24")
        with page.expect_download() as dl:
            page.click("#download")
        with open(dl.value.path(),encoding="utf-8",newline="") as f:
            rows=list(csv.DictReader(f))
        expected=assess(load(ROOT/"catalog.json"),load(ROOT/"scenarios.json")[0],24)
        assert [r["id"] for r in rows]==[r["id"] for r in expected["plan"]]
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors,errors
        page.close()
    browser.close()
print("Browser acceptance: 1440px and 390px; scenario, filter, search, planning parity, download, width, no page errors: PASS")
