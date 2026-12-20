"""R15 reproducible gender and race-relations evidence screening; stdlib only."""
from pathlib import Path
import argparse,csv,hashlib,json,math,statistics
BASE=Path(__file__).resolve().parent
SCOPE={'ATG','BHS','BRB','BLZ','DMA','GRD','GUY','HTI','JAM','KNA','LCA','VCT','SUR','TTO','MSR'}
GDI=['gdi','female_hdi','male_hdi','life_f','life_m','expected_school_f','expected_school_m','mean_school_f','mean_school_m','gni_f','gni_m']
GII=['gii','mmr_2020','adolescent_birth_2023','parliament_f_2023','secondary_f','secondary_m','lfpr_f_2023','lfpr_m_2023']
def rows(path):
 with path.open(encoding='utf-8',newline='') as f:
  rr=list(csv.DictReader(f))
 if any(None in r or any(x is None for x in r.values()) for r in rr):raise ValueError('Malformed CSV')
 return rr
def num(v,lo=0,hi=None):
 if v=='':return None
 n=float(v)
 if not math.isfinite(n) or n<lo or (hi is not None and n>hi):raise ValueError('out-of-range/invalid number')
 return n
def read(data):
 g=rows(data/'gdi.csv');i=rows(data/'gii.csv');local=rows(data/'local_evidence.csv');sources=json.loads((data/'sources.json').read_text(encoding='utf-8'))
 for x in (g,i):
  if len(x)!=len(SCOPE) or {r['iso3'] for r in x}!=SCOPE:raise ValueError('duplicate or missing country')
 for s in sources.values():
  if not s['url'].startswith('https://') or not s['note']:raise ValueError('invalid source')
 for r in g:
  if r['table_year']!='2025':raise ValueError('wrong GDI reference year')
  for k in GDI:r[k]=num(r[k],hi=1 if k.endswith('_hdi') else 3 if k=='gdi' else 120 if k.startswith('life') else 40 if 'school' in k else None)
  if r['gdi'] is not None:
   if r['female_hdi'] is None or not r['male_hdi'] or abs(r['female_hdi']/r['male_hdi']-r['gdi'])>0.003:raise ValueError('GDI ratio cross-check')
  elif r['female_hdi'] is not None or r['male_hdi'] is not None:raise ValueError('unexpected component')
 for r in i:
  for k in GII:r[k]=num(r[k],hi=1 if k=='gii' else 100 if k.startswith(('parliament','secondary','lfpr')) else 1000 if k.startswith('adolescent') else 100000)
  if r['quality_note'].startswith('HOLD') and r['iso3']!='BHS':raise ValueError('unrecognized quality hold')
  if r['iso3']=='BHS' and r['quality_note']!='HOLD_LFPR_GII_UNUSUAL_VALUES':raise ValueError('required BHS hold')
 if any(next(r for r in g if r['iso3']=='MSR')[k] is not None for k in GDI) or any(next(r for r in i if r['iso3']=='MSR')[k] is not None for k in GII):raise ValueError('unexpected Montserrat data in pinned snapshot')
 seen=set()
 for r in local:
  key=tuple(r[k] for k in ('iso3','year','kind','indicator','category'))
  if key in seen:raise ValueError('duplicate local observation')
  seen.add(key)
  if r['iso3'] not in SCOPE or r['source_id'] not in sources or not r['locator'] or not r['denominator']:raise ValueError('local observation provenance')
  if r['kind'] not in {'composition','ethnic_poverty','gender_poverty','survey_discrimination','administrative_complaints'} or r['unit'] not in ('count','percent'):raise ValueError('unsupported evidence kind or unit')
  r['value']=num(r['value'],hi=100 if r['unit']=='percent' else None)
  if r['value'] is None or (r['unit']=='count' and not r['value'].is_integer()):raise ValueError('invalid observation')
  if r['unit']=='count':r['value']=int(r['value'])
 return g,i,local,sources
def diff(a,b):return None if a is None or b is None else round(a-b,8)
def ratio(a,b):return None if a is None or b is None or b<=0 else round(100*a/b,8)
def describe(values):
 vals=[v for v in values if v is not None]
 return {'n':len(vals),'mean':statistics.mean(vals) if vals else None,'median':statistics.median(vals) if vals else None,'min':min(vals) if vals else None,'max':max(vals) if vals else None,'loo_median_range':[min(med),max(med)] if len(vals)>1 and (med:=[statistics.median(vals[:j]+vals[j+1:]) for j in range(len(vals))]) else None}
