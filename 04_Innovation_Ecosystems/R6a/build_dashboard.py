import argparse,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("--summary",type=Path,default=ROOT/"results/summary.json");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
data=json.loads(a.summary.read_text(encoding="utf-8"))
page=(ROOT/"dashboard_template.html").read_text(encoding="utf-8").replace("__DATA__",json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")).replace("__SOLVER__",(ROOT/"dashboard_solver.js").read_text(encoding="utf-8"))
a.output.write_text(page,encoding="utf-8")
