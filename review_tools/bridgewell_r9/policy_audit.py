"""R9 exploratory operational-loss audit of already evaluated R8/R8.1 predictions.
No model fitting, threshold selection, forecasting deployment, or causal inference.
"""
import argparse, hashlib, html, json, math
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
NAMES={'persistence':'Persistence','local_drift':'Local drift','mean_change':'Mean change','damped_drift':'Fixed damped drift','nested_damped_drift':'Tuned damped drift','logit_trend':'Logistic trend','gompertz_trend':'Gompertz trend','fixed_ridge':'Fixed ridge','nested_scaled_ridge':'Tuned scaled ridge','fixed_rf':'Fixed forest','nested_rf':'Tuned forest'}
DESIGNS={'caribbean_rolling':'Caribbean rolling origin','caribbean_loco':'Caribbean country holdout','pacific_transfer':'Pacific geographic transfer'}
TOLERANCES=[1,2,5,10]
THRESHOLDS=[70,80,90]
WEIGHTS=[(1,1),(2,1),(5,1),(1,2),(1,5)]
def check(x,message):
 if not x:raise ValueError(message)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load_json(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write_json(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
def signed_loss(e,over,under):return np.where(e>=0,e*over,-e*under)
def threshold_counts(actual,prediction,h):
 a=np.asarray(actual)>=h;b=np.asarray(prediction)>=h
 return dict(tp=int((a&b).sum()),tn=int((~a&~b).sum()),fp=int((~a&b).sum()),fn=int((a&~b).sum()))
def manifest_guard(results):
 entries=load_json(results/'output_manifest.json')
 expected={'country_metrics.csv','coverage.csv','folds.csv','metrics.csv','nested_tuning.csv','predictions.csv','summary.json','training_refit.csv','uncertainty.csv','year_metrics.csv'}
 check(len(entries)==len(expected) and {x['file'] for x in entries}==expected,'Unexpected manifest')
 for x in entries:
  p=results/x['file'];check(p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],'Manifest mismatch '+x['file'])
def load_results(results):
 manifest_guard(results);s=load_json(results/'summary.json');p=pd.read_csv(results/'predictions.csv');m=pd.read_csv(results/'metrics.csv');cov=pd.read_csv(results/'coverage.csv')
 check(len(p)==s['prediction_records'] and not p.duplicated(['design','iso3','year','method']).any(),'Prediction identity mismatch')
 check(p.actual.between(0,100).all() and p.prediction.between(0,100).all(),'Invalid observed/predicted range')
 check(np.allclose(p.prediction-p.actual,p.error,rtol=0,atol=1e-9) and np.allclose(abs(p.error),p.absolute_error,rtol=0,atol=1e-9),'Error mismatch')
 for d,g in p.groupby('design'):
  check(d in DESIGNS and set(g.method)==set(NAMES),'Unexpected design or model')
  check(g.groupby(['iso3','year']).size().eq(len(NAMES)).all(),'Methods on different rows')
  check(g.groupby(['iso3','year']).actual.nunique().eq(1).all(),'Actuals differ across methods')
  r='pacific' if d=='pacific_transfer' else 'caribbean';v=cov[(cov.region==r)&cov.eligible]
  check(set(zip(v.iso3,v.year))==set(zip(g.iso3,g.year)),'Coverage mismatch')
  for r in m[m.design==d].itertuples():
   q=g[g.method==r.method]
   check(len(q)==r.n and abs(q.absolute_error.mean()-r.mae)<1e-9 and abs(np.sqrt(np.mean(q.error**2))-r.rmse)<1e-9,'R8 metric mismatch')
 if 'pacific_transfer' in set(p.design):
  check(s['external_status']=='EXECUTED_WITH_WDI_GEOGRAPHIC_HOLDOUT_NOT_INDEPENDENT_PROVIDER','Pacific provenance status invalid')
  # Require the R8.1 audit file and independent reconstruction/replay results before downstream use.
  aud=load_json(results.parent/'AUDIT.json')
  check(aud.get('raw_target_reconstruction')=='PASS' and aud.get('coverage_reconstruction')=='PASS' and len(aud.get('replay_comparison',{}))==9 and aud.get('raw_sha256')==s.get('external_raw_sha256') and aud.get('prediction_records')==len(p),'R8.1 audit missing or inconsistent')
 return p,s
def analyze(p):
 loss=[];tail=[];threshold=[];sensitivity=[]
 for (d,m),g in p.groupby(['design','method']):
  e=g.error.to_numpy();ae=abs(e);n=len(g)
  for over,under in WEIGHTS:
   loss.append(dict(design=d,method=m,n=n,over_cost=over,under_cost=under,mean_loss=float(signed_loss(e,over,under).mean())))
  for t in TOLERANCES:tail.append(dict(design=d,method=m,n=n,tolerance_pp=t,exceed_count=int((ae>t).sum()),exceed_rate=float((ae>t).mean())))
  for h in THRESHOLDS:
   c=threshold_counts(g.actual,g.prediction,h);actual_below=c['tn']+c['fp'];actual_above=c['tp']+c['fn']
   threshold.append(dict(design=d,method=m,n=n,threshold_pct=h,**c,misclassified=c['fp']+c['fn'],misclassification_rate=(c['fp']+c['fn'])/n,actual_below=actual_below,actual_at_or_above=actual_above,false_above_rate=c['fp']/actual_below if actual_below else np.nan,false_below_rate=c['fn']/actual_above if actual_above else np.nan))
 for d,g in p.groupby('design'):
  z=g[g.method.isin(['local_drift','fixed_ridge'])].pivot(index=['iso3','year'],columns='method',values='absolute_error').reset_index()
  z['contrast']=z.fixed_ridge-z.local_drift
  for col in ['iso3','year']:
   for val in sorted(z[col].unique()):
    q=z[z[col]!=val]
    sensitivity.append(dict(design=d,omitted_axis=col,omitted_value=str(val),remaining_country_years=len(q),ridge_minus_drift_mae=q.contrast.mean()))
 L=pd.DataFrame(loss);T=pd.DataFrame(tail);H=pd.DataFrame(threshold);S=pd.DataFrame(sensitivity)
 validate(L,T,H,S)
 return L,T,H,S
def validate(L,T,H,S):
 check((L.mean_loss>=0).all(),'Negative loss')
 check(T.groupby(['design','method']).apply(lambda q:q.sort_values('tolerance_pp').exceed_count.is_monotonic_decreasing,include_groups=False).all(),'Exceedance not monotone')
 check((H.tp+H.tn+H.fp+H.fn==H.n).all(),'Confusion matrix count failure')
 check((H.fp+H.fn==H.misclassified).all(),'Threshold error count failure')
 check((H.actual_below+H.actual_at_or_above==H.n).all(),'Threshold denominator failure')
 check(np.isfinite(S.ridge_minus_drift_mae).all(),'Invalid omission contrast')
def generate_figures(L,T,H,S,out):
 plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':'#15334b','axes.titlecolor':'#15334b','text.color':'#15334b','figure.facecolor':'white'})
 ds=[d for d in DESIGNS if d in set(L.design)];models=['local_drift','damped_drift','fixed_ridge','persistence','fixed_rf'];colors=['#087e82','#697b35','#456d95','#a36b35','#8770a0']
 fig,ax=plt.subplots(1,len(ds),figsize=(5.1*len(ds),4),squeeze=False,layout='constrained')
 for a,d in zip(ax[0],ds):
  q=T[T.design==d]
  for m,col in zip(models,colors):
   g=q[q.method==m];a.plot(g.tolerance_pp,100*g.exceed_rate,marker='o',color=col,label=NAMES[m])
  a.set(title=DESIGNS[d],xlabel='Absolute error tolerance (pp)',ylabel='Observations exceeding tolerance (%)',xticks=TOLERANCES,ylim=(0,100));a.grid(alpha=.2)
 ax[0,-1].legend(frameon=False,fontsize=9);fig.savefig(out/'01_exceedance.png',dpi=170);plt.close(fig)
 fig,ax=plt.subplots(1,len(ds),figsize=(5.1*len(ds),4.1),squeeze=False,layout='constrained')
 for a,d in zip(ax[0],ds):
  q=L[L.design==d]
  for m,col in zip(models,colors):
   g=q[q.method==m];a.plot(range(len(WEIGHTS)),g.mean_loss,marker='o',color=col,label=NAMES[m])
  a.set(title=DESIGNS[d],ylabel='Mean weighted error (pp-equivalent)',xlabel='Overprediction cost : underprediction cost',xticks=list(range(len(WEIGHTS))),xticklabels=[f'{x}:{y}' for x,y in WEIGHTS]);a.grid(alpha=.2)
 ax[0,-1].legend(frameon=False,fontsize=9);fig.savefig(out/'02_asymmetric.png',dpi=170);plt.close(fig)
 fmt=lambda z:f'{z:.2f}'
 fig,ax=plt.subplots(1,len(ds),figsize=(5.1*len(ds),4.1),squeeze=False,layout='constrained')
 for a,d in zip(ax[0],ds):
  q=H[(H.design==d)&H.method.isin(models)];xx=np.arange(len(THRESHOLDS))
  for i,(m,col) in enumerate(zip(models,colors)):
   g=q[q.method==m].sort_values('threshold_pct');a.bar(xx+(i-2)*.15,100*g.misclassification_rate,width=.14,color=col,label=NAMES[m])
  a.set(title=DESIGNS[d],ylabel='Threshold classification disagreement (%)',xlabel='Illustrative internet-use threshold (%)',xticks=xx,xticklabels=THRESHOLDS,ylim=(0,max(10,100*q.misclassification_rate.max()*1.2)));a.grid(axis='y',alpha=.2)
 ax[0,-1].legend(frameon=False,fontsize=9);fig.savefig(out/'03_threshold.png',dpi=170);plt.close(fig)
def md_table(headers,rows):return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)
def report(L,T,H,S,s):
 ds=[d for d in DESIGNS if d in set(L.design)];parts=['# Forecast reliability for digital public-policy monitoring','**Reviewer supplement | R9 exploratory operational-loss analysis**','This supplement examines previously evaluated out-of-sample forecasts. It neither fits nor selects new predictive models. All cost ratios and cutoffs are illustrative post-hoc diagnostics, not official policy targets, institutional preferences, or pre-registered hypotheses. National internet-use rates do not capture affordability, disability inclusion, skills, service quality or equity.']
 parts+=['## Research scope',f"The archived benchmark contains {s['prediction_records']:,} repeated model-design prediction records. The Caribbean analysis uses {s['caribbean_eval_unique']} distinct country-year targets per design. "+(f"The audited geographic transfer archive adds {s['external_eval_unique']} Pacific targets from the same WDI/ITU provider." if 'pacific_transfer' in ds else "Pacific results were reported in a separate local run but complete raw evidence and replay are not present in this analysis. No Pacific diagnostic is computed here."),'## 1. How often are forecasts materially wrong?','An absolute-error exceedance is counted only when error is strictly greater than a tolerance. A value equal to the tolerance does not exceed it. Each denominator is the number of matched eligible country-years, not the number of repeated predictions.']
 rows=[]
 for d in ds:
  for m in ['local_drift','damped_drift','fixed_ridge','persistence','fixed_rf']:
   g=T[(T.design==d)&(T.method==m)].set_index('tolerance_pp');rows.append([DESIGNS[d],NAMES[m],int(g.n.iloc[0])]+[f"{int(g.loc[t,'exceed_count'])} ({g.loc[t,'exceed_rate']:.1%})" for t in TOLERANCES])
 parts+=[md_table(['Design','Method','n','>1 pp','>2 pp','>5 pp','>10 pp'],rows),'![Exceedance curves](figures/01_exceedance.png)','Figure 1. Selected conventional and pooled baselines, using identical eligible observations inside each design.','## 2. What if over-forecasting is more costly?','Weighted error equals overprediction cost multiplied by positive signed error, or underprediction cost multiplied by its magnitude when signed error is negative. Costs are unitless comparative weights, so the loss has percentage-point-equivalent units. These are illustrative decision preferences, not actual economic costs.']
 rows=[]
 for d in ds:
  for a,b in WEIGHTS:
   g=L[(L.design==d)&(L.over_cost==a)&(L.under_cost==b)].sort_values('mean_loss');z=g.iloc[0];ties=g[np.isclose(g.mean_loss,z.mean_loss,atol=1e-10,rtol=0)]
   rows.append([DESIGNS[d],f'{a}:{b}',', '.join(NAMES[m] for m in ties.method),f'{z.mean_loss:.4f}'])
 parts +=[md_table(['Design','Over:under','Lowest observed loss','Loss'],rows),'![Asymmetric loss curves](figures/02_asymmetric.png)','Figure 2. Illustration of how forecast rankings can depend on asymmetric error costs.','## 3. Threshold decisions and false reassurance','For an illustrative threshold h, an observed or forecast internet-use value at or above h is classified as at-or-above. A false-above classification means the forecast exceeded the threshold when the observation did not. A false-below classification means the opposite. Neither classification determines readiness for digital government: national internet use is only one input. False-above rates use actual-below rows as denominator, and false-below rates use actual-at-or-above rows. A zero denominator remains missing.']
 rows=[]
 for d in ds:
  for m in ['local_drift','damped_drift','fixed_ridge','persistence','fixed_rf']:
   for h in [80]:
    z=H[(H.design==d)&(H.method==m)&(H.threshold_pct==h)].iloc[0];rows.append([DESIGNS[d],NAMES[m],int(z.n),f'{z.fp}/{z.actual_below}',f'{z.fn}/{z.actual_at_or_above}',f'{z.misclassification_rate:.1%}'])
 parts +=[md_table(['Design','Method','n','False above','False below','All disagreement'],rows),'![Threshold classification disagreement](figures/03_threshold.png)','Figure 3. The 70%, 80%, and 90% values are sensitivity cutoffs only.','## 4. Influence of single country or year','Deleting each evaluated country or year from saved paired errors checks whether an observed average contrast is driven by one cluster. This does not refit models or create independent results. Positive differences favour local drift under MAE.']
 rows=[]
 for (d,a),g in S.groupby(['design','omitted_axis']):
  rows.append([DESIGNS[d],a,len(g),f'{g.ridge_minus_drift_mae.min():.4f}',f'{g.ridge_minus_drift_mae.max():.4f}',int((g.ridge_minus_drift_mae<=0).sum())])
 parts +=[md_table(['Design','Omit','Cases','Min delta (pp)','Max delta (pp)','Nonpositive'],rows),'## 5. Recommended institutional implementation','A government monitoring team should define loss, cutoffs and acceptable error with service managers and affected communities before deploying any forecast. Use a transparent benchmark as a default candidate, not an automatic model approval. Retain data vintages, report the coverage denominator and reasons for missingness, compare models under the agreed loss, and require human review whenever a high-consequence decision is contemplated. A separate pilot with prospective release dates and disaggregated evidence is necessary.','## Reproducibility and limitations','All computations are descriptive and post-hoc. Additional comparison cells are not independent samples and no p-values or confirmatory significance claims are generated. The archived R8 output manifest and original metrics are checked before computing the diagnostics. Earlier regional validation does not imply independently sourced or real-time evidence. Actual users, deployment benefits and official threshold tolerances were not measured. The supplement does not establish causal policy impacts.']
 return '\n\n'.join(parts)+'\n'
