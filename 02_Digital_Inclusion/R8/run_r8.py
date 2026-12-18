"""R8 auditable forecast comparison. Latest-revised annual WDI, not real-time forecasts."""
from __future__ import annotations
import argparse, hashlib, itertools, json, platform, sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
import sklearn, scipy
HERE=Path(__file__).resolve().parent
PROTOCOL=json.loads((HERE/'PROTOCOL.json').read_text(encoding='utf-8'))
FEATURES=PROTOCOL['features']; YEARS=range(2016,2025)
CARIBBEAN=['ATG','BHS','BLZ','BRB','DMA','GRD','GUY','HTI','JAM','KNA','LCA','SUR','TTO','VCT']
METHODS=PROTOCOL['comparisons']; SEED=PROTOCOL['seed']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write_json(p,d):p.write_text(json.dumps(d,indent=2,allow_nan=False,default=str)+'\n',encoding='utf8')
def parse_wdi(path,countries):
    data=json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data,list) or len(data)!=2 or not isinstance(data[1],list):
        raise ValueError('Expected two-element WDI response')
    meta,rows=data
    if int(meta['pages'])!=1 or int(meta['total'])!=len(rows) or str(meta['sourceid'])!='2':
        raise ValueError('Incomplete or wrong-source WDI record set')
    desired=set(itertools.product(countries,range(2000,2025)))
    seen=set(); clean=[]
    for r in rows:
        if r['indicator']['id']!=PROTOCOL['indicator']:raise ValueError('Wrong indicator')
        key=(r['countryiso3code'],int(r['date']))
        if key in seen or key not in desired:raise ValueError('Duplicate or unexpected record '+str(key))
        v=r['value']
        if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not np.isfinite(v) or not 0<=v<=100):
            raise ValueError('Out-of-bounds observation '+str(key))
        seen.add(key)
        clean.append(dict(iso3=key[0],year=key[1],value=v,footnote=r.get('footnote',''),obs_status=r.get('obs_status','')))
    if seen!=desired:raise ValueError('Incomplete requested country-year grid')
    return pd.DataFrame(clean).sort_values(['iso3','year']).reset_index(drop=True),meta
def lag_panel(obs):
    p=obs[['iso3','year','value']].copy().rename(columns={'year':'target_year','value':'target'})
    for i in (1,2,3):p['lag'+str(i)]=p.groupby('iso3').target.shift(i)
    return p.dropna(subset=['target','lag1','lag2','lag3']).reset_index(drop=True)
def clip(y):return np.clip(np.asarray(y,dtype=float),0,100)
def baseline(te,method,parameter=None):
    y=te[['lag3','lag2','lag1']].to_numpy()
    if method=='persistence':return clip(y[:,2])
    if method=='local_drift':return clip(2*y[:,2]-y[:,1])
    if method=='mean_change':return clip(y[:,2]+(y[:,2]-y[:,0])/2)
    if method in ('damped_drift','nested_damped_drift'):
        return clip(y[:,2]+(.5 if parameter is None else parameter)*(y[:,2]-y[:,1]))
    # Three-point least-squares trend in transformed fraction; intercept at middle x=0.
    eps=PROTOCOL['bounded_epsilon_fraction']; f=np.clip(y/100,eps,1-eps)
    if method=='logit_trend':
        z=np.log(f/(1-f)); zh=z.mean(axis=1)+(z[:,2]-z[:,0]); return 100*expit(zh)
    if method=='gompertz_trend':
        z=np.log(-np.log(f)); zh=z.mean(axis=1)+(z[:,2]-z[:,0]); return 100*np.exp(-np.exp(np.clip(zh,-30,30)))
    raise KeyError(method)
def eligible(tr):return len(tr)>=PROTOCOL['min_train_rows'] and tr.iso3.nunique()>=PROTOCOL['min_train_countries']
def model(method,parameter):
    if method=='fixed_ridge':return Ridge(alpha=1.0)
    if method=='nested_scaled_ridge':return make_pipeline(StandardScaler(),Ridge(alpha=parameter))
    depth,leaf=parameter
    return RandomForestRegressor(n_estimators=PROTOCOL['rf_trees'],max_depth=depth,min_samples_leaf=leaf,random_state=SEED,n_jobs=1)
