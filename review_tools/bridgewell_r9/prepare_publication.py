"""Build an exact, verified publication payload from the successful local review stage."""
import argparse,hashlib,json,shutil,zipfile,html,re
from pathlib import Path
import pandas as pd
import numpy as np
import policy_audit as policy
import coverage_stress as risk
from build_country_dashboard import build as country_dashboard
BASE="0c0c26652629a1ba8c93019ad6484a7c27dc343e"
ZIP_SHA="c1d88b29d40cb75ea4cc89644d1f055ef650d70f09fefc8da1ce59f425945262"
RAW_SHA="f5dee7fe1d59f508fdd7ce0fce8e599c1451d123a8c0bb9e6f97fd9177362781"
MANIFEST_SHA="111b9d6959524750c412c412855c51819b41c955fde540eae3b1074278bce998"
def need(x,msg):
    if not x:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def write(p,s):p.write_text(s.rstrip()+"\n",encoding="utf8")
def match_df(x,y,lab):
    need(x.shape==y.shape and list(x.columns)==list(y.columns),lab+" shape")
    for c in x:
        if pd.api.types.is_numeric_dtype(x[c]) and pd.api.types.is_numeric_dtype(y[c]):
            need(np.allclose(x[c],y[c],rtol=0,atol=1e-9,equal_nan=True),lab+" "+c)
        else:
            need(x[c].astype(str).equals(y[c].astype(str)),lab+" "+c)
