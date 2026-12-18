"""Acquire precisely the pre-locked external WDI query. No silent substitution/retry to another region."""
import argparse, json, urllib.request, datetime, hashlib, tempfile, shutil
from pathlib import Path
from run_r8 import PROTOCOL, HERE, parse_wdi, sha, write_json
def acquire(out):
    if out.exists():raise FileExistsError('Existing evidence directory must be preserved')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        temp=Path(tmp); raw=temp/'external_raw_wdi.json'
        req=urllib.request.Request(PROTOCOL['external_source_url'],headers={'User-Agent':'Bridgewell-R8-research/1.0','Accept':'application/json'})
        with urllib.request.urlopen(req,timeout=90) as response:
            data=response.read(5_000_001)
            if len(data)>5_000_000:raise ValueError('Unexpected response size')
            raw.write_bytes(data)
        obs,meta=parse_wdi(raw,PROTOCOL['external_iso3'])
        write_json(temp/'source_receipt.json',{'url':PROTOCOL['external_source_url'],'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':sha(raw),'protocol_sha256':sha(HERE/'PROTOCOL.json'),'lastupdated':meta.get('lastupdated'),'grid':len(obs),'nonmissing':int(obs.value.notna().sum()),'provider':'ITU via World Bank WDI','license':'CC BY 4.0 per WDI indicator metadata; cite ITU'})
        shutil.copytree(temp,out)
    print('EXTERNAL SOURCE ACQUISITION PASS:',out)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();acquire(a.out.resolve())
