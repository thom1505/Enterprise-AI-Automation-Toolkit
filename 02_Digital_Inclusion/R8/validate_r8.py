"""Independent reconstructed metrics, provenance, coverage, JS rendering and source integrity."""
import argparse, json, tempfile, subprocess, re, hashlib, itertools
from pathlib import Path
import numpy as np,pandas as pd
from run_r8 import HERE, METHODS, PROTOCOL, sha, write_json
from build_publication import NAMES
def check(results,docs,require_js=False):
 summary=json.loads((results/'summary.json').read_text())
 for r in json.loads((results/'output_manifest.json').read_text()):
  path=results/r['file'];assert path.is_file() and sha(path)==r['sha256'] and path.stat().st_size==r['bytes'],r
 p=pd.read_csv(results/'predictions.csv');m=pd.read_csv(results/'metrics.csv')
 assert len(p)==summary['prediction_records'] and p.prediction.between(0,100).all() and len(p)==p.drop_duplicates(['design','iso3','year','method']).shape[0]
 assert np.allclose(p.prediction-p.actual,p.error,atol=1e-10,rtol=0)
 assert np.allclose(abs(p.error),p.absolute_error,atol=1e-10,rtol=0)
 for r in m.itertuples():
  q=p[(p.design==r.design)&(p.method==r.method)]
  assert len(q)==r.n and q.iso3.nunique()==r.countries
  for a,b in [(q.absolute_error.mean(),r.mae),(np.sqrt(np.mean(q.error**2)),r.rmse),(q.error.mean(),r.bias),(q.absolute_error.quantile(.9),r.p90_abs),(q.absolute_error.max(),r.max_abs),(q.groupby('iso3').absolute_error.mean().mean(),r.macro_country_mae)]:
   assert abs(a-b)<1e-9
 cov=pd.read_csv(results/'coverage.csv')
 for d,g in p.groupby('design'):
  assert set(g.method)==set(METHODS)
  region='pacific' if d=='pacific_transfer' else 'caribbean'
  q=cov[(cov.region==region)&cov.eligible]
  assert set(zip(q.iso3,q.year))==set(zip(g.iso3,g.year))
  assert g.groupby(['iso3','year']).size().eq(len(METHODS)).all()
 folds=pd.read_csv(results/'folds.csv')
 assert (folds.train_max_year<folds.year).all()
 assert folds.groupby('design').test_rows.sum().to_dict()==p.groupby('design').size().floordiv(len(METHODS)).to_dict()
 for d,g in p.groupby('design'):
  for year,sub in g.groupby('year'):
   # Every method uses identical target values per country-year.
   assert sub.groupby('iso3').actual.nunique().eq(1).all()
 u=pd.read_csv(results/'uncertainty.csv')
 for r in u.itertuples():
  w=p[p.design==r.design].pivot(index=['iso3','year'],columns='method',values='absolute_error')
  assert abs((w.fixed_ridge-w.local_drift).mean()-r.point)<1e-10
  assert r.valid_draws+r.empty_draws==PROTOCOL['bootstrap_draws'] and r.lower_95<=r.upper_95
 dashboard=(docs/'dashboard.html').read_text(encoding='utf8')
 embedded=pd.DataFrame(json.loads(re.search(r'const records=(\[.*?\]), names=',dashboard,re.S)[1]))
 j=p.merge(embedded,on=['design','iso3','year','method'],suffixes=('_csv','_web'),validate='one_to_one')
 assert len(j)==len(p)==len(embedded)
 assert np.max(abs(j.actual_csv-j.actual_web))==0 and np.max(abs(j.prediction_csv-j.prediction_web))==0
 for pathname in ['dashboard.html','research-paper.html']:
  html=(docs/pathname).read_text(encoding='utf8')
  for im in re.findall(r'<img[^>]+src="([^"]+)"',html):
   assert (docs/im).is_file(),im
 assert (docs/'Bridgewell_R8_Conference_Manuscript.pdf').read_bytes()[:5]==b'%PDF-'
 assert '{{' not in (docs/'Bridgewell_R8_Conference_Manuscript.md').read_text(encoding='utf8')
 combinations=None;empty=None
 with tempfile.TemporaryDirectory() as d:
  output=Path(d)/'js.json'
  try:subprocess.run(['node',str(HERE/'dashboard_test.js'),str(docs/'dashboard.html'),str(output)],check=True)
  except FileNotFoundError:
   if require_js:raise
  else:
   x=json.loads(output.read_text());combinations=len(x['results']);empty=0
   for k,r in x['results'].items():
    design,met,co,yr=k.split('|');g=p[p.design==design]
    if co!='all':g=g[g.iso3==co]
    if yr!='all':g=g[g.year==int(yr)]
    if g.empty:
     empty+=1;assert not r['rows'] and r['coverage'].startswith('No eligible')
    else:
     expected={NAMES[method]:(len(z),z.absolute_error.mean() if met=='mae' else np.sqrt(np.mean(z.error**2))) for method,z in g.groupby('method')}
     assert set(expected)==set(a[0] for a in r['rows'])
     for name,n,val in r['rows']:
      assert int(n)==expected[name][0] and abs(float(val)-expected[name][1])<0.00005001
     assert r['coverage'].startswith(str(len(g)//len(METHODS))+' eligible')
   assert 'Trinidad and Tobago (TTO)' in x['labels']
 assert summary['external_status']!='NOT_EXECUTED' or not p.design.str.startswith('pacific').any()
 result={'metric_reconstruction':'PASS','coverage_and_fold_accounting':'PASS','manifest':'PASS','embedded_prediction_parity':'PASS','dashboard_filter_combinations':combinations,'dashboard_missing_combinations':empty,'dashboard_mode':'Node simulated DOM, not real-browser or accessibility certification' if combinations else 'NOT_EXECUTED (Node unavailable)','external_status':summary['external_status'],'pdf_header_and_figure_links':'PASS'}
 print(json.dumps(result,indent=2));return result
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--results',type=Path,required=True);a.add_argument('--docs',type=Path,required=True);a.add_argument('--require-js',action='store_true');a.add_argument('--report',type=Path);z=a.parse_args();report=check(z.results.resolve(),z.docs.resolve(),z.require_js)
 if z.report:write_json(z.report,report)