def main(repo,stage,out):
    zpath=stage/"Bridgewell_Validated_Review_Evidence.zip"
    need(sha(zpath)==ZIP_SHA,"Evidence ZIP differs from successful console-log receipt")
    roots={"R8_1":stage/"02_Digital_Inclusion/R8_1","R9_Policy":stage/"R9_Policy","R92_Caribbean_Risk":stage/"R92_Caribbean_Risk"}
    with zipfile.ZipFile(zpath) as z:
        need(z.testzip() is None,"ZIP CRC failure")
        inventory={}
        for info in z.infolist():
            n=info.filename.replace("\\","/")
            if info.is_dir() or n.endswith("/"):continue
            parts=n.split("/")
            need(parts[0] in roots and all(p not in ("",".","..") for p in parts) and n not in inventory,"Unexpected ZIP entry: "+n)
            f=roots[parts[0]].joinpath(*parts[1:])
            need(f.is_file() and z.read(info)==f.read_bytes(),"Stage differs from hashed ZIP: "+n)
            inventory[n]=f
        expected={k+"/"+f.relative_to(v).as_posix() for k,v in roots.items() for f in v.rglob("*") if f.is_file()}
        need(set(inventory)==expected,"ZIP/stage inventory differs")
    a=roots["R8_1"];res=a/"results"
    need(sha(a/"source/external_raw_wdi.json")==RAW_SHA and sha(res/"output_manifest.json")==MANIFEST_SHA,"Raw/manifest hash differs")
    aud=read(a/"AUDIT.json");val=read(a/"VALIDATION.json")
    for k in ["raw_target_reconstruction","raw_fixed_baselines","fold_membership_reconstruction","coverage_reconstruction","aggregate_metric_reconstruction"]:need(aud.get(k)=="PASS","Audit "+k)
    need(aud["prediction_records"]==3344 and aud["folds"]==135 and aud["pacific_target_rows"]==70 and aud["caribbean_target_rows"]==117,"Audit counts")
    need(len(aud["replay_comparison"])==9 and all(x["max_absolute_numeric_difference"]==0 for x in aud["replay_comparison"].values()),"Replay comparison failed")
    for k in ["metric_reconstruction","coverage_and_fold_accounting","manifest","embedded_prediction_parity","pdf_header_and_figure_links"]:need(val.get(k)=="PASS","Validation "+k)
    manifest=read(stage/"release_manifest.json")
    expected={f.relative_to(stage).as_posix() for d in [a,stage/"docs/r8-1"] for f in d.rglob("*") if f.is_file()}
    need(len(manifest)==len(expected) and {x["path"] for x in manifest}==expected,"R8.1 release manifest inventory")
    for e in manifest:
        f=stage/e["path"];need(f.stat().st_size==e["bytes"] and sha(f)==e["sha256"],"R8.1 manifest "+e["path"])
    p,s=policy.load_results(res);L,T,H,S=policy.analyze(p)
    for f,n in [(L,"asymmetric_loss.csv"),(T,"error_exceedance.csv"),(H,"threshold_disagreement.csv"),(S,"cluster_omission.csv")]:
        match_df(f,pd.read_csv(roots["R9_Policy"]/n),"Policy "+n)
    need((len(L),len(T),len(H),len(S))==(165,132,99,65),"Policy counts")
    pc,m,g=risk.load(repo/"02_Digital_Inclusion/R8/results",repo/"02_Digital_Inclusion/R7c/r7b_snapshot/results/raw_wdi.json")
    C,Q,W,B,V,R=risk.analyze(pc,m,g)
    for f,n in [(C,"country_errors"),(Q,"country_weight_metrics"),(W,"country_paired_comparison"),(B,"prior_access_bands"),(V,"coverage_by_country"),(R,"worst_country_weight_sensitivity"),(risk.envelope(Q),"exact_weight_envelope")]:
        match_df(f,pd.read_csv(roots["R92_Caribbean_Risk"]/(n+".csv")),"Country risk "+n)
    need(len(p)==3344 and len(pc)==2574,"Diagnostic prediction counts")
    print("HASHED ZIP, RAW EVIDENCE, ALL AUDITS, POLICY AND COUNTRY-RISK NUMERICAL PARITY: PASS")
    out.mkdir(parents=True,exist_ok=False)
    for source,target in [(a,"02_Digital_Inclusion/R8_1"),(roots["R9_Policy"],"02_Digital_Inclusion/R9"),(roots["R92_Caribbean_Risk"],"02_Digital_Inclusion/R9_2"),(stage/"docs/r8-1","docs/r8-1")]:
        need(not (repo/target).exists(),"Publication target already exists: "+target)
        shutil.copytree(source,out/target)
    # Preserve reproducibility scripts with the new analyses.
    for n,target in [("policy_audit.py","02_Digital_Inclusion/R9"),("test_policy_audit.py","02_Digital_Inclusion/R9"),("test_dashboard.js","02_Digital_Inclusion/R9"),("coverage_stress.py","02_Digital_Inclusion/R9_2"),("test_coverage.py","02_Digital_Inclusion/R9_2"),("build_country_dashboard.py","02_Digital_Inclusion/R9_2")]:
        shutil.copyfile(Path(__file__).with_name(n),out/target/n)
    tool_dir=out/"review_tools/bridgewell_r9";tool_dir.mkdir(parents=True)
    for n in ["README.md","Run-BridgewellReview.ps1","audit_r81.py","build_r81.py","coverage_stress.py","policy_audit.py","test_coverage.py","test_dashboard.js","test_policy_audit.py","test_r81.py","build_country_dashboard.py","prepare_publication.py","Publish-BridgewellR9.ps1"]:
        shutil.copyfile(Path(__file__).with_name(n),tool_dir/n)
    # Dashboard pages served by GitHub Pages must have their image assets under docs.
    d9=out/"docs/r9";d9.mkdir()
    shutil.copyfile(roots["R9_Policy"]/"policy-dashboard.html",d9/"dashboard.html")
    shutil.copytree(roots["R9_Policy"]/"figures",d9/"figures")
    d92=out/"docs/r9-2";d92.mkdir()
    country_dashboard(roots["R92_Caribbean_Risk"],d92/"dashboard.html")
    # Include explicit provenance and publication limitations.
    report="""# R9.2 - Country-risk and prior-access sensitivity\n\nCaribbean-only analysis of 2,574 saved predictions, 117 of 126 eligible scheduled country-years per design. Equal-country mean absolute error and worst-country MAE are calculated over 14 represented countries. The weight scenarios are exploratory, not normative or preregistered. No subgroup equity or population-level fairness claim. The exact lower envelope and prior-year access-band results are in the CSV files. See the interactive country-risk dashboard for scenario comparison.\n"""
    write(out/"02_Digital_Inclusion/R9_2/README.md",report)
    write(out/"02_Digital_Inclusion/R9/README.md","# R9 - Combined policy diagnostics\n\nUses the audited R8.1 geographic holdout archive. 396 illustrative policy comparisons and 65 cluster omissions on 3,344 repeated prediction records. No claim of independent samples, causality, official policy targets, human peer review or prospective performance. See REVIEW_SUPPLEMENT.md.")
    readme=(repo/"README.md").read_text(encoding="utf-8-sig")
    anchor="<!-- BRIDGEWELL-R8-RESEARCH -->";index=(repo/"docs/index.html").read_text(encoding="utf-8-sig")
    need(index.count(anchor)==1 and "<!-- BRIDGEWELL-R9-REVIEW -->" not in index and "## R9 - Audited cross-regional research" not in readme,"Unexpected public navigation state")
    addition="""## R9 - Audited cross-regional research\n\nThe R8.1 computational replay added 70 eligible Pacific country-years (10 of 13 requested countries) to the 117 eligible Caribbean country-years in each of two validation designs. All nine archived CSV tables reproduced exactly in the local replay: 3,344 prediction records, 135 folds, eleven methods. R9 adds 396 exploratory policy comparisons and 65 cluster omissions. R9.2 reports separate Caribbean-only country-risk sensitivities. The Pacific evidence is an external geographic test from the same WDI/ITU provider, not independent-source replication. No conference acceptance, deployment effectiveness or ITU endorsement is claimed.\n\n- [Combined forecast dashboard](docs/r8-1/dashboard.html)\n- [Research review manuscript](docs/r8-1/research-paper.html)\n- [PDF review manuscript](docs/r8-1/Bridgewell_R8_Conference_Manuscript.pdf)\n- [R8.1 source and numerical audit](02_Digital_Inclusion/R8_1/)\n- [Policy decision dashboard](docs/r9/dashboard.html)\n- [Combined policy results](02_Digital_Inclusion/R9/)\n- [Caribbean country-risk dashboard](docs/r9-2/dashboard.html)\n- [Country-risk evidence](02_Digital_Inclusion/R9_2/)\n\nLocal dashboard data parity passed; Node was unavailable for the R8.1 interaction test. Independent human review and conference formatting remain outstanding.\n"""
    nav="""<!-- BRIDGEWELL-R9-REVIEW -->\n<section style="max-width:1100px;margin:28px auto;padding:24px;background:white;color:#15334b;border:1px solid #b4c6d0;border-radius:12px;"><h2>Cross-regional digital inclusion research</h2><p>Eleven methods · 3,344 prediction records · 135 folds. Audited Caribbean and Pacific geographic holdout; same-provider retrospective evidence.</p><p><a href="r8-1/dashboard.html">Forecast observatory</a> | <a href="r9/dashboard.html">Policy decision dashboard</a> | <a href="r9-2/dashboard.html">Country-risk dashboard</a> | <a href="r8-1/research-paper.html">Review manuscript</a></p><p>Exploratory research; not peer-reviewed or a deployed decision system.</p></section>\n"""
    write(out/"README.md",readme.rstrip()+"\n\n"+addition)
    write(out/"docs/index.html",index.replace(anchor,nav+anchor))
    # Verify local relative image targets and output manifest before transferring to Git.
    for d in [out/"docs/r8-1",d9,d92]:
        for page in d.glob("*.html"):
            for src in re.findall(r'<img[^>]+src="([^"]+)"',page.read_text(encoding="utf8")):
                if not src.startswith("data:"):need((page.parent/src).is_file(),"Missing figure: "+src)
    items=[{"path":f.relative_to(out).as_posix(),"sha256":sha(f),"bytes":f.stat().st_size} for f in sorted(out.rglob("*")) if f.is_file()]
    (out.parent/"publish_manifest.json").write_text(json.dumps(items,indent=2)+"\n",encoding="utf8")
    print("PUBLICATION PAYLOAD VALIDATED",len(items),"files")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for n in ["repo","stage","out"]:p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();main(a.repo.resolve(),a.stage.resolve(),a.out.resolve())
