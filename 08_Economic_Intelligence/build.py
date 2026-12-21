"""Validate E01 frozen source rows and generate a reproducible public dashboard."""
from pathlib import Path
import csv,json,math,hashlib
from decimal import Decimal
from collections import defaultdict
from urllib.parse import urlparse
P=Path(__file__).resolve().parent
D=P/'data'
OUT=P.parent/'docs'/'economic-intelligence'/'index.html'
def rows(filename):
 with (D/filename).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def unique(items,key):
 keys=[key(x) for x in items]
 if len(set(keys))!=len(keys):raise ValueError('Duplicate key')
def dec(n):
 d=Decimal(str(n))
 if not d.is_finite():raise ValueError('Nonfinite number')
 return d
def pct_delta(base,new):
 return None if base==0 else round(float((new-base)/base*100),2)
def derive(fiscal):
 # No cross-country money comparison; no mixed fiscal vintages, scope, currency or stages.
 group=defaultdict(dict)
 for x in fiscal:
  k=(x['country'],x['period'],x['scope'],x['currency'],x['scale'],x['source_id'],x['measure'])
  group[k][x['stage']]=dec(x['value'])
 values=[]
 for (c,p,scope,cur,scale,source,measure),st in sorted(group.items()):
  for a,b in [('Budget estimate','Revised estimate'),('Originally approved','Proposed supplementary')]:
   if a in st and b in st:
    values.append(dict(country=c,period=p,metric=measure,calculation=f'{b} vs {a}',baseline=float(st[a]),comparison=float(st[b]),value=pct_delta(st[a],st[b]),unit='%',source_id=source,scope=scope,note='Change in plans, not actual budget execution.'))
 groups=defaultdict(dict)
 for x in fiscal:
  k=tuple(x[f] for f in ['country','period','stage','scope','currency','scale','source_id'])
  groups[k][x['measure']]=dec(x['value'])
 for (c,p,stage,scope,cur,scale,source),st in sorted(groups.items()):
  if c not in ('TTO','JAM'):continue
  revenue=st.get('Revenue and grants',st.get('Total revenue'))
  exp=st.get('Total expenditure')
  if revenue is None or exp is None:continue
  values.append(dict(country=c,period=p,metric='Revenue less expenditure',calculation=stage,baseline=float(revenue),comparison=float(exp),value=float(revenue-exp),unit=f'{cur} {scale}',source_id=source,scope=scope,note='Arithmetic balance of same-stage source totals; not a harmonised fiscal measure.'))
 return values
def build():
 countries=json.loads((D/'jurisdictions.json').read_text(encoding='utf-8'))
 sources=rows('source_registry.csv');macro=rows('macro_snapshot.csv');fiscal=rows('fiscal_snapshot.csv');worklist=rows('document_worklist.csv')
 unique(countries,lambda x:x['id']);unique(sources,lambda x:x['id']);unique(macro,lambda x:(x['country'],x['indicator'],x['year']));unique(fiscal,lambda x:tuple(x[k] for k in ('country','period','stage','measure','source_id')));unique(worklist,lambda x:(x['country'],x['document_type']))
 codes={x['id'] for x in countries};source_ids={x['id'] for x in sources}
 for s in sources:
  assert s['country']=='REG' or s['country'] in codes
  assert urlparse(s['url']).scheme=='https' and urlparse(s['url']).netloc
  assert s['status'] in ('located','inherited','extracted')
 for x in macro+fiscal:
  assert x['country'] in codes and x['source_id'] in source_ids
  x['value']=float(dec(x['value']))
 for x in macro:
  x['year']=int(x['year']);assert 1960<=x['year']<=2026
 for x in fiscal:
  assert x['stage'] in ('Actual','Provisional','Estimate','Projection','Originally approved','Proposed supplementary','Budget estimate','Revised estimate','Approved estimate','Draft estimate')
  assert x['currency'] in ('TTD','JMD','GYD','BBD') and x['scale'] in ('unit','units','thousand','million','billion')
 for x in worklist:
  assert x['country'] in codes and (not x['source_id'] or x['source_id'] in source_ids)
 derived=derive(fiscal)
 coverage=[dict(country=c['id'],macro_count=sum(x['country']==c['id'] for x in macro),fiscal_count=sum(x['country']==c['id'] for x in fiscal),linked_sources=sum(x['country']==c['id'] for x in sources),budget_entry=any(x['id']=='BUD_'+c['id'] for x in sources)) for c in countries]
 data=dict(version='E01',snapshot_date='2026-12-21',countries=countries,sources=sources,macro=macro,fiscal=fiscal,worklist=worklist,derived=derived,coverage=coverage)
 payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 template=(P/'dashboard_template.html').read_text(encoding='utf-8');assert template.count('__DATA_JSON__')==1
 OUT.parent.mkdir(exist_ok=True,parents=True)
 OUT.write_text(template.replace('__DATA_JSON__',payload),encoding='utf-8')
 summary=dict(jurisdictions=len(countries),source_entries=len(sources),new_source_entries=sum(s['status']!='inherited' for s in sources),inherited_source_entries=sum(s['status']=='inherited' for s in sources),macro_records=len(macro),macro_jurisdictions=len({x['country'] for x in macro}),macro_indicators=len({x['indicator'] for x in macro}),fiscal_records=len(fiscal),fiscal_jurisdictions=len({x['country'] for x in fiscal}),derived_calculations=len(derived),document_tasks=len(worklist),budget_entry_points=sum(x['budget_entry'] for x in coverage),source_url_count=len({x['url'] for x in sources}),data_sha256={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(D.iterdir()) if x.is_file() and x.name!='summary.json'})
 (D/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(summary,indent=2))
 return data,summary
if __name__=='__main__':build()
