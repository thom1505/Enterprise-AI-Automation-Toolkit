"""Deterministic public-aggregate diagnostics. Never treats a link or missing value as evidence."""
from pathlib import Path
import argparse,csv,hashlib,json,math,statistics
from urllib.parse import urlsplit
BASE=Path(__file__).resolve().parent
DATA=BASE/'data'
ARCHIVE_REL='02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json'
ARCHIVE_SHA='bdb516c37bed7739b2c80e810bc8bdd897dc732fe74d5f9ca2f25fdc25dbc0dc'
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,v): Path(p).write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def csvout(p,rows,fields=None):
 fields=fields or list(rows[0])
 with Path(p).open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def number(v,lo=None,hi=None):
 if v is None:return None
 if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):raise ValueError('Invalid number')
 if lo is not None and v<lo or hi is not None and v>hi:raise ValueError('Out of range')
 return v
def assert_unique(seq,key):
 seen=set()
 for row in seq:
  k=key(row)
  if k in seen:raise ValueError('duplicate: '+str(k))
  seen.add(k)
def catalog(data=DATA):
 nations=load(data/'countries.json');dims=load(data/'dimensions.json');types=load(data/'document_types.json');sources=load(data/'sources.json')
 assert_unique(nations,lambda x:x['iso3']);assert_unique(types,lambda x:x['code']);assert_unique(sources,lambda x:x['id'])
 assert len(nations)==15 and [r['id'] for r in dims]==list(range(1,13))
 cc={x['iso3'] for x in nations};tt={x['code'] for x in types}; ss={x['id']:x for x in sources}
 for s in sources:
  u=urlsplit(s['url'])
  if u.scheme!='https' or not u.netloc or u.username or u.password:raise ValueError('unsafe source URL')
  if s['country'] not in cc|{'REG'} or s['document_type'] not in tt|{'OFFICE'}:raise ValueError('scope')
  if s['kind'] not in ('report','portal','notice','restricted_catalog','dataset_summary','archive'):raise ValueError('kind')
  if not s['title'] or not s['publisher'] or not s['access'] or not s['verified_on'] or not set(s['dimensions'])<=set(range(1,13)):raise ValueError('source metadata')
  if s['kind']=='restricted_catalog' and 'public GitHub' not in s['access'] and 'redistribut' not in s['access'] and 'permission' not in s['access'] and 'link only' not in s['access']:raise ValueError('restricted source access')
 return nations,dims,types,sources,ss
def gap_grid(nations,types,sources):
 out=[]
 for c in nations:
  for t in types:
   direct=[s for s in sources if s['country']==c['iso3'] and s['document_type']==t['code']]
   report=[s for s in direct if s['kind'] in ('report','dataset_summary') and s['id']!='HTI-POP24']
   status='publication_or_results_located' if report else 'discovery_only' if direct else 'not_yet_located'
   # A linked publication is not a downloaded or fully extracted dataset.
   out.append(dict(iso3=c['iso3'],country=c['name'],document_type=t['code'],document=t['name'],priority=t['priority'],status=status,source_ids=';'.join(s['id'] for s in direct),next_step='Check edition, access rights, methodology, acquire permitted aggregate fields' if report else 'Locate exact national edition and confirm applicability'))
 return out
def census_analysis(s,valid_countries,ss):
 cols=s['columns']; a={}; b={}
 for key,target in [('a',a),('b',b)]:
  if s[key]['source_id'] not in ss:raise ValueError('missing census source')
  for v in s[key]['rows']:
   if len(v)!=len(cols):raise ValueError('census shape')
   r=dict(zip(cols,v)); c=r['iso3']
   if c not in valid_countries or c in target:raise ValueError('wrong/duplicate census scope')
   for f in cols[1:]:number(r[f],0)
   if not isinstance(r['year'],int) or not 2000<=r['year']<=2026 or not isinstance(r['population'],int) or r['population']==0:raise ValueError('invalid census population/year')
   target[c]=r
 conflicts=[]; hold=set()
 for c in sorted(a.keys()&b.keys()):
  for f in cols[1:]:
   if a[c][f] is not None and b[c][f] is not None and a[c][f]!=b[c][f]:
    conflicts.append(dict(iso3=c,field=f,source_a=s['a']['source_id'],value_a=a[c][f],source_b=s['b']['source_id'],value_b=b[c][f],status='REVIEW_REQUIRED'))
    hold.add(c)
 for x in s['additional_checks']:
  c=x['iso3'];f=x['field']
  if x['source_id'] not in ss or c not in a or f not in cols[1:]:raise ValueError('invalid additional check')
  if a[c][f]!=x['value']:
   conflicts.append(dict(iso3=c,field=f,source_a=s['a']['source_id'],value_a=a[c][f],source_b=x['source_id'],value_b=x['value'],status='REVIEW_REQUIRED'))
   hold.add(c)
 results=[]
 for c,r in sorted(a.items()):
  eligible=c not in hold
  results.append(dict(**r,source_id=s['a']['source_id'],corroboration='two CARICOM views' if c in b else 'one CARICOM view',quality='REVIEW_REQUIRED' if not eligible else 'SCREENING_ONLY',dwelling_units_per_1000=round(r['dwellings']/r['population']*1000,3) if eligible and r['dwellings'] is not None else None))
 return results,conflicts
