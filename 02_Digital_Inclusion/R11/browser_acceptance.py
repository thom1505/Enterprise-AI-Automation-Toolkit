"""Optional browser acceptance: pip install playwright; playwright install chromium."""
from pathlib import Path
import argparse
import os
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser();p.add_argument('--page',default=(ROOT/'docs/r11/index.html').as_uri());a=p.parse_args()
    reference=json.loads((Path(__file__).resolve().parent/'results/synthetic_run/score/summary.json').read_text())
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_EXECUTABLE'))
        for width in (390,768,1440):
            page=browser.new_page(viewport={'width':width,'height':900})
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(a.page,wait_until='load')
            assert page.locator('h1').inner_text()=='Prospective validation laboratory'
            assert page.locator('.notice').inner_text().startswith('Fictional workflow demonstration')
            assert page.locator('#vintage option').count()==2
            for vintage in ('first','latest','first'):
                page.select_option('#vintage',vintage)
                rows=page.locator('#metric-rows tr')
                assert rows.count()==3
                for i,method in enumerate(('persistence','local_drift','mean_change')):
                    nums=[float(x) for x in rows.nth(i).locator('td').all_text_contents()]
                    for k,num in zip(('mae_pp','rmse_pp','bias_pp','max_abs_pp'),nums):
                        assert abs(num-reference['scores'][vintage][method][k])<=0.00501
            assert page.locator('table').count()==2
            assert page.locator('table').nth(1).locator('tbody tr').count()==6
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert not errors,errors
            print(f'{width}px: viewport, vintage controls, metric parity, coverage and JS errors PASS')
            page.close()
        browser.close()
if __name__=='__main__':main()
