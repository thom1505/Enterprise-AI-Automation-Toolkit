"""Bridgewell research pilot. Synthetic inputs only; reserved questions are not scored."""
import argparse, csv, hashlib, json, math, statistics, sys, tempfile
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from assistant import retrieve, tokens

def load(name): return json.loads((HERE/name).read_text(encoding='utf-8'))
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pct(n,d):
    if d<=0 or not 0<=n<=d: raise ValueError('Invalid numerator/denominator')
    return n/d

def validate(corpus,questions):
    ids={p['id'] for p in corpus}
    if len(ids)!=len(corpus) or len({q['id'] for q in questions})!=len(questions): raise ValueError('Duplicate IDs')
    if len({q['question'].casefold().strip() for q in questions})!=len(questions): raise ValueError('Duplicate questions')
    splits={s:{q['domain'] for q in questions if q['split']==s} for s in ('development','reserved')}
    if not all(splits.values()) or splits['development']&splits['reserved']: raise ValueError('Domain split overlap or empty split')
    for q in questions:
        if q['split'] not in splits or not set(q['relevant'])<=ids or len(set(q['relevant']))!=len(q['relevant']): raise ValueError('Invalid label or split')
        if any(not i.startswith(q['domain']+'.md:') for i in q['relevant']): raise ValueError('Unexpected cross-domain label')

def bm25(question,passages,coverage=None):
    q=set(tokens(question)); n=len(passages)
    if not q: return []
    avg=statistics.mean(sum(t.values()) for _,t in passages); df=Counter(t for _,terms in passages for t in terms)
    scores=[]
    for ident,terms in passages:
        overlap=q.intersection(terms)
        if not overlap or coverage is not None and len(overlap)/len(q)<coverage: continue
        score=sum(math.log(1+(n-df[t]+0.5)/(df[t]+0.5))*terms[t]*2.5/(terms[t]+1.5*(.25+.75*sum(terms.values())/avg)) for t in overlap)
        scores.append((score,ident))
    return [i for _,i in sorted(scores,key=lambda x:(-x[0],x[1]))[:3]]

def evaluate(corpus,questions):
    validate(corpus,questions)
    dev=[q for q in questions if q['split']=='development']
    rows=[]; metrics=[]
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        for domain in sorted({p['domain'] for p in corpus}):
            pp=sorted([p for p in corpus if p['domain']==domain],key=lambda p:int(p['id'].rsplit(':',1)[1]))
            (d/(domain+'.md')).write_text('# Synthetic '+domain+'\n\n'+'\n\n'.join(p['text'] for p in pp)+'\n',encoding='utf-8')
        index=[(p['id'],Counter(tokens(p['text']))) for p in corpus]
        methods={'lexical':lambda q:[f"{r['source']}:{r['paragraph']}" for r in retrieve(q,d,limit=3)],'BM25':lambda q:bm25(q,index),'BM25 coverage 0.5':lambda q:bm25(q,index,.5)}
        for method,fn in methods.items():
            mrows=[]
            for q in dev:
                hits=fn(q['question']); gold=set(q['relevant']); tp=len(gold.intersection(hits))
                mrows.append(dict(method=method,question_id=q['id'],domain=q['domain'],answerable=bool(gold),relevant=';'.join(q['relevant']),retrieved=';'.join(hits),precision=tp/len(hits) if hits else 0,precision_at_3=tp/3,recall=tp/len(gold) if gold else None,mrr=next((1/i for i,h in enumerate(hits,1) if h in gold),0),abstained=not hits))
            pos=[r for r in mrows if r['answerable']];neg=[r for r in mrows if not r['answerable']]
            metrics.append(dict(method=method,returned_precision=statistics.mean(r['precision'] for r in pos),precision_at_3=statistics.mean(r['precision_at_3'] for r in pos),recall_at_3=statistics.mean(r['recall'] for r in pos),mrr_at_3=statistics.mean(r['mrr'] for r in pos),unsupported_abstention=statistics.mean(r['abstained'] for r in neg),answerable_abstention=statistics.mean(r['abstained'] for r in pos)))
            rows.extend(mrows)
    return rows,metrics

def inclusion(data):
    out=[]
    for r in data:
        n=r['surveyed']; device=pct(r['device'],n); connected=pct(r['connected'],n)
        out.append(dict(area=r['area'],suppressed=n<5,surveyed=n if n>=5 else None,device_rate=device if n>=5 else None,connectivity_rate=connected if n>=5 else None,device_connectivity_gap=device-connected if n>=5 else None))
    return out