class Engine:
    def __init__(self,carib):self.data=carib.sort_values(['target_year','iso3']).reset_index(drop=True); self.cache={};self.selection={};self.tuning=[]
    def training(self,year,held=None):
        tr=self.data[self.data.target_year<year]
        return tr if held is None else tr[tr.iso3!=held]
    def fitted(self,year,held,method,param):
        key=(year,held,method,param)
        if key not in self.cache:
            tr=self.training(year,held)
            if not eligible(tr):raise ValueError('Insufficient training data: '+str(key))
            m=model(method,param);m.fit(tr[FEATURES],tr.target);self.cache[key]=m
        return self.cache[key]
    def predict(self,year,held,method,param,te):
        if method in METHODS[:7]:return baseline(te,method,param)
        return clip(self.fitted(year,held,method,param).predict(te[FEATURES]))
    def tune(self,year,held,method):
        key=(year,held,method)
        if key in self.selection:return self.selection[key]
        grid={'nested_damped_drift':PROTOCOL['damping'],'nested_scaled_ridge':PROTOCOL['ridge_alphas'],
              'nested_rf':[(x['max_depth'],x['min_samples_leaf']) for x in PROTOCOL['rf_grid']]}[method]
        # Inner validation set is Caribbean only, excluding held country throughout.
        train=self.training(year,held)
        valid=[i for i in range(year-PROTOCOL['inner_years'],year) if eligible(self.training(i,held)) and (train.target_year==i).any()]
        if len(valid)<PROTOCOL['min_inner_windows']:raise ValueError('Insufficient inner windows')
        scores=[]
        for prm in grid:
            e=[]
            for iy in valid:
                te=train[train.target_year==iy]
                e.extend(abs(self.predict(iy,held,method,prm,te)-te.target.to_numpy()))
            scores.append(float(np.mean(e)))
        best=min(range(len(grid)),key=lambda i:(scores[i],i))
        self.selection[key]=grid[best]
        for i,prm in enumerate(grid):
            self.tuning.append(dict(outer_year=year,held_country=held or '',method=method,parameter=json.dumps(prm),inner_windows=len(valid),inner_mae=scores[i],selected=i==best))
        return grid[best]
    def evaluate(self,evaluation,design):
        results=[]; folds=[]
        for y in YEARS:
            ey=evaluation[evaluation.target_year==y]
            group=[(None,ey)] if design!='caribbean_loco' else [(c,ey[ey.iso3==c]) for c in sorted(ey.iso3.unique())]
            for held,te in group:
                if te.empty:continue
                tr=self.training(y,held)
                if not eligible(tr):raise ValueError('Too little training')
                assert tr.target_year.max()<y
                assert held is None or held not in set(tr.iso3)
                if design=='pacific_transfer':assert not set(te.iso3)&set(tr.iso3)
                params={'nested_damped_drift':self.tune(y,held,'nested_damped_drift'),
                        'nested_scaled_ridge':self.tune(y,held,'nested_scaled_ridge'),
                        'nested_rf':self.tune(y,held,'nested_rf'),'fixed_rf':(5,3)}
                folds.append(dict(design=design,year=y,held_country=held or '',training_rows=len(tr),train_max_year=int(tr.target_year.max()),training_countries=tr.iso3.nunique(),test_rows=len(te)))
                for meth in METHODS:
                    pred=self.predict(y,held,meth,params.get(meth),te)
                    for row,pr in zip(te.itertuples(index=False),pred):
                        er=float(pr-row.target)
                        results.append(dict(design=design,iso3=row.iso3,year=y,method=meth,actual=row.target,prediction=float(pr),error=er,absolute_error=abs(er)))
            print(design,y,len(ey),flush=True)
        return results,folds
def metrics(p):
    rows=[]
    for (d,m),g in p.groupby(['design','method']):
        rows.append(dict(design=d,method=m,n=len(g),countries=g.iso3.nunique(),mae=g.absolute_error.mean(),rmse=np.sqrt(np.mean(g.error**2)),bias=g.error.mean(),p90_abs=np.quantile(g.absolute_error,.9),max_abs=g.absolute_error.max(),macro_country_mae=g.groupby('iso3').absolute_error.mean().mean()))
    return pd.DataFrame(rows).sort_values(['design','mae'])
