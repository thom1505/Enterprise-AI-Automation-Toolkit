"""Run actual Chromium browser acceptance against a temporary local server.
Uses fictional info only; no external messages, authentication or uploads.
"""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import argparse,json,re

ROOT=Path(__file__).resolve().parents[1]
def test(base):
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for w,h in [(1440,900),(768,1024),(390,844),(320,740)]:
            page=browser.new_page(viewport={"width":w,"height":h},accept_downloads=True)
            errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)))
            def overflow():assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),("overflow",w,page.url)
            page.goto(base,wait_until="domcontentloaded");page.get_by_role("heading",name=re.compile("Development intelligence",re.I)).first.wait_for()
            page.wait_for_function("document.querySelector('.brand img').complete && document.querySelector('.brand img').naturalWidth > 0")
            overflow()
            if w<=840:
                page.get_by_role("button",name="Menu",exact=True).click()
                assert page.get_by_role("navigation",name="Main navigation").is_visible()
            page.goto(base+"jewel-ali.html",wait_until="domcontentloaded")
            page.get_by_role("heading",name="Jewel Ali",exact=True).wait_for()
            assert page.locator("#expertise article").count()==8
            assert "Former Chief of Mission" in page.locator(".founder-highlights").inner_text()
            assert "not been independently reviewed" in page.locator("#leadership").inner_text()
            overflow()
            page.goto(base+"client-platform.html#team",wait_until="domcontentloaded")
            founder=page.locator("#team-list article").filter(has_text="Jewel Ali")
            founder.get_by_role("link",name="View full professional profile").wait_for()
            assert "Founder & Lead Consultant" in founder.inner_text()
            page.goto(base+"development-intelligence.html",wait_until="domcontentloaded")
            page.get_by_text("224 source references",exact=False).first.wait_for()
            page.locator("#country").select_option("GUY");assert "Guyana" in page.locator("#country-stats").inner_text()
            page.locator("#source-search").fill("MICS");assert "MICS" in page.locator("#source-rows").inner_text()
            page.locator("#source-search").fill("not-a-real-source-12345");assert "No records" in page.locator("#source-rows").inner_text()
            page.locator("#opportunity-sector").select_option("Engineering & climate");assert "3 notices" in page.locator("#opp-count").inner_text()
            overflow()
            page.goto(base+"client-engagement.html?service=engineering",wait_until="domcontentloaded");assert page.locator("#service").input_value()=="engineering";page.locator("#sample").click()
            page.locator("#attachments").set_input_files({"name":"fictional-test.txt","mimeType":"text/plain","buffer":b"Fictional, nonconfidential test."})
            page.locator("#acknowledge").check();page.locator("#engagement-form button[type=submit]").click()
            assert "fictional-test.txt" in page.locator("#brief").inner_text() and "not attached" in page.locator("#brief").inner_text()
            with page.expect_download() as d:page.locator("#brief-download").click()
            data=json.loads(Path(d.value.path()).read_text());assert data["status"]=="LOCAL_DRAFT_NOT_SUBMITTED";assert data["document_references"][0]["name"]=="fictional-test.txt"
            overflow()
            page.goto(base+"research.html",wait_until="domcontentloaded");page.locator("#search").fill("gender");assert page.locator("article.card:visible").count()>0;overflow()
            page.goto(base+"governance.html",wait_until="domcontentloaded");page.get_by_role("heading",name="Evidence with accountability.").wait_for();overflow()
            assert not errors,errors
            print(f"PASS {w}px: home, mobile navigation, logo, evidence filters, local attachment metadata and export, research and governance.")
            page.close()
        browser.close()
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--base-url");args=parser.parse_args()
    if args.base_url:test(args.base_url.rstrip("/")+"/")
    else:
        server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(ROOT/"docs")));Thread(target=server.serve_forever,daemon=True).start()
        try:test(f"http://127.0.0.1:{server.server_port}/")
        finally:server.shutdown()