def dashboard(L,T,H,S,s,out):
 data=[] 
 for r in L.itertuples(index=False):data.append({'kind':'loss','design':r.design,'method':r.method,'setting':f'{r.over_cost}:{r.under_cost}','n':r.n,'value':r.mean_loss,'detail':'weighted error (pp-equivalent)'})
 for r in T.itertuples(index=False):data.append({'kind':'tail','design':r.design,'method':r.method,'setting':str(r.tolerance_pp),'n':r.n,'value':r.exceed_rate*100,'detail':f'{r.exceed_count}/{r.n} above tolerance'})
 for r in H.itertuples(index=False):data.append({'kind':'threshold','design':r.design,'method':r.method,'setting':str(r.threshold_pct),'n':r.n,'value':r.misclassification_rate*100,'detail':f'False above {r.fp}/{r.actual_below}; false below {r.fn}/{r.actual_at_or_above}'})
 js=json.dumps(data,separators=(',',':'),allow_nan=False);ds={d:DESIGNS[d] for d in DESIGNS if d in set(L.design)}
 opts=''.join(f'<option value="{d}">{html.escape(name)}</option>' for d,name in ds.items())
 status='Pacific audited archive included' if 'pacific_transfer' in ds else 'Caribbean only; Pacific evidence audit pending'
 page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Forecast reliability | Research supplement</title><style>
 *{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif;color:#152f46;background:#f4f7f8}header{background:#15334b;color:white;padding:2.5rem max(6%,calc((100vw - 1060px)/2));}h1{font-size:clamp(1.8rem,4vw,2.75rem);line-height:1.15;margin:.4rem 0}header p{max-width:740px;color:#e3edf0}main{max-width:1100px;padding:1rem;margin:auto}article{background:white;border:1px solid #d4dee4;border-radius:12px;padding:clamp(1rem,3vw,2rem);margin:1rem 0}.controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:1rem}label{font-weight:650;font-size:.9rem}select{display:block;font:inherit;width:100%;padding:.6rem;background:white;border:1px solid #8197a8;border-radius:6px;color:#15334b}select:focus-visible{outline:3px solid #a76c31}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:.9rem}td,th{padding:.65rem;border-bottom:1px solid #d4dee4;text-align:left}th{background:#e8eff0}.wrap{overflow:auto}.notice{border-left:4px solid #b56827;background:#fff8ec;padding:1rem}.track{height:.55rem;background:#e5ecee;border-radius:12px}.fill{height:100%;background:#087e82;border-radius:12px}.muted{color:#516578;font-size:.9rem}figure{margin:1rem 0}img{width:100%;height:auto}a{color:#087e82}
 </style></head><body><header><small>RESEARCH SUPPLEMENT · R9</small><h1>Forecast reliability for public-policy monitoring</h1><p>Inspect large errors, unequal consequences and illustrative threshold decisions. This is a retrospective exploratory comparison, not a deployed decision system.</p></header><main><article class="notice"><strong>Evidence:</strong> STATUS. Cutoffs are illustrative, not official targets.</article><article><h2>Explore the policy diagnostics</h2><div class="controls"><label>Validation design<select id="design">OPTIONS</select></label><label>Diagnostic<select id="kind"><option value="tail">Large-error frequency</option><option value="loss">Asymmetric error cost</option><option value="threshold">Threshold disagreement</option></select></label><label>Scenario<select id="setting"></select></label></div><p id="description" aria-live="polite"></p><div class="wrap"><table><thead><tr><th>Method</th><th>Country-years</th><th>Observed loss (lower is better)</th><th>Interpretation</th></tr></thead><tbody id="rows"></tbody></table></div><p class="muted">Rates are descriptive; none certify policy effectiveness. Thresholds use actual above/below denominators.</p></article><article><h2>Visual evidence</h2><figure><img src="figures/01_exceedance.png" alt="Fraction of absolute errors larger than illustrative tolerances"></figure><figure><img src="figures/02_asymmetric.png" alt="Weighted error under over and underprediction scenarios"></figure><figure><img src="figures/03_threshold.png" alt="Threshold disagreement across methods"></figure></article></main><script>
 const records=DATA, names=NAMES;const settings={tail:['1','2','5','10'],loss:['1:1','2:1','5:1','1:2','1:5'],threshold:['70','80','90']};const el=x=>document.getElementById(x);
 function configure(){const k=el('kind').value;el('setting').replaceChildren(...settings[k].map(v=>{let o=document.createElement('option');o.value=v;o.textContent=v+(k==='tail'?' pp':k==='threshold'?'%':' over:under');return o}));el('setting').value=settings[k][0];render()}
 function render(){const k=el('kind').value, s=el('setting').value,d=el('design').value;const q=records.filter(x=>x.kind===k&&x.setting===s&&x.design===d).sort((a,b)=>a.value-b.value||a.method.localeCompare(b.method));el('rows').replaceChildren();el('description').textContent=q.length+' models on matched observations; '+(k==='loss'?'pp-equivalent weighted error.':'percentage of matched cases.');const max=Math.max(...q.map(x=>x.value),1e-10);for(const r of q){const tr=document.createElement('tr');for(const v of [names[r.method],String(r.n),r.value.toFixed(2)+(k==='loss'?' pp':'%'),r.detail]){let td=document.createElement('td');td.textContent=v;tr.append(td)}el('rows').append(tr)}}
 el('design').addEventListener('change',render);el('kind').addEventListener('change',configure);el('setting').addEventListener('change',render);configure();
 </script></body></html>'''
 page=page.replace('STATUS',html.escape(status)).replace('OPTIONS',opts).replace('DATA',js).replace('NAMES',json.dumps(NAMES))
 (out/'policy-dashboard.html').write_text(page,encoding='utf8')
def main(results,out):
 p,s=load_results(results);L,T,H,S=analyze(p);out.mkdir(parents=True,exist_ok=False);(out/'figures').mkdir()
 for x,n in [(L,'asymmetric_loss.csv'),(T,'error_exceedance.csv'),(H,'threshold_disagreement.csv'),(S,'cluster_omission.csv')]:x.to_csv(out/n,index=False)
 generate_figures(L,T,H,S,out/'figures');(out/'REVIEW_SUPPLEMENT.md').write_text(report(L,T,H,S,s),encoding='utf8');dashboard(L,T,H,S,s,out)
 report_summary={'status':'EXPLORATORY_POST_HOC_POLICY_DIAGNOSTICS','source_manifest_sha256':sha(results/'output_manifest.json'),'prediction_records':len(p),'designs':list(L.design.unique()),'asymmetric_rows':len(L),'exceedance_rows':len(T),'threshold_rows':len(H),'omission_rows':len(S),'validation':'PASS','independent_human_review':False}
 write_json(out/'summary.json',report_summary)
 print(json.dumps(report_summary,indent=2))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--results',type=Path,required=True);a.add_argument('--out',type=Path,required=True);v=a.parse_args();main(v.results.resolve(),v.out.resolve())
