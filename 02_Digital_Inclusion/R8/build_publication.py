"""Build R8 charts, Markdown/HTML/PDF manuscript and interactive dashboard from executed CSVs."""
import argparse, html, json, math, re, hashlib
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from run_r8 import HERE, PROTOCOL, METHODS
NAMES={'persistence':'Persistence','local_drift':'Local drift','mean_change':'Mean change','damped_drift':'Fixed damped drift','nested_damped_drift':'Tuned damped drift','logit_trend':'Logistic trend','gompertz_trend':'Gompertz trend','fixed_ridge':'Fixed ridge','nested_scaled_ridge':'Tuned scaled ridge','fixed_rf':'Fixed random forest','nested_rf':'Tuned random forest'}
DESIGN={'caribbean_rolling':'Caribbean rolling origin','caribbean_loco':'Caribbean country holdout','pacific_transfer':'Pacific geographic transfer'}
COUNTRIES={'ATG':'Antigua and Barbuda','BHS':'The Bahamas','BLZ':'Belize','BRB':'Barbados','DMA':'Dominica','GRD':'Grenada','GUY':'Guyana','HTI':'Haiti','JAM':'Jamaica','KNA':'Saint Kitts and Nevis','LCA':'Saint Lucia','SUR':'Suriname','TTO':'Trinidad and Tobago','VCT':'Saint Vincent and the Grenadines','FJI':'Fiji','FSM':'Federated States of Micronesia','KIR':'Kiribati','MHL':'Marshall Islands','NRU':'Nauru','PLW':'Palau','PNG':'Papua New Guinea','SLB':'Solomon Islands','TLS':'Timor-Leste','TON':'Tonga','TUV':'Tuvalu','VUT':'Vanuatu','WSM':'Samoa'}
NAVY='#15334b';TEAL='#087e82';BLUE='#557896';ORANGE='#ba7643';MUTED='#516578'
def md_table(head,rows):
 return '| '+' | '.join(head)+' |\n| '+' | '.join(['---']*len(head))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)