def parse_wdi(payload,indicator,cc,years):
 if not isinstance(payload,list) or len(payload)!=2 or not isinstance(payload[0],dict) or not isinstance(payload[1],list):raise ValueError('invalid WDI response')
 meta,rs=payload
 if str(meta.get('sourceid'))!='2' or str(meta.get('page'))!='1' or str(meta.get('pages'))!='1' or int(meta.get('total',-1))!=len(rs):raise ValueError('incomplete/wrong source WDI response')
 rows=[];seen=set()
 for r in rs:
  c=r['countryiso3code']; y=int(r['date']); i=r['indicator']['id']
  if i!=indicator['code'] or c not in cc or y not in years or (c,y) in seen:raise ValueError('unexpected or duplicate WDI record')
  seen.add((c,y)); v=number(r['value'],*indicator['range'])
  rows.append(dict(iso3=c,year=y,indicator=i,value=v,unit=indicator['unit'],status='null' if v is None else 'observed',footnote=r.get('footnote',''),provider_lastupdated=meta.get('lastupdated',''),provider_label=r['indicator']['value']))
 for c in sorted(cc):
  for y in sorted(years):
   if (c,y) not in seen: rows.append(dict(iso3=c,year=y,indicator=indicator['code'],value=None,unit=indicator['unit'],status='absent',footnote='',provider_lastupdated=meta.get('lastupdated',''),provider_label=''))
 return sorted(rows,key=lambda r:(r['iso3'],r['year']))
def common_year(rows,cc,year):
 x=[r for r in rows if r['year']==year and r['status']=='observed']
 assert_unique(x,lambda r:r['iso3'])
 if any(r['iso3'] not in cc for r in x):raise ValueError('scope')
 vals=[r['value'] for r in x]
 return dict(year=year,n=len(vals),target_n=len(cc),missing=sorted(cc-{r['iso3'] for r in x}),mean=statistics.mean(vals) if vals else None,median=statistics.median(vals) if vals else None,min=min(vals) if vals else None,max=max(vals) if vals else None)
def report_observations(data,cc,ss):
 obs=load(data/'report_observations.json')
 assert_unique(obs,lambda x:(x['iso3'],x['indicator'],x['year'],x['group'],x['source_id']))
 for x in obs:
  if x['iso3'] not in cc or x['source_id'] not in ss or ss[x['source_id']]['country']!=x['iso3'] or not x['locator'] or not x['definition']:raise ValueError('observation provenance')
  number(x['value'],0,100 if x['unit']=='percent' else 1 if x['unit']=='index' else None)
  if ss[x['source_id']]['kind']=='restricted_catalog':raise ValueError('restricted source')
  if not isinstance(x['year'],int) or x['year']>2026:raise ValueError('invalid year')
 return obs
