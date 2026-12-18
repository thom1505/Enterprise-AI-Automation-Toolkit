"""Optional rendered browser verification; not executed in development."""
import argparse,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument("page",type=Path);a=p.parse_args()
with sync_playwright() as pw:
    o={"headless":True,"args":["--no-sandbox"]}
    if shutil.which("chromium"):o["executable_path"]=shutil.which("chromium")
    browser=pw.chromium.launch(**o)
    for width in (1440,768,390,320):
        page=browser.new_page(viewport={"width":width,"height":900},accept_downloads=True)
        errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(a.page.resolve().as_uri())
        assert page.locator("#ai-recall").inner_text()=="86.7%"
        for tab in ("mission","evidence","calendar","validation"):
            page.locator(f'[data-tab="{tab}"]').click()
            assert page.locator("#"+tab).is_visible()
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),f"{tab}: overflow at {width}"
        page.locator('[data-tab="evidence"]').click();page.locator("#stream").select_option("innovation")
        assert page.locator("#evidence-rows tr").count()==5
        with page.expect_download() as d:page.locator("#export").click()
        assert json.loads(d.value.path().read_text())["status"]=="UNREVIEWED_PUBLIC_DEMONSTRATION"
        assert not errors,errors
        print(f"{width}px rendered layout and interaction checks passed")
        page.close()
    browser.close()
