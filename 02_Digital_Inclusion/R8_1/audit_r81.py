"""Independent raw-grid and output checks, followed by exact R8 computational replay.

The R8.1 release is evidence-dependent. Never substitute fabricated Pacific data.
"""
from __future__ import annotations
import argparse, hashlib, json, math, shutil, subprocess, sys
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd

CARIBBEAN = 'ATG BHS BLZ BRB DMA GRD GUY HTI JAM KNA LCA SUR TTO VCT'.split()
PACIFIC = 'FJI FSM KIR MHL NRU PLW PNG SLB TLS TON TUV VUT WSM'.split()
METHODS = 'persistence local_drift mean_change damped_drift nested_damped_drift logit_trend gompertz_trend fixed_ridge nested_scaled_ridge fixed_rf nested_rf'.split()
DESIGNS = ['caribbean_rolling','caribbean_loco','pacific_transfer']
EXPECTED_RAW = 'f5dee7fe1d59f508fdd7ce0fce8e599c1451d123a8c0bb9e6f97fd9177362781'
EXPECTED_CAR = 'bdb516c37bed7739b2c80e810bc8bdd897dc732fe74d5f9ca2f25fdc25dbc0dc'
EXPECTED_PROTOCOL = '5e60adedaaef392801bc0d28aadd97e3693e97adca640117e2a264455f17ba09'
FILES = set('country_metrics.csv coverage.csv folds.csv metrics.csv nested_tuning.csv predictions.csv summary.json training_refit.csv uncertainty.csv year_metrics.csv'.split())
def need(ok, message):
    if not ok: raise ValueError(message)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p, obj): p.write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n', encoding='utf-8')
def raw_grid(path, countries):
    meta, rows = read(path)
    need(int(meta['pages']) == 1 and int(meta['total']) == len(rows) and str(meta['sourceid'])=='2', 'Wrong or incomplete WDI response')
    grid = {}
    for r in rows:
        k = (r['countryiso3code'], int(r['date']))
        need(k not in grid and r['indicator']['id']=='IT.NET.USER.ZS', 'Duplicated record or wrong indicator')
        v = r['value']
        need(v is None or type(v) in (int,float) and math.isfinite(v) and 0<=v<=100, 'Invalid raw value')
        grid[k] = v
    need(set(grid)=={(c,y) for c in countries for y in range(2000,2025)}, 'Unexpected raw grid')
    return grid, meta
def eligible(grid):
    return {(c,y):tuple(grid[c,y-lag] for lag in (0,1,2,3)) for c,y in grid if y>=2003 and all(grid[c,y-lag] is not None for lag in range(4))}
def verify_manifest(directory):
    manifest=read(directory/'output_manifest.json')
    need({r['file'] for r in manifest} == FILES and len(manifest)==len(FILES), 'Unexpected result manifest inventory')
    for r in manifest:
        f=directory/r['file']
        need(f.is_file() and sha(f)==r['sha256'] and f.stat().st_size==r['bytes'], 'File integrity failure: '+r['file'])
def near(a,b,label,tol=1e-8):
    need(np.allclose(a,b,atol=tol,rtol=0,equal_nan=False),label)
