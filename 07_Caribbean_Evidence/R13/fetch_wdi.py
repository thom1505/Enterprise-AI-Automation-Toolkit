"""Opt-in World Bank aggregate acquisition. Run outside Git repository; review before publishing."""
import argparse,datetime as dt,hashlib,json,time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from evidence import BASE,DATA,load,save,catalog,parse_wdi,common_year,csvout
def make_url(cc,code,start,end):
 return 'https://api.worldbank.org/v2/country/'+';'.join(sorted(cc))+'/indicator/'+code+'?'+urlencode(dict(format='json',source=2,date=f'{start}:{end}',per_page=10000,footnote='y'))
def fetch(out,start,end,delay=0.5,reader=None):
 if not 1960<=start<=end<=dt.datetime.now(dt.timezone.utc).year:raise ValueError('invalid dates')
 repo=BASE.parents[1].resolve();out=out.resolve()
 if out==repo or repo in out.parents:raise ValueError('Acquisition must be outside repository for review')
 out.mkdir(parents=True,exist_ok=False);raw=out/'raw';raw.mkdir()
 nations,_,_,_,_=catalog();cc={c['iso3'] for c in nations if c['wb_scope']};years=set(range(start,end+1))
 indicators=load(DATA/'wdi_indicators.json')
 allrows=[];receipts=[];stats=[]
 def request(url):
  with urlopen(Request(url,headers={'User-Agent':'Bridgewell-evidence-research/1.0','Accept':'application/json'}),timeout=60) as r:
   if r.geturl().split('/')[2]!='api.worldbank.org':raise ValueError('unexpected redirect')
   body=r.read(8_000_001)
   if len(body)>8_000_000:raise ValueError('response too large')
   return body
 reader=reader or request
 for ind in indicators:
  url=make_url(cc,ind['code'],start,end)
  rec=dict(indicator=ind['code'],url=url,retrieved_utc=dt.datetime.now(dt.timezone.utc).isoformat())
  try:
   blob=reader(url); file=raw/(ind['code']+'.json');file.write_bytes(blob)
   rec.update(file=str(file.relative_to(out)),sha256=hashlib.sha256(blob).hexdigest(),bytes=len(blob))
   rows=parse_wdi(json.loads(blob),ind,cc,years)
   rec.update(status='PARSED_REVIEW_REQUIRED',observed=sum(r['status']=='observed' for r in rows),null=sum(r['status']=='null' for r in rows),absent=sum(r['status']=='absent' for r in rows))
   allrows.extend(rows)
   if ind['compare']=='same_year':
    for y in sorted(years):
     s=common_year(rows,cc,y);s['missing']=';'.join(s['missing']);stats.append(dict(indicator=ind['code'],unit=ind['unit'],**s))
  except Exception as e:
   rec.update(status='FAILED_REVIEW_REQUIRED',error=type(e).__name__+': '+str(e)[:300])
  receipts.append(rec);save(out/'source_receipts.json',receipts)
  if delay:time.sleep(delay)
 fields=['iso3','year','indicator','value','unit','status','footnote','provider_lastupdated','provider_label']
 csvout(out/'observations.csv',allrows,fields)
 csvout(out/'same_year_summary.csv',stats,['indicator','unit','year','n','target_n','missing','mean','median','min','max'])
 summary=dict(status='REVIEW_REQUIRED_NOT_PUBLISHED',series_requested=len(indicators),series_parsed=sum(r['status']=='PARSED_REVIEW_REQUIRED' for r in receipts),series_failed=sum(r['status']=='FAILED_REVIEW_REQUIRED' for r in receipts),scope=sorted(cc),excluded_country=['MSR'],years=[start,end],records=len(allrows),non_null=sum(r['status']=='observed' for r in allrows),note='Aggregate WDI only; unweighted observed-country statistics; country-only indicators not summarized across countries. Verify metadata, third-party terms, missingness, vintage, methods and publication rights separately. No auto publication.')
 save(out/'summary.json',summary);print(json.dumps(summary,indent=2));return summary
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--start',type=int,default=2000);p.add_argument('--end',type=int,default=2024);a=p.parse_args();s=fetch(a.out,a.start,a.end);raise SystemExit(1 if s['series_failed'] else 0)
