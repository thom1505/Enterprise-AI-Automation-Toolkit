"""Seeded synthetic stress and independent exhaustive oracle. Not field research."""
import argparse,csv,copy,itertools,json,random,time,platform,statistics
from pathlib import Path
from hardened import *
SEED=2601218
TRIALS=10000
ORACLE_CASES=200

def verify(r,b):
    t=r["totals"]
    assert t["known"]+t["unknown"]==18 and t["target_met"]+t["gaps"]==t["known"]
    plan=r["plan"];ids=[p["id"] for p in plan]
    assert len(ids)==len(set(ids)) and r["allocated_person_days"]==sum(p["person_days"] for p in plan)
    assert 0<=r["allocated_person_days"]<=b and r["allocated_person_days"]+r["unallocated_person_days"]==b
    expected={x["id"] for x in r["controls"] if x["status"]!="Target met"}
    assert not(set(ids)&set(r["unscheduled"])) and set(ids)|set(r["unscheduled"])==expected
    unknown,gaps=rank(r["controls"])
    assert [p["id"] for p in plan if p["kind"]=="Evidence collection"]==[x["id"] for x in unknown[:b]]
    assert r["priority_objective"]==sum(x["priority"] for x in gaps if x["id"] in ids)
    assert r["priority_objective"]>=r["greedy_priority_objective"]

def oracle(gaps,cap):
    # Exhaustively enumerate feasible subsets; independent of DP recurrence.
    best=(0,0,0); selected=[]
    n=len(gaps)
    for size in range(n+1):
        for sub in itertools.combinations(range(n),size):
            cost=sum(gaps[i]["person_days"] for i in sub)
            if cost>cap:continue
            score=sum(gaps[i]["priority"] for i in sub)
            key=(score,-cost,sum(1<<(n-1-i) for i in sub))
            if key>best:best=key;selected=list(sub)
    return [gaps[i]["id"] for i in selected],best[0],-best[1]

def fixture(rng,catalog,index,limit_gaps=False):
    c=copy.deepcopy(catalog)
    for x in c:
        x["impact"]=rng.randint(1,5);x["person_days"]=rng.randint(1,30)
    sid=f"T{index}";obs=[]
    gapcount=0
    for ctl in c:
        level=rng.choice([None,0,1,2,3])
        if limit_gaps and level in (0,1,2):
            gapcount+=1
            if gapcount>10:level=3
        obs.append(dict(control_id=ctl["id"],level=level,evidence_ref=None if level is None else f"FIXTURE-{sid}-{ctl['id']}",evidence_note="Seeded synthetic stress fixture"))
    return c,dict(id=sid,name="Seeded synthetic stress scenario",classification="SYNTHETIC",observations=obs)

def malformed_probes(c,s):
    probes=[
      ("float_target",lambda c,s:c[0].update(target=3.0),24),
      ("null_owner",lambda c,s:c[0].update(owner=None),24),
      ("empty_title",lambda c,s:c[0].update(title=""),24),
      ("empty_scenario_id",lambda c,s:s.update(id=""),24),
      ("formula_owner",lambda c,s:c[0].update(owner="=1+1"),24),
      ("bare_evidence_prefix",lambda c,s:s["observations"][0].update(evidence_ref="FIXTURE-"),24),
      ("huge_action_effort",lambda c,s:c[0].update(person_days=10**8),24),
      ("extra_scenario_field",lambda c,s:s.update(private_note="fictional"),24),
      ("null_observations",lambda c,s:s.update(observations=None),24),
      ("huge_budget",lambda c,s:None,10**30),
      ("duplicate_control",lambda c,s:c.__setitem__(1,copy.deepcopy(c[0])),24),
      ("wrong_control_function",lambda c,s:c[0].update(function="Identify"),24),
      ("boolean_level",lambda c,s:s["observations"][0].update(level=True),24),
      ("unknown_with_ref",lambda c,s:s["observations"][0].update(level=None),24),
      ("non_synthetic",lambda c,s:s.update(classification="REAL"),24),
      ("fractional_budget",lambda c,s:None,24.5),
      ("empty_evidence_note",lambda c,s:s["observations"][0].update(evidence_note=""),24),
      ("unbounded_evidence_note",lambda c,s:s["observations"][0].update(evidence_note="a"*501),24),
      ("bad_evidence_ref",lambda c,s:s["observations"][0].update(evidence_ref="FIXTURE-WRONG"),24),
      ("missing_id",lambda c,s:s.pop("id"),24),
      ("null_catalog_record",lambda c,s:c.__setitem__(0,None),24),
      ("control_chars",lambda c,s:c[0].update(owner="sample\towner"),24),
    ]
    result=[]
    for name,change,budget in probes:
        cc,ss=copy.deepcopy(c),copy.deepcopy(s);change(cc,ss)
        def test(fn):
            try:fn(cc,ss,budget)
            except ValueError:return "REJECTED_VALUEERROR"
            except Exception as e:return "REJECTED_"+type(e).__name__.upper()
            return "ACCEPTED"
        old,new=test(baseline.assess),test(assess)
        assert new=="REJECTED_VALUEERROR",(name,new)
        result.append(dict(probe=name,r5a=old,r5b=new))
    return result

