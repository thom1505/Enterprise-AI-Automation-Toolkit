"""Optional browser acceptance; requires Playwright and Chromium."""
import argparse,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument("page",type=Path);p.add_argument("--shots",type=Path);a=p.parse_args()
with sync_playwright() as pw:
    options={"headless":True,"args":["--no-sandbox"]}
    binary=shutil.which("chromium") or shutil.which("google-chrome")
    if binary:options["executable_path"]=binary
    browser=pw.chromium.launch(**options)
    for width,height in [(1440,1000),(768,1024),(390,844),(320,700)]:
        page=browser.new_page(viewport={"width":width,"height":height},accept_downloads=True)
        errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(a.page.resolve().as_uri())
        assert page.locator("#rank-rows tr").count()==4
        assert page.locator("#stake-rows tr").count()==6
        assert page.locator("#selection-list li").count()==4
        assert page.locator("#used").inner_text()=="$64k"
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"),f"Overflow at {width}"
        page.locator("#group").select_option("Finance")
        assert page.locator("#stake-rows tr").count()==1 and "NEDCO" in page.locator("#stake-rows").inner_text()
        page.locator("#search").fill("no impossible matches")
        assert "0 of 6" in page.locator("#match-count").inner_text()
        page.locator("#search").fill("");page.locator("#group").select_option("")
        page.locator("#budget").evaluate("(e)=>{e.value=0;e.dispatchEvent(new Event('input',{bubbles:true}))}")
        assert page.locator("#export").is_disabled() and "Infeasible" in page.locator("#status").inner_text()
        page.locator("#reset").click()
        with page.expect_download() as d:page.locator("#export").click()
        data=json.loads(d.value.path().read_text())
        assert data["status"]=="SYNTHETIC_EXERCISE_ONLY" and data["plan"]["ids"]==["A","D","E","G"]
        assert not errors,errors
        if a.shots:
            a.shots.mkdir(parents=True,exist_ok=True);page.evaluate("scrollTo(0,0)");page.screenshot(path=str(a.shots/f"r6a-{width}.png"),full_page=True)
        print(f"{width}px: layout, search/filter, infeasible guard and export PASS")
        page.close()
    browser.close()
