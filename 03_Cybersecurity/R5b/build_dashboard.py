import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("--summary",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
data=json.loads(a.summary.read_text(encoding="utf-8"))
if data["classification"]!="SYNTHETIC_STRESS_TEST":raise ValueError("Unexpected input classification")
html=(ROOT/"dashboard_template.html").read_text(encoding="utf-8")
if html.count("__DATA__")!=1:raise ValueError("Template marker")
a.output.write_text(html.replace("__DATA__",json.dumps(data,ensure_ascii=True,separators=(",",":"),allow_nan=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")),encoding="utf-8")
