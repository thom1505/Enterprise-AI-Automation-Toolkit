import argparse,json
from pathlib import Path
from bridgewell_core.integrity import load,verify
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("--bundle",type=Path,default=ROOT/"results");p.add_argument("--stress",type=Path,default=ROOT/"validation/integrity_stress.json");p.add_argument("--output",type=Path,required=True);a=p.parse_args()
d={"summary":load(a.bundle/"summary.json"),"evidence":load(a.bundle/"evidence.json"),"delivery_matrix":load(a.bundle/"delivery_matrix.json"),"manifest":verify(a.bundle),"stress":load(a.stress),"unit_tests":25}
page=(ROOT/"dashboard_template.html").read_text(encoding="utf-8").replace("__DATA__",json.dumps(d,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c"))
a.output.write_bytes(page.encode("utf-8"))
