"""R2a exploratory development-only threshold sensitivity; no model selection."""
import argparse,csv,json,statistics,hashlib
from collections import Counter
from pathlib import Path
import run_research as r

THRESHOLDS=tuple(i/10 for i in range(11))

def study(corpus, questions):
    r.validate(corpus,questions)
    dev=[q for q in questions if q['split']=='development']
    index=[(p['id'],Counter(r.tokens(p['text']))) for p in corpus]
    rows=[]; summary=[]
    for threshold in THRESHOLDS:
        group=[]
        for q in dev:
            hits=r.bm25(q['question'],index,threshold)
            gold=set(q['relevant']); tp=len(gold.intersection(hits))
            group.append(dict(threshold=threshold,question_id=q['id'],domain=q['domain'],answerable=bool(gold),retrieved=';'.join(hits),relevant=';'.join(q['relevant']),returned_precision=tp/len(hits) if hits else 0.0,recall=tp/len(gold) if gold else None,abstained=not hits))
        pos=[x for x in group if x['answerable']]; neg=[x for x in group if not x['answerable']]
        summary.append(dict(threshold=threshold,returned_precision=statistics.mean(x['returned_precision'] for x in pos),recall=statistics.mean(x['recall'] for x in pos),unsupported_abstention=statistics.mean(x['abstained'] for x in neg),answerable_abstention=statistics.mean(x['abstained'] for x in pos),answerable_count=len(pos),unsupported_count=len(neg),unsupported_abstained=sum(x['abstained'] for x in neg),answerable_abstained=sum(x['abstained'] for x in pos)))
        rows+=group
    return rows,summary

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    if a.out.exists(): raise FileExistsError(a.out)
    corpus=r.load('corpus.json'); questions=r.load('questions.json');rows,s=study(corpus,questions)
    a.out.mkdir(parents=True)
    with (a.out/'threshold_queries.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(status='EXPLORATORY_DEVELOPMENT_ONLY',passages=len(corpus),reserved_unscored=sum(x['split']=='reserved' for x in questions),evaluations=len(rows),thresholds=s,sha256={str(f.relative_to(r.ROOT)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in [r.ROOT/'assistant.py',r.HERE/'run_research.py',r.HERE/'threshold_study.py',r.HERE/'corpus.json',r.HERE/'questions.json']})
    (a.out/'threshold_summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    lines=['# R2a | BM25 coverage threshold sensitivity','','25 development questions (15 answerable, 10 unsupported); 32 synthetic passages; 11 thresholds; 275 correlated query-method evaluations. 15 reserved queries unscored.','','| Threshold | Returned precision | Recall@3 | Unsupported abstention | Answerable abstention |','|---:|---:|---:|---:|---:|']
    for x in s: lines.append('| '+f"{x['threshold']:.1f}"+' | '+' | '.join(f'{x[k]:.1%}' for k in ['returned_precision','recall','unsupported_abstention','answerable_abstention'])+' |')
    lines+=['','No threshold is selected. The same development questions are reused across all settings, so 275 evaluations are not 275 independent samples. Coverage is the fraction of distinct normalized query tokens present in each passage. A zero threshold still requires lexical overlap. Empty precision is zero. Recall uses author-assigned sufficient-evidence labels; no claim of exhaustive relevance. No LLM, independent labels, field data or confirmatory inference.','','Next: acquire independently authored and sealed test cases, compare semantic/hybrid methods, document threshold decision before opening test labels.']
    (a.out/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');print('\n'.join(lines))
if __name__=='__main__':main()
