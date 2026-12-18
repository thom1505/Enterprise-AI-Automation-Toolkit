"""Optional local browser regression test, requires Playwright and Chromium.
Run from repo root: python 02_Digital_Inclusion/R10/browser_acceptance.py
"""
import argparse
import csv
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

NAMES = {"persistence":"Persistence","local_drift":"Local drift","mean_change":"Mean change",
         "damped_drift":"Fixed damped drift","nested_damped_drift":"Tuned damped drift",
         "logit_trend":"Logistic trend","gompertz_trend":"Gompertz trend","fixed_ridge":"Fixed ridge",
         "nested_scaled_ridge":"Tuned scaled ridge","fixed_rf":"Fixed forest","nested_rf":"Tuned forest"}

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--chromium",default=None,help="Chromium executable path (otherwise use Playwright browser)")
    arg.add_argument("--repo",type=Path,default=Path.cwd())
    arg.add_argument("--risk-page",type=Path,default=None,help="Optional generated risk dashboard, relative or absolute")
    a=arg.parse_args()
    repo=a.repo.resolve()
    risk=(a.risk_page or repo/"docs/r9-2/dashboard.html").resolve()
    with (repo/"02_Digital_Inclusion/R9_2/country_weight_metrics.csv").open() as f:
        costs=list(csv.DictReader(f))
    with (repo/"02_Digital_Inclusion/R10/results/decision_regret.csv").open() as f:
        regrets=list(csv.DictReader(f))
    checks=0
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=a.chromium,headless=True,args=["--no-sandbox"])
        for width in [390,1440]:
            page=browser.new_page(viewport={"width":width,"height":900})
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(risk.as_uri())
            page.locator("#weight").wait_for()
            assert page.locator("#weight").get_attribute("aria-valuetext")=="0%"
            assert page.get_by_role("slider",name="Weight on worst-country error",exact=True).count()==1
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),("risk page overflows",width)
            for design in ["caribbean_rolling","caribbean_loco"]:
                page.locator("#design").select_option(design)
                R=[r for r in costs if r["design"]==design]
                Z=[r for r in regrets if r["design"]==design]
                expected_regret=min(Z,key=lambda r:float(r["worst_regret"]))
                assert NAMES[expected_regret["method"]] in page.locator("#regretBest").inner_text()
                assert f'{float(expected_regret["worst_regret"]):.3f} pp' in page.locator("#regretBest").inner_text()
                for w in range(101):
                    page.locator("#weight").evaluate("(el,w)=>{el.value=String(w);el.dispatchEvent(new Event('input',{bubbles:true}));}",w)
                    values=sorted(((1-w/100)*float(r["macro_mae"])+w/100*float(r["worst_country_mae"]),r["method"]) for r in R)
                    winners={NAMES[m] for v,m in values if abs(v-values[0][0])<1e-10}
                    expected=f'{values[0][0]:.3f} pp'
                    assert page.locator("#weight").get_attribute("aria-valuetext")==f"{w}%"
                    best=page.locator("#best").inner_text()
                    assert all(x in best for x in winners) and expected in best,(width,design,w,best,expected)
                    assert page.locator("#rows tr").count()==11
                    checks+=1
                page.locator("#weight").press("Home")
                assert page.locator("#weight").get_attribute("aria-valuetext")=="0%"
                page.locator("#weight").press("End")
                assert page.locator("#weight").get_attribute("aria-valuetext")=="100%"
                for m in NAMES:
                    page.locator("#method").select_option(m)
                    assert page.locator("#bands tr").count()==3
            assert not errors,errors
            page.goto((repo/"docs/r10/research-paper.html").as_uri())
            page.locator("#policy").wait_for()
            page.evaluate("Promise.all(Array.from(document.images).map(i=>{i.loading='eager';return i.decode()}))")
            assert page.evaluate("Array.from(document.images).every(i=>i.complete&&i.naturalWidth>0)")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),("paper overflows",width)
            assert page.locator("#policy").count()==1 and page.locator("#limitations").count()==1
            assert not errors,errors
            page.close()
        browser.close()
    print(json.dumps({"status":"PASS","viewport_widths":[390,1440],"risk_weight_scenarios_checked":checks,
                      "keyboard_home_end":True,"accessible_label_and_value":True,"manuscript_images":True,
                      "method_band_filters":44,"browser":"Chromium"},indent=2))
if __name__=="__main__":main()
