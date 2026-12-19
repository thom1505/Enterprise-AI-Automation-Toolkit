"""Build a public dashboard from versioned synthetic R12 assessment outputs."""
import argparse,json
from pathlib import Path
from assess import HERE,canonical,load,evaluate,get_catalog
def build():
    items=[]
    for code in ("NGO","REFERRAL","UTILITY","PAYMENT"):
        path=HERE/"results"/(code+".json")
        result=load(path)
        if result["mode"]!="synthetic" or path.read_bytes()!=canonical(evaluate(load(HERE/"examples"/(code+".json")),get_catalog())):
            raise ValueError("Only replay-verified synthetic results may be published here")
        # Public projection: no submitted notes, reviewer names, evidence IDs or raw data.
        records=[{k:r[k] for k in ("id","dimension","title","phase","owner","blocking","required_level","status","meets_declared_evidence","action","evidence")} for r in result["controls"]]
        items.append({k:result[k] for k in ("case_id","title","gate","counts","dimensions")} | {"controls":records})
    data=json.dumps(items,ensure_ascii=True,separators=(",",":")).replace("<","\\u003c")
    return TEMPLATE.replace("__DATA__",data)
TEMPLATE='''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bridgewell | Digital transformation assurance</title>
<style>
:root{color-scheme:light;--navy:#132b40;--muted:#526577;--teal:#147773;--bg:#f2f6f8;--border:#dee6eb;--amber:#815214}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--navy);font:16px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:#12677b;text-underline-offset:3px}a:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #a86b16;outline-offset:3px}.wrap{max-width:1200px;margin:auto;padding:24px}header{background:var(--navy);color:white}nav{display:flex;flex-wrap:wrap;gap:18px;font-size:.9rem}header a{color:#d9e9ed}h1{font-size:clamp(1.9rem,4vw,3rem);line-height:1.15;margin:26px 0 12px;letter-spacing:-.035em}header p{color:#dce9ef;max-width:74ch}h2{font-size:1.35rem;line-height:1.25;margin:0 0 12px}p{margin:0 0 12px}.notice{background:#fff6e5;border-left:4px solid #a86b16;padding:14px 18px;margin-bottom:20px}.panel,.metric{background:white;border:1px solid var(--border);border-radius:12px;padding:20px}.panel{margin-bottom:20px}.filters{display:flex;flex-wrap:wrap;align-items:end;gap:14px;margin-bottom:20px}.filters>div{flex:1;min-width:220px}label{display:block;font-weight:650;font-size:.9rem;margin-bottom:6px}select{padding:10px;color:var(--navy);background:white;border:1px solid #8fa4b2;border-radius:6px;font:inherit;width:100%}.check{display:flex;align-items:center;gap:8px;margin:0;padding:10px 0}.cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:20px}.metric strong{display:block;font-size:clamp(1.55rem,3vw,2.4rem);line-height:1.2;font-variant-numeric:tabular-nums}.metric span,.note,footer{color:var(--muted);font-size:.9rem}.bars{display:grid;gap:14px}.barline{display:grid;grid-template-columns:140px minmax(0,1fr) 56px;align-items:center;gap:14px}.track{height:13px;background:#e7edf0;border-radius:20px;overflow:hidden}.fill{height:100%;background:var(--teal);border-radius:20px}.num{text-align:right;font-variant-numeric:tabular-nums}.gate{color:var(--amber);font-weight:700}.table-wrap{overflow:auto;margin-top:10px}table{border-collapse:collapse;width:100%;min-width:760px;font-size:.9rem}th,td{text-align:left;vertical-align:top;padding:12px;border-bottom:1px solid var(--border)}thead th{background:#edf3f5;white-space:nowrap}td:nth-child(2){min-width:150px}td:last-child{min-width:240px}.status{font-weight:650}.gap,.unknown{color:var(--amber)}.tested,.documented{color:#17625b}ul{padding-left:20px}li{margin:5px 0}.cols{display:grid;grid-template-columns:1fr 1fr;gap:20px}.source{font-size:.9rem}@media(max-width:650px){.wrap{padding:18px 14px}.cards,.cols{grid-template-columns:1fr}.panel,.metric{padding:16px}.barline{grid-template-columns:100px minmax(0,1fr) 44px;gap:10px}.filters>div{min-width:100%}}@media print{header{background:white;color:#111}header p,header a{color:#222}.filters{display:none}.panel{break-inside:avoid}table{min-width:0}}
</style></head>
<body><header><div class="wrap"><nav aria-label="Research navigation"><a href="../index.html">Bridgewell Advisory</a><a href="../r11/index.html">Prospective research (R11)</a><a href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/main/05_Shared_Infrastructure/R12">Code and methodology</a></nav><h1>Digital transformation assurance</h1><p>Evidence requirements for digital inclusion, public infrastructure, AI governance, cybersecurity and sustainable delivery.</p></div></header>
<main class="wrap"><div class="notice"><strong>Fictional consultancy demonstrations.</strong> This is Bridgewell's own checklist, not an official UNDP or ITU assessment. Declared evidence is not authenticated; no deployment approval is granted.</div>
<section class="filters" aria-label="Assessment filters"><div><label for="case">Programme concept</label><select id="case"><option value="NGO">NGO operations framework</option><option value="REFERRAL">Public service referral</option><option value="UTILITY">Utility and geospatial data</option><option value="PAYMENT">Emergency assistance payments</option></select></div><div><label for="dimension">Assessment dimension</label><select id="dimension"><option value="All">All dimensions</option><option>Infrastructure</option><option>Governance</option><option>Capacity</option><option>Finance</option><option>Trust</option></select></div><label class="check"><input type="checkbox" id="open-only" checked> Outstanding actions only</label></section>
<noscript><div class="notice">JavaScript is required for interactive evidence filtering. Review the linked GitHub results for the full static records.</div></noscript>
<section class="cards" aria-label="Selected-case evidence counts" aria-live="polite"><div class="metric"><span>Applicable controls</span><strong id="applicable">22</strong><span>Case scope</span></div><div class="metric"><span>Declared requirements met</span><strong id="met">8</strong><span>Not independently verified</span></div><div class="metric"><span>Unresolved blocking controls</span><strong id="blockers">13</strong><span id="gate" class="gate">Known gap — blocked</span></div></section>
<section class="panel"><h2>Five readiness dimensions</h2><p class="note">Declared requirements met / applicable controls. Counts are not maturity scores.</p><div class="bars" id="bars"></div></section>
<section class="panel"><h2 id="action-heading">Evidence action register</h2><p class="note" id="result-count" aria-live="polite"></p><div class="table-wrap" role="region" aria-label="Evidence actions table" tabindex="0"><table><thead><tr><th scope="col">Control</th><th scope="col">Declared status</th><th scope="col">Phase / responsible role</th><th scope="col">Evidence required / proposed action</th></tr></thead><tbody id="rows"></tbody></table></div></section>
<section class="panel cols"><div><h2>Trinidad and Tobago context</h2><p>UNDP’s December 2026 country AI landscape summary identifies stronger emerging capability in public-sector AI and the ecosystem than in oversight and trust/safety. Use its findings to guide consultation and evidence collection, not as a Bridgewell country score.</p><a href="https://www.undp.org/trinidad-and-tobago/publications/trinidad-and-tobago-artificial-intelligence-landscape-assessment">Read the UNDP country report</a></div><div><h2>Delivery and review</h2><p>Start with service needs; assess authority and affected users; compare architectures and alternatives; design controls and financing; independently test, review and hand over.</p><a href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/main/05_Shared_Infrastructure/R12">Runbook, source register and acceptance templates</a></div></section>
<footer>Bridgewell independent advisory method · no authenticated client evidence, country maturity ranking or approval.</footer></main>
<script type="application/json" id="evidence">__DATA__</script><script>
"use strict";
const data=JSON.parse(document.getElementById("evidence").textContent);
const get=id=>document.getElementById(id), cs=get("case"), dim=get("dimension"), only=get("open-only");
const dimensions=["Infrastructure","Governance","Capacity","Finance","Trust"];
const label={unknown:"Unknown",gap:"Known gap",documented:"Documented",tested:"Tested"};
function make(tag,content){const el=document.createElement(tag);if(content!==undefined)el.textContent=content;return el}
function render(){
 const item=data.find(d=>d.case_id===cs.value);if(!item)return;
 get("applicable").textContent=item.counts.applicable;get("met").textContent=item.counts.declared_requirements_met;
 get("blockers").textContent=item.counts.unresolved_blockers;
 get("gate").textContent={BLOCKED_KNOWN_GAP:"Known gap — blocked",EVIDENCE_INCOMPLETE:"Evidence incomplete",HUMAN_REVIEW_REQUIRED:"Human review required"}[item.gate];
 const bars=get("bars");bars.replaceChildren();
 for(const d of dimensions){
   const counts=item.dimensions[d],line=make("div"),track=make("div"),fill=make("div"),n=make("span",counts.declared_requirements_met+"/"+counts.applicable);
   line.className="barline";track.className="track";fill.className="fill";n.className="num";
   fill.style.width=(counts.applicable?100*counts.declared_requirements_met/counts.applicable:0)+"%";track.append(fill);line.append(make("span",d),track,n);bars.append(line);
 }
 const list=item.controls.filter(r=>(dim.value==="All"||r.dimension===dim.value)&&(!only.checked||!r.meets_declared_evidence));
 list.sort((a,b)=>Number(b.blocking)-Number(a.blocking)||Number(b.status==="gap")-Number(a.status==="gap")||a.id.localeCompare(b.id));
 get("result-count").textContent=list.length+" controls shown · "+item.title;
 const body=get("rows");body.replaceChildren();
 for(const r of list){
   const tr=make("tr"),th=make("th",r.id+" · "+r.title);th.scope="row";
   const st=make("td",label[r.status]+(r.blocking?" · blocking":" · advisory"));st.className="status "+r.status;
   const own=make("td",r.phase+" / "+r.owner);
   const act=make("td",r.evidence+" Required level: "+r.required_level+". "+(r.meets_declared_evidence?"Declared requirement met; verify independently.":r.action));
   tr.append(th,st,own,act);body.append(tr);
 }
 if(!list.length){const row=make("tr"),td=make("td","No controls match these filters.");td.colSpan=4;row.append(td);body.append(row)}
}
for(const e of [cs,dim,only])e.addEventListener("change",render);render();
</script></body></html>'''
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);args=p.parse_args()
    with args.out.open("x",encoding="utf-8",newline="\n") as f:f.write(build())
