"""Optional Playwright/Chromium acceptance checks; real local browser, no network."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from evidence import BASE,load
def check(path,chromium=None,screenshot_dir=None):
 data=load(BASE/'results/dashboard_data.json'); count=0
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=chromium,headless=True,args=['--no-sandbox'])
  for w,h in [(1440,900),(390,844)]:
   page=b.new_page(viewport={'width':w,'height':h})
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(path.resolve().as_uri());page.wait_for_selector('#source-rows tr')
   assert page.locator('#source-count').inner_text()==f"{data['summary']['sources']} matching source records";count+=1
   assert page.locator('#page-status').inner_text().startswith('Showing 1–12')
   page.click('#next');assert '13–24' in page.locator('#page-status').inner_text();count+=1
   page.select_option('#country','TTO');page.fill('#search','MICS');assert 'TTO' not in page.locator('#source-rows').inner_text() or 'MICS' in page.locator('#source-rows').inner_text()
   assert 'MICS' in page.locator('#source-rows').inner_text();count+=1
   page.fill('#search','unfindable_x');assert 'No source matches' in page.locator('#source-rows').inner_text();count+=1
   page.fill('#search','');page.click('[data-tab="analysis-panel"]');assert '41.2 percentage points' in page.locator('#diagnostics').inner_text();assert 'Safely managed drinking water service' in page.locator('#observation-rows').inner_text();count+=1
   page.select_option('#country','BLZ');assert '25.6 percentage points' in page.locator('#diagnostics').inner_text();count+=1
   page.select_option('#country','MSR');assert 'Review required' in page.locator('#census-rows').inner_text();assert 'No archived' in page.locator('#internet-chart').inner_text();count+=1
   page.click('[data-tab="quality-panel"]');assert 'Review required' in page.locator('#conflict-rows').inner_text();count+=1
   page.select_option('#country','ALL');page.select_option('#gap-status','not_yet_located');assert str(data['summary']['not_yet_located_slots'])+' matching' in page.locator('#gap-summary').inner_text();count+=1
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1');count+=1
   if screenshot_dir:
    screenshot_dir.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(screenshot_dir/f'quality_{w}.png'),full_page=True)
   page.click('[data-tab="source-panel"]');page.select_option('#country','ALL');page.select_option('#kind','restricted_catalog');assert 'restricted catalog' in page.locator('#source-rows').inner_text();count+=1
   assert not errors,errors;count+=1
   page.close()
  b.close()
 return {'checks':count,'viewports':[1440,390],'status':'PASS','limitations':'Local Chromium checks; not a full accessibility audit or live GitHub Pages test.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--page',type=Path,default=BASE.parents[1]/'docs/r13/index.html');p.add_argument('--chromium');p.add_argument('--screenshots',type=Path);a=p.parse_args();print(json.dumps(check(a.page,a.chromium,a.screenshots),indent=2))
