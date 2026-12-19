"""Create and execute a fictional prospective workflow; no real data are used."""
import argparse
from pathlib import Path
from datetime import datetime
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prospective import METHODS, INDICATOR, canonical, sha, build_freeze, build_score, verify_score, write_new

def generate(out):
    p={"study_id":"R11-fictional-workflow","mode":"synthetic","indicator":INDICATOR,"source_id":"fictional-provider",
       "target_year":2030,"issue_at":"2029-12-18T12:00:00Z","evaluation_cutoff_at":"2032-12-31T23:59:59Z",
       "countries":[f"SYN-{x}" for x in "ABCDEF"],"max_observation_horizon":3,
       "min_coverage":0.7,"methods":list(METHODS),"primary_loss":"MAE_pp"}
    values={"SYN-A":{2026:30,2027:35,2028:40},
            "SYN-B":{2026:82,2027:86,2028:92},
            "SYN-C":{2025:35,2026:38,2027:42},
            "SYN-D":{2026:55,2027:None,2028:60},
            "SYN-E":{2023:50,2024:52,2025:54},
            "SYN-F":{2026:61,2027:66,2028:68}}
    hist=[{"country":c,"year":y,"value":v,"available_at":f"{y+1}-06-30T00:00:00Z"}
          for c,ys in values.items() for y,v in ys.items()]
    actuals=[{"country":"SYN-A","year":2030,"value":50,"released_at":"2031-06-01T00:00:00Z","vintage":"first"},
             {"country":"SYN-A","year":2030,"value":49,"released_at":"2032-06-01T00:00:00Z","vintage":"revision"},
             {"country":"SYN-B","year":2030,"value":98,"released_at":"2031-07-01T00:00:00Z","vintage":"first"},
             {"country":"SYN-C","year":2030,"value":54,"released_at":"2031-08-01T00:00:00Z","vintage":"first"},
             {"country":"SYN-C","year":2030,"value":56,"released_at":"2032-08-01T00:00:00Z","vintage":"revision"},
             {"country":"SYN-D","year":2030,"value":63,"released_at":"2031-06-01T00:00:00Z","vintage":"first"}]
    hraw=canonical({"fictional":True,"records":hist})
    oraw=canonical({"fictional":True,"records":actuals})
    def snapshot(records,raw,retrieved):
        return {"mode":"synthetic","indicator":INDICATOR,"source_id":"fictional-provider",
                "source_url":"urn:bridgewell:synthetic","retrieved_at":retrieved,
                "raw_sha256":sha(raw),"observations":records}
    inputs={"protocol.json":canonical(p),"history.json":canonical(snapshot(hist,hraw,"2029-12-17T12:00:00Z")),
            "history.raw":hraw,"outcomes.json":canonical(snapshot(actuals,oraw,"2032-12-01T12:00:00Z")),
            "outcomes.raw":oraw}
    files=build_freeze(inputs["protocol.json"],inputs["history.json"],hraw)
    anchor=sha(files["manifest.json"])
    out.mkdir(parents=True,exist_ok=False)
    write_new(out/"inputs",inputs)
    write_new(out/"freeze",files)
    scored,report=build_score(out/"freeze",anchor,"synthetic-demo-not-registered","2029-12-18T12:01:00Z",inputs["outcomes.json"],oraw)
    write_new(out/"score",scored)
    verify_score(out/"freeze",out/"score",anchor)
    (out/"anchor.txt").write_text(anchor+"\n",encoding="utf-8",newline="\n")
    print("SYNTHETIC WORKFLOW ONLY; not prospective research evidence.")
    print("Frozen predictions:",len(__import__("json").loads(files["predictions.json"])))
    print("Matched fictional targets:",report["matched_scored"],"/",report["scheduled"],"; gate:",report["coverage_gate"])
    print("Replay byte parity: PASS")
    return report
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    generate(parser.parse_args().out)