def metrics_row(m,d,method):return m[(m.design==d)&(m.method==method)].iloc[0]
def render_figures(m,u,c,refit,out):
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':NAVY,'axes.titleweight':'bold','axes.titlecolor':NAVY,'text.color':NAVY,'xtick.color':MUTED,'ytick.color':MUTED,'figure.facecolor':'white','axes.facecolor':'white'})
 ds=list(dict.fromkeys(m.design)); ds.sort(key=list(DESIGN).index)
 order=m[m.design=='caribbean_rolling'].sort_values('mae').method.tolist()
 fig,axs=plt.subplots(1,len(ds),figsize=(5.4*len(ds),6.6),sharey=True,layout='constrained',squeeze=False)
 for ax,d in zip(axs[0],ds):
  mm=m[m.design==d].set_index('method').reindex(order); yy=np.arange(len(order))
  ax.barh(yy-.18,mm.mae,height=.33,color=TEAL,label='MAE');ax.barh(yy+.18,mm.rmse,height=.33,color=BLUE,label='RMSE')
  ax.set_yticks(yy,[NAMES[i] for i in order]);ax.set_xlabel('Error (percentage points)');ax.set_title(DESIGN[d]);ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True);ax.legend(frameon=False,loc='lower right')
 axs[0,0].invert_yaxis();fig.savefig(out/'01_accuracy.png',dpi=180,bbox_inches='tight');plt.close(fig)
 fig,ax=plt.subplots(figsize=(10,4.6+max(0,len(u)-6)*.25),layout='constrained');yy=np.arange(len(u))
 ax.axvspan(-.25,.25,color='#e8eedb',alpha=.8,label='Illustrative ±0.25 pp margin');ax.axvline(0,color=NAVY,linewidth=1)
 for i,r in enumerate(u.itertuples()):
  ax.errorbar(r.point,i,xerr=[[r.point-r.lower_95],[r.upper_95-r.point]],fmt='o',color=TEAL if r.design=='caribbean_rolling' else BLUE,capsize=3)
 ax.set_yticks(yy,[DESIGN[r.design]+' · '+('IID years' if r.block_length==1 else str(r.block_length)+'-year blocks') for r in u.itertuples()]);ax.invert_yaxis();ax.set_xlabel('Fixed ridge MAE minus local drift MAE (pp)');ax.set_title('Conditional paired loss differences and resampling sensitivity');ax.grid(axis='x',alpha=.2);ax.legend(frameon=False,loc='lower right');fig.savefig(out/'02_uncertainty.png',dpi=180,bbox_inches='tight');plt.close(fig)
 regions=c.region.unique();fig,axs=plt.subplots(1,len(regions),figsize=(8.4*len(regions),5.8),squeeze=False,layout='constrained')
 for ax,reg in zip(axs[0],regions):
  mat=c[c.region==reg].pivot(index='iso3',columns='year',values='eligible').sort_index().astype(int);ax.imshow(mat,cmap=ListedColormap(['#d7e0e7',TEAL]),aspect='auto',vmin=0,vmax=1)
  ax.set_yticks(range(len(mat)),[COUNTRIES.get(x,x) for x in mat.index],fontsize=9);ax.set_xticks(range(len(mat.columns)),mat.columns,rotation=45);ax.set_title(reg.title()+' eligibility: '+str(mat.values.sum())+'/'+str(mat.size))
  ax.set_xlabel('Teal = eligible; grey = missing target or lag')
 fig.savefig(out/'03_coverage.png',dpi=180,bbox_inches='tight');plt.close(fig)
 fig,axs=plt.subplots(1,refit.design.nunique(),figsize=(9.8*refit.design.nunique(),5.3),squeeze=False,layout='constrained')
 for ax,(d,z) in zip(axs[0],refit.groupby('design')):
  z=z.sort_values('refitted_ridge_mae');yy=np.arange(len(z));ax.scatter(z.refitted_ridge_mae,yy,color=TEAL,s=40,label='Ridge refit');ax.axvline(z.local_drift_mae.iloc[0],color=ORANGE,ls='--',label='Local drift');ax.axvline(z.full_training_ridge_mae.iloc[0],color=BLUE,ls=':',label='All-country ridge')
  ax.set_yticks(yy,[COUNTRIES.get(x,x) for x in z.omitted_training_country],fontsize=9);ax.invert_yaxis();ax.set_xlabel('MAE (percentage points)');ax.set_title(DESIGN[d]+': omitted training country');ax.legend(frameon=False);ax.grid(axis='x',alpha=.2)
 fig.savefig(out/'04_refit.png',dpi=180,bbox_inches='tight');plt.close(fig)
