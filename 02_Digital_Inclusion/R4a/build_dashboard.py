"""Reproducibly render the offline report page from the frozen snapshot."""
import argparse
import csv
import json
from html import escape
from pathlib import Path
from inclusion import load_snapshot,summarize,SNAPSHOT,SOURCE

def render():
    rows=load_snapshot(); s=summarize(rows)
    observed=sorted([r for r in rows if r["year"]==s["year"]],key=lambda r:(-r["internet_use_pct"],r["country"]))
    body_rows="".join(f'<tr data-value="{r["internet_use_pct"]}"><th scope="row">{escape(r["country"])}</th><td><div class="plot"><span class="fill" style="width:{r["internet_use_pct"]}%"></span><span class="threshold" aria-hidden="true"></span></div></td><td class="num">{r["internet_use_pct"]}%</td><td class="status"></td></tr>' for r in observed)
    alt_rows="".join(f'<tr><th scope="row">{escape(r["country"])}</th><td>{r["year"]}</td><td>{r["internet_use_pct"]}%</td></tr>' for r in s["excluded"])
    return '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bridgewell | Digital Inclusion R4a</title>
<style>
:root{--ink:#18283b;--navy:#12263b;--muted:#465a6c;--teal:#176b67;--gold:#d9b167;--line:#dee6e8;--bg:#f6f8f7}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--ink)}a{color:#175c69}
header{background:var(--navy);color:white;padding:24px max(5%,calc((100% - 1100px)/2)) 38px}
header a{color:#f2d197}nav{display:flex;gap:18px;flex-wrap:wrap;margin-bottom:32px;font-size:14px}
.eyebrow{color:#f2d197;font-size:13px;font-weight:700;letter-spacing:.11em;text-transform:uppercase}
h1{font-size:clamp(32px,5vw,54px);letter-spacing:-.04em;line-height:1.05;margin:13px 0}
header p{max-width:770px;margin:.7rem 0 0;color:#e0e8ef}main{max-width:1100px;margin:auto;padding:25px 4% 48px}
.summary{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:28px}
.metric{background:#fff;border:1px solid var(--line);padding:18px;border-radius:8px}
.metric strong{display:block;color:var(--teal);font-size:32px;line-height:1.15;font-variant-numeric:tabular-nums}
.metric small{display:block;color:var(--muted);font-size:14px;margin-top:5px}
section{background:#fff;border:1px solid var(--line);padding:22px;border-radius:8px;margin-bottom:20px}
h2{margin:0 0 6px;font-size:23px;letter-spacing:-.02em}p{margin:7px 0 15px}.sub{color:var(--muted);font-size:14px}
.controls{display:flex;align-items:center;gap:15px;flex-wrap:wrap;margin:18px 0}label{font-weight:600}select,button{font:inherit;padding:8px 12px;border:1px solid #8c9da8;border-radius:6px;background:white;color:var(--ink)}
button{background:var(--teal);color:white;border-color:var(--teal);cursor:pointer}a:focus-visible,button:focus-visible,select:focus-visible{outline:3px solid #cb8d00;outline-offset:3px}
.result{background:#e8f3ef;border-left:4px solid var(--teal);padding:10px 14px;margin-bottom:12px}
table{width:100%;border-collapse:collapse;font-size:14px}th,td{border-bottom:1px solid var(--line);padding:11px 8px;text-align:left}
thead th{background:#eef3f3;color:var(--ink);font-size:12px}.num{font-variant-numeric:tabular-nums;font-weight:700;text-align:right;white-space:nowrap}.plot{height:16px;position:relative;background:#edf1f2;border-radius:2px;min-width:75px}
.fill{display:block;height:100%;background:var(--teal);border-radius:2px}.threshold{position:absolute;top:-3px;bottom:-3px;left:80%;border-left:2px dashed #18283b}.status{font-size:12px;white-space:nowrap}
.legend{font-size:12px;color:var(--muted);margin-top:8px}.note{padding:10px 14px;background:#f8f1e4;border-left:4px solid #a57d37}ul{padding-left:20px}
footer{font-size:13px;color:var(--muted);padding-top:12px}
@media(max-width:640px){main{padding:18px 3% 32px}.summary{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.metric{padding:12px}.metric strong{font-size:27px}section{padding:12px}th,td{padding:8px 4px}table{font-size:12px}.status{white-space:normal;min-width:49px}.plot{min-width:40px}.controls{gap:8px}nav{gap:12px;margin-bottom:20px}}
</style></head>
<body><header><nav aria-label="Main navigation"><a href="index.html">Bridgewell</a><a href="research-lab.html">Research laboratory</a><a href="workflow-lab.html">Supervised workflows</a></nav>
<div class="eyebrow">Bridgewell Advisory · R4a</div><h1>Digital inclusion in the Caribbean</h1>
<p>2024 internet-use baseline, evidence coverage and policy-planning scenarios for 14 sovereign CARICOM members. Independent research; not an ITU assessment.</p></header>
<main><div class="summary">
<div class="metric"><strong>'''+f'{s["mean_pct"]:.1f}%'+'''</strong><small>Unweighted country mean</small></div>
<div class="metric"><strong>'''+f'{s["median_pct"]:.0f}%'+'''</strong><small>Median country rate</small></div>
<div class="metric"><strong>'''+f'{s["range_pp"]} pp'+'''</strong><small>Between-country range</small></div>
<div class="metric"><strong>'''+f'{s["included"]}/{s["cohort_size"]}'+'''</strong><small>Common-year coverage</small></div></div>
<section><h2>Internet use — 2024 comparison</h2><p class="sub">Rounded percentage of individuals using the internet, reported by WDI from ITU. No population weighting.</p>
<div class="controls"><label for="target">Illustrative target</label><select id="target"><option value="70">70%</option><option value="80" selected>80%</option><option value="90">90%</option><option value="95">95%</option></select><button type="button" id="download">Download source CSV</button></div>
<div id="scenario" role="status" class="result">7 of 13 below 80%; mean shortfall 6.0 pp</div>
<table aria-label="Country internet use and illustrative scenario"><thead><tr><th scope="col">Country</th><th scope="col">0–100%</th><th scope="col">Rate</th><th scope="col">Scenario</th></tr></thead><tbody>'''+body_rows+'''</tbody></table>
<p class="legend">Dashed line: chosen planning threshold. Equal rates meet the threshold. Thresholds are not ITU targets.</p></section>
<section><h2>Evidence coverage and limitations</h2><p>Suriname's latest displayed observation is older and excluded from common-year metrics.</p><table><thead><tr><th scope="col">Country</th><th scope="col">Year</th><th scope="col">Rate</th></tr></thead><tbody>'''+alt_rows+'''</tbody></table>
<p class="note">National internet use does not measure accessibility, affordability, digital skills, safety, device access or connection quality. No priority community, causal effect or validated intervention can be inferred from these data.</p>
<ul><li>Fourteen sovereign CARICOM full members; Montserrat and associate members are outside the selected cohort.</li><li>Whole-percent display values, transcribed 17 December 2026. Not full-precision API data.</li><li>No personal records, missing-value imputation or subgroup estimates.</li></ul></section>
<section><h2>From diagnosis to delivery</h2><p>Proposed consultancy package: source and data-quality register, accessible stakeholder consultation, needs assessment, programme design, results framework, learning session and reporting. Confirm scope, targets, consent and ownership with commissioning partners before implementation.</p><p><a href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/main/02_Digital_Inclusion/R4a">Research code, protocol and consultancy toolkit (repository)</a></p></section>
<footer>Data: <a href="'''+SOURCE+'''">WDI Internet use (ITU), CC BY 4.0</a> · <a href="https://www.itu.int/itu-d/sites/projectumc/aboutumc/">ITU UMC framework</a> · <a href="https://caricom.org/member-states-and-associate-members/">CARICOM membership</a>.</footer>
</main><script>
const rows = '''+json.dumps(observed,ensure_ascii=True)+''';
const sourceCSV = '''+json.dumps(SNAPSHOT.read_text(encoding="utf-8"))+''';
const sel=document.getElementById('target');
function update(){
 const t=Number(sel.value);
 const below=rows.filter(r=>r.internet_use_pct<t).length;
 const shortfall=rows.reduce((a,r)=>a+Math.max(0,t-r.internet_use_pct),0)/rows.length;
 document.getElementById('scenario').textContent=below+' of '+rows.length+' below '+t+'%; mean shortfall '+shortfall.toFixed(1)+' pp';
 document.querySelectorAll('tr[data-value]').forEach(tr=>{
   tr.querySelector('.threshold').style.left=t+'%';
   tr.querySelector('.status').textContent=Number(tr.dataset.value)<t?'Below':'Meets';
 });
}
sel.addEventListener('change',update); update();
document.getElementById('download').addEventListener('click',()=>{
 const url=URL.createObjectURL(new Blob([sourceCSV],{type:'text/csv;charset=utf-8'}));
 const a=document.createElement('a'); a.href=url; a.download='internet_use_snapshot.csv'; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
});
</script></body></html>
'''

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--output",type=Path,required=True); a=p.parse_args()
    a.output.write_text(render(),encoding="utf-8")
