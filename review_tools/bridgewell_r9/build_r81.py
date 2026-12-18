"""Extend the versioned R8 publication using the actually archived Pacific results."""
import argparse, json, sys
from pathlib import Path
import pandas as pd
def main(repo,results,docs):
    sys.path.insert(0,str(repo/'02_Digital_Inclusion/R8'))
    import build_publication as b
    s=json.loads((results/'summary.json').read_text(encoding='utf8'))
    if s['external_status']!='EXECUTED_WITH_WDI_GEOGRAPHIC_HOLDOUT_NOT_INDEPENDENT_PROVIDER':raise ValueError('Pacific evidence missing')
    m=pd.read_csv(results/'metrics.csv');u=pd.read_csv(results/'uncertainty.csv');p=pd.read_csv(results/'predictions.csv');c=pd.read_csv(results/'coverage.csv');r=pd.read_csv(results/'training_refit.csv')
    q=m[m.design=='pacific_transfer'].set_index('method')
    cov=c[c.region=='pacific']; included=sorted(cov[cov.eligible].iso3.unique());excluded=sorted(set(cov.iso3)-set(included))
    drift=q.loc['local_drift'];pers=q.loc['persistence'];ridge=q.loc['fixed_ridge']
    reduction=100*(1-drift.mae/pers.mae)
    best=q.mae.idxmin();bestr=q.rmse.idxmin()
    primary=u[u.design=='pacific_transfer'].sort_values('block_length')
    uncertainty='; '.join(f"{'IID years' if z.block_length==1 else str(z.block_length)+'-year blocks'}: [{z.lower_95:.4f}, {z.upper_95:.4f}]" for z in primary.itertuples())
    refit=r[r.design=='pacific_transfer']
    docs.mkdir(parents=True);fig=docs/'figures';fig.mkdir()
    b.render_figures(m,u,c,r,fig)
    raw=b.create_manuscript(m,u,c,r,s,fig)
    # Add result-derived external summaries without changing the locked protocol.
    raw=raw.replace('R8 revision | Exploratory','R8.1 revision | Exploratory',1)
    ext_desc=f"Pacific transfer evaluated {int(drift.n)} of {len(cov)} scheduled target country-years across {len(included)} of {cov.iso3.nunique()} requested countries. The raw source contained {s['external_grid']} annual rows, a different denominator. {b.NAMES[best]} led on MAE ({q.loc[best,'mae']:.4f} pp); {b.NAMES[bestr]} led on RMSE ({q.loc[bestr,'rmse']:.4f} pp). Drift reduced MAE by {reduction:.2f}% relative to persistence. The primary fixed ridge minus drift MAE difference was {ridge.mae-drift.mae:.4f} pp. Same provider; retrospective geographic transfer, not an independent measurement or real-time deployment."
    raw=raw.replace('### External transfer status\n\n','### External transfer results\n\n'+ext_desc+'\n\n'+f"Conditional paired 95% resampling intervals for the prespecified contrast (pp): {uncertainty}. These intervals are conditional on the fitted predictions, not formal significance claims or a full training-refit bootstrap. Omitted-training-country ridge refits ranged from {refit.refitted_ridge_mae.min():.4f} to {refit.refitted_ridge_mae.max():.4f} pp.\n\nCountries with no eligible evaluation cells: "+', '.join(b.COUNTRIES.get(z,z) for z in excluded)+'. Missingness is not imputed.\n\n',1)
    raw=raw.replace('eligible Pacific country-years from 325 requested records','eligible Pacific country-years; the raw source contains 325 requested annual records')
    raw=raw.replace('External geographic testing should be evaluated exactly as registered in the local protocol without tuning on Pacific outcomes.','External geographic testing was executed under the local locked protocol, without tuning on Pacific outcomes; it was not third-party preregistered.')
    # Explicitly extend abstract and conclusions via stable section markers.
    marker='## 1. Introduction'
    if marker not in raw:raise ValueError('Abstract marker changed')
    raw=raw.replace(marker,f"External geographical evaluation: {ext_desc}\n\n"+marker,1)
    marker='## 9. Conclusion'
    if marker in raw:
        # Section naming may differ; append result immediately after heading.
        i=raw.index('\n',raw.index(marker))
        raw=raw[:i+1]+'\n'+ext_desc+'\n'+raw[i+1:]
    else:
        # Stable conclusion results sentence produced by R8 builder.
        phrase='The appropriate conclusion is bounded to the tested data and use case.'
        if phrase not in raw:raise ValueError('Conclusion marker changed')
        raw=raw.replace(phrase, ext_desc+' '+phrase,1)
    (docs/'Bridgewell_R8_Conference_Manuscript.md').write_text(raw,encoding='utf8')
    (docs/'research-paper.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>R8.1 conference review manuscript</title><style>{b.STYLE}</style></head><body><header><small>RESEARCH REVIEW DRAFT</small><h1>Conference manuscript · R8.1</h1><nav><a href="dashboard.html">Interactive observatory</a><a href="Bridgewell_R8_Conference_Manuscript.pdf">PDF</a></nav></header><main><article class="paper">{b.html_from_md(raw)}</article></main></body></html>',encoding='utf8')
    b.pdf_from_md(raw,docs)
    b.dashboard(p,m,u,c,s,docs)
    path=docs/'dashboard.html';page=path.read_text(encoding='utf8')
    page=page.replace('Bridgewell Research Observatory | R8','Bridgewell Research Observatory | R8.1')
    page=page.replace('R8 draft review','R8.1 draft review')
    page=page.replace('<section><h2>Explore model performance</h2>',f'<section><h2>Pacific transfer results</h2><div class="kpis"><div class="kpi">Eligible Pacific country-years<strong>{int(drift.n)}/{len(cov)}</strong></div><div class="kpi">Pacific countries represented<strong>{len(included)}/{cov.iso3.nunique()}</strong></div><div class="kpi">Drift MAE<strong>{drift.mae:.3f} pp</strong></div><div class="kpi">MAE reduction vs persistence<strong>{reduction:.1f}%</strong></div></div><p>{b.esc(ext_desc)}</p><p class="muted">Unscored countries: {b.esc(", ".join(b.COUNTRIES.get(z,z) for z in excluded))}. The detailed country-year coverage chart includes all requested countries.</p><p><a href="../../02_Digital_Inclusion/R8_1/results/metrics.csv">Download research tables from GitHub</a></p></section><section><h2>Explore model performance</h2>')
    # GitHub Pages serves docs only; avoid a dead repository-relative URL.
    page=page.replace('../../02_Digital_Inclusion/R8_1/results/metrics.csv','https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/tree/main/02_Digital_Inclusion/R8_1/results')
    path.write_text(page,encoding='utf8')
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for x in ('repo','results','docs'):a.add_argument('--'+x,type=Path,required=True)
    v=a.parse_args();main(v.repo.resolve(),v.results.resolve(),v.docs.resolve())
