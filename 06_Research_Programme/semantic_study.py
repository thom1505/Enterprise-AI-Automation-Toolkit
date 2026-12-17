"""R2b exploratory semantic/hybrid retrieval; never score reserved queries."""
import argparse, csv, hashlib, json, math, platform, statistics, sys
from collections import Counter
from pathlib import Path
import numpy as np
import run_research as r

K=3
DIMS=8
POOL=10
RRF_K=60
LSA_MIN=.20
DENSE_MIN=.35  # illustrative, not calibrated; optional pretrained model
EPS=1e-9

def norm(a):
    a=np.asarray(a,dtype=float)
    d=np.linalg.norm(a,axis=-1,keepdims=True)
    return np.divide(a,d,out=np.zeros_like(a),where=d>EPS)

def rank(ids,scores,threshold=0.0):
    if len(ids)!=len(scores) or not np.all(np.isfinite(scores)):
        raise ValueError('Invalid scores')
    return [i for s,i in sorted(((round(float(s),8),i) for i,s in zip(ids,scores) if s>max(EPS,threshold)),key=lambda z:(-z[0],z[1]))]

def chargrams(text):
    return [w[i:i+n] for w in r.tokens(text) for n in (3,4,5) for i in range(len(w)-n+1)]

class VectorIndex:
    def __init__(self, texts, tokenize):
        self.tokenize=tokenize
        counts=[Counter(tokenize(t)) for t in texts]
        df=Counter(w for c in counts for w in c)
        self.vocab={w:i for i,w in enumerate(sorted(df))}
        self.idf=np.array([1+math.log((1+len(texts))/(1+df[w])) for w in self.vocab])
        self.docs=norm(np.stack([self.encode_count(c) for c in counts]))
    def encode_count(self,c):
        x=np.zeros(len(self.vocab))
        for w,f in c.items():
            if w in self.vocab: x[self.vocab[w]]=1+math.log(f)
        return x*self.idf
    def encode(self,q): return norm(self.encode_count(Counter(self.tokenize(q))))

class Index:
    def __init__(self, corpus):
        self.ids=[p['id'] for p in corpus]; texts=[p['text'] for p in corpus]
        self.counts=[Counter(r.tokens(t)) for t in texts]
        self.df=Counter(w for c in self.counts for w in c)
        self.avg=statistics.mean(sum(c.values()) for c in self.counts)
        self.word=VectorIndex(texts,r.tokens); self.char=VectorIndex(texts,chargrams)
        _,s,v=np.linalg.svd(self.word.docs,full_matrices=False)
        self.dims=min(DIMS,int(np.sum(s>EPS)))
        if self.dims==0: raise ValueError('Empty latent space')
        self.basis=v[:self.dims].T
        self.latent=norm(self.word.docs@self.basis)
    def bm25(self,q,coverage=0):
        q=set(r.tokens(q)); n=len(self.ids);scores=[]
        for terms in self.counts:
            overlap=q.intersection(terms)
            if not overlap or len(overlap)/len(q)<coverage: scores.append(0.0);continue
            scores.append(sum(math.log(1+(n-self.df[t]+.5)/(self.df[t]+.5))*terms[t]*2.5/(terms[t]+1.5*(.25+.75*sum(terms.values())/self.avg)) for t in sorted(overlap)))
        return rank(self.ids,scores)
    def tfidf(self,q,character=False):
        v=self.char if character else self.word
        return rank(self.ids,v.docs@v.encode(q))
    def lsa(self,q,threshold=0):
        return rank(self.ids,self.latent@norm(self.word.encode(q)@self.basis),threshold)

def fuse(*rankings):
    s=Counter()
    for ranking in rankings:
        for i,ident in enumerate(ranking[:POOL],1): s[ident]+=1/(RRF_K+i)
    return sorted(s,key=lambda ident:(-round(s[ident],12),ident))

