"""Seeded corruption and gate checks; deliberately not a penetration test."""
import argparse,copy,json,random,shutil,tempfile,subprocess,sys
from pathlib import Path
from bridgewell_core.integrity import *
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument("--repo",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
rng=random.Random(270118);blocked={k:0 for k in ("file_mutation","file_missing","extra_file","wrong_digest","stale_review")}
with tempfile.TemporaryDirectory() as t:
    t=Path(t);reference=ROOT/"results";expected=verify(reference)
    for kind in blocked:
        for i in range(100):
            folder=t/"packet";shutil.copytree(reference,folder)
            try:
                files=sorted(FILES)
                if kind=="file_mutation":
                    f=folder/rng.choice(files);b=bytearray(f.read_bytes());j=rng.randrange(len(b));b[j]^=1<<rng.randrange(8);f.write_bytes(b);verify(folder,expected)
                elif kind=="file_missing":(folder/rng.choice(files)).unlink();verify(folder,expected)
                elif kind=="extra_file":(folder/f"extra-{i}.txt").write_text("unexpected");verify(folder,expected)
                elif kind=="wrong_digest":verify(folder,"0"*64 if expected!="0"*64 else "1"*64)
                else:
                    record=t/"review.json";review(folder,record,"SCRIPTED_TEST_REVIEWER","APPROVED_DEMO_ONLY","software test")
                    r=load(record);r["manifest_sha256"]="0"*64;write(record,r)
                    try:release(folder,record,t/"export",expected)
                    finally:record.unlink()
            except ValueError:blocked[kind]+=1
            else:raise RuntimeError("Mutation not detected: "+kind)
            finally:shutil.rmtree(folder)
    replays=[]
    cfg=load(ROOT/"data/mission.json")
    for name,country,horizon,budget in [("jamaica","JAM",25,70),("barbados","BRB",25,70),("compressed","TTO",12,70),("finance_floor","TTO",25,0)]:
        c=copy.deepcopy(cfg);c.update(id="BW-"+name.upper().replace("_","-"),country=country,horizon=horizon)
        c["innovation"]["budget"]=budget
        cp=t/(name+".json");write(cp,c);out=t/name
        subprocess.run([sys.executable,"-B",str(ROOT/"run_mission.py"),"run","--repo",str(a.repo.resolve()),"--config",str(cp),"--out",str(out)],check=True,capture_output=True)
        s=load(out/"summary.json");verify(out)
        outcome={"case":name,"country":country,"calendar":s["mission_schedule"]["status"],"portfolio":"FEASIBLE" if s["innovation_plan"] is not None else "INFEASIBLE","source_parity":s["replay"]["r4a_parity"] and s["replay"]["r5d_case_parity"]}
        assert outcome["source_parity"]
        if name=="compressed":assert outcome["calendar"]=="INFEASIBLE"
        if name=="finance_floor":assert outcome["portfolio"]=="INFEASIBLE"
        if name in {"jamaica","barbados"}:assert outcome["calendar"]=="FEASIBLE" and outcome["portfolio"]=="FEASIBLE"
        replays.append(outcome)
a.out.mkdir(parents=True,exist_ok=True)
summary={"classification":"SYNTHETIC_SOFTWARE_INTEGRITY_PROBES","seed":270118,"blocked":blocked,"total":sum(blocked.values()),"additional_mission_replays":replays,"limitations":"Detects accidental changed files and stale review hashes against a trusted expected manifest. No authentication, digital signature, penetration test, attacker-resistance or actual institutional effectiveness."}
write(a.out/"integrity_stress.json",summary)
print(json.dumps(summary,indent=2))
