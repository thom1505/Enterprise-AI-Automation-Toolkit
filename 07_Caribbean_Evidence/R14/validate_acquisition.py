"""Replay a local R13 acquisition against raw response bytes; never publish or approve rights."""
import argparse,csv,hashlib,json,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
def review(run,r13):
 sys.path.insert(0,str(r13.resolve()))
 from evidence import catalog,parse_wdi,common_year,load
 from fetch_wdi import make_url
 run=run.resolve(); data=r13/'data'; nations,_,_,_,_=catalog(data)
 cc={c['iso3'] for c in nations if c['wb_scope']};specs=load(data/'wdi_indicators.json')
 receipts=load(run/'source_receipts.json'); summary=load(run/'summary.json')
 if summary['status']!='REVIEW_REQUIRED_NOT_PUBLISHED' or summary['scope']!=sorted(cc) or summary['excluded_country']!=['MSR']:raise ValueError('Summary scope')
 start,end=summary['years']
 if not (isinstance(start,int) and isinstance(end,int) and 1960<=start<=end<=2026):raise ValueError('Invalid year range')
 years=set(range(start,end+1))
 if [r['indicator'] for r in receipts]!=[s['code'] for s in specs]:raise ValueError('Receipt inventory mismatch')
 rows=[];bench=[];checks=[]
 for s,r in zip(specs,receipts):
  code=s['code']
  if r['url']!=make_url(cc,code,start,end):raise ValueError('Receipt URL mismatch: '+code)
  ok=r['status']=='PARSED_REVIEW_REQUIRED'
  if not ok and r['status']!='FAILED_REVIEW_REQUIRED':raise ValueError('Unexpected receipt status')
  if r.get('file'):
   expected='raw/'+code+'.json'
   if r['file'].replace('\\','/')!=expected:raise ValueError('Unexpected raw filename')
   p=(run/expected).resolve()
   if p.parent!=run/'raw':raise ValueError('Raw path escape')
   b=p.read_bytes()
   if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']:raise ValueError('Raw integrity mismatch: '+code)
   if ok:
    rr=parse_wdi(json.loads(b),s,cc,years)
    for field in ('observed','null','absent'):
     if sum(x['status']==field for x in rr)!=r[field]:raise ValueError('Receipt counts mismatch')
    rows.extend(rr)
    if s['compare']=='same_year':
     for y in sorted(years):
      x=common_year(rr,cc,y);x['missing']=';'.join(x['missing']);bench.append(dict(indicator=code,unit=s['unit'],**x))
  elif ok:raise ValueError('Successful receipt missing raw file')
  checks.append({'indicator':code,'status':r['status'],'raw_hash_verified':bool(r.get('file'))})
 def comparable(path,expected,fields):
  with path.open(encoding='utf-8',newline='') as f:
   reader=csv.DictReader(f)
   if reader.fieldnames!=fields:raise ValueError('CSV field mismatch: '+path.name)
   actual=list(reader)
  strings=[{k:'' if x[k] is None else str(x[k]) for k in fields} for x in expected]
  if actual!=strings:raise ValueError('CSV replay differs: '+path.name)
 comparable(run/'observations.csv',rows,['iso3','year','indicator','value','unit','status','footnote','provider_lastupdated','provider_label'])
 comparable(run/'same_year_summary.csv',bench,['indicator','unit','year','n','target_n','missing','mean','median','min','max'])
 parsed=sum(x['status']=='PARSED_REVIEW_REQUIRED' for x in checks)
 if (summary['series_requested'],summary['series_parsed'],summary['series_failed'],summary['records'],summary['non_null'])!=(len(specs),parsed,len(specs)-parsed,len(rows),sum(x['status']=='observed' for x in rows)):raise ValueError('Summary numerical mismatch')
 return {'status':'REPLAY_PASS_REVIEW_REQUIRED' if parsed==len(specs) else 'PARTIAL_REPLAY_PASS_REVIEW_REQUIRED','series_parsed':parsed,'series_failed':len(specs)-parsed,'records':len(rows),'non_null':sum(x['status']=='observed' for x in rows),'checks':checks,'publication_approved':False,'rights_review_complete':False,'independent_human_review':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--r13',type=Path,default=BASE.parent/'R13');a=p.parse_args();result=review(a.run,a.r13);print(json.dumps(result,indent=2));raise SystemExit(0 if result['series_failed']==0 else 2)