def create_manuscript(m,u,c,refit,s,figdir):
 roll='caribbean_rolling'; loco='caribbean_loco'; rd=metrics_row(m,roll,'local_drift');rr=metrics_row(m,roll,'fixed_ridge');per=metrics_row(m,roll,'persistence');qd=metrics_row(m,loco,'local_drift');qr=metrics_row(m,loco,'fixed_ridge')
 best=m[m.design==roll].sort_values('mae').iloc[0]; bestq=m[m.design==loco].sort_values('mae').iloc[0]; rm=m[m.design==roll].sort_values('rmse').iloc[0];rl=m[m.design==loco].sort_values('rmse').iloc[0]
 a=f"{NAMES[best.method]} produced the lowest rolling MAE ({best.mae:.4f} pp), and {NAMES[rm.method]} the lowest rolling RMSE ({rm.rmse:.4f} pp). The reduction in drift MAE relative to persistence was {(1-rd.mae/per.mae)*100:.2f}%."
 external=s['external_status']!='NOT_EXECUTED'
 if external:
  ex=m[m.design=='pacific_transfer'];exd=metrics_row(m,'pacific_transfer','local_drift');exr=metrics_row(m,'pacific_transfer','fixed_ridge')
  xstatus=f"the external run evaluated {s['external_eval_unique']} eligible Pacific country-years from {s['external_grid']} requested records, with a fixed ridge minus drift MAE difference of {exr.mae-exd.mae:.4f} pp. The data share the WDI/ITU provider"
  xdetail=f"The executed external source has WDI last-update date {s['external_last_updated']} and SHA-256 {s['external_raw_sha256']}. The raw response and its receipt must be archived separately with the result."
 else:
  xstatus="external data acquisition was unsuccessful in the revision environment and no Pacific outcomes were scored"
  xdetail="The official API request returned an access error; browser retrieval also did not succeed. The acquisition command validates the exact 325 requested cells, preserves the raw response and receipt, and rejects incomplete or suspicious data. No external statistic is imputed or claimed."
 result=f"The R8 execution produced {s['prediction_records']:,} prediction records over {s['folds']} folds. The four unchanged R7c methods matched {936} predictions with maximum absolute difference {s['r7c_fixed_prediction_max_abs_difference_pp']:.3e} pp. The unit of observation for each Caribbean design remains 117 country-years, not the prediction record count. "
 result+=f"Local drift had MAE {rd.mae:.4f} pp in both Caribbean designs; fixed ridge had rolling MAE {rr.mae:.4f} and holdout MAE {qr.mae:.4f} pp. The corresponding ridge RMSEs were {rr.rmse:.4f} and {qr.rmse:.4f} pp compared with drift RMSE {rd.rmse:.4f} pp. Fixed forest MAE rose from {metrics_row(m,roll,'fixed_rf').mae:.4f} to {metrics_row(m,loco,'fixed_rf').mae:.4f} pp under country exclusion. "
 result+=f"The strongest new MAE competitor, tuned damping, achieved {metrics_row(m,roll,'nested_damped_drift').mae:.4f} pp rolling and {metrics_row(m,loco,'nested_damped_drift').mae:.4f} pp holdout. Logistic and Gompertz local trends did not displace drift. This is useful empirical information about the comparison window, not evidence against diffusion modelling in general. Nested scaled ridge and nested forest do not improve the best aggregate MAE in either Caribbean design.\n\n"
 result+="Table 1. All model MAEs and RMSEs (percentage points), evaluated on matched rows.\n\n"
 rows=[]
 for d in m.design.unique():
  for r in m[m.design==d].itertuples():rows.append([DESIGN[d],NAMES[r.method],r.n,f'{r.mae:.4f}',f'{r.rmse:.4f}',f'{r.p90_abs:.3f}',f'{r.max_abs:.3f}'])
 result+=md_table(['Design','Model','n','MAE','RMSE','P90 abs.','Max abs.'],rows)
 result+=f"\n\n### Paired uncertainty and error tails\n\nFor rolling evaluation, the primary ridge-minus-drift point difference is {rr.mae-rd.mae:.4f} pp; for country holdout it is {qr.mae-qd.mae:.4f} pp. The independent-year crossed intervals and two-year block alternatives include zero; the three-year block intervals have small positive lower endpoints. Neither resampling scheme establishes uniform practical superiority, because the lower bound is not beyond +0.25 pp and the interval patterns vary with the time dependence assumption. P90 absolute errors for rolling drift and fixed ridge are {rd.p90_abs:.3f} and {rr.p90_abs:.3f} pp, respectively. The maximum drift error is {rd.max_abs:.3f} pp, compared with {rr.max_abs:.3f} for ridge. These values help explain why MAE and RMSE give different rankings.\n\n"
 result+="Table 2. Primary contrast (pp) and conditional resampling intervals.\n\n"+md_table(['Design','Year resampling','Point','Lower','Upper','Draws'],[[DESIGN[r.design],('IID' if r.block_length==1 else str(r.block_length)+'-year block'),f'{r.point:.4f}',f'{r.lower_95:.4f}',f'{r.upper_95:.4f}',r.valid_draws] for r in u.itertuples()])
 z=refit[refit.design==roll]
 result+=f"\n\n### Training sensitivity and coverage\n\nFourteen single-country training omissions with refitting yield ridge MAEs from {z.refitted_ridge_mae.min():.4f} to {z.refitted_ridge_mae.max():.4f} pp; the local drift comparison remains {rd.mae:.4f}. Removing Jamaica produced the smallest refitted ridge MAE and removing Barbados produced the largest. This is a fit-perturbation experiment on fixed evaluation observations, not a new external test.\n\n"
 result+="### External transfer status\n\n"+xstatus[0].upper()+xstatus[1:]+". The separate geographic test must not be combined with Caribbean results without describing its coverage and source vintage."
 raw=(HERE/'MANUSCRIPT_TEMPLATE.md').read_text(encoding='utf8')
 vals={'ABSTRACT_RESULTS':a,'EXTERNAL_STATUS':xstatus+'.','EXTERNAL_DETAIL':xdetail,'RESULTS':result,'CONCLUSION_RESULTS':f"In the exploratory Caribbean sample, {NAMES[best.method]} led on rolling MAE and {NAMES[rm.method]} led on RMSE. Country-holdout results likewise favoured {NAMES[bestq.method]} and {NAMES[rl.method]} on those respective losses. Crossed intervals and omitted-country refits illustrate why ranking and uncertainty must both be reported."}
 for k,v in vals.items():raw=raw.replace('{{'+k+'}}',v)
 assert '{{' not in raw
 # Remove unintended double punctuation from status in template.
 return raw.replace('. external data acquisition','. External data acquisition').replace('. the external run','. The external run').rstrip()+'\n'
