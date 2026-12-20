"""Opt-in WDI raw acquisition, outside repo; never overwrites pinned research."""
from pathlib import Path
import argparse,datetime,hashlib,json,math,time
from urllib.request import Request,urlopen
from urllib.parse import urlencode,urlsplit
from research import BASE,SCOPE,METRICS,load,save,table,numeric,outcsv
SCOPE_WDI=set(SCOPE)-{'MSR'}
def make_url(m):
 return 'https://api.worldbank.org/v2/country/'+';'.join(sorted(SCOPE_WDI))+'/indicator/'+m['code']+'?'+urlencode({'format':'json','source':2,'date':m['year'],'per_page':1000,'footnote':'y'})
def parse(blob,m):
 body=json.loads(blob)
 if not isinstance(body,list) or len(body)!=2 or not isinstance(body[0],dict) or not isinstance(body[1],list):raise ValueError('unexpected API envelope')
 meta,items=body
 if str(meta.get('pages'))!='1' or str(meta.get('page'))!='1' or int(meta.get('total',-1))!=len(items):raise ValueError('incomplete API response')
 seen={}
 for x in items:
  c=x.get('countryiso3code')
  if c not in SCOPE_WDI or c in seen or str(x.get('date'))!=str(m['year']) or x.get('indicator',{}).get('id')!=m['code']:raise ValueError('unexpected row identity')
  v=x.get('value')
  if 'value' not in x or isinstance(v,bool):raise ValueError('invalid API value')
  seen[c]=numeric(v,m['unit']) if v is not None else None
 return seen,meta.get('lastupdated')
def compare(known,live,unit,present):
 if not present:return 'absent_from_api'
 if live is None:return 'both_missing' if known is None else 'pinned_present_api_null'
 if known is None:return 'new_observation'
 return 'within_display_precision' if abs(live-known)<=(0 if unit=='persons' else .05000001) else 'changed'
def request(url):
 with urlopen(Request(url,headers={'Accept':'application/json','User-Agent':'Bridgewell-R16-research/1.0'}),timeout=60) as r:
  u=urlsplit(r.geturl())
  if u.scheme!='https' or u.hostname!='api.worldbank.org':raise ValueError('unexpected redirect')
  b=r.read(8_000_001)
  if len(b)>8_000_000:raise ValueError('response too large')
  return b
def acquire(out,reader=request,delay=.5):
 out=out.resolve();repo=BASE.parents[1].resolve()
 if out==repo or repo in out.parents:raise ValueError('choose a review output directory outside repository')
 out.mkdir(parents=True,exist_ok=False);raw=out/'raw';raw.mkdir()
 series=load(BASE/'data/series.json');known={r['iso3']:r for r in table(BASE/'data/regional.csv')};results=[];receipts=[]
 for k,m in series.items():
  url=make_url(m);rec={'indicator':k,'code':m['code'],'year':m['year'],'url':url,'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  try:
   b=reader(url);p=raw/(m['code']+'.json');p.write_bytes(b)
   rec.update(sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),file=str(p.relative_to(out)))
   values,updated=parse(b,m);rec.update(status='PARSED_REVIEW_REQUIRED',provider_lastupdated=updated)
   for c in sorted(SCOPE_WDI):
    prior=numeric(known[c][k],m['unit'],True);v=values.get(c)
    results.append(dict(iso3=c,indicator=k,series_code=m['code'],year=m['year'],pinned_display=prior,api_value=v,unit=m['unit'],status=compare(prior,v,m['unit'],c in values),provider_lastupdated=updated))
  except Exception as e:rec.update(status='FAILED_REVIEW_REQUIRED',error=type(e).__name__+': '+str(e)[:250])
  receipts.append(rec);save(out/'source_receipts.json',receipts)
  if delay:time.sleep(delay)
 if results:outcsv(out/'display_api_comparison.csv',results)
 summary={'status':'REVIEW_REQUIRED_NOT_PUBLISHED','requested':len(series),'parsed':sum(r['status']=='PARSED_REVIEW_REQUIRED' for r in receipts),'failed':sum(r['status']=='FAILED_REVIEW_REQUIRED' for r in receipts),'comparison_rows':len(results),'changed_or_missing_api':sum(r['status'] not in ('both_missing','within_display_precision') for r in results),'excluded':['MSR'],'warning':'New API vintage may differ; do not silently replace published display snapshots. Independently review source metadata and values.'};save(out/'summary.json',summary);return summary
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();s=acquire(a.out);print(json.dumps(s,indent=2));raise SystemExit(1 if s['failed'] else 0)
