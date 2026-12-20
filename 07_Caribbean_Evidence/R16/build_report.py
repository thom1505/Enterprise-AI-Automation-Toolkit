"""Build a printable, source-linked illustrated research note from R16 results."""
from pathlib import Path
import argparse,html,json
BASE=Path(__file__).resolve().parent
esc=lambda x:html.escape(str(x),quote=True)
def row(label,values,colors,maximum=100,unit='%'):
 inner=''
 for val,color in zip(values,colors):
  if val is None:continue
  inner+=f'<div class="track"><div class="bar {color}" style="width:{min(100,val/maximum*100):.4f}%"></div><span>{val:g}{unit}</span></div>'
 return '<div class="row"><span>'+esc(label)+'</span><div>'+inner+'</div></div>'
def build(data,out):
 d=json.loads(data.read_text(encoding='utf8'));e=d['r16'];reg=e['regional'];nat=e['national'];s=e['summary'];name={p['iso3']:p['country'] for p in d['profiles']}
 def source(k):
  r=e['sources'][k];return f'<a href="{esc(r["url"])}">{esc(r["title"])}</a>'
 def local(metric,c,groups):
  rr={r['group']:r['value'] for r in nat if r['metric']==metric and r['iso3']==c}
  return ''.join(row(g,[rr[g]],['teal']) for g in groups)
 migrant=''.join(row(name[c],[v['migrant_share']],['teal']) for c,v in reg.items() if v['migrant_share'] is not None)
 neet=''.join(row(name[c],[v['neet_female'],v['neet_male']],['teal','indigo']) for c,v in reg.items() if v['neet_female'] is not None)
 social=local('Bottom-two-quintile households receiving any transfer or benefit','JAM',['All bottom-two-quintile households','Male-headed household','Female-headed household'])
 disability=local('Functional difficulty in at least one domain','JAM',['All children','Poorest wealth quintile','Richest wealth quintile','Male','Female'])
 ipv=''
 for c in ['GRD','GUY','JAM','SUR','TTO']:
  r={x['metric']:x for x in nat if x['iso3']==c and x['domain']=='GBV'}
  y=r['Lifetime physical and/or sexual IPV']['period'];ipv+=row(name[c]+' ('+y+')',[r['Lifetime physical and/or sexual IPV']['value'],r['Prior 12 months physical and/or sexual IPV']['value']],['teal','indigo'])
 h=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Bridgewell | Inclusive development research note</title><style>
 *{{box-sizing:border-box}}body{{margin:0;font:16px/1.6 system-ui,sans-serif;color:#243747;background:#f3f6f7}}header{{background:#132d43;color:white;padding:30px max(22px,calc((100% - 960px)/2));}}header a{{color:#d1e7f5}}h1{{font-size:clamp(2rem,4vw,2.7rem);line-height:1.2;margin:12px 0}}main{{max-width:1000px;margin:auto;padding:20px}}section{{background:white;padding:22px;border:1px solid #dce5e9;border-radius:10px;margin:16px 0}}h2{{line-height:1.25;font-size:1.4rem}}p{{margin:0 0 12px}}a{{color:#08638a}}.small{{font-size:.86rem;color:#526777}}.row{{display:grid;grid-template-columns:minmax(110px,1fr) minmax(130px,2fr);align-items:center;gap:12px;margin:8px 0;font-size:.88rem}}.track{{display:flex;align-items:center;min-height:22px;position:relative;gap:5px;background:#f0f5f6;margin:3px 0}}.bar{{height:12px;flex:none;border-radius:2px}}.teal{{background:#087d78}}.indigo{{background:#596997}}.track span{{font-weight:650;font-variant-numeric:tabular-nums}}.legend{{font-size:.85rem;display:flex;gap:18px;flex-wrap:wrap}}.legend b{{display:inline-block;width:12px;height:12px;margin-right:6px}}.note{{border-left:4px solid #d59c35;background:#fff8e8;padding:12px}}button{{padding:9px 12px;font:inherit;border:0;border-radius:5px;background:#132d43;color:white;cursor:pointer}}@media(max-width:480px){{main{{padding:10px}}section{{padding:12px}}.row{{gap:6px}}}}@media print{{body,section,header{{background:white!important;color:#222}}main{{padding:0}}header{{padding:0}}header a,button{{display:none}}section{{border:0;padding:8px 0;break-inside:avoid}}.bar{{print-color-adjust:exact;-webkit-print-color-adjust:exact}}}}
 </style></head><body><header><a href="index.html">Integrated dashboard</a><p>BRIDGEWELL ADVISORY · R16 RESEARCH NOTE</p><h1>Migration, youth opportunity and inclusive development</h1><p>Caribbean comparative evidence and national case studies · 19 December 2026</p></header><main>
 <section><h2>Overview</h2><p>Six regional indicators: {s['regional_observations']}/{s['regional_cells']} observed cells; {s['national_observations']} national observations. Exploratory aggregate research, no causal or individual intersectional inference.</p><p><a href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/blob/main/07_Caribbean_Evidence/R16/REPORT.md">Full research methodology and references</a></p><button onclick="window.print()">Print / save PDF</button></section>
 <section><h2>Figure 1. International migrant stock share, 2024</h2><p>{s['observed_migrant_stock_sum']:,} estimated migrants in 14 observed members; observed-country median share {s['regional_statistics']['migrant_share']['median']:.2f}%.</p><p class="small">Estimated percentage of total resident population; Montserrat unavailable. Not immigration flow or integration.</p>{migrant}<p class="small">{source('WDI_MIG_SHARE')} · {source('WDI_MIG_COUNT')}</p></section>
 <section><h2>Figure 2. Youth not in employment, education or training, 2025</h2><p>Female rate higher in {s['female_neet_higher']}/{s['regional_statistics']['neet_gap_f_m']['n']} matched members; median paired gap {s['regional_statistics']['neet_gap_f_m']['median']:.2f} percentage points.</p><div class="legend"><span><b class="teal"></b>Female</span><span><b class="indigo"></b>Male</span></div><p class="small">Percent of respective youth population ages 15–24; modelled ILO estimates. Five members missing.</p>{neet}<p class="small">{source('WDI_NEET_F')} · {source('WDI_NEET_M')}</p></section>
 <section><h2>Figure 3. National physical and/or sexual intimate partner violence</h2><div class="legend"><span><b class="teal"></b>Lifetime</span><span><b class="indigo"></b>Prior 12 months</span></div><p class="small">Ever-partnered women ages 15–64; historic survey field years shown; no country ranking or current-status inference.</p>{ipv}<p class="small">{source('UNW_IPV')}</p></section>
 <section><h2>Figure 4. Jamaica child functional difficulty, 2022</h2><p class="small">Ages 2–17, percent reported by caregivers with difficulty in at least one domain, selected marginal groups; not diagnosis.</p>{disability}<p class="small">{source('JAM_FUNCTION')}</p></section>
 <section><h2>Figure 5. Jamaica social transfers, 2022</h2><p class="small">Percentage of households in bottom two asset-wealth quintiles reporting receipt in preceding three months. Not individual recipient coverage or proof of eligibility.</p>{social}<p class="small">{source('JAM_TRANSFER_HH')}</p></section>
 <section><h2>Policy implications and limits</h2><p>Validate education-to-employment pathways, accessible services, social support navigation and safe referral with national statistical agencies and affected communities. Historical national instruments and modelled current-vintage WDI measures cannot be merged into an equality score.</p><p class="note">Source display observations and report transcriptions need independent double-entry and raw archive verification. No survey-design-adjusted sampling uncertainty, causal mechanism or independent review. IOM DTM respondent observations are non-probability and not population estimates.</p></section>
 </main></body></html>'''
 out.parent.mkdir(parents=True,exist_ok=True);out.write_text(h,encoding='utf8',newline='\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=BASE/'results/dashboard_data.json');p.add_argument('--out',type=Path,default=BASE.parents[1]/'docs/r16/research-report.html');a=p.parse_args();build(a.data,a.out)
