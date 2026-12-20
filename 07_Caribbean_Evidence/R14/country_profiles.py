"""Reproducible country diagnostic briefs from the pinned R13 evidence release."""
from pathlib import Path
import argparse, csv, hashlib, json, math, statistics
BASE=Path(__file__).resolve().parent
R13=BASE.parent/'R13'
PIN='c046c991381ff4c62f6a4edafc3310a773f754a1'
EXPECTED={'dashboard_data.json':'999aae10ce8092641350e948f44432a710e3649c','archived_internet_use.csv':'852f17b7cc20a2db75d93a13df4fd27455040795'}
STATUS=('publication_or_results_located','discovery_only','not_yet_located')
DIM_CENSUS=1
COUNTRY_DIM_TASK={1:'Validate population denominators and census edition with the national statistical office.',2:'Acquire national accounts, GDP series and sector definitions.',3:'Obtain the latest poverty assessment and verify definitions, weights and survey year.',4:'Obtain labour force survey and comparable employment/skills definitions.',5:'Acquire education and health administrative or survey aggregates and denominators.',6:'Acquire disaggregated indicators and check confidentiality and sample sizes.',7:'Obtain migration stock/flow and mobility evidence; do not infer migration from population change.',8:'Obtain water, sanitation, nutrition and food security indicators and service definitions.',9:'Acquire hazard exposure, vulnerability and national adaptation evidence.',10:'Validate internet access alongside affordability, accessibility and digital skills evidence.',11:'Review institutional mandates, operative strategies and governance arrangements.',12:'Obtain budget, public investment and development financing documents.'}
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf-8')
def blob(p):
 b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def csvread(p):
 with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def csvwrite(p,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def check_unique(rows,key):
 a=[key(r) for r in rows]
 if len(a)!=len(set(a)):raise ValueError('Duplicate input key')
def read_inputs(root):
 root=Path(root)
 manifest={}
 for f,h in EXPECTED.items():
  p=root/f
  if blob(p)!=h:raise ValueError('R13 immutable input mismatch: '+f)
  manifest[f]={'git_blob_sha1':h,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 d=load(root/'dashboard_data.json');rows=csvread(root/'archived_internet_use.csv')
 return d,rows,manifest
def validate(d,rows):
 cc={c['iso3'] for c in d['countries']};wb={c['iso3'] for c in d['countries'] if c['wb_scope']};dd={x['id'] for x in d['dimensions']};tt={t['code'] for t in d['types']};ss={s['id'] for s in d['sources']}
 if len(cc)!=15 or len(wb)!=14 or dd!=set(range(1,13)) or len(tt)!=42:raise ValueError('Scope mismatch')
 check_unique(d['countries'],lambda x:x['iso3']);check_unique(d['sources'],lambda x:x['id'])
 check_unique(d['gaps'],lambda x:(x['iso3'],x['document_type']))
 if {(r['iso3'],r['document_type']) for r in d['gaps']}!={(c,t) for c in cc for t in tt}:raise ValueError('Incomplete document inventory')
 if any(r['status'] not in STATUS or any(s not in ss for s in r['source_ids'].split(';') if s) for r in d['gaps']):raise ValueError('Document status/source mismatch')
 check_unique(rows,lambda r:(r['iso3'],r['year']))
 if {(r['iso3'],int(r['year'])) for r in rows}!={(c,y) for c in wb for y in range(2000,2025)}:raise ValueError('Archived WDI scope')
 if len({r['provider_lastupdated'] for r in rows})!=1:raise ValueError('Mixed archive vintage')
 for r in rows:
  if r['indicator']!='IT.NET.USER.ZS' or r['unit']!='percent' or r['status'] not in ('observed','null','absent'):raise ValueError('WDI metadata')
  if r['status']=='observed':
   v=float(r['value'])
   if not math.isfinite(v) or not 0<=v<=100:raise ValueError('Invalid internet observation')
  elif r['value']!='':raise ValueError('Missing record carries value')
 check_unique(d['census'],lambda x:x['iso3'])
 for row in d['observations']:
  if row['iso3'] not in cc or row['source_id'] not in ss or row['dimension'] not in dd or not row['locator'] or not row['definition']:raise ValueError('Observation provenance')
 for row in d['census']:
  if row['iso3'] not in cc or row['source_id'] not in ss or row['quality'] not in ('SCREENING_ONLY','REVIEW_REQUIRED'):raise ValueError('Census provenance')
  if row['quality']=='REVIEW_REQUIRED' and row['dwelling_units_per_1000'] is not None:raise ValueError('Unresolved census derivation')
 for row in d['conflicts']:
  if row['iso3'] not in cc or row['source_a'] not in ss or row['source_b'] not in ss:raise ValueError('Conflict provenance')
 return cc,wb
def build(d,rows,manifest):
 cc,wb=validate(d,rows)
 ids={s['id']:s for s in d['sources']};types={x['code']:x for x in d['types']}
 series={(r['iso3'],int(r['year'])):float(r['value']) if r['status']=='observed' else None for r in rows}
 comparable=[series[c,2024] for c in sorted(wb) if series[c,2024] is not None]
 benchmark={'year':2024,'n':len(comparable),'eligible':len(wb),'mean':statistics.mean(comparable),'median':statistics.median(comparable),'missing':sorted(c for c in wb if series[c,2024] is None),'excluded':['MSR'],'definition':'Unweighted mean and median of observed sovereign CARICOM countries; not a population-weighted regional estimate.'}
 if benchmark['n']!=d['summary']['wdi_common_year_2024']['n'] or abs(benchmark['mean']-d['summary']['wdi_common_year_2024']['mean'])>1e-10:raise ValueError('R13 benchmark mismatch')
 profiles=[];matrix=[];actions=[]
 for c in d['countries']:
  iso=c['iso3']; gaps=[r for r in d['gaps'] if r['iso3']==iso];obs=[r for r in d['observations'] if r['iso3']==iso];census=next((r for r in d['census'] if r['iso3']==iso),None);conflicts=[r for r in d['conflicts'] if r['iso3']==iso];diag=[r for r in d['diagnostics'] if r['iso3']==iso]
  inet=None
  if iso in wb:
   h=[{'year':y,'value':series[iso,y]} for y in range(2000,2025)]; a,b=series[iso,2015],series[iso,2024]
   inet={'history':h,'n':sum(r['value'] is not None for r in h),'value_2024':b,'change_2015_2024_pp':round(b-a,8) if a is not None and b is not None else None,'deviation_2024_mean_pp':round(b-benchmark['mean'],8) if b is not None else None,'source_id':'ARCHIVE-WDI','indicator_url':ids['REG-WDI-INTERNET']['url'],'vintage':d['summary']['wdi_provider_lastupdated']}
  dim=[]
  for x in d['dimensions']:
   n=x['id']; gg=[r for r in gaps if n in types[r['document_type']]['dimensions']]; oo=[r for r in obs if r['dimension']==n]; counts={s:sum(r['status']==s for r in gg) for s in STATUS}
   # Census summary data counted only for the population dimension, never as confirmation of all census-related dimensions.
   census_usable=bool(n==DIM_CENSUS and census and census['quality']=='SCREENING_ONLY')
   internet_usable=bool(n==10 and inet and inet['value_2024'] is not None)
   historical_internet=bool(n==10 and inet and inet['n']>0)
   evidence_count=len(oo)+int(census_usable)+int(historical_internet)
   if n==1 and conflicts:state='CONFLICT_REVIEW_REQUIRED'
   elif evidence_count:state='SCREENING_EVIDENCE'
   elif counts[STATUS[0]] or counts[STATUS[1]]:state='DOCUMENT_LINKS_ONLY'
   else:state='EVIDENCE_GAP'
   row={'iso3':iso,'dimension':n,'name':x['name'],'status':state,'document_slots':len(gg),'located':counts[STATUS[0]],'discovery':counts[STATUS[1]],'pending':counts[STATUS[2]],'report_observations':len(oo),'census_screening':census_usable,'archived_internet_history':historical_internet,'internet_2024_available':internet_usable,'next_step':COUNTRY_DIM_TASK[n]}
   dim.append(row);matrix.append(row)
  for g in sorted(gaps,key=lambda z: (z['priority']!='essential',z['status']==STATUS[0],z['document_type'])):
   actions.append({'iso3':iso,'priority':g['priority'],'document_type':g['document_type'],'document':g['document'],'status':g['status'],'source_ids':g['source_ids'],'action':g['next_step']})
  sourceids={r['source_id'] for r in obs+diag}
  if census:sourceids.add(census['source_id'])
  for t in conflicts:sourceids.update((t['source_a'],t['source_b']))
  if inet:sourceids.update(('ARCHIVE-WDI','REG-WDI-INTERNET'))
  for r in gaps:sourceids.update(s for s in r['source_ids'].split(';') if s)
  totals={s:sum(r['status']==s for r in gaps) for s in STATUS}
  profiles.append({'iso3':iso,'name':c['name'],'totals':totals,'dimensions':dim,'observations':obs,'diagnostics':diag,'census':census,'conflicts':conflicts,'internet':inet,'documents':gaps,'sources':[ids[s] for s in sorted(sourceids)],'screening_dimension_count':sum(r['status']=='SCREENING_EVIDENCE' for r in dim),'conflict_dimension_count':sum(r['status']=='CONFLICT_REVIEW_REQUIRED' for r in dim)})
 summary={'status':'EXPLORATORY_EVIDENCE_DIAGNOSTICS','source_commit':PIN,'inputs':manifest,'countries':len(profiles),'dimension_country_cells':len(matrix),'dimension_status_counts':{s:sum(r['status']==s for r in matrix) for s in ['SCREENING_EVIDENCE','CONFLICT_REVIEW_REQUIRED','DOCUMENT_LINKS_ONLY','EVIDENCE_GAP']},'document_slots':len(actions),'essential_slots':sum(r['priority']=='essential' for r in actions),'located':sum(p['totals'][STATUS[0]] for p in profiles),'discovery':sum(p['totals'][STATUS[1]] for p in profiles),'pending':sum(p['totals'][STATUS[2]] for p in profiles),'archived_wdi_observed':sum(r['status']=='observed' for r in rows),'independent_review':False,'fresh_data_acquired':False,'benchmark':benchmark}
 return {'summary':summary,'profiles':profiles},matrix,actions
def fmt(v):
 if v is None:return 'Not available'
 if isinstance(v,int):return f'{v:,}'
 return f'{v:,.2f}'.rstrip('0').rstrip('.')
def markdown(p,b):
 lines=[f"# {p['name']} | Country diagnostic brief",'',f"**Bridgewell R14 | {p['iso3']} | Preliminary evidence screening, not a comprehensive country assessment.**",'',f"Document inventory: {p['totals'][STATUS[0]]} specific publication/results links, {p['totals'][STATUS[1]]} discovery-only, {p['totals'][STATUS[2]]} not yet located (42 slots).",'', '## Key evidence']
 if p['internet']:
  w=p['internet'];lines.extend([f"- Internet use (2024): {fmt(w['value_2024'])}"+('%' if w['value_2024'] is not None else '')+f"; coverage {w['n']}/25 archived years.",f"- 2015–2024 change: {fmt(w['change_2015_2024_pp'])} percentage points where both endpoints exist. Archive vintage {w['vintage']}.",f"- 2024 unweighted observed-country mean: {fmt(b['mean'])}% ({b['n']}/{b['eligible']} sovereign members); not a population-weighted regional estimate. [Archive](https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/blob/95c956e209e24869261d1e66f121ff81d2a449ca/02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json)"])
 else:lines.append('- Montserrat is outside the archived WDI scope; no internet value inferred.')
 if p['census']:
  c=p['census'];lines.append(f"- Census screening: {'HOLD — conflicting source details, no numeric headline' if c['quality']=='REVIEW_REQUIRED' else fmt(c['population'])+' persons ('+str(c['year'])+', source screening only)'}. See source register and conflict details.")
 else:lines.append('- No census value in R13 screening table.')
 for r in p['diagnostics']:lines.append(f"- {r['metric']} ({r['year']}): {fmt(r['value'])} {r['unit']}. [{r['source_id']}]. {r['interpretation']}")
 lines.extend(['','## Twelve diagnostic dimensions','','| Dimension | Evidence status | Documents located / slots | Next step |','|---|---|---:|---|'])
 for d in p['dimensions']:lines.append(f"| {d['name']} | {d['status']} | {d['located']}/{d['document_slots']} | {d['next_step']} |")
 lines.extend(['','## Extracted report observations','','| Indicator | Year | Group | Value | Unit | Source / locator |','|---|---:|---|---:|---|---|'])
 for r in p['observations']:lines.append(f"| {r['label']} | {r['year']} | {r['group']} | {fmt(r['value'])} | {r['unit']} | {r['source_id']}, {r['locator']} |")
 if not p['observations']:lines.append('| No extracted report observations | — | — | — | — | — |')
 lines.extend(['','## Conflicts requiring reconciliation'])
 for r in p['conflicts']:lines.append(f"- {r['field']}: {r['source_a']} reports {r['value_a']}; {r['source_b']} reports {r['value_b']}. Hold census headline until verified.")
 if not p['conflicts']:lines.append('- No conflict recorded in this screening dataset; this is not proof of accuracy.')
 lines.extend(['','## Sources'])
 for s in p['sources']:lines.append(f"- **{s['id']}** — [{s['title']}]({s['url']}); {s['publisher']}; {s['kind']}; {s['access']}.")
 lines.extend(['','## Limitations','No independent field/source review, causal inference, overall country ranking, or complete country profile. Document slots overlap diagnostic dimensions; do not sum dimension counts to estimate unique documents. Missing observations are not zero. Different survey definitions and years are not interchangeable.',''])
 return '\n'.join(lines)
def main():
 a=argparse.ArgumentParser();a.add_argument('--r13-results',type=Path,default=R13/'results');a.add_argument('--out',type=Path,default=BASE/'results');opt=a.parse_args();d,rows,m=read_inputs(opt.r13_results);result,matrix,actions=build(d,rows,m);out=opt.out;out.mkdir(parents=True,exist_ok=True);(out/'profiles').mkdir(exist_ok=True);save(out/'profiles.json',result);save(out/'summary.json',result['summary']);csvwrite(out/'dimension_matrix.csv',matrix);csvwrite(out/'document_worklist.csv',actions)
 for p in result['profiles']:(out/'profiles'/f"{p['iso3']}.md").write_text(markdown(p,result['summary']['benchmark']),encoding='utf-8',newline='\n')
 print(json.dumps(result['summary'],indent=2))
if __name__=='__main__':main()
