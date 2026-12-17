"""Bridgewell Advisory v0.2 exploratory retrieval benchmark; standard library only."""
import argparse
import csv
import hashlib
import json
import math
import re
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from assistant import retrieve, tokens

P2, P3 = 'procurement.md:2', 'procurement.md:3'
G2, G3 = 'ai_governance.md:2', 'ai_governance.md:3'
R2, R3 = 'reporting.md:2', 'reporting.md:3'
# Author-assigned labels, frozen in this script; not independent validation.
CASES = [
 ('What procurement approvals and quotations are required?', [P2,P3]),
 ('What must be documented before a purchase commitment?', [P2]),
 ('Who approves procurement requests before buying?', [P2]),
 ('How many written quotations are required above USD 5000?', [P3]),
 ('Who approves a documented exception to the quotation rule?', [P3]),
 ('What procurement justification and estimated cost are needed?', [P2]),
 ('What are the requirements for responsible AI governance and human oversight?', [G2,G3]),
 ('Who must review AI-generated material before publication?', [G2]),
 ('Can confidential documents be uploaded to unapproved services?', [G2]),
 ('What must automation proposals identify?', [G3]),
 ('What are the access restrictions and failure handling requirements?', [G3]),
 ('What safeguards apply to personal information and automation audit requirements?', [G2,G3]),
 ('What should monthly project reports include?', [R2]),
 ('How are expenditure risks and milestones reported?', [R2]),
 ('Who checks draft reports before submission?', [R3]),
 ('Why must source records be retained?', [R3]),
 ('What should monthly reports contain and who checks drafts?', [R2,R3]),
 ('Which requirements cover planned activities for the next month?', [R2]),
 ('zebra astrophysics', []),
 ('What is the annual leave entitlement?', []),
 ('What is the procurement manager salary?', []),
 ('What is the retention period in years for source records?', []),
 ('Which encryption algorithm is mandatory for confidential documents?', []),
 ('What is the exact deadline date for monthly project reports?', []),
]
K = 3
COVERAGE = 0.5  # illustrative predeclared filter, not calibrated


def corpus(directory):
    out=[]
    for p in sorted(directory.glob('*.md')):
        for i, text in enumerate(re.split(r'\n\s*\n',p.read_text(encoding='utf-8')),1):
            text=text.strip()
            if text and not text.startswith('#'):
                out.append((f'{p.name}:{i}',Counter(tokens(text))))
    return out


def bm25(question, passages, filtered=False):
    q=set(tokens(question))
    if not q or not passages:
        return []
    n=len(passages)
    avg=statistics.mean(sum(t.values()) for _,t in passages)
    df=Counter(t for _,terms in passages for t in terms)
    scored=[]
    for ident,terms in passages:
        overlap=q.intersection(terms)
        if not overlap or (filtered and len(overlap)/len(q)<COVERAGE):
            continue
        score=0.0
        for t in overlap:
            f=terms[t]
            idf=math.log(1+(n-df[t]+0.5)/(df[t]+0.5))
            score+=idf*f*2.5/(f+1.5*(0.25+0.75*sum(terms.values())/avg))
        scored.append((score,ident))
    return [ident for _,ident in sorted(scored,key=lambda x:(-x[0],x[1]))[:K]]


def evaluate(name, search):
    rows=[]
    for i,(question,labels) in enumerate(CASES,1):
        start=time.perf_counter()
        hits=search(question)
        elapsed=(time.perf_counter()-start)*1000
        expected=set(labels)
        tp=len(expected.intersection(hits))
        precision=tp/len(hits) if hits else 0.0
        recall=tp/len(expected) if expected else None
        rr=next((1/j for j,h in enumerate(hits,1) if h in expected),0.0)
        rows.append(dict(method=name,case=i,question=question,expected=';'.join(labels),retrieved=';'.join(hits),precision_returned=precision,precision_at_3=tp/K,recall_at_3=recall,reciprocal_rank=rr,answerable=bool(expected),abstained=not hits,latency_ms=elapsed))
    pos=[r for r in rows if r['answerable']]
    neg=[r for r in rows if not r['answerable']]
    mean=lambda key,rs:statistics.mean(r[key] for r in rs)
    p=mean('precision_returned',pos); r=mean('recall_at_3',pos)
    return rows,dict(method=name,precision_returned=p,precision_at_3=mean('precision_at_3',pos),recall_at_3=r,mrr_at_3=mean('reciprocal_rank',pos),f1_of_macro_precision_recall=2*p*r/(p+r) if p+r else 0,unsupported_abstention=mean('abstained',neg),answerable_abstention=mean('abstained',pos),mean_latency_ms=mean('latency_ms',rows))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=ROOT/'01_Enterprise_AI'/'benchmark_v02')
    args=parser.parse_args()
    docs=ROOT/'samples'
    passages=corpus(docs)
    assert len(passages)==6 and {i for i,_ in passages}=={P2,P3,G2,G3,R2,R3}, 'Unexpected corpus'
    assert len(CASES)==24 and sum(bool(x) for _,x in CASES)==18
    assert all(set(x)<={i for i,_ in passages} for _,x in CASES)
    methods={
       'v0.1 lexical':lambda q:[f"{h['source']}:{h['paragraph']}" for h in retrieve(q,docs,limit=K)],
       'BM25':lambda q:bm25(q,passages),
       'BM25 coverage':lambda q:bm25(q,passages,True),
    }
    rows=[]; summary=[]
    for name,search in methods.items():
        detail,metrics=evaluate(name,search)
        rows.extend(detail);summary.append(metrics)
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'query_results.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    evidence={'cases':24,'answerable':18,'unsupported':6,'passages':6,'k':K,'coverage_threshold':COVERAGE,'python':sys.version.split()[0],'sha256':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'assistant.py',Path(__file__).resolve(),*sorted(docs.glob('*.md'))]},'metrics':summary}
    (args.out/'summary.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
    lines=['# Bridgewell Advisory: v0.2 exploratory retrieval benchmark','','24 author-labeled questions (18 answerable, 6 unsupported); 6 synthetic passages; top 3.','','| Method | Returned precision | P@3 | Recall@3 | MRR@3 | Unsupported abstention | Answerable abstention |','|---|---:|---:|---:|---:|---:|---:|']
    for s in summary:
        lines.append('| '+s['method']+' | '+' | '.join(f'{s[k]:.1%}' for k in ['precision_returned','precision_at_3','recall_at_3','mrr_at_3','unsupported_abstention','answerable_abstention'])+' |')
    lines+=['','Metrics are macro-averaged over answerable questions except unsupported abstention, which is averaged over unsupported questions. Returned precision is zero for an empty result; P@3 divides by 3. An unsupported query is counted as abstained only when no passages return. MRR measures the reciprocal rank of the first relevant passage. F1 in JSON is the harmonic mean of macro returned precision and recall.','', 'BM25 uses k1=1.5, b=0.75; the coverage variant requires at least half the distinct normalized query tokens in each returned passage. This threshold is illustrative, not calibrated.','', 'Latency is informational: the baseline reads files each query while BM25 uses an in-memory corpus, so timings are not a controlled speed comparison.','', '## Limitations','', 'Small fictional corpus; author-assigned labels; no independent held-out corpus; some unsupported queries share vocabulary with relevant policies. No claim of production accuracy or generative AI performance. Retrieval of a passage does not establish that it answers the question. No runtime code was changed.','', 'See query_results.csv for each query and summary.json for source hashes and complete metrics.','']
    (args.out/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
    print('\n'.join(lines))
    print('BENCHMARK COMPLETE:',args.out)

if __name__=='__main__':
    main()
