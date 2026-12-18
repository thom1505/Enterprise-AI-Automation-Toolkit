import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("--summary",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
d=json.loads(a.summary.read_text(encoding="utf-8"))
if d["classification"]!="SYNTHETIC_CONSTRAINED_PLANNING_STRESS" or len(d["plans"])!=9:raise ValueError("Expected nine synthetic exact plans")
t=(ROOT/"dashboard_template.html").read_text(encoding="utf-8")
if t.count("__DATA__")!=1:raise ValueError("Template marker")
s=json.dumps(d,ensure_ascii=True,separators=(",",":"),allow_nan=False).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
a.output.write_text(t.replace("__DATA__",s),encoding="utf-8")