def uncertainty(p,draws=None):
    rng=np.random.default_rng(SEED+1); B=draws or PROTOCOL['bootstrap_draws']; rows=[]
    for d,g in p.groupby('design'):
        w=g.pivot(index=['iso3','year'],columns='method',values='absolute_error')
        # Primary contrast only; pairs aligned. Independent country, contiguous circular blocks of ordered years.
        delta=(w.fixed_ridge-w.local_drift).unstack().reindex(columns=list(YEARS))
        a=delta.to_numpy(); nrow,ncol=a.shape; mask=np.isfinite(a); a0=np.nan_to_num(a)
        point=float(np.nanmean(a))
        for mode,L in [('crossed_iid',1),('crossed_year_block',2),('crossed_year_block',3)]:
            rc=rng.integers(0,nrow,size=(B,nrow))
            if L==1:cy=rng.integers(0,ncol,size=(B,ncol))
            else:
                starts=rng.integers(0,ncol,size=(B,int(np.ceil(ncol/L))))
                cy=((starts[:,:,None]+np.arange(L))%ncol).reshape(B,-1)[:,:ncol]
            # resampling rows & columns; fixed predictions, not model refitting
            v=a0[rc[:,:,None],cy[:,None,:]]; present=mask[rc[:,:,None],cy[:,None,:]]
            den=present.sum(axis=(1,2)); vals=v.sum(axis=(1,2))[den>0]/den[den>0]
            lo,hi=np.quantile(vals,[.025,.975])
            rows.append(dict(design=d,contrast='fixed_ridge minus local_drift',mode=mode,block_length=L,point=point,lower_95=float(lo),upper_95=float(hi),valid_draws=len(vals),empty_draws=B-len(vals),countries=int(nrow),years=int(g.year.nunique()),margin_pp=PROTOCOL['practical_margin_pp']))
    return pd.DataFrame(rows)
def coverage(obs,pan,design):
    eval_=pan[pan.target_year.between(2016,2024)]
    # Include every requested country even if no eligible targets.
    rows=[]
    for iso in sorted(obs.iso3.unique()):
        for y in YEARS:
            r=obs[(obs.iso3==iso)&obs.year.between(y-3,y)]
            keys=r.loc[r.value.isna(),'year'].tolist()
            rows.append(dict(region=design,iso3=iso,year=y,eligible=bool(((eval_.iso3==iso)&(eval_.target_year==y)).any()),missing_years=';'.join(map(str,keys))))
    return rows
def refit_sensitivity(engine,pan,p,design):
    out=[]
    orig=p[(p.design==design)&(p.method=='fixed_ridge')].set_index(['iso3','year'])
    for held in CARIBBEAN:
        errors=[]; base_errors=[]; drift_errors=[]
        for year in YEARS:
            te=pan[pan.target_year==year]
            if te.empty:continue
            pred=engine.predict(year,held,'fixed_ridge',None,te)
            errors.extend(abs(pred-te.target.to_numpy()))
            base_errors.extend([orig.loc[(r.iso3,year),'absolute_error'] for r in te.itertuples()])
            drift_errors.extend(abs(baseline(te,'local_drift')-te.target.to_numpy()))
        out.append(dict(design=design,omitted_training_country=held,n=len(errors),refitted_ridge_mae=np.mean(errors),full_training_ridge_mae=np.mean(base_errors),local_drift_mae=np.mean(drift_errors),delta_vs_drift=np.mean(errors)-np.mean(drift_errors)))
    return out
