"""Three fictional advisory cases; no actual client evidence or authority."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from assess import FEATURES,create_blank,evaluate,get_catalog,write_new
ROOT=Path(__file__).resolve().parents[1]
def scenario(code,title,features,documented,tested,gaps):
    scope={f:f in features for f in FEATURES}
    case=create_blank(code,title,"synthetic",scope,get_catalog())
    for cid in documented+tested:
        case["assessments"][cid].update(status="tested" if cid in tested else "documented",
            evidence_ref="FICTIONAL-"+code+"-"+cid,reviewer_role="Simulated reviewer",note="Hypothetical evidence declaration only; no test of a real service.")
    for cid,note in gaps.items():
        case["assessments"][cid].update(status="gap",note=note)
    return case
def all_cases():
    return [
        scenario("NGO","NGO operations framework (fictional)",["ai","personal","agentic"],
            ["G01","G02","G03","G05","G07","I02","F02"],["C01"],
            {"I01":"Assisted low-bandwidth workflows not yet specified.","T05":"Agent action allowlist and independent approval tests missing.","F01":"No recurrent cost owner."}),
        scenario("REFERRAL","Public service referral concept (fictional)",["dpi","identity","exchange","personal","consequential"],
            ["G01","G04","G07","I02","F02"],[],
            {"G02":"Authority for cross-agency referral not established.","I04":"Alternative identity verification not tested.","T01":"Privacy impact assessment not yet completed.","C04":"Independent, accessible redress not established."}),
        scenario("UTILITY","Shared utility and geospatial data concept (fictional)",["dpi","exchange","engineering"],
            ["G01","G02","G03","G04","G06","G07","I01","I02","I03","F01","F02"],["I06","I08","C01","T02"],
            {"I07":"Physical and survey validation remains outstanding."}),
        scenario("PAYMENT","Emergency assistance payment concept (fictional)",["dpi","identity","payment","exchange","personal","consequential"],
            ["G01","G03","G04","G07","I02","I03","F02"],["I05"],
            {"I04":"Alternative identity and enrolment path not verified.","C04":"Appeal and payment exception pathway not demonstrated.","T03":"Exclusion testing for people without accounts or phones is outstanding."}),
    ]
if __name__=="__main__":
    for case in all_cases():
        write_new(ROOT/"examples"/(case["case_id"]+".json"),case)
        result=evaluate(case,get_catalog())
        write_new(ROOT/"results"/(case["case_id"]+".json"),result)
        print(case["case_id"],result["gate"],result["counts"])
