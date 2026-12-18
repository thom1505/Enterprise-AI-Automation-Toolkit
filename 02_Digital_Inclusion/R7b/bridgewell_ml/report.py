"""Render a result-backed research appendix and lightweight dashboard."""
import argparse,base64,csv,html,json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from .data import COUNTRIES,YEARS,URL,decode,require
from .study import audit
NAMES={"persistence":"Persistence","drift":"Linear drift","ridge":"Ridge regression","rf":"Random forest"}
BLUE="#3d6e91";TEAL="#157e80";GOLD="#b98138";INK="#19394d"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,"axes.spines.right":False,"axes.axisbelow":True,"axes.labelcolor":INK,"text.color":INK,"xtick.color":INK,"ytick.color":INK})
def render(root,page,fixture=False):
    root=Path(root);s,val,test=audit(root,allow_fixture=fixture);chosen=s["selected_ml"]
    figs=root/"figures";figs.mkdir(exist_ok=False)
    def save(fig,name):
        fig.savefig(figs/(name+".png"),dpi=160,bbox_inches="tight",pad_inches=.15);plt.close(fig)
    fig,axs=plt.subplots(1,2,figsize=(10,3.4),layout="constrained")
    maxmae=max(v["mae_pp"] for key in ["validation","test"] for v in s[key].values())
    for ax,key,title in zip(axs,["validation","test"],["2019–2021 | Selection","2022–2024 | Final test"]):
        m=s[key];y=list(range(len(m)));bars=ax.barh(y,[v["mae_pp"] for v in m.values()],color=[TEAL if k==chosen else BLUE for k in m]);ax.set_yticks(y,[NAMES[k] for k in m]);ax.invert_yaxis();ax.set_xlim(0,max(1,maxmae*1.23));ax.set_title(title,loc="left",weight="bold");ax.set_xlabel("MAE (percentage points; lower is better)");ax.grid(axis="x",alpha=.2);ax.bar_label(bars,fmt="%.2f",padding=4)
    save(fig,"01_model_mae")
    fig,ax=plt.subplots(figsize=(6.6,4.4),layout="constrained")
    for method,marker,color in [("persistence","x",BLUE),(chosen,"o",TEAL)]:
        ps=[r for r in test if r["method"]==method];ax.scatter([r["actual"] for r in ps],[r["prediction"] for r in ps],marker=marker,color=color,alpha=.65,label=NAMES[method])
    ax.plot([0,100],[0,100],color=GOLD,ls="--",label="Perfect agreement");ax.set(xlim=(0,100),ylim=(0,100),xlabel="Observed internet use (%)",ylabel="Estimated internet use (%)");ax.legend(frameon=False,loc="lower left",bbox_to_anchor=(0,1.02),ncol=2,fontsize=9);ax.grid(alpha=.16);save(fig,"02_observed_estimated")
    ct=s["country_test"];fig,ax=plt.subplots(figsize=(8.1,max(3.5,.35*len(ct)+1.4)),layout="constrained");y=np.arange(len(ct));ax.barh(y-.18,[v["persistence"]["mae_pp"] for v in ct.values()],height=.34,color=BLUE,label="Persistence");ax.barh(y+.18,[v[chosen]["mae_pp"] for v in ct.values()],height=.34,color=TEAL,label=NAMES[chosen]);ax.set_yticks(y,list(ct));ax.invert_yaxis();ax.set_xlabel("Within-country test MAE (percentage points)");ax.legend(frameon=False,loc="lower left",bbox_to_anchor=(0,1.02),ncol=2,fontsize=10);ax.grid(axis="x",alpha=.2);save(fig,"03_country_errors")
    with (root/"observations.csv").open(encoding="utf-8") as f:obs=list(csv.DictReader(f))
    v={(r["iso3"],int(r["year"])):r["status"]=="observed" for r in obs};fig,ax=plt.subplots(figsize=(9,4.6),layout="constrained");from matplotlib.colors import ListedColormap
    ax.imshow([[int(v[c,y]) for y in YEARS] for c in COUNTRIES],aspect="auto",cmap=ListedColormap(["#e1e7e8",TEAL]),vmin=0,vmax=1);ax.set_yticks(range(len(COUNTRIES)),COUNTRIES);ax.set_xticks(range(0,len(YEARS),4),YEARS[::4]);ax.set_xlabel("Source year (teal = observed; grey = missing or excluded)");save(fig,"04_availability")
    cy=s["year_test"];fig,ax=plt.subplots(figsize=(7.4,3.2),layout="constrained");x=np.arange(len(cy));width=.24
    for i,(method,color) in enumerate([("persistence",BLUE),("drift",GOLD),(chosen,TEAL)]):ax.bar(x+(i-1)*width,[v[method]["bias_pp"] for v in cy.values()],width,color=color,label=NAMES[method])
    ax.set_xticks(x,list(cy));ax.axhline(0,color=INK,lw=.8);ax.set_ylabel("Mean error (pp; estimate − observed)");ax.set_xlabel("Final test target year");ax.legend(frameon=False,loc="lower left",bbox_to_anchor=(0,1.02),ncol=3,fontsize=9);ax.grid(axis="y",alpha=.2);save(fig,"05_year_bias")
    best=s["test"][chosen];persist=s["test"]["persistence"];delta=best["mae_pp"]-persist["mae_pp"];drift=s["test"]["drift"]["mae_pp"];relation=("lower" if delta<0 else "higher" if delta>0 else "equal")
    # No post-test winner adoption; report both baseline comparisons.
    conclusion=f"The validation-selected {NAMES[chosen]} had test MAE {best['mae_pp']:.3f} pp; persistence had {persist['mae_pp']:.3f} pp and drift had {drift:.3f} pp. ML minus persistence = {delta:+.3f} pp ({relation} error). This is a descriptive held-out comparison, not proof of general superiority."
    cap=[("01_model_mae","Model selection and final test MAE. Only the chosen ML model is evaluated in the final test alongside both baselines."),
         ("02_observed_estimated","Observed versus estimated final-test values. The diagonal denotes exact agreement."),
         ("03_country_errors","Country-level test errors; coverage varies and individual countries may have very few observations."),
         ("04_availability","Observed data availability (raw source, not eligible lagged rows). No interpolation or zero imputation."),
         ("05_year_bias","Mean signed error for each of the three held-out target years. Positive = overestimate.")]
    # PDF appendix includes the actual validated figures, not pre-written example numbers.
    from matplotlib.backends.backend_pdf import PdfPages
    import textwrap
    with PdfPages(root/"R7b_Research_Appendix.pdf",metadata={"Title":"Bridgewell R7b historical digital inclusion","Author":"Bridgewell Advisory Ltd."}) as pdf:
        fig=plt.figure(figsize=(8.27,11.69));fig.patch.set_facecolor("white")
        def wrapped(y,title,body):
            fig.text(.08,y,title,fontsize=13,weight="bold",color=INK)
            lines=textwrap.fill(body,width=87)
            fig.text(.08,y-.018,lines,fontsize=10.5,va="top",color=INK,linespacing=1.5)
        fig.text(.08,.95,"BRIDGEWELL ADVISORY LTD. | RESEARCH APPENDIX R7b",fontsize=10,color=TEAL,weight="bold")
        fig.text(.08,.88,"Historical digital inclusion\nPyCaret model comparison",fontsize=25,weight="bold",color=INK)
        fig.text(.08,.825,"SYNTHETIC FIXTURE — NOT RESEARCH RESULTS" if fixture else "Exploratory retrospective evaluation • no future forecast",fontsize=10,color=TEAL)
        wrapped(.77,"Objective and protocol","Compare one-year estimates using persistence, drift and two pooled PyCaret regressors. WDI IT.NET.USER.ZS; 14 sovereign CARICOM members; train 2003–2018, validation 2019–2021, test 2022–2024. No missing value imputation; external evaluation labels never passed to PyCaret.")
        wrapped(.61,"Key finding",conclusion)
        wrapped(.47,"Coverage", "; ".join(f"{k}: {v['n']} eligible rows in {v['countries']} countries" for k,v in s["splits"].items())+". The validation-selected ML candidate is "+NAMES[chosen]+".")
        wrapped(.36,"Limitations","Latest-revised observations, no vintage-specific reconstruction, rolling one-year prediction only. Country observations are dependent, coverage differs, and no causal inference, policy impact or production effectiveness is claimed.")
        wrapped(.21,"Evidence","Frozen source SHA-256: "+s["source"]["sha256"]+". Full protocol, per-row predictions, numerical verification and environment manifest accompany this appendix.")
        fig.text(.08,.035,"01  |  R7b result-backed appendix",fontsize=9,color=TEAL)
        pdf.savefig(fig);plt.close(fig)
        for n,(name,caption) in enumerate(cap,2):
            fig=plt.figure(figsize=(11.69,8.27));fig.text(.06,.94,"BRIDGEWELL ADVISORY LTD. | R7b",fontsize=11,weight="bold",color=TEAL)
            fig.text(.06,.88,textwrap.fill(f"Figure {n-1}. "+caption,width=96),fontsize=14,weight="bold",color=INK,va="top")
            ax=fig.add_axes([.06,.08,.88,.70]);ax.imshow(plt.imread(figs/(name+".png")));ax.axis("off")
            fig.text(.06,.035,f"{n:02d} | "+("Synthetic fixture" if fixture else "Retrospective study; no prospectively observed outcomes"),fontsize=9,color=TEAL)
            pdf.savefig(fig);plt.close(fig)
    md=["# R7b | Historical digital inclusion: PyCaret research appendix","","**"+("SYNTHETIC TEST FIXTURE — DO NOT PUBLISH" if fixture else "Exploratory retrospective evaluation; not a future forecast")+"**","",
        "[PDF research appendix](R7b_Research_Appendix.pdf)","","## Objective and methods","",
        "Compare persistence, linear drift, ridge and random forest for one-year-ahead country internet-use estimates. Data: World Bank WDI IT.NET.USER.ZS, ITU provider; 14 sovereign CARICOM members, 2000–2024. Training targets 2003–2018; validation 2019–2021, test 2022–2024. All four numeric predictors derive from the target year and prior three consecutive observed years. Only validation chooses the ML model; fixed parameters and seed. The PyCaret experiment includes only the current training window; its internal scores are discarded. Finalization fits on all eligible training rows. Predictions are bounded to 0–100 for all methods; primary metric is pooled MAE (pp), with equal-country MAE sensitivity.","",
        f"Source retrieval: {s['source']['retrieved_utc']}; raw SHA-256: `{s['source']['sha256']}`. [WDI source]({URL}) and [PyCaret regression documentation](https://pycaret.readthedocs.io/en/latest/api/regression.html).","","## Eligible rows","","| Split | Rows | Countries | Target years |","|---|---:|---:|---|"]
    for k,v in s["splits"].items():md.append(f"| {k} | {v['n']} | {v['countries']} | {min(v['years'])}–{max(v['years'])} |")
    md+=["","## Results","","Validation-selected ML: **"+NAMES[chosen]+"**. Validation-selected best overall: **"+NAMES[s["selected_overall_validation"]]+"**.",""]
    for split in ("validation","test"):
        md += [f"### {split.title()}","","| Model | N | MAE (pp) | RMSE (pp) | Bias (pp) | Equal-country MAE (pp) | Clipped |","|---|---:|---:|---:|---:|---:|---:|"]
        for k,m in s[split].items():md.append(f"| {NAMES[k]} | {m['n']} | {m['mae_pp']:.3f} | {m['rmse_pp']:.3f} | {m['bias_pp']:+.3f} | {m['macro_country_mae_pp']:.3f} | {s['clipping'][split][k]} |")
        md.append("")
    md+=["## Interpretation","",conclusion,"","## Figures",""]
    for n,(name,caption) in enumerate(cap,1):md += [f"![Figure {n}. {caption}](figures/{name}.png)","",f"Figure {n}. {caption}",""]
    md += ["## Limitations and delivery relevance","","Latest-revised WDI series, not historical as-published vintages. Rolling one-step estimates may use preceding held-out-year observations once available; no multi-year forecast. Complete-case selection can bias coverage. Country observations are dependent; no inferential significance or causal claim. No independently assessed digital skills, accessibility, service quality, subgroup equity or programme outcomes. A low benchmark error is not an impact assessment. Use as an analytical planning demonstration with validated local needs assessment.","","All model predictions, coverage, raw response and environment versions are included. Replaying the frozen data must reproduce the same numerical files before publication.",""]
    (root/"REPORT.md").write_text("\n".join(md),encoding="utf-8")
    def esc(v):return html.escape(str(v))
    cards="".join(f'<div class="card"><small>{esc(label)}</small><strong>{esc(value)}</strong></div>' for label,value in [("Eligible test rows",s["splits"]["test"]["n"]),("Chosen ML",NAMES[chosen]),("Final test MAE",f"{best['mae_pp']:.2f} pp"),("ML − persistence",f"{delta:+.2f} pp")])
    photos="".join(f'<figure><img alt="{esc(caption)}" src="data:image/png;base64,{base64.b64encode((figs/(name+".png")).read_bytes()).decode()}"><figcaption>{esc(caption)}</figcaption></figure>' for name,caption in cap)
    tables=""
    for split in ("validation","test"):
        trs="".join(f"<tr><th scope='row'>{esc(NAMES[k])}</th><td>{m['n']}</td><td>{m['mae_pp']:.3f}</td><td>{m['rmse_pp']:.3f}</td><td>{m['bias_pp']:+.3f}</td><td>{m['macro_country_mae_pp']:.3f}</td></tr>" for k,m in s[split].items())
        tables+=f'<section><h2>{split.title()} metrics</h2><div class="scroll"><table><thead><tr><th>Method</th><th>N</th><th>MAE (pp)</th><th>RMSE (pp)</th><th>Bias (pp)</th><th>Country MAE (pp)</th></tr></thead><tbody>{trs}</tbody></table></div></section>'
    # Table filters operate against the exact archived test rows, not new predictions.
    data_json=json.dumps(test,ensure_ascii=True,separators=(",",":"))
    filters='''<section><h2>Inspect individual final-test predictions</h2><label for="country">Country</label> <select id="country"><option value="">All countries</option></select> <label for="method">Method</label> <select id="method"><option value="">All methods</option></select><p id="count" aria-live="polite"></p><div class="scroll"><table><thead><tr><th>Country</th><th>Year</th><th>Method</th><th>Observed (%)</th><th>Estimated (%)</th><th>Error (pp)</th></tr></thead><tbody id="rows"></tbody></table></div></section>'''
    script='''<script>(()=>{const data=DATA, names={persistence:"Persistence",drift:"Linear drift",ridge:"Ridge",rf:"Random forest"}, c=document.getElementById("country"),m=document.getElementById("method"), tbody=document.getElementById("rows");for(const v of [...new Set(data.map(x=>x.iso3))].sort())c.add(new Option(v,v));for(const v of [...new Set(data.map(x=>x.method))])m.add(new Option(names[v],v));function update(){const selected=data.filter(x=>(!c.value||x.iso3===c.value)&&(!m.value||x.method===m.value));tbody.replaceChildren();for(const x of selected){const tr=document.createElement("tr");for(const v of [x.iso3,x.target_year,names[x.method],x.actual.toFixed(2),x.prediction.toFixed(2),(x.prediction-x.actual).toFixed(2)]){const td=document.createElement("td");td.textContent=v;tr.append(td)}tbody.append(tr)} document.getElementById("count").textContent=selected.length+" prediction rows"}c.addEventListener("change",update);m.addEventListener("change",update);update()})()</script>'''.replace("DATA",data_json)
    page=Path(page);page.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bridgewell | PyCaret study</title><style>body{{margin:0;background:#f4f7f8;color:#19394d;font:16px/1.6 system-ui}}header{{background:#19394d;color:white;padding:2rem max(1rem,calc((100% - 1040px)/2))}}header a{{color:#deeeee}}h1{{font-size:clamp(1.8rem,4vw,2.7rem);line-height:1.15}}main{{max-width:1040px;margin:auto;padding:1rem}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:.8rem}}.card,section,figure{{background:white;border:1px solid #d9e4e7;border-radius:10px;padding:1rem;margin:1rem 0}}.card strong{{display:block;font-size:1.65rem}}.scroll{{overflow-x:auto}}table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #e0e8e9;padding:.65rem;text-align:left;white-space:nowrap}}figure{{overflow-x:auto}}img{{width:100%;min-width:460px}}figcaption{{color:#435865}}a{{color:#0a6773}}a:focus-visible{{outline:3px solid #b98138}}</style></head><body><header><strong>BRIDGEWELL ADVISORY LTD.</strong><h1>Historical digital inclusion | R7b</h1><p>{'SYNTHETIC FIXTURE – NOT RESEARCH RESULTS' if fixture else 'Retrospective one-step PyCaret evaluation; not a future forecast.'}</p><a href="index.html">Platform</a> · <a href="research-paper.html">Integrated manuscript</a></header><main><div class="cards">{cards}</div><section><h2>Finding</h2><p>{esc(conclusion)}</p><p>Training 2003–2018, model selection 2019–2021, final test 2022–2024. Latest-revised WDI; no causal or programme impact claim.</p></section>{tables}{filters}{photos}<section><h2>Reproducibility</h2><p>Full-precision WDI IT.NET.USER.ZS, 14 sovereign CARICOM members; no missing-value imputation. Raw source SHA-256: <code style="overflow-wrap:anywhere">{esc(s['source']['sha256'])}</code></p><a href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/main/02_Digital_Inclusion/R7b/results">Source, predictions and complete research appendix</a> · <a href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/blob/main/02_Digital_Inclusion/R7b/results/R7b_Research_Appendix.pdf">PDF appendix</a></section></main>{script}</body></html>''',encoding="utf-8")
    print("R7B RESEARCH APPENDIX, FIVE FIGURES AND DASHBOARD CREATED")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);p.add_argument("--page",type=Path,required=True);a=p.parse_args();render(a.out,a.page)