def score(corpus,questions,model=None):
    r.validate(corpus,questions)
    dev=[q for q in questions if q['split']=='development']
    assert len(dev)==25 and sum(bool(q['relevant']) for q in dev)==15
    ix=Index(corpus)
    methods={
        'BM25':lambda q:ix.bm25(q),
        'BM25 coverage 0.5':lambda q:ix.bm25(q,.5),
        'Word TF-IDF':lambda q:ix.tfidf(q),
        'Character TF-IDF':lambda q:ix.tfidf(q,True),
        'LSA-8':lambda q:ix.lsa(q),
        'LSA-8 gated 0.20':lambda q:ix.lsa(q,LSA_MIN),
        'Hybrid BM25+LSA':lambda q:fuse(ix.bm25(q),ix.lsa(q,LSA_MIN)),
        'Hybrid BM25+char':lambda q:fuse(ix.bm25(q),ix.tfidf(q,True)),
    }
    if model is not None:
        # Only corpus passages and development queries are encoded.
        from sentence_transformers import SentenceTransformer
        encoder=SentenceTransformer(str(model),device='cpu',local_files_only=True,trust_remote_code=False)
        docs=encoder.encode([p['text'] for p in corpus],normalize_embeddings=True,show_progress_bar=False)
        qs=encoder.encode([q['question'] for q in dev],normalize_embeddings=True,show_progress_bar=False)
        similarities={q['question']:docs@v for q,v in zip(dev,qs)}
        methods.update({'Pretrained dense forced':lambda q:[i for _,i in sorted(zip(-similarities[q],ix.ids))],
                        'Pretrained dense gated 0.35':lambda q:rank(ix.ids,similarities[q],DENSE_MIN),
                        'Hybrid BM25+dense':lambda q:fuse(ix.bm25(q),rank(ix.ids,similarities[q],DENSE_MIN))})
    rows=[];summary=[]
    for name,fn in methods.items():
        group=[]
        for q in dev:
            hits=fn(q['question'])[:K]; gold=set(q['relevant']);tp=len(gold.intersection(hits))
            group.append(dict(method=name,question_id=q['id'],domain=q['domain'],answerable=bool(gold),retrieved=';'.join(hits),relevant=';'.join(q['relevant']),returned_precision=tp/len(hits) if hits else 0.,precision_at_3=tp/K,recall_at_3=tp/len(gold) if gold else None,mrr_at_3=next((1/i for i,h in enumerate(hits,1) if h in gold),0.),abstained=not hits))
        pos=[x for x in group if x['answerable']];neg=[x for x in group if not x['answerable']]
        m=lambda key,rs:statistics.mean(x[key] for x in rs)
        summary.append(dict(method=name,returned_precision=m('returned_precision',pos),precision_at_3=m('precision_at_3',pos),recall_at_3=m('recall_at_3',pos),mrr_at_3=m('mrr_at_3',pos),unsupported_abstention=m('abstained',neg),answerable_abstention=m('abstained',pos),answerable_count=len(pos),unsupported_count=len(neg)))
        rows.extend(group)
    return rows,summary

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--model-dir',type=Path);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    if a.model_dir is not None and not a.model_dir.is_dir():raise ValueError('Local model directory required')
    corpus=r.load('corpus.json');questions=r.load('questions.json');rows,s=score(corpus,questions,a.model_dir)
    a.out.mkdir(parents=True)
    with (a.out/'query_results.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result=dict(status='EXPLORATORY_DEVELOPMENT_ONLY',python=platform.python_version(),numpy=np.__version__,passages=len(corpus),development_questions=25,reserved_unscored=sum(q['split']=='reserved' for q in questions),evaluations=len(rows),parameters=dict(k=K,latent_dimensions=DIMS,lsa_gate=LSA_MIN,dense_gate=DENSE_MIN,rrf_k=RRF_K,candidate_pool=POOL),pretrained_model_executed=a.model_dir is not None,metrics=s,sha256={str(f.relative_to(r.ROOT)).replace('\\','/'):r.digest(f) for f in [r.ROOT/'assistant.py',r.HERE/'run_research.py',Path(__file__).resolve(),r.HERE/'corpus.json',r.HERE/'questions.json']})
    if a.model_dir is not None:
        import importlib.metadata as md
        result['model_sha256']={str(f.relative_to(a.model_dir)).replace('\\','/'):r.digest(f) for f in sorted(a.model_dir.rglob('*')) if f.is_file()}
        result['model_packages']={n:md.version(n) for n in ['sentence-transformers','transformers','torch']}
    (a.out/'summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    lines=['# R2b | Lexical, latent-semantic and hybrid retrieval','','32 synthetic passages; 25 development questions (15 answerable, 10 unsupported). 15 reserved author-draft questions unscored. '+str(len(rows))+' repeated query-method evaluations, not independent observations.','','| Method | Returned precision | P@3 | Recall@3 | MRR@3 | Unsupported abstention | Answerable abstention |','|---|---:|---:|---:|---:|---:|---:|']
    for x in s:lines.append('| '+x['method']+' | '+' | '.join(f'{x[k]:.1%}' for k in ['returned_precision','precision_at_3','recall_at_3','mrr_at_3','unsupported_abstention','answerable_abstention'])+' |')
    lines+=['','## Method and limitations','','Word TF-IDF uses sublinear term frequency, smoothed IDF and cosine normalization. Character TF-IDF uses within-token 3–5 character n-grams. LSA projects normalized word TF-IDF into eight corpus-derived SVD dimensions; it is not a pretrained language model. RRF fuses top-ten candidates with rank constant 60. Gates 0.20 (LSA) and 0.35 (optional dense) are illustrative, not calibrated. All return at most three passages. Empty returned precision is zero. All metrics use the R1 author-assigned evidence labels; unsupported abstention measures empty results, not correct factual generation. No threshold or method is adopted.','', 'Pretrained model executed: '+str(a.model_dir is not None)+'. No reserved query was embedded or scored. All passages are indexed; the split is by query domain, not unseen documents. Small fictional corpus and shared author labels preclude confirmatory inference or claims of deployment effectiveness. No LLM generation or real user performance tested.','']
    (a.out/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8');print('\n'.join(lines))
if __name__=='__main__':main()
