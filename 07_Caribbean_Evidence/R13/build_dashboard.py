import argparse,json
from pathlib import Path
from evidence import BASE,load
def build(data,output):
 d=load(data);d['gaps']=[{k:x[k] for k in ('iso3','document_type','status')} for x in d['gaps']]
 page=(BASE/'dashboard_template.html').read_text(encoding='utf-8')
 # JSON script content cannot terminate the script, even when source titles contain HTML delimiters.
 blob=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
 assert page.count('__DATA__')==1
 output.parent.mkdir(parents=True,exist_ok=True);output.write_text(page.replace('__DATA__',blob),encoding='utf-8')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=BASE/'results/dashboard_data.json');p.add_argument('--out',type=Path,default=BASE.parents[1]/'docs/r13/index.html');a=p.parse_args();build(a.data,a.out)