def cyber(data):
    out=[]
    for r in data:
        if not 0<r['paired']<=r['enrolled'] or r['mentor_sessions']<0: raise ValueError('Invalid cohort')
        pre=pct(r['pre_sum'],100*r['paired'])*100; post=pct(r['post_sum'],100*r['paired'])*100
        out.append(dict(cohort=r['cohort'],enrolled=r['enrolled'],completion_rate=pct(r['completed'],r['enrolled']),paired_assessment_rate=pct(r['paired'],r['enrolled']),mean_pre=pre,mean_post=post,mean_change_points=post-pre,mentor_sessions=r['mentor_sessions']))
    return out

def innovation(data):
    nodes=data['nodes']; adj={n['id']:set() for n in nodes}
    if len(adj)!=len(nodes): raise ValueError('Duplicate node')
    edges=set()
    for a,b in data['edges']:
        if a not in adj or b not in adj or a==b: raise ValueError('Invalid edge')
        e=tuple(sorted((a,b)))
        if e in edges: raise ValueError('Duplicate edge')
        edges.add(e); adj[a].add(b);adj[b].add(a)
    return dict(groups=sorted({n['group'] for n in nodes}),nodes=len(nodes),edges=len(edges),degree={k:len(v) for k,v in adj.items()},isolates=sorted(k for k,v in adj.items() if not v),density=2*len(edges)/(len(nodes)*(len(nodes)-1)))

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
    if args.out.exists(): raise FileExistsError('Output exists; choose a new directory')
    c=load('corpus.json');q=load('questions.json');p=load('pilot_inputs.json')
    rows,m=evaluate(c,q)
    summary=dict(status='EXPLORATORY_SYNTHETIC_DEVELOPMENT_ONLY',passages=len(c),development=sum(x['split']=='development' for x in q),reserved_unscored=sum(x['split']=='reserved' for x in q),evaluations=len(rows),metrics=m,pilots=dict(inclusion=inclusion(p['inclusion']),cyber=cyber(p['cyber']),innovation=innovation(p['innovation'])),input_sha256={f.name:digest(f) for f in [HERE/'corpus.json',HERE/'questions.json',HERE/'pilot_inputs.json',HERE/'run_research.py',ROOT/'assistant.py']})
    args.out.mkdir(parents=True)
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    with (args.out/'query_results.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    lines=['# Bridgewell research pilot — development results','','Synthetic corpus and author-assigned labels. Reserved domains not scored. No independent validation.','',f"{len(c)} passages; {summary['development']} development questions; {summary['reserved_unscored']} reserved questions; {len(rows)} evaluations.",'','| Method | Returned precision | P@3 | Recall@3 | MRR@3 | Unsupported abstention | Answerable abstention |','|---|---:|---:|---:|---:|---:|---:|']
    for s in m: lines.append('| '+s['method']+' | '+' | '.join(f'{s[k]:.1%}' for k in ['returned_precision','precision_at_3','recall_at_3','mrr_at_3','unsupported_abstention','answerable_abstention'])+' |')
    lines+=['','Macro metrics on answerable questions except unsupported abstention. Empty returned precision is zero. Labels are sufficient-evidence references, not an exhaustive independent relevance judgment. No threshold tuning or reserved evaluation performed.','','## Other pilot computations','','| Area | Device | Connectivity |','|---|---:|---:|']
    for r in summary['pilots']['inclusion']: lines.append(f"| {r['area']} | {'suppressed' if r['suppressed'] else format(r['device_rate'],'.1%')} | {'suppressed' if r['suppressed'] else format(r['connectivity_rate'],'.1%')} |")
    lines+=['','| Cyber cohort | Completion | Paired coverage | Mean score change (points) |','|---|---:|---:|---:|']
    for r in summary['pilots']['cyber']:lines.append(f"| {r['cohort']} | {r['completion_rate']:.1%} | {r['paired_assessment_rate']:.1%} | {r['mean_change_points']:.1f} |")
    i=summary['pilots']['innovation'];lines+=['',f"Innovation mapping: {i['nodes']} fictional nodes, {i['edges']} undirected ties, density {i['density']:.3f}; isolated nodes: {', '.join(i['isolates']) or 'none'}.",'','Pilot figures are fabricated input examples, not empirical results about any country, client, training participant or programme. Computational outputs are reproducible calculations only. No actual agent, consultation, training, country profile, or impact evaluation has been delivered.','']
    (args.out/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
    print('\n'.join(lines))
if __name__=='__main__':main()