def run(repo,out,external=None):
    if out.exists():raise FileExistsError('Use a new output directory')
    raw=repo/'02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json'
    if sha(raw)!=PROTOCOL['caribbean_raw_sha256']:raise ValueError('Original frozen Caribbean bytes differ')
    obs,car_meta=parse_wdi(raw,CARIBBEAN); car=lag_panel(obs)
    old=pd.read_csv(raw.parent/'model_panel.csv').sort_values(['iso3','target_year']).reset_index(drop=True)
    assert len(car)==len(old)==295
    assert car[['iso3','target_year']].equals(old[['iso3','target_year']])
    assert np.allclose(car[['target','lag1','lag2','lag3']],old[['target','lag1','lag2','lag3']],atol=1e-10,rtol=0)
    ext=None; extmeta=None
    if external:
        receipt=json.loads((external.parent/'source_receipt.json').read_text(encoding='utf-8-sig'))
        if receipt.get('url')!=PROTOCOL['external_source_url'] or receipt.get('sha256')!=sha(external) or receipt.get('protocol_sha256')!=sha(HERE/'PROTOCOL.json'):
            raise ValueError('External source receipt does not match fixed protocol and raw bytes')
        extobs,extmeta=parse_wdi(external,PROTOCOL['external_iso3'])
        ext=lag_panel(extobs)
        if not len(ext[ext.target_year.between(2016,2024)]):raise ValueError('No eligible external evaluation data')
    out.mkdir(parents=True)
    eng=Engine(car)
    ev=car[car.target_year.between(2016,2024)]
    preds=[];folds=[]
    for test,design in [(ev,'caribbean_rolling'),(ev,'caribbean_loco')]+([(ext[ext.target_year.between(2016,2024)],'pacific_transfer')] if ext is not None else []):
        pr,fo=eng.evaluate(test,design);preds.extend(pr);folds.extend(fo)
    p=pd.DataFrame(preds)
    assert not p.duplicated(['design','iso3','year','method']).any()
    assert p.prediction.between(0,100).all()
    for design,g in p.groupby('design'):
        assert set(g.method)==set(METHODS)
        assert g.groupby(['iso3','year']).size().eq(len(METHODS)).all()
    # R7c fixed methods independently reconcile numerically.
    oldpred=pd.read_csv(repo/'02_Digital_Inclusion/R7c/research/results/all_predictions.csv')
    x=p[p.method.isin(['persistence','local_drift','fixed_ridge','fixed_rf']) & p.design.str.startswith('caribbean')].copy()
    x['method']=x.method.replace({'local_drift':'drift','fixed_ridge':'ridge','fixed_rf':'rf'})
    x['design']=x.design.replace({'caribbean_rolling':'rolling','caribbean_loco':'loco'})
    j=x.merge(oldpred,left_on=['design','iso3','year','method'],right_on=['design','iso3','target_year','method'],validate='one_to_one')
    parity=float(abs(j.prediction_x-j.prediction_y).max())
    print('R7c fixed-method parity by method:',j.assign(delta=abs(j.prediction_x-j.prediction_y)).groupby('method').delta.max().to_dict(),flush=True)
    assert len(j)==936 and parity<1e-7,('R7c parity',parity)
    m=metrics(p); u=uncertainty(p)
    cov=coverage(obs,car,'caribbean')+(coverage(extobs,ext,'pacific') if ext is not None else [])
    refit=refit_sensitivity(eng,ev,p,'caribbean_rolling')+(refit_sensitivity(eng,ext[ext.target_year.between(2016,2024)],p,'pacific_transfer') if ext is not None else [])
    p.to_csv(out/'predictions.csv',index=False);m.to_csv(out/'metrics.csv',index=False)
    pd.DataFrame(folds).to_csv(out/'folds.csv',index=False);pd.DataFrame(eng.tuning).to_csv(out/'nested_tuning.csv',index=False)
    u.to_csv(out/'uncertainty.csv',index=False);pd.DataFrame(cov).to_csv(out/'coverage.csv',index=False);pd.DataFrame(refit).to_csv(out/'training_refit.csv',index=False)
    p.groupby(['design','iso3','method']).absolute_error.agg(n='size',mae='mean',max_abs='max').reset_index().to_csv(out/'country_metrics.csv',index=False)
    p.groupby(['design','year','method']).absolute_error.agg(n='size',mae='mean').reset_index().to_csv(out/'year_metrics.csv',index=False)
    summary={'research_status':'EXPLORATORY_CARIBBEAN_PLUS_EXTERNAL_GEOGRAPHIC_TEST' if ext is not None else 'EXPLORATORY_CARIBBEAN_EXTERNAL_PENDING','external_status':'EXECUTED_WITH_WDI_GEOGRAPHIC_HOLDOUT_NOT_INDEPENDENT_PROVIDER' if ext is not None else 'NOT_EXECUTED','caribbean_grid':len(obs),'caribbean_eligible_panel':len(car),'caribbean_eval_unique':len(ev),'prediction_records':len(p),'folds':len(folds),'r7c_fixed_prediction_max_abs_difference_pp':parity,'external_requested_grid':len(PROTOCOL['external_iso3'])*25,'external_grid':len(extobs) if ext is not None else None,'external_eval_unique':int(ext.target_year.between(2016,2024).sum()) if ext is not None else None,'external_raw_sha256':sha(external) if external else None,'external_last_updated':extmeta.get('lastupdated') if extmeta else None,'caribbean_raw_sha256':sha(raw),'caribbean_last_updated':car_meta.get('lastupdated'),'protocol_sha256':sha(HERE/'PROTOCOL.json'),'environment':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__},'independent_human_review':False,'prospective_vintages':False}
    write_json(out/'summary.json',summary)
    write_json(out/'output_manifest.json',[{'file':path.name,'sha256':sha(path),'bytes':path.stat().st_size} for path in sorted(out.iterdir()) if path.is_file()])
    print(m.to_string(index=False)); print('R8 EXECUTION PASS',json.dumps(summary),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--external-file',type=Path); a=p.parse_args()
    run(a.repo.resolve(),a.out.resolve(),a.external_file.resolve() if a.external_file else None)
