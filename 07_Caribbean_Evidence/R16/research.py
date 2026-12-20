"""R16: extension of pinned R15 data; reproducible aggregate evidence screening."""
from pathlib import Path
import argparse,csv,hashlib,json,math,statistics,re
from urllib.parse import urlsplit
BASE=Path(__file__).resolve().parent
R15=BASE.parent/'R15'/'results'/'dashboard_data.json'
R15_SHA='19856e8f87fb46965eeb0123357fe4cb1b5294c389da097d5a5bab4cc3f00d3b'
SCOPE=('ATG','BHS','BRB','BLZ','DMA','GRD','GUY','HTI','JAM','KNA','LCA','VCT','SUR','TTO','MSR')
METRICS=('migrant_stock','migrant_share','neet_total','neet_female','neet_male','youth_unemployment')
DOMAINS=('GBV','Disability inclusion','Social protection','Youth and labour','Migration inclusion')
ALLOWED_UNITS={'percent','persons'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def table(p):
 with p.open(encoding='utf-8',newline='') as f:rr=list(csv.DictReader(f))
 if any(None in r or any(v is None for v in r.values()) for r in rr):raise ValueError('malformed CSV')
 return rr
def numeric(x,unit,missing=False):
 if x=='' and missing:return None
 try:n=float(x)
 except (ValueError,TypeError):raise ValueError('nonnumeric')
 if not math.isfinite(n) or n<0 or unit not in ALLOWED_UNITS or (unit=='percent' and n>100) or (unit=='persons' and not n.is_integer()):raise ValueError('invalid value or unit')
 return int(n) if unit=='persons' else n
def describe(vals):
 a=[x for x in vals if x is not None]
 return {'n':len(a),'scope':len(SCOPE),'missing':len(SCOPE)-len(a),'min':min(a) if a else None,'median':statistics.median(a) if a else None,'max':max(a) if a else None,'loo_median_range':[min(m),max(m)] if len(a)>1 and (m:=[statistics.median(a[:i]+a[i+1:]) for i in range(len(a))]) else None}
def read(data,base):
 if sha(base)!=R15_SHA:raise ValueError('R15 source digest differs from pinned release')
 d=load(base);sources=load(data/'sources.json');series=load(data/'series.json')
 if tuple(series)!=METRICS or set(r['iso3'] for r in d['profiles'])!=set(SCOPE) or len(d['profiles'])!=15:raise ValueError('unexpected series or R15 scope')
 if set(sources)&set(d['sources']):raise ValueError('source ID collision')
 for s in sources.values():
  u=urlsplit(s['url'])
  if u.scheme!='https' or not u.hostname or u.username or u.password or not s['note']:raise ValueError('invalid source')
 for k,s in series.items():
  if s['source_id'] not in sources or s['unit'] not in ALLOWED_UNITS or s['year']!=(2024 if k.startswith('migrant') else 2025) or not re.fullmatch(r'[A-Z0-9.]+',s['code']):raise ValueError('invalid series metadata')
 rows=table(data/'regional.csv')
 if len(rows)!=len(SCOPE) or set(r['iso3'] for r in rows)!=set(SCOPE):raise ValueError('duplicate or missing country')
 reg={}
 for r in rows:
  c=r['iso3']
  if set(r)!={'iso3',*METRICS}:raise ValueError('unexpected regional schema')
  a={k:numeric(r[k],series[k]['unit'],True) for k in METRICS}
  if c=='MSR' and any(v is not None for v in a.values()):raise ValueError('unexpected Montserrat value in pinned display')
  if (a['migrant_stock'] is None)!=(a['migrant_share'] is None):raise ValueError('incomplete migrant pair')
  t,f,m=(a[k] for k in ('neet_total','neet_female','neet_male'))
  if (t is None or f is None or m is None):
   if any(v is not None for v in (t,f,m)):raise ValueError('incomplete NEET triple')
  elif not min(f,m)-0.11<=t<=max(f,m)+0.11:raise ValueError('NEET total outside component bounds')
  a['neet_gap_f_m']=None if f is None or m is None else round(f-m,8)
  reg[c]=a
 national=table(data/'national.csv');seen=set()
 for r in national:
  key=tuple(r[k] for k in ('iso3','domain','period','metric','group'))
  if key in seen or r['iso3'] not in SCOPE or r['domain'] not in DOMAINS:raise ValueError('duplicate or invalid national row')
  seen.add(key)
  if r['source_id'] not in sources or not all(r[k] for k in ('period','metric','group','denominator','locator','limitations')):raise ValueError('missing provenance')
  r['value']=numeric(r['value'],r['unit']);r['reported_n']=numeric(r['reported_n'],'persons',True)
  if r['reported_n']==0:raise ValueError('zero reported denominator')
  if r['source_id']=='TTO_DTM' and 'Non-probability' not in r['limitations']:raise ValueError('DTM sampling caveat absent')
 return d,sources,series,reg,national
def compute(data,base):
 d,sources,series,reg,nat=read(data,base);stats={k:describe([reg[c][k] for c in SCOPE]) for k in (*METRICS,'neet_gap_f_m')}
 def get(c,period,met,g):
  a=[r['value'] for r in nat if (r['iso3'],r['period'],r['metric'],r['group'])==(c,period,met,g)]
  if len(a)!=1:raise ValueError('required diagnostic row missing')
  return a[0]
 deriv=[]
 def gap(c,period,met,a,b,title,note):
  deriv.append(dict(iso3=c,period=period,metric=title,value=round(get(c,period,met,a)-get(c,period,met,b),8),unit='percentage points',caveat=note))
 gap('JAM','2022','Functional difficulty in at least one domain','Poorest wealth quintile','Richest wealth quintile','Poorest minus richest child functional difficulty','Caregiver-reported, not disability diagnosis or poverty effect; no design-based interval.')
 gap('JAM','2022','Functional difficulty in at least one domain','Male','Female','Male minus female child functional difficulty','Separate sex distribution, not intersectional or causal.')
 gap('JAM','2022','Functional difficulty in at least one domain','Rural','Urban','Rural minus urban child functional difficulty','Descriptive difference, no significance claim.')
 gap('JAM','2022','Members in households receiving any transfer or benefit','Female-headed household','Male-headed household','Transfer coverage gap by household-head sex: female minus male','Household members, not individual recipient sex, no eligibility or impact inference.')
 gap('JAM','2022','Bottom-two-quintile households receiving any transfer or benefit','Female-headed household','Male-headed household','Bottom-two-quintile household transfer gap: female-headed minus male-headed','Households, different denominator from members; not proof of need or programme effectiveness.')
 gap('BLZ','2024-09','Labour force participation','Male 14–24','Female 14–24','Youth participation: male minus female','National age band 14–24; not ILO NEET, survey-specific.')
 gap('BLZ','2024-09','Labour force participation','Male 25+','Female 25+','Adult participation: male minus female','National age band 25+; survey-specific.')
 low=get('JAM','2022','Bottom-two-quintile households receiving any transfer or benefit','All bottom-two-quintile households')
 deriv.append(dict(iso3='JAM',period='2022',metric='Bottom-two-quintile households not reporting any transfer or benefit',value=round(100-low,8),unit='percent',caveat='Three-month recall; not a legal entitlement or poverty measure.'))
 for c in ('GRD','GUY','JAM','SUR','TTO'):
  r=[x for x in nat if x['iso3']==c and x['domain']=='GBV'];period=r[0]['period']
  vals={x['metric']:x['value'] for x in r}
  if len(r)!=3 or len({x['period'] for x in r})!=1 or not vals['Prior 12 months physical and/or sexual IPV']<=vals['Lifetime physical and/or sexual IPV']<=vals['Lifetime any IPV (four forms)']:raise ValueError('IPV period/measure inconsistency')
  if period not in ('2016','2017','2018'):raise ValueError('unexpected survey year')
 if abs(sum(r['value'] for r in nat if r['metric']=='Sex distribution of analyzed respondents')-100)>0.15:raise ValueError('DTM category total mismatch')
 positive=sum(reg[c]['neet_gap_f_m']>0 for c in SCOPE if reg[c]['neet_gap_f_m'] is not None)
 summary={'release':'R16','scope_members':15,'regional_observations':sum(reg[c][k] is not None for c in SCOPE for k in METRICS),'regional_cells':len(SCOPE)*len(METRICS),'national_observations':len(nat),'national_countries':sorted({r['iso3'] for r in nat}),'new_sources':len(sources),'regional_statistics':stats,'female_neet_higher':positive,'female_neet_lower':sum(reg[c]['neet_gap_f_m']<0 for c in SCOPE if reg[c]['neet_gap_f_m'] is not None),'observed_migrant_stock_sum':sum(reg[c]['migrant_stock'] or 0 for c in SCOPE),'national_diagnostics':deriv,'r15_sha256':sha(base),'input_sha256':{p.name:sha(p) for p in sorted(data.iterdir()) if p.is_file()},'independent_review':False,'fresh_api_acquisition':False,'limitations':'Pinned official displayed aggregates and transcriptions, not independent source verification or new raw data acquisition. Unweighted available-member statistics; no intersectional effects, cross-vintage joins, inference or vulnerability rankings.'}
 extension={'summary':summary,'series':series,'sources':sources,'regional':reg,'national':nat,'domains':list(DOMAINS),'derived':deriv,'coverage':{c:{'migration':reg[c]['migrant_stock'] is not None,'youth':reg[c]['neet_total'] is not None,**{k:any(r['iso3']==c and r['domain']==k for r in nat) for k in DOMAINS}} for c in SCOPE}}
 return {**d,'r16':extension}
def outcsv(p,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def run(data,base,out):
 d=compute(data,base);e=d['r16'];out.mkdir(parents=True,exist_ok=True)
 save(out/'dashboard_data.json',d);save(out/'summary.json',e['summary'])
 outcsv(out/'regional_indicators.csv',[dict(iso3=c,**e['regional'][c]) for c in SCOPE])
 outcsv(out/'coverage.csv',[dict(iso3=c,**e['coverage'][c]) for c in SCOPE])
 outcsv(out/'regional_long.csv',[dict(iso3=c,indicator=k,series_code=m['code'],year=m['year'],value=e['regional'][c][k],unit=m['unit'],population=m['population'],source_id=m['source_id'],status='available' if e['regional'][c][k] is not None else 'not_available_in_display') for c in SCOPE for k,m in e['series'].items()])
 outcsv(out/'national_diagnostics.csv',e['derived'])
 return d
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=BASE/'data');p.add_argument('--r15',type=Path,default=R15);p.add_argument('--out',type=Path,default=BASE/'results');a=p.parse_args();print(json.dumps(run(a.data,a.r15,a.out)['r16']['summary'],indent=2))