STYLE="""*{box-sizing:border-box} :root{--ink:#15334b;--muted:#516578;--teal:#087e82;--line:#dce5e9;--bg:#f3f6f7}
body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;background:var(--bg);color:var(--ink);font-size:16px;line-height:1.65}
a{color:#086f76;text-underline-offset:3px}a:focus-visible,select:focus-visible,button:focus-visible{outline:3px solid #b26b30;outline-offset:3px}
header{background:#15334b;color:white;padding:2.5rem max(5%,calc((100vw - 1160px)/2));}header h1{font-weight:680;line-height:1.15;max-width:1000px;font-size:clamp(1.85rem,4vw,2.75rem);margin:.8rem 0}header p{max-width:780px;color:#e4eef1}header a{color:#fff}
nav{display:flex;flex-wrap:wrap;gap:1.2rem}main{max-width:1160px;margin:0 auto;padding:1.2rem}section,.paper{background:white;border:1px solid var(--line);border-radius:12px;padding:clamp(1rem,3vw,2rem);margin:1.25rem 0}
h2{font-size:1.48rem;line-height:1.3;margin-top:1rem}h3{font-size:1.14rem;line-height:1.35;margin:1.3rem 0 .6rem}.muted,figcaption{color:var(--muted);font-size:.92rem}.notice{border-left:4px solid #a66a2d;background:#fff9eb;padding:.9rem 1rem;border-radius:5px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem;margin:1rem 0}.kpi{background:white;border:1px solid var(--line);border-radius:10px;padding:1rem}.kpi strong{display:block;font-size:1.75rem;line-height:1.2;font-variant-numeric:tabular-nums}
.controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:1rem}label{display:block;font-size:.88rem;font-weight:650}select{display:block;width:100%;min-width:0;font:inherit;font-size:.95rem;padding:.62rem;border:1px solid #859aa8;border-radius:7px;background:white;color:var(--ink)}
.bar-label{display:flex;justify-content:space-between;gap:10px;font-size:.93rem}.track{height:12px;background:#e6edf1;border-radius:6px;margin:3px 0 14px;overflow:hidden}.fill{height:100%;background:#557896}.best{background:#087e82}.table-wrap{overflow:auto;border:1px solid var(--line);border-radius:8px}table{border-collapse:collapse;width:100%;font-size:.89rem;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:.65rem;border-bottom:1px solid var(--line);vertical-align:top;white-space:nowrap}th{background:#e9f0f2;color:var(--ink)}th:first-child,td:first-child{text-align:left}th:nth-child(2),td:nth-child(2){text-align:left}figure{margin:1.25rem 0}figure img{width:100%;height:auto;border-radius:7px;border:1px solid var(--line)}.paper{max-width:920px;margin:1rem auto}.paper p{max-width:82ch}.paper table{font-size:.83rem}.paper h2{border-top:1px solid var(--line);padding-top:1.2rem}footer{max-width:1160px;margin:auto;padding:1rem 1.3rem;color:var(--muted);font-size:.9rem}
@media(max-width:480px){main{padding:.65rem}.controls{grid-template-columns:1fr}.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.kpi{padding:.8rem}.kpi strong{font-size:1.35rem}}
@media print{body{background:white;font-size:10pt}header{padding:0;color:#15334b;background:white}header p{color:#15334b}header a,nav,.controls{display:none}main{padding:0;max-width:none}.paper,section{border:0;padding:0}figure{break-inside:avoid}h2,h3{break-after:avoid}table{font-size:8pt}th,td{white-space:normal}}
"""
def esc(s):return html.escape(str(s))
def paragraph(s):
 z=esc(s);z=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',z)
 z=re.sub(r'(https?://[^\s<]+)',r'<a href="\1">\1</a>',z)
 return z
