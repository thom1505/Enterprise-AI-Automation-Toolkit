from playwright.sync_api import sync_playwright
from pathlib import Path
import json,os
p=Path(__file__).resolve().parent.parent/'docs'/'research-lab.html'
with sync_playwright() as w:
 kwargs={'executable_path':os.environ['BRIDGEWELL_CHROMIUM']} if os.environ.get('BRIDGEWELL_CHROMIUM') else {}
 b=w.chromium.launch(headless=True,**kwargs)
 for width,height in [(390,844),(1440,900)]:
  page=b.new_page(viewport={'width':width,'height':height},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(p.read_text())
  assert page.locator('#ai-output').inner_text().find('63.3%')>=0
  page.locator('#threshold').fill('5');assert '13.3%' in page.locator('#ai-output').inner_text()
  with page.expect_download() as d:page.locator('#ai-export').click()
  assert json.loads(Path(d.value.path()).read_text())['metric']['threshold']==.5
  page.locator('[data-tab=inclusion]').click();assert '75.0%' in page.locator('#inc-out').inner_text()
  page.locator('#n').fill('4');page.locator('#device').fill('3');page.locator('#connected').fill('2');page.locator('#inc-form button').click();assert 'Suppressed' in page.locator('#inc-out').inner_text()
  with page.expect_download() as d:page.locator('#inc-export').click()
  assert json.loads(Path(d.value.path()).read_text())['surveyed'] is None
  page.locator('#connected').fill('5');page.locator('#inc-form button').click();assert 'Counts must' in page.locator('#inc-out').inner_text();assert page.locator('#inc-export').is_disabled()
  page.locator('[data-tab=cyber]').click();assert '25.0 points' in page.locator('#cyber-out').inner_text();page.locator('#post').fill('1501');page.locator('#cyber-form button').click();assert 'Check participant' in page.locator('#cyber-out').inner_text()
  page.locator('[data-tab=network]').click();assert '33.3%' in page.locator('#network-out').inner_text();page.locator('input[value="G-F"]').check();assert '40.0%' in page.locator('#network-out').inner_text();assert 'none' in page.locator('#network-out').inner_text()
  with page.expect_download() as d:page.locator('#net-export').click()
  assert len(json.loads(Path(d.value.path()).read_text())['edges'])==6
  page.locator('[data-tab=evidence]').click();assert 'Research protocol' in page.locator('#evidence').inner_text()
  for tab in ['ai','inclusion','cyber','network','evidence']:
   page.locator(f'[data-tab={tab}]').click();assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
  assert not errors,errors
  print(f'PASS {width}x{height}: threshold selection/export, inclusion/suppression/invalid counts/export, cohort calculation/invalid score, network edit/export, evidence navigation, no horizontal overflow or JS errors')
  page.close()
 b.close()