def diagnostics(obs):
 def get(c,i,y,g):return next(x['value'] for x in obs if (x['iso3'],x['indicator'],x['year'],x['group'])==(c,i,y,g))
 def gap(c,i,y,g,j,z,h):return round(get(c,i,y,g)-get(c,j,z,h),6)
 return [
 dict(iso3='TTO',year='2022',metric='Basic minus safely managed drinking water',value=gap('TTO','WS.2',2022,'national','WS.6',2022,'national'),unit='percentage points',source_id='TTO-MICS22',interpretation='Service-quality gap between published aggregate indicators; not a causal or household transition estimate.'),
 dict(iso3='TTO',year='2022',metric='Basic minus water available when needed',value=gap('TTO','WS.2',2022,'national','WS.3',2022,'national'),unit='percentage points',source_id='TTO-MICS22',interpretation='Different indicator definitions; a screening gap only.'),
 dict(iso3='BLZ',year='2022',metric='Rural minus urban MPI incidence',value=gap('BLZ','MPI_H',2022,'rural','MPI_H',2022,'urban'),unit='percentage points',source_id='BLZ-MPI22',interpretation='Within-country descriptive inequality; no causal inference.'),
 dict(iso3='LCA',year='2006–2016',metric='Change in national money-metric poverty',value=gap('LCA','POV_NAT',2016,'national','POV_NAT',2006,'national'),unit='percentage points',source_id='LCA-SLC16',interpretation='Historical report values; methodology comparability limitations noted by report.'),
 dict(iso3='GUY',year='2012–2022',metric='Census population change',value=gap('GUY','CENSUS_NATIONAL',2022,'national','CENSUS_NATIONAL',2012,'national'),unit='persons',source_id='GUY-CENSUS22',interpretation='Preliminary census counts; not a projection or a migration estimate.')]
def run(data,archive,out):
 nations,dims,types,sources,ss=catalog(data);cc={r['iso3'] for r in nations};wb={r['iso3'] for r in nations if r['wb_scope']}
 gaps=gap_grid(nations,types,sources); census,conflicts=census_analysis(load(data/'census_snapshots.json'),cc,ss)
 obs=report_observations(data,cc,ss);diag=diagnostics(obs); specs=load(data/'wdi_indicators.json')
 if sha(archive)!=ARCHIVE_SHA:raise ValueError('Frozen WDI source hash mismatch; do not silently refresh')
 wdi=parse_wdi(load(archive),next(x for x in specs if x['code']=='IT.NET.USER.ZS'),wb,set(range(2000,2025)))
 sy=common_year(wdi,wb,2024)
 coverage={r['iso3']:sum(g['iso3']==r['iso3'] and g['status']=='publication_or_results_located' for g in gaps) for r in nations}
 source_map={x['id']:x for x in sources}
 q={'sources':len(sources),'specific_publication_links':sum(x['kind'] in ('report','dataset_summary') for x in sources),'national_members':len(nations),'document_types':len(types),'checklist_slots':len(gaps),'located_slots':sum(g['status']=='publication_or_results_located' for g in gaps),'discovery_slots':sum(g['status']=='discovery_only' for g in gaps),'not_yet_located_slots':sum(g['status']=='not_yet_located' for g in gaps),'census_rows':len(census),'census_review_countries':sorted({x['iso3'] for x in conflicts}),'census_conflicts':len(conflicts),'report_observations':len(obs),'report_countries':sorted({x['iso3'] for x in obs}),'wdi_rows':len(wdi),'wdi_observed':sum(r['status']=='observed' for r in wdi),'wdi_missing':sum(r['status']!='observed' for r in wdi),'wdi_archive_sha256':ARCHIVE_SHA,'wdi_provider_lastupdated':wdi[0]['provider_lastupdated'],'wdi_common_year_2024':sy,'requested_future_wdi_series':len(specs),'fresh_multi_indicator_api_executed':False,'full_documents_downloaded':0,'microdata_downloaded':0,'independent_human_review':False}
 out.mkdir(parents=True,exist_ok=True)
 for name,rows in [('document_inventory',gaps),('census_screening',census),('census_conflicts',conflicts),('selected_report_observations',obs),('diagnostics',diag),('archived_internet_use',wdi)]:
  csvout(out/(name+'.csv'),rows)
 save(out/'summary.json',q)
 save(out/'dashboard_data.json',dict(summary=q,countries=nations,dimensions=dims,types=types,sources=sources,gaps=gaps,census=census,conflicts=conflicts,observations=obs,diagnostics=diag,coverage=coverage,internet=[r for r in wdi if r['year'] in (2015,2020,2024)],specs=specs))
 return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,default=BASE.parents[1]/ARCHIVE_REL);p.add_argument('--out',type=Path,default=BASE/'results');a=p.parse_args();print(json.dumps(run(DATA,a.archive,a.out),indent=2))
