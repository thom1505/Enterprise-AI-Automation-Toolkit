"""Optional WDI ingestion into a new private, versioned run directory.
No credentials needed; no automatic publication; retain original responses and checksums.
Run explicitly: python fetch_wdi.py --output ./private_wdi_run --start 2012 --end 2025
"""
import argparse,csv,hashlib,json,time
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen
P=Path(__file__).resolve().parent
INDICATORS={'NY.GDP.MKTP.KD.ZG':'real GDP growth (%)','NY.GDP.PCAP.CD':'GDP per capita (current USD)','FP.CPI.TOTL.ZG':'consumer price inflation (%)','SL.UEM.TOTL.ZS':'unemployment (% of labour force; ILO modelled)','TG.VAL.TOTL.GD.ZS':'merchandise trade (% of GDP)'}
def url(codes,indicator,start,end,page=1):
 if indicator not in INDICATORS: raise ValueError('Unsupported indicator')
 if not codes or any(len(c)!=3 or not c.isalpha() or c!=c.upper() for c in codes):raise ValueError('Invalid World Bank country code')
 if not (1960<=start<=end<=datetime.now(timezone.utc).year):raise ValueError('Invalid year range')
 return 'https://api.worldbank.org/v2/country/'+';'.join(codes)+'/indicator/'+indicator+'?'+urlencode({'source':2,'date':f'{start}:{end}','format':'json','per_page':1000,'page':page})
def parse(raw,codes,indicator,start,end):
 payload=json.loads(raw)
 if not isinstance(payload,list) or len(payload)!=2 or not isinstance(payload[0],dict) or not isinstance(payload[1],list):raise ValueError('Unexpected API response')
 meta,items=payload
 rec=[]
 for a in items:
  c=a.get('countryiso3code'); y=int(a['date'])
  if c not in codes or not start<=y<=end or a['indicator']['id']!=indicator:raise ValueError('Unexpected returned record')
  val=a.get('value')
  if val is not None and (isinstance(val,bool) or not isinstance(val,(int,float))):raise ValueError('Unexpected value')
  rec.append({'country':c,'indicator':indicator,'year':y,'value':val,'status':'missing' if val is None else ('modelled ILO estimate' if indicator=='SL.UEM.TOTL.ZS' else 'published historical series; may include estimates'),'provider_status':a.get('obs_status',''),'last_updated':meta.get('lastupdated','')})
 return meta,rec
def run(out,start,end):
 out=Path(out)
 out.mkdir(parents=True,exist_ok=False)
 countries=json.loads((P/'data/jurisdictions.json').read_text())
 codes=sorted({c['wdi_code'] for c in countries if c['wdi_code']})
 allrows=[]; receipts=[]
 # Single-country calls isolate unsupported economies; no silent partial successes.
 for c in codes:
  for indicator in INDICATORS:
   page=1
   while True:
    u=url([c],indicator,start,end,page)
    try:
     with urlopen(Request(u,headers={'User-Agent':'Bridgewell-E01-public-research/1.0','Accept':'application/json'}),timeout=45) as response: raw=response.read()
     path=out/f'{c}_{indicator}_{page}.json';path.write_bytes(raw)
     meta,rec=parse(raw,[c],indicator,start,end)
     for r in rec:r['source_url']=u;r['raw_file']=path.name
     allrows.extend(rec)
     receipts.append({'country':c,'indicator':indicator,'page':page,'url':u,'file':path.name,'sha256':hashlib.sha256(raw).hexdigest(),'rows':len(rec),'status':'received'})
     if page>=int(meta['pages']):break
     page+=1
    except Exception as exc:
     receipts.append({'country':c,'indicator':indicator,'page':page,'url':u,'status':'failed','error':str(exc)});break
    finally:time.sleep(.3)
 fields=['country','indicator','year','value','status','provider_status','last_updated','source_url','raw_file']
 with (out/'wdi_observations.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(allrows)
 summary={'retrieved_utc':datetime.now(timezone.utc).isoformat(),'records':len(allrows),'failed_requests':sum(x['status']=='failed' for x in receipts),'receipts':receipts}
 (out/'receipts.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps({k:v for k,v in summary.items() if k!='receipts'}))
 if not allrows or summary['failed_requests']:raise SystemExit('Incomplete acquisition. Review receipts; never silently promote this run.')
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--output',required=True);a.add_argument('--start',type=int,default=2012);a.add_argument('--end',type=int,default=2025);args=a.parse_args();run(args.output,args.start,args.end)