def compute(g,i,local,sources):
 idx={r['iso3']:r for r in i};profiles=[]
 for a in g:
  b=idx[a['iso3']];hold=b['quality_note'].startswith('HOLD')
  p={'iso3':a['iso3'],'country':a['country'],'gdi':a,'gii':b,'lfpr_hold':hold,'gii_screening':None if hold else b['gii'],
    'income_f_m_pct':ratio(a['gni_f'],a['gni_m']),'income_m_f_gap_pct':None if a['gni_f'] is None or not a['gni_m'] else round(100*(1-a['gni_f']/a['gni_m']),8),
    'mean_school_gap_f_m_years':diff(a['mean_school_f'],a['mean_school_m']), 'expected_school_gap_f_m_years':diff(a['expected_school_f'],a['expected_school_m']),
    'life_gap_f_m_years':diff(a['life_f'],a['life_m']),
    'lfpr_gap_m_f_pp':None if hold else diff(b['lfpr_m_2023'],b['lfpr_f_2023']),
    'local':[r for r in local if r['iso3']==a['iso3']]}
  profiles.append(p)
 def localget(c,k,ind,cat):return next(r['value'] for r in local if (r['iso3'],r['kind'],r['indicator'],r['category'])==(c,k,ind,cat))
 def lp(k,cat):return localget('BLZ',k,'Multidimensional poverty incidence',cat)
 def complaint(ind,cat):return localget('TTO','administrative_complaints',ind,cat)
 allc=complaint('All complaints','All received');eligible=complaint('Complaints alleging recognized grounds','Eligible recognized grounds');race=complaint('Complaints alleging race and/or ethnicity','Recognized grounds');sex=complaint('Complaints alleging sex','Recognized grounds')
 if not 0<eligible<=allc or max(race,sex)>eligible:raise ValueError('complaint denominator mismatch')
 derived=[
 {'iso3':'BLZ','year':2022,'metric':'Maya minus Creole household-head poverty incidence','value':diff(lp('ethnic_poverty','Maya'),lp('ethnic_poverty','Creole')),'unit':'percentage points','source_id':'BLZ_MPI','caveat':'Not adjusted for geography, income, household size or other confounders; not a causal discrimination estimate.'},
 {'iso3':'BLZ','year':2022,'metric':'Male-headed minus female-headed poverty incidence (national)','value':diff(lp('gender_poverty','Male-headed: national'),lp('gender_poverty','Female-headed: national')),'unit':'percentage points','source_id':'BLZ_MPI','caveat':'Household-head sex, not person-level poverty.'},
 {'iso3':'BLZ','year':2022,'metric':'Male-headed minus female-headed poverty incidence (rural)','value':diff(lp('gender_poverty','Male-headed: rural'),lp('gender_poverty','Female-headed: rural')),'unit':'percentage points','source_id':'BLZ_MPI','caveat':'Household-head sex and rural residence.'},
 {'iso3':'BLZ','year':2022,'metric':'Male-headed minus female-headed poverty incidence (urban)','value':diff(lp('gender_poverty','Male-headed: urban'),lp('gender_poverty','Female-headed: urban')),'unit':'percentage points','source_id':'BLZ_MPI','caveat':'Household-head sex and urban residence; direction reverses relative to rural.'},
 {'iso3':'JAM','year':2022,'metric':'Urban minus rural ethnic or immigration origin discrimination/harassment','value':diff(localget('JAM','survey_discrimination','Ethnic or immigration origin','Urban'),localget('JAM','survey_discrimination','Ethnic or immigration origin','Rural')),'unit':'percentage points','source_id':'JAM_MICS','caveat':'Women ages 15–49 only, preceding 12 months. No design-based confidence interval available.'},
 {'iso3':'TTO','year':2019,'metric':'Race/ethnicity allegations among recognized-ground complaints','value':round(100*race/eligible,8),'unit':'percent','source_id':'EOC2019','caveat':f'{race}/{eligible}; not a population prevalence, overlapping grounds.'},
 {'iso3':'TTO','year':2019,'metric':'Race/ethnicity allegations among all received complaints','value':round(100*race/allc,8),'unit':'percent','source_id':'EOC2019','caveat':f'{race}/{allc}; denominator differs from about 31% stated in report text.'},
 {'iso3':'TTO','year':2019,'metric':'Sex allegations among recognized-ground complaints','value':round(100*sex/eligible,8),'unit':'percent','source_id':'EOC2019','caveat':f'{sex}/{eligible}; overlapping grounds; not proven discrimination.'}]
 for p in profiles:p['derived']=[d for d in derived if d['iso3']==p['iso3']]
 metrics=['income_f_m_pct','mean_school_gap_f_m_years','expected_school_gap_f_m_years','life_gap_f_m_years','lfpr_gap_m_f_pp','gii_screening']
 summ={k:describe([p[k] for p in profiles]) for k in metrics}
 complete=[p for p in profiles if p['income_f_m_pct'] is not None and p['mean_school_gap_f_m_years'] is not None]
 summary={'countries_in_scope':15,'gdi_values':sum(p['gdi']['gdi'] is not None for p in profiles),'gii_reported':sum(p['gii']['gii'] is not None for p in profiles),'gii_screening':summ['gii_screening']['n'],'lfpr_eligible_pairs':summ['lfpr_gap_m_f_pp']['n'],'local_observations':len(local),'local_countries':sorted({r['iso3'] for r in local}),'source_records':len(sources),'income_lower_female_count':sum(p['income_f_m_pct']<100 for p in complete),'schooling_female_at_least_male_count':sum(p['mean_school_gap_f_m_years']>=0 for p in complete),'joint_complete_n':len(complete),'regional_statistics':summ,'independent_review':False,'raw_pdf_downloaded':False,'cross_classified_sex_ethnicity_outcomes_available':False,'interpretation':'Unweighted descriptive observed-country statistics; not CARICOM population estimates or causal inference. Leave-one-country-out range is sensitivity, not a confidence interval.'}
 return {'summary':summary,'profiles':profiles,'sources':sources,'local_diagnostics':derived}
def write_csv(p,records):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def run(data,out):
 out.mkdir(parents=True,exist_ok=True);r=compute(*read(data));r['summary']['input_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(data.iterdir()) if p.is_file()};save(out/'summary.json',r['summary']);save(out/'dashboard_data.json',r)
 write_csv(out/'country_gaps.csv',[{k:p[k] for k in ('iso3','country','income_f_m_pct','income_m_f_gap_pct','mean_school_gap_f_m_years','expected_school_gap_f_m_years','life_gap_f_m_years','lfpr_gap_m_f_pp','gii_screening','lfpr_hold')} for p in r['profiles']]);write_csv(out/'local_diagnostics.csv',r['local_diagnostics']);return r
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=BASE/'data');ap.add_argument('--out',type=Path,default=BASE/'results');a=ap.parse_args();print(json.dumps(run(a.data,a.out)['summary'],indent=2))