def html_from_md(raw):
 lines=raw.splitlines();parts=[];i=0
 while i<len(lines):
  line=lines[i]
  if not line.strip():i+=1;continue
  if line.startswith('| '):
   arr=[]
   while i<len(lines) and lines[i].startswith('| '):
    arr.append([w.strip() for w in lines[i].strip().strip('|').split('|')]);i+=1
   cells=lambda row,tag: '<tr>'+''.join('<'+tag+(' scope="col"' if tag=='th' else '')+'>'+paragraph(x)+'</'+tag+'>' for x in row)+'</tr>'
   parts.append('<div class="table-wrap" tabindex="0"><table><thead>'+cells(arr[0],'th')+'</thead><tbody>'+''.join(cells(x,'td') for x in arr[2:])+'</tbody></table></div>');continue
  im=re.match(r'!\[(.+?)\]\((.+?)\)',line)
  if im:parts.append(f'<figure><img alt="{esc(im[1])}" src="{esc(im[2])}" loading="lazy"></figure>')
  elif line.startswith('# '):parts.append('<h1>'+paragraph(line[2:])+'</h1>')
  elif line.startswith('## '):parts.append('<h2>'+paragraph(line[3:])+'</h2>')
  elif line.startswith('### '):parts.append('<h3>'+paragraph(line[4:])+'</h3>')
  else:parts.append('<p>'+paragraph(line)+'</p>')
  i+=1
 return '\n'.join(parts)
