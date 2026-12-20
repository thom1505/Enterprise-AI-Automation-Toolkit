from pathlib import Path
import argparse,json
BASE=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=BASE/'results/dashboard_data.json');p.add_argument('--out',type=Path,default=BASE.parents[1]/'docs/r16/index.html');a=p.parse_args()
d=json.loads(a.data.read_text(encoding='utf-8'))
s=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
t=(BASE/'dashboard_template.html').read_text(encoding='utf-8');assert t.count('__DATA__')==1
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(t.replace('__DATA__',s),encoding='utf-8',newline='\n')
