"""R3b. Local deterministic, approval-controlled workflow demonstrator. No network/tools external to SQLite."""
import argparse, hashlib, json, sqlite3
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent

def canonical(v): return json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(',',':'))
def digest(v): return hashlib.sha256(canonical(v).encode()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def connect(path):
    db=sqlite3.connect(path, timeout=10)
    db.row_factory=sqlite3.Row
    db.executescript('''CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, brief TEXT NOT NULL, draft TEXT NOT NULL, hash TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('PENDING','APPROVED','REJECTED','RELEASED')), reviewer TEXT);
    CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, job_id TEXT NOT NULL, event TEXT NOT NULL, actor TEXT NOT NULL, ts TEXT NOT NULL, details TEXT NOT NULL, prev TEXT NOT NULL, hash TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS released(job_id TEXT PRIMARY KEY, payload TEXT NOT NULL);''')
    return db

def event(db,job,kind,actor,details):
    prev=db.execute('SELECT hash FROM events ORDER BY seq DESC LIMIT 1').fetchone()
    seq=db.execute('SELECT COALESCE(MAX(seq),0)+1 FROM events').fetchone()[0]
    data=dict(seq=seq,job_id=job,event=kind,actor=actor,ts=now(),details=canonical(details),prev=prev[0] if prev else 'GENESIS')
    db.execute('INSERT INTO events VALUES (:seq,:job_id,:event,:actor,:ts,:details,:prev,:hash)',dict(data,hash=digest(data)))

def verify(db):
    prev='GENESIS'; expected=1
    for row in db.execute('SELECT * FROM events ORDER BY seq'):
        d=dict(row); h=d.pop('hash')
        if d['seq']!=expected or d['prev']!=prev or digest(d)!=h: raise ValueError('Audit chain failed')
        prev=h; expected+=1
    for j in db.execute('SELECT * FROM jobs'):
        if digest(json.loads(j['draft']))!=j['hash']: raise ValueError('Draft integrity failed')
        history=list(db.execute('SELECT * FROM events WHERE job_id=? ORDER BY seq',(j['id'],)))
        kinds=[r['event'] for r in history]
        allowed={'PENDING':['DRAFTED'],'APPROVED':['DRAFTED','APPROVED'],'REJECTED':['DRAFTED','REJECTED'],'RELEASED':['DRAFTED','APPROVED','RELEASED']}
        if kinds!=allowed[j['state']] or any(json.loads(r['details']).get('draft_hash')!=j['hash'] for r in history): raise ValueError('Job state or event mismatch')
        if (j['reviewer'] != (history[1]['actor'] if len(history)>1 else None)): raise ValueError('Reviewer mismatch')
        rel=db.execute('SELECT payload FROM released WHERE job_id=?',(j['id'],)).fetchone()
        if bool(rel)!=(j['state']=='RELEASED') or rel and rel[0]!=j['draft']: raise ValueError('Release mismatch')
    return expected-1

def plan(brief,catalog):
    if set(brief)!={'case_id','workstream','requester','requirements','inputs','classification'}: raise ValueError('Unexpected brief fields')
    if brief['classification']!='SYNTHETIC': raise ValueError('Only synthetic briefs permitted')
    for key in ('case_id','requester'):
        if not isinstance(brief[key],str) or not brief[key].strip(): raise ValueError('Missing '+key)
    if brief['workstream'] not in catalog: raise ValueError('Unknown workstream')
    if not isinstance(brief['requirements'],list) or not brief['requirements']: raise ValueError('Missing requirements')
    if not isinstance(brief['inputs'],list) or not all(isinstance(x,str) and x.strip() for x in brief['inputs']): raise ValueError('Invalid inputs')
    allowed=catalog[brief['workstream']]; selected=brief['requirements']
    if not all(isinstance(x,str) and x in allowed for x in selected) or len(set(selected))!=len(selected): raise ValueError('Unknown or duplicate requirement')
    items=[]
    for i,key in enumerate(selected,1):
        r=allowed[key]
        items.append(dict(requirement=key,output=r['output'],acceptance=r['acceptance'],owner=r['owner'],sequence=i,depends_on=selected[:i-1][-1:],status='PROPOSED_NOT_DELIVERED'))
    return dict(case_id=brief['case_id'],workstream=brief['workstream'],classification='SYNTHETIC',brief_hash=digest(brief),catalog_hash=digest(catalog),requirements_matrix=items,inputs=brief['inputs'],risks=['Client data and stakeholder access not confirmed','Independent acceptance and authorization required'],limitations='Structured template plan only; no fieldwork, LLM planning, external integrations or completed consultancy deliverables.')

def create(db,brief,catalog):
    draft=plan(brief,catalog); job=brief['case_id']; h=digest(draft)
    with db:
        db.execute('BEGIN IMMEDIATE'); verify(db)
        existing=db.execute('SELECT brief,hash FROM jobs WHERE id=?',(job,)).fetchone()
        if existing:
            if existing['brief']!=canonical(brief) or existing['hash']!=h: raise ValueError('Conflicting case ID')
            return job
        db.execute('INSERT INTO jobs VALUES (?,?,?,?,?,NULL)',(job,canonical(brief),canonical(draft),h,'PENDING'))
        event(db,job,'DRAFTED',brief['requester'],{'draft_hash':h})
    return job

def review(db,job,actor,decision,expected_hash):
    if not actor.strip() or decision not in ('APPROVED','REJECTED'): raise ValueError('Invalid review')
    with db:
        db.execute('BEGIN IMMEDIATE'); verify(db)
        j=db.execute('SELECT * FROM jobs WHERE id=?',(job,)).fetchone()
        if not j or j['state']!='PENDING': raise ValueError('Not awaiting review')
        if actor.strip().casefold()==json.loads(j['brief'])['requester'].strip().casefold(): raise ValueError('Requester cannot self-review')
        if expected_hash!=j['hash']: raise ValueError('Stale or wrong draft hash')
        db.execute('UPDATE jobs SET state=?,reviewer=? WHERE id=?',(decision,actor,job))
        event(db,job,decision,actor,{'draft_hash':j['hash']})

def release(db,job):
    with db:
        db.execute('BEGIN IMMEDIATE'); verify(db)
        j=db.execute('SELECT * FROM jobs WHERE id=?',(job,)).fetchone()
        if not j or j['state'] not in ('APPROVED','RELEASED'): raise ValueError('Release blocked: approval required')
        if j['state']=='RELEASED': return json.loads(j['draft'])
        db.execute('INSERT INTO released VALUES (?,?)',(job,j['draft']))
        db.execute('UPDATE jobs SET state=? WHERE id=?',('RELEASED',job))
        event(db,job,'RELEASED','local-release',{'draft_hash':j['hash']})
        return json.loads(j['draft'])

def demo(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=False)
    cat=read(HERE/'catalog.json'); briefs=read(HERE/'demo_briefs.json')
    db=connect(out/'workflow.sqlite'); results=[]
    for brief in briefs:
        job=create(db,brief,cat); create(db,brief,cat)
        j=db.execute('SELECT * FROM jobs WHERE id=?',(job,)).fetchone()
        try: release(db,job)
        except ValueError: blocked=True
        else: raise AssertionError('Premature release allowed')
        decision='REJECTED' if brief['case_id']=='CYBER-01' else 'APPROVED'
        review(db,job,'DEMO_REVIEWER',decision,j['hash'])
        if decision=='APPROVED':
            draft=release(db,job); assert release(db,job)==draft
            (out/(job+'.json')).write_text(json.dumps(draft,indent=2)+'\n',encoding='utf-8')
        else:
            try: release(db,job)
            except ValueError: pass
            else: raise AssertionError('Rejected release allowed')
        results.append(dict(case=job,workstream=brief['workstream'],requirements=len(brief['requirements']),premature_release_blocked=blocked,decision=decision,state=db.execute('SELECT state FROM jobs WHERE id=?',(job,)).fetchone()[0]))
    count=verify(db)
    summary=dict(status='SYNTHETIC_WORKFLOW_DEMONSTRATION',cases=results,audit_events=count,local_releases=db.execute('SELECT COUNT(*) FROM released').fetchone()[0],external_actions=0,model_executed=False,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'workflow.py',HERE/'catalog.json',HERE/'demo_briefs.json']},limitations='Scripted demo reviews, no authentication, no measured organizational outcomes; hash chain is not tamper-proof against database owner.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    (out/'audit.json').write_text(json.dumps([dict(r) for r in db.execute('SELECT * FROM events ORDER BY seq')],indent=2)+'\n',encoding='utf-8'); db.close(); print(json.dumps(summary,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    d=sub.add_parser('demo'); d.add_argument('--out',required=True,type=Path)
    for cmd in ('create','show','review','release','verify'):
        a=sub.add_parser(cmd); a.add_argument('--db',required=True,type=Path)
        if cmd=='create': a.add_argument('--brief',required=True,type=Path)
        elif cmd!='verify': a.add_argument('--job',required=True)
        if cmd=='review':
            a.add_argument('--actor',required=True); a.add_argument('--decision',required=True,choices=['APPROVED','REJECTED']); a.add_argument('--hash',required=True)
    a=p.parse_args()
    if a.cmd=='demo': demo(a.out); return
    if a.cmd!='create' and not a.db.is_file(): raise FileNotFoundError(a.db)
    db=connect(a.db)
    try:
        if a.cmd=='create': print(create(db,read(a.brief),read(HERE/'catalog.json')))
        elif a.cmd=='verify': print('Audit events verified:',verify(db))
        elif a.cmd=='review': review(db,a.job,a.actor,a.decision,a.hash); print(a.decision)
        elif a.cmd=='release': print(json.dumps(release(db,a.job),indent=2))
        else:
            verify(db); j=db.execute('SELECT * FROM jobs WHERE id=?',(a.job,)).fetchone()
            if j is None: raise ValueError('Unknown job')
            print(json.dumps(dict(state=j['state'],draft_hash=j['hash'],draft=json.loads(j['draft'])),indent=2))
    finally: db.close()
if __name__=='__main__': main()