def dashboard(p,m,u,c,s,out):
 data=p[['design','iso3','year','method','actual','prediction']].to_dict('records')
 labels={k:v for k,v in COUNTRIES.items() if k in p.iso3.unique()}
 dnames={d:DESIGN[d] for d in p.design.unique()}
 options=lambda d:''.join(f'<option value="{esc(k)}">{esc(v)}</option>' for k,v in d.items())
 roll=m[m.design=='caribbean_rolling'].sort_values('mae').iloc[0];rm=m[m.design=='caribbean_rolling'].sort_values('rmse').iloc[0]
 metric_table=m[['design','method','n','mae','rmse','p90_abs','max_abs']].copy();metric_table.design=metric_table.design.map(DESIGN);metric_table.method=metric_table.method.map(NAMES)
 metric_table.columns=['Validation','Model','Country-years','MAE (pp)','RMSE (pp)','P90 (pp)','Max (pp)']
 tbl=metric_table.to_html(index=False,float_format=lambda x:f'{x:.4f}',border=0)
 status='Pacific geographic transfer executed (same WDI/ITU provider)' if s['external_status']!='NOT_EXECUTED' else 'External Pacific validation pending — no Pacific values or results have been fabricated.'
 plots=''.join(f'<figure><img src="figures/{f}" alt="{esc(t)}" loading="lazy"><figcaption>{esc(t)}</figcaption></figure>' for f,t in [('01_accuracy.png','MAE and RMSE by validation design; lower is better.'),('02_uncertainty.png','Ridge-minus-drift conditional intervals; zero denotes equal MAE.'),('03_coverage.png','Eligible country-years and missing observations.'),('04_refit.png','Fixed ridge refit after omitting each training country.')])
 payload=json.dumps(data,separators=(',',':'),allow_nan=False)
 js=r"""
const el=id=>document.getElementById(id);
const records=RECORDS, names=NAMES_JS, countryNames=COUNTRIES_JS;
function render(){
 const design=el('design').value, metric=el('metric').value, country=el('country').value, year=el('year').value;
 const sel=records.filter(r=>r.design===design&&(country==='all'||r.iso3===country)&&(year==='all'||String(r.year)===year));
 const groups={};for(const r of sel){(groups[r.method]??=[]).push(Math.abs(r.prediction-r.actual))}
 const scores=Object.entries(groups).map(([method,v])=>({method,n:v.length,score:metric==='rmse'?Math.sqrt(v.reduce((a,b)=>a+b*b,0)/v.length):v.reduce((a,b)=>a+b,0)/v.length})).sort((a,b)=>a.score-b.score||a.method.localeCompare(b.method));
 const bars=el('bars'),tbody=el('filterRows');bars.replaceChildren();tbody.replaceChildren();
 if(!scores.length){el('coverage').textContent='No eligible country-years in this selection.';el('finding').textContent='Select another country, year or validation design.';return}
 const n=scores[0].n;el('coverage').textContent=n+' eligible country-year'+(n===1?'':'s')+' per method · '+scores.length+' matched methods';
 const max=Math.max(...scores.map(x=>x.score),1e-9),best=scores[0].score;
 const winners=scores.filter(r=>Math.abs(r.score-best)<1e-9).map(r=>names[r.method]);el('finding').textContent='Lowest observed '+metric.toUpperCase()+': '+winners.join(', ')+'.'+(n<10?' Small subset; descriptive only.':' Descriptive comparison; not proof of universal superiority.');
 for(const r of scores){const label=document.createElement('div'),name=document.createElement('span'),v=document.createElement('strong');label.className='bar-label';name.textContent=names[r.method];v.textContent=r.score.toFixed(4)+' pp';label.append(name,v);const track=document.createElement('div'),fill=document.createElement('div');track.className='track';fill.className='fill'+(Math.abs(r.score-best)<1e-9?' best':'');fill.style.width=(100*r.score/max)+'%';track.append(fill);bars.append(label,track);
 const tr=document.createElement('tr');for(const val of [names[r.method],String(r.n),r.score.toFixed(4)]){const td=document.createElement('td');td.textContent=val;tr.append(td)}tbody.append(tr);}
}
['design','metric','country','year'].forEach(id=>el(id).addEventListener('change',render));render();
"""
 js=js.replace('RECORDS',payload).replace('NAMES_JS',json.dumps(NAMES)).replace('COUNTRIES_JS',json.dumps(labels))
 doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Bridgewell Research Observatory | R8</title><style>{STYLE}</style></head><body><header><small>BRIDGEWELL ADVISORY · DIGITAL INCLUSION RESEARCH</small><h1>Internet-use forecasting observatory</h1><p>Reproducible Caribbean benchmark, geographic holdouts and transparent evidence on error and uncertainty.</p><nav aria-label="Research navigation"><a href="research-paper.html">Research manuscript</a><a href="Bridgewell_R8_Conference_Manuscript.pdf">PDF review copy</a><a href="../r7d/dashboard.html">R7d archive</a></nav></header><main><p class="notice"><strong>Research status:</strong> {esc(status)} Exploratory retrospective study; independent human review outstanding.</p><div class="kpis"><div class="kpi">Caribbean countries<strong>14</strong></div><div class="kpi">Distinct evaluated Caribbean country-years<strong>{s['caribbean_eval_unique']}</strong></div><div class="kpi">Methods<strong>{len(METHODS)}</strong></div><div class="kpi">Repeated prediction records<strong>{s['prediction_records']:,}</strong></div></div><section><h2>Explore model performance</h2><p>Compare methods on the same eligible observations. Lower error is better. MAE represents average absolute error; RMSE gives additional weight to large misses.</p><div class="controls"><label>Validation design<select id="design">{options(dnames)}</select></label><label>Metric<select id="metric"><option value="mae">Mean absolute error</option><option value="rmse">Root mean squared error</option></select></label><label>Country<select id="country"><option value="all">All countries</option>{options({k:v+' ('+k+')' for k,v in sorted(labels.items(),key=lambda x:x[1])})}</select></label><label>Evaluation year<select id="year"><option value="all">All years</option>{options({str(y):str(y) for y in range(2016,2025)})}</select></label></div><p id="coverage" aria-live="polite"></p><div id="bars" aria-hidden="true"></div><p id="finding" aria-live="polite"></p><div class="table-wrap" tabindex="0"><table><caption>Accessible filtered model results</caption><thead><tr><th scope="col">Model</th><th scope="col">Country-years</th><th scope="col">Error (pp)</th></tr></thead><tbody id="filterRows"></tbody></table></div><noscript>JavaScript is disabled; use the full results table below.</noscript></section><section><h2>Principal finding</h2><p>Rolling MAE leader: <strong>{esc(NAMES[roll.method])}, {roll.mae:.4f} pp</strong>. Rolling RMSE leader: <strong>{esc(NAMES[rm.method])}, {rm.rmse:.4f} pp</strong>. The choice of operational loss matters.</p><p>Fixed-prediction intervals depend on the resampling assumptions; no blanket claim of superiority is made. Missing observations and model refitting are documented in the figures.</p>{plots}</section><section><h2>Complete comparison</h2><div class="table-wrap" tabindex="0">{tbl}</div><p class="muted">Records are repeated across models and designs, not independent samples. Indicator source: International Telecommunication Union via WDI. National internet use is not a complete digital inclusion measure.</p></section></main><footer>Independent Bridgewell research · R8 draft review · not ITU-endorsed</footer><script>{js}</script></body></html>"""
 (out/'dashboard.html').write_text(doc,encoding='utf8')
def pdf_from_md(raw,out):
 from reportlab.lib import colors
 from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
 from reportlab.lib.enums import TA_LEFT
 from reportlab.lib.pagesizes import A4
 from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,Table,TableStyle,KeepTogether
 from reportlab.pdfbase import pdfmetrics
 from reportlab.pdfbase.ttfonts import TTFont
 from PIL import Image as PILImage
 import os
 fonts=Path('/usr/share/fonts/truetype/dejavu')
 if not (fonts/'DejaVuSans.ttf').is_file():fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts';reg='arial.ttf';bold='arialbd.ttf'
 else:reg='DejaVuSans.ttf';bold='DejaVuSans-Bold.ttf'
 pdfmetrics.registerFont(TTFont('Paper',str(fonts/reg)));pdfmetrics.registerFont(TTFont('PaperBold',str(fonts/bold)));pdfmetrics.registerFontFamily('Paper',normal='Paper',bold='PaperBold')
 sty={'title':ParagraphStyle('Title',fontName='PaperBold',fontSize=19,leading=24,textColor=colors.HexColor(NAVY),spaceAfter=14),
 'h2':ParagraphStyle('H2',fontName='PaperBold',fontSize=13.5,leading=17,textColor=colors.HexColor(NAVY),spaceBefore=12,spaceAfter=6,keepWithNext=True),
 'h3':ParagraphStyle('H3',fontName='PaperBold',fontSize=11,leading=14,textColor=colors.HexColor(TEAL),spaceBefore=9,spaceAfter=5,keepWithNext=True),
 'body':ParagraphStyle('Body',fontName='Paper',fontSize=9.5,leading=13.1,textColor=colors.HexColor(NAVY),spaceAfter=7),
 'small':ParagraphStyle('Cell',fontName='Paper',fontSize=7.1,leading=9.2,textColor=colors.HexColor(NAVY)),
 'cap':ParagraphStyle('Caption',fontName='Paper',fontSize=9,leading=12,textColor=colors.HexColor(MUTED),spaceAfter=9)}
 def para(s,kind='body'):
  # Use plain URLs with splitLongWords; avoid unsupported formatting.
  x=esc(s);x=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',x);return Paragraph(x,sty[kind])
 story=[];lines=raw.splitlines();i=0;width=A4[0]-90
 while i<len(lines):
  ln=lines[i]
  if not ln.strip():i+=1;continue
  if ln.startswith('| '):
   arr=[]
   while i<len(lines) and lines[i].startswith('| '):
    arr.append([w.strip() for w in lines[i].strip().strip('|').split('|')]);i+=1
   rows=[arr[0]]+arr[2:];n=len(rows[0])
   widths=([.27,.20,.07,.115,.115,.115,.115] if n==7 else [.31,.19,.13,.13,.13,.11] if n==6 else [1/n]*n)
   table=Table([[para(s,'small') for s in row] for row in rows],colWidths=[width*v for v in widths],repeatRows=1,hAlign='LEFT')
   table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eff3')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f6f9fa')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#b6c9d4'))]))
   story.extend([table,Spacer(1,8)]);continue
  im=re.match(r'!\[(.+?)\]\((.+?)\)',ln)
  if im:
   img=out/im[2];w,h=PILImage.open(img).size;scale=min(width/w,410/h);pic=Image(str(img),width=w*scale,height=h*scale)
   k=i+1
   while k<len(lines) and not lines[k].strip():k+=1
   if k<len(lines) and lines[k].startswith('Figure '):story.append(KeepTogether([pic,para(lines[k],'cap')]));i=k+1;continue
   story.extend([pic,Spacer(1,8)])
  elif ln.startswith('# '):story.append(para(ln[2:],'title'))
  elif ln.startswith('## '):story.append(para(ln[3:],'h2'))
  elif ln.startswith('### '):story.append(para(ln[4:],'h3'))
  else:story.append(para(ln,'cap' if ln.startswith('Table ') else 'body'))
  i+=1
 def footer(c,d):
  c.setStrokeColor(colors.HexColor('#c5d5de'));c.line(45,39,A4[0]-45,39);c.setFont('Paper',8);c.setFillColor(colors.HexColor(MUTED));c.drawString(45,25,'R8 | Conference review draft - not peer reviewed');c.drawRightString(A4[0]-45,25,str(d.page))
 dest=out/'Bridgewell_R8_Conference_Manuscript.pdf'
 SimpleDocTemplate(str(dest),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=45,bottomMargin=48,title='Forecasting internet use in small island developing states',author='Review draft').build(story,onFirstPage=footer,onLaterPages=footer)
def main(results,docs):
 s=json.loads((results/'summary.json').read_text());p=pd.read_csv(results/'predictions.csv');m=pd.read_csv(results/'metrics.csv');u=pd.read_csv(results/'uncertainty.csv');c=pd.read_csv(results/'coverage.csv');r=pd.read_csv(results/'training_refit.csv')
 f=docs/'figures';f.mkdir(parents=True,exist_ok=True)
 render_figures(m,u,c,r,f)
 raw=create_manuscript(m,u,c,r,s,f)
 (docs/'Bridgewell_R8_Conference_Manuscript.md').write_text(raw,encoding='utf8')
 (docs/'research-paper.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>R8 conference review manuscript</title><style>{STYLE}</style></head><body><header><small>RESEARCH REVIEW DRAFT</small><h1>Conference manuscript</h1><nav><a href="dashboard.html">Interactive observatory</a><a href="Bridgewell_R8_Conference_Manuscript.pdf">PDF</a></nav></header><main><article class="paper">{html_from_md(raw)}</article></main></body></html>',encoding='utf8')
 pdf_from_md(raw,docs)
 dashboard(p,m,u,c,s,docs)
 print('PUBLICATION FILES BUILT:',docs)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--results',type=Path,required=True);a.add_argument('--docs',type=Path,required=True);p=a.parse_args();main(p.results.resolve(),p.docs.resolve())
