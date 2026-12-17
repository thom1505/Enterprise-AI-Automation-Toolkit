"""Optional Chromium UI acceptance; requires Playwright and Chromium."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import argparse,json
p=argparse.ArgumentParser();p.add_argument('--chromium');a=p.parse_args()
s=(Path(__file__).resolve().parent.parent/'docs/retrieval-study.html').read_text(encoding='utf-8')
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=a.chromium,headless=True,args=['--no-sandbox'])
    for width,height in [(390,844),(1440,900)]:
        page=b.new_page(viewport={'width':width,'height':height},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(s)
        assert page.locator('#metrics .metric').count()==5
        assert '90.0%' in page.locator('#metrics .metric').nth(1).inner_text()
        page.select_option('#method','1')
        assert '13.3%' in page.locator('#metrics .metric').nth(1).inner_text()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        with page.expect_download() as dl: page.click('#export')
        data=json.loads(Path(dl.value.path()).read_text());assert data['selected']['method']=='BM25 coverage 0.5'
        assert not errors,errors
        print('PASS',width,height,'metric selection, comparison export, no page overflow, no JS errors')
        page.close()
    b.close()
