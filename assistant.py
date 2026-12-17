"""Local, deterministic knowledge-retrieval and review prototype."""
import argparse
import hashlib
import json
import math
import re
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOP = set('a an the is are was were to of for in on and or how what when who which can do does i me my with by please about'.split())

def tokens(text):
    result = []
    for t in re.findall(r'[a-z0-9]+', text.lower()):
        if t in STOP:
            continue
        # Minimal plural normalization, not semantic search.
        if len(t) > 4 and t.endswith('s') and not t.endswith(('ss', 'us', 'is')):
            t = t[:-1]
        result.append(t)
    return result

def retrieve(question, directory, limit=3):
    q = set(tokens(question))
    if not q:
        return []
    passages = []
    for path in sorted(Path(directory).glob('*.md')):
        content = path.read_bytes()
        raw = content.decode('utf-8')
        for i, paragraph in enumerate(re.split(r'\n\s*\n', raw), 1):
            paragraph = paragraph.strip()
            if paragraph and not paragraph.startswith('#'):
                passages.append((path.name, i, paragraph, Counter(tokens(paragraph)), hashlib.sha256(content).hexdigest()))
    df = Counter(t for _,_,_,terms,_ in passages for t in terms)
    ranked = []
    for name,i,paragraph,terms,digest in passages:
        overlap = q.intersection(terms)
        if not overlap:
            continue
        score = sum((1+math.log(terms[t])) * (1+math.log((len(passages)+1)/(df[t]+1))) for t in overlap) / math.sqrt(sum(terms.values()))
        ranked.append(dict(source=name, paragraph=i, excerpt=paragraph, score=round(score,6), source_sha256=digest))
    return sorted(ranked, key=lambda r: (-r['score'],r['source'],r['paragraph']))[:limit]

def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('CREATE TABLE IF NOT EXISTS drafts (id INTEGER PRIMARY KEY, question TEXT NOT NULL, evidence TEXT NOT NULL, status TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, draft_id INTEGER NOT NULL, action TEXT NOT NULL, at_utc TEXT NOT NULL)')
    return db

def event(db, ident, action):
    db.execute('INSERT INTO events(draft_id,action,at_utc) VALUES(?,?,?)',(ident,action,datetime.now(timezone.utc).isoformat()))

def create_draft(db, question, evidence):
    if not evidence:
        return None
    with db:
        cur = db.execute('INSERT INTO drafts(question,evidence,status) VALUES(?,?,?)',(question,json.dumps(evidence),'PENDING'))
        ident = cur.lastrowid
        event(db,ident,'DRAFT_CREATED')
    return ident

def review(db, ident, decision):
    if decision not in ('APPROVED','REJECTED'):
        raise ValueError('Invalid decision')
    with db:
        cur = db.execute("UPDATE drafts SET status=? WHERE id=? AND status='PENDING'",(decision,ident))
        if cur.rowcount != 1:
            raise ValueError('Draft does not exist or is no longer pending')
        event(db,ident,decision)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--docs',type=Path,default=ROOT/'samples')
    parser.add_argument('--db',type=Path,default=ROOT/'runtime'/'review.sqlite3')
    sub = parser.add_subparsers(dest='command',required=True)
    ask = sub.add_parser('ask'); ask.add_argument('question')
    rev = sub.add_parser('review'); rev.add_argument('id',type=int); rev.add_argument('decision',choices=['approve','reject'])
    sub.add_parser('audit')
    args = parser.parse_args()
    args.db.parent.mkdir(parents=True,exist_ok=True)
    with connect(args.db) as db:
        if args.command=='ask':
            evidence=retrieve(args.question,args.docs)
            if not evidence:
                print('No matching evidence. No draft created.'); return
            ident=create_draft(db,args.question,evidence)
            print(f'Draft {ident} — PENDING HUMAN REVIEW. Retrieved excerpts, not a verified answer.')
            for r in evidence:
                print(f"\n[{r['source']} paragraph {r['paragraph']}]\n{r['excerpt']}")
        elif args.command=='review':
            review(db,args.id,{'approve':'APPROVED','reject':'REJECTED'}[args.decision]); print('Review recorded locally; nothing sent or published.')
        else:
            print(json.dumps([dict(row) for row in db.execute('SELECT * FROM events ORDER BY id')],indent=2))

if __name__=='__main__':
    main()