def audit_panel(car_grid, pac_grid, results):
    car_all=eligible(car_grid); pac_all=eligible(pac_grid) if pac_grid else {}
    car={k:v for k,v in car_all.items() if k[1]>=2016}
    pac={k:v for k,v in pac_all.items() if k[1]>=2016}
    panels={'caribbean_rolling':car,'caribbean_loco':car}
    if pac_grid: panels['pacific_transfer']=pac
    p=pd.read_csv(results/'predictions.csv')
    ids=['design','iso3','year','method']
    actual_keys=set(map(tuple,p[ids].to_numpy()))
    expected={(d,c,y,m) for d,grid in panels.items() for c,y in grid for m in METHODS}
    need(actual_keys==expected and len(p)==len(expected),'Prediction key mismatch')
    max_drift=0.0
    for r in p.itertuples():
        target,a,b,c=panels[r.design][r.iso3,r.year]
        need(math.isfinite(r.prediction) and 0<=r.prediction<=100,'Invalid forecast range')
        near(r.actual,target,'Raw target mismatch')
        near(r.error,r.prediction-target,'Signed error mismatch')
        near(r.absolute_error,abs(r.prediction-target),'Absolute error mismatch')
        fixed={'persistence':a,'local_drift':2*a-b,'mean_change':a+(a-c)/2,'damped_drift':a+(a-b)*.5}
        if r.method in fixed:
            delta=abs(r.prediction-min(100,max(0,fixed[r.method])))
            need(delta<1e-8,'Independent baseline reconstruction failed')
            if r.method=='local_drift':max_drift=max(max_drift,delta)
    # Independently reconstruct fold membership and size from raw historical targets.
    fold_expected=[]
    for d,grid in panels.items():
        for y in range(2016,2025):
            cs=sorted(c for c,yr in grid if yr==y)
            for held in (cs if d=='caribbean_loco' else ['']):
                n=len(cs) if not held else 1
                if not n:continue
                train=[(c,yr) for c,yr in car_all if yr<y and c!=held]
                fold_expected.append((d,y,held,len(train),max(yr for c,yr in train),len(set(c for c,yr in train)),n))
    f=pd.read_csv(results/'folds.csv',keep_default_na=False)
    cols=['design','year','held_country','training_rows','train_max_year','training_countries','test_rows']
    need(set(map(tuple,f[cols].to_numpy()))==set(fold_expected) and len(f)==len(fold_expected),'Fold inventory mismatch')
    # Reconstruct coverage, including wholly unscored countries.
    cov=pd.read_csv(results/'coverage.csv',keep_default_na=False)
    expected_cov=set()
    for reg,g in [('caribbean',car_grid)]+([('pacific',pac_grid)] if pac_grid else []):
        for c,y in g:
            if y>=2016:
                missing=';'.join(str(z) for z in range(y-3,y+1) if g[c,z] is None)
                expected_cov.add((reg,c,y,not missing,missing))
    cv=set(map(tuple,cov[['region','iso3','year','eligible','missing_years']].to_numpy()))
    need(cv==expected_cov and len(cov)==len(expected_cov),'Coverage mismatch')
    scores=pd.read_csv(results/'metrics.csv')
    need(len(scores)==len(panels)*len(METHODS) and not scores.duplicated(['design','method']).any(),'Metric keys mismatch')
    for r in scores.itertuples():
        g=p[(p.design==r.design)&(p.method==r.method)]
        need(len(g)==r.n and g.iso3.nunique()==r.countries,'Metric count mismatch')
        vals=[g.absolute_error.mean(),np.sqrt(np.mean(g.error**2)),g.error.mean(),g.absolute_error.quantile(.9),g.absolute_error.max(),g.groupby('iso3').absolute_error.mean().mean()]
        near(vals,[r.mae,r.rmse,r.bias,r.p90_abs,r.max_abs,r.macro_country_mae],'Metric reconstruction mismatch')
    return {'raw_target_reconstruction':'PASS','raw_fixed_baselines':'PASS','fold_membership_reconstruction':'PASS','coverage_reconstruction':'PASS','aggregate_metric_reconstruction':'PASS','prediction_records':len(p),'folds':len(f),'caribbean_target_rows':len(car),'pacific_target_rows':len(pac),'max_drift_reconstruction_difference_pp':max_drift}
def compare_csvs(a,b):
    # Exact identifiers and categorical fields; numerical tolerance for CSV roundtrip.
    comparisons={}
    for name in sorted(FILES-{'summary.json'}):
        x=pd.read_csv(a/name,keep_default_na=False);y=pd.read_csv(b/name,keep_default_na=False)
        need(x.shape==y.shape and list(x.columns)==list(y.columns),'Replay shape mismatch '+name)
        d=0.
        for c in x:
            if pd.api.types.is_numeric_dtype(x[c]) and pd.api.types.is_numeric_dtype(y[c]) and not pd.api.types.is_bool_dtype(x[c]):
                near(x[c],y[c],f'Replay difference: {name}/{c}',tol=1e-7)
                d=max(d,float(np.max(np.abs(x[c].to_numpy(float)-y[c].to_numpy(float)))) if len(x) else 0.)
            else:need(x[c].astype(str).equals(y[c].astype(str)),f'Replay categorical mismatch {name}/{c}')
        comparisons[name]={'rows':len(x),'max_absolute_numeric_difference':d}
    return comparisons