def run(output):
    c=strict_load(R5A/"catalog.json");ss=strict_load(R5A/"scenarios.json");rng=random.Random(SEED)
    probes=malformed_probes(c,ss[0]); compare=[]; browser_vectors=[]
    for s in ss:
        previous=-1
        for b in range(MAX_BUDGET+1):
            r=assess(c,s,b);verify(r,b)
            assert r["priority_objective"]>=previous;previous=r["priority_objective"]
            assert r==assess(c,s,b)
            compare.append(dict(scenario=s["id"],budget=b,greedy=r["greedy_priority_objective"],exact=r["priority_objective"],gain=r["priority_gain"]))
            browser_vectors.append(dict(scenario=s["id"],budget=b,plan=r["plan"],remaining=r["unallocated_person_days"],pending=r["unscheduled"],objective=r["priority_objective"],greedy=r["greedy_priority_objective"]))
    went_up=equal=0;gains=[];timings=[]
    for i in range(TRIALS):
        cc,s=fixture(rng,c,i);b=rng.randint(0,MAX_BUDGET)
        start=time.perf_counter_ns();r=assess(cc,s,b);timings.append((time.perf_counter_ns()-start)/1e6)
        verify(r,b);gain=r["priority_gain"];gains.append(gain)
        went_up+=gain>0;equal+=gain==0
    for i in range(ORACLE_CASES):
        cc,s=fixture(rng,c,TRIALS+i,True);b=rng.randint(0,MAX_BUDGET)
        r=assess(cc,s,b);unknown,gaps=rank(r["controls"])
        cap=b-min(b,len(unknown))
        got=optimum(gaps,cap);want=oracle(gaps,cap)
        assert ([x["id"] for x in got[0]],got[1],got[2])==want
    fixed=[r for r in compare if r["budget"]==24]
    result=dict(phase="R5b",classification="SYNTHETIC_STRESS_TEST",seed=SEED,randomized_cases=TRIALS,randomized_control_evaluations=TRIALS*18,oracle_cases=ORACLE_CASES,
                fixed_budget_sweep_cases=len(compare),malformed_probes=len(probes),r5a_accepted=sum(r["r5a"]=="ACCEPTED" for r in probes),r5b_accepted=0,
                randomized_improved=went_up,randomized_equal=equal,randomized_worse=TRIALS-went_up-equal,mean_priority_gain=round(statistics.mean(gains),6),max_priority_gain=max(gains),
                default_budget_comparison=fixed,scenarios=[assess(c,s,24) for s in ss],limitations="Synthetic fixtures; objective gain is not measured risk reduction. No actual client, attack, load on network/production or dependency validation.")
    output.mkdir(parents=True,exist_ok=True)
    def write_json(name,obj): (output/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    write_json("summary.json",result);write_json("browser_vectors.json",browser_vectors)
    write_json("runtime.json",dict(python=platform.python_version(),platform=platform.system(),trials=TRIALS,median_ms=statistics.median(timings),p95_ms=sorted(timings)[9499],elapsed_assessment_seconds=sum(timings)/1000))
    for file,rows in [("malformed_probes.csv",probes),("budget_sweep.csv",compare)]:
        with (output/file).open("w",encoding="utf-8",newline="") as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    lines=["# R5b | Cybersecurity assessment stress test","","All cases are authored or seeded synthetic software tests, not independent institutions.","",
           f"- Malformed input probes: {len(probes)}; R5a accepted {result['r5a_accepted']}; R5b accepted 0.",
           f"- {len(compare)} fixed-scenario capacity comparisons (three fixtures × 121 budgets).",
           f"- {TRIALS:,} randomized scenarios ({TRIALS*18:,} scenario-control calculations).",
           f"- {ORACLE_CASES} independent exhaustive-subset oracle checks.",
           f"- Exact objective improved in {went_up:,} random scenarios, tied in {equal:,}, lower in {result['randomized_worse']}.",
           f"- Mean objective gain: {result['mean_priority_gain']:.3f}; maximum gain: {result['max_priority_gain']}.",
           "","| Fixture (24 days) | Greedy priority | Exact priority | Gain |","|---|---:|---:|---:|"]
    lines.extend(f"| {r['scenario']} | {r['greedy']} | {r['exact']} | {r['gain']} |" for r in fixed)
    lines.extend(["","Unknown evidence retains one-day reservation; exact 0/1 allocation maximizes the sum of the authored gap-priority points, then minimizes effort, then breaks ties by rank. Objective points do not measure real risk reduction. No dependencies, costs or actual effectiveness assessed.","","The runtime.json records this environment only and is excluded from deterministic output parity.",""])
    (output/"REPORT.md").write_text("\n".join(lines),encoding="utf-8")
    print("\n".join(lines))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();run(a.output)
