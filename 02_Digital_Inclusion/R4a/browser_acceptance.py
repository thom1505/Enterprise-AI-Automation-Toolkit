"""Optional browser acceptance: playwright and Chromium installed separately."""
from pathlib import Path
import csv
import io
import argparse
from playwright.sync_api import sync_playwright

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--chromium",type=str,default=None)
    p.add_argument("--screenshot-dir",type=Path)
    a=p.parse_args()
    page_path=Path(__file__).resolve().parents[2]/"docs/digital-inclusion.html"
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=a.chromium,headless=True)
        for width in (1440,390,320):
            page=browser.new_page(viewport={"width":width,"height":1000},accept_downloads=True)
            errors=[]
            page.on("pageerror",lambda error:errors.append(str(error)))
            page.goto(page_path.as_uri())
            assert page.locator("tr[data-value]").count()==13
            assert page.locator("#scenario").inner_text()=="7 of 13 below 80%; mean shortfall 6.0 pp"
            for target,count in [(70,2),(90,11),(95,13)]:
                page.select_option("#target",str(target))
                assert page.locator("#scenario").inner_text().startswith(f"{count} of 13 below {target}%")
                assert page.locator("td.status").all_inner_texts().count("Below")==count
            page.select_option("#target","80")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            with page.expect_download() as event: page.click("#download")
            download=event.value
            assert download.suggested_filename=="internet_use_snapshot.csv"
            with open(download.path(),encoding="utf-8",newline="") as handle:
                records=list(csv.DictReader(handle))
            assert len(records)==14 and any(r["iso3"]=="SUR" and r["year"]=="2023" for r in records)
            assert not errors,errors
            if a.screenshot_dir:
                a.screenshot_dir.mkdir(parents=True,exist_ok=True)
                page.screenshot(path=a.screenshot_dir/f"r4a_{width}.png",full_page=True)
            page.close()
            print(f"PASS: {width}px, target controls, source CSV download, zero page errors, no horizontal overflow")
        browser.close()
if __name__=="__main__": main()