def main(repo,archive,stage):
    r8=repo/'02_Digital_Inclusion/R8'
    raw=archive/'source/external_raw_wdi.json';receipt=archive/'source/source_receipt.json'
    car=repo/'02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json'
    results=archive/'results'
    need(sha(raw)==EXPECTED_RAW and sha(car)==EXPECTED_CAR and sha(r8/'PROTOCOL.json')==EXPECTED_PROTOCOL,'Run is not the exact logged research vintage/protocol')
    rec=read(receipt); prot=read(r8/'PROTOCOL.json')
    need(rec['url']==prot['external_source_url'] and rec['sha256']==EXPECTED_RAW and rec['protocol_sha256']==EXPECTED_PROTOCOL,'Receipt mismatch')
    verify_manifest(results)
    s=read(results/'summary.json')
    need(s['external_status']=='EXECUTED_WITH_WDI_GEOGRAPHIC_HOLDOUT_NOT_INDEPENDENT_PROVIDER' and s['external_raw_sha256']==EXPECTED_RAW and s['caribbean_raw_sha256']==EXPECTED_CAR and s['protocol_sha256']==EXPECTED_PROTOCOL,'Summary provenance mismatch')
    cg,cm=raw_grid(car,CARIBBEAN);pg,pm=raw_grid(raw,PACIFIC)
    need(rec['grid']==325 and rec['nonmissing']==sum(v is not None for v in pg.values()) and rec['lastupdated']==pm['lastupdated'],'Receipt grid or vintage mismatch')
    audit=audit_panel(cg,pg,results)
    need((audit['prediction_records'],audit['folds'],audit['caribbean_target_rows'],audit['pacific_target_rows'])==(3344,135,117,70),'Logged experiment counts differ')
    need((s['prediction_records'],s['folds'],s['caribbean_eval_unique'],s['external_eval_unique'])==(3344,135,117,70),'Summary counts differ')
    # Check all prior Caribbean predictions against the published R8 artifact.
    prior=pd.read_csv(r8/'results/predictions.csv')
    combined=pd.read_csv(results/'predictions.csv')
    join=prior.merge(combined[combined.design.str.startswith('caribbean')],on=['design','iso3','year','method'],suffixes=('_r8','_archive'),validate='one_to_one')
    need(len(join)==len(prior)==2574,'Caribbean design/model key parity failure')
    for name in ('actual','prediction','error','absolute_error'):
        near(join[name+'_r8'],join[name+'_archive'],'Published Caribbean parity '+name,tol=1e-7)
    audit['published_caribbean_parity']={'rows':len(join),'max_prediction_difference_pp':float(abs(join.prediction_r8-join.prediction_archive).max())}
    print('INDEPENDENT RAW-GRID, BASELINE, FOLD AND METRIC RECONSTRUCTION PASS',flush=True)
    evidence=stage/'02_Digital_Inclusion/R8_1'
    evidence.mkdir(parents=True)
    replay=stage/'replay'
    subprocess.run([sys.executable,'-B',str(r8/'run_r8.py'),'--repo',str(repo),'--out',str(replay),'--external-file',str(raw)],check=True)
    verify_manifest(replay)
    audit['replay_comparison']=compare_csvs(results,replay)
    audit['archive_output_manifest_sha256']=sha(results/'output_manifest.json')
    audit['raw_sha256']=sha(raw)
    audit['protocol_sha256']=EXPECTED_PROTOCOL
    audit['same_provider_external_holdout']=True
    audit['independent_human_review']=False
    print('FULL R8 COMPUTATIONAL REPLAY: PASS',flush=True)
    # Keep exact original experimental files, not newly generated numbers.
    shutil.copytree(results,evidence/'results')
    (evidence/'source').mkdir()
    for name in ('external_raw_wdi.json','source_receipt.json'):shutil.copyfile(archive/'source'/name,evidence/'source'/name)
    write(evidence/'AUDIT.json',audit)
    subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('build_r81.py')),'--repo',str(repo),'--results',str(evidence/'results'),'--docs',str(stage/'docs/r8-1')],check=True)
    # Reuse R8 independent result/dashboard validator; Node checks are required only when installed.
    args=[sys.executable,'-B',str(r8/'validate_r8.py'),'--results',str(evidence/'results'),'--docs',str(stage/'docs/r8-1'),'--report',str(evidence/'VALIDATION.json')]
    if shutil.which('node'):args.append('--require-js')
    subprocess.run(args,check=True)
    for name in ('audit_r81.py','build_r81.py','test_r81.py'):
        shutil.copyfile(Path(__file__).with_name(name),evidence/name)
    (evidence/'README.md').write_text('# R8.1 — Pacific geographic holdout\n\nExact R8 protocol, retrieved same-provider WDI Pacific source, archived predictions and independent raw-grid reconstruction plus full computational replay. No new model or threshold selected. 70 of 117 scheduled Pacific evaluation cells were eligible; 10 of 13 countries contributed. No independent provider, prospective vintage validation or human peer review. See AUDIT.json and VALIDATION.json. Figures and narrative are under docs/r8-1.\n',encoding='utf8')
    (stage/'docs/r8-1/.gitattributes').write_text('*.pdf binary\n*.png binary\n',encoding='utf8')
    write(stage/'release_manifest.json',[{'path':f.relative_to(stage).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)} for d in (evidence,stage/'docs/r8-1') for f in sorted(d.rglob('*')) if f.is_file()])
    print('R8.1 REVIEW PACKAGE BUILT:',stage,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for x in ('repo','archive','stage'):a.add_argument('--'+x,type=Path,required=True)
    v=a.parse_args();main(v.repo.resolve(),v.archive.resolve(),v.stage.resolve())
