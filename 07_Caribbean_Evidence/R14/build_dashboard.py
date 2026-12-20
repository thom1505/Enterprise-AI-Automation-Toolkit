from pathlib import Path
import argparse,json
BASE=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--profiles',type=Path,default=BASE/'results/profiles.json');p.add_argument('--out',type=Path,default=BASE.parents[1]/'docs/r14/index.html');a=p.parse_args()
d=json.loads(a.profiles.read_text(encoding='utf-8'));template=(BASE/'dashboard_template.html').read_text(encoding='utf-8')
assert template.count('__DATA__')==1
# Keep script data inert even if a source title happens to contain HTML syntax.
serialized=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(template.replace('__DATA__',serialized),encoding='utf-8',newline='\n')
