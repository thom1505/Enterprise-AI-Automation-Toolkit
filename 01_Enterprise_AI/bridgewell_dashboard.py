"""Bridgewell Advisory local research dashboard. Python standard library only."""
import argparse
import json
import secrets
import sys
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
if not (ROOT / 'assistant.py').is_file():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
from assistant import retrieve, connect, create_draft, review

HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bridgewell Advisory | Research dashboard</title>
<style>
:root{--navy:#10243e;--gold:#bf9954;--ink:#172b41;--muted:#54677c;--line:#dce3eb;--bg:#f3f6fa}*{box-sizing:border-box}body{margin:0;font:15px/1.55 system-ui,sans-serif;background:var(--bg);color:var(--ink)}header{background:var(--navy);color:white;padding:22px 5%;display:flex;align-items:center;gap:18px;border-bottom:4px solid var(--gold)}header img{width:78px;height:78px;object-fit:contain;border-radius:7px}h1{font-size:26px;margin:0}header p{margin:3px 0;color:#e5d6b6}main{max-width:1160px;margin:auto;padding:24px}nav{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 20px}button,select,input{font:inherit}button{cursor:pointer;border:1px solid var(--line);background:white;padding:9px 15px;border-radius:7px;color:var(--ink)}button:hover{background:#e8edf4}button.active,button.primary{background:var(--navy);color:white;border-color:var(--navy)}button:disabled{opacity:.5;cursor:not-allowed}button:focus-visible,input:focus-visible{outline:3px solid #bf9954;outline-offset:2px}.card{background:white;border:1px solid var(--line);border-radius:12px;padding:19px;margin-bottom:15px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}.grid .card{margin:0}.number{font-size:30px;font-weight:650}.small{font-size:13px;color:var(--muted)}h2{margin:0 0 12px;font-size:23px}h3{font-size:17px;margin:0 0 8px}.notice{border-left:4px solid var(--gold);padding:10px 15px;background:#fff8e9;margin-bottom:18px}.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center}input{width:100%;padding:12px;border:1px solid #adbccc;border-radius:7px;margin:8px 0}.evidence{border-left:3px solid var(--gold);padding:10px 14px;margin:12px 0;background:#f6f8fa;overflow-wrap:anywhere}.pill{font-size:12px;padding:3px 8px;border-radius:5px;background:#edf1f5;color:#344c63;font-weight:600}table{width:100%;border-collapse:collapse;text-align:left}td,th{padding:9px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:13px;color:var(--muted)}.scroll{overflow-x:auto}.bar{height:10px;background:#e4eaf1;border-radius:4px;overflow:hidden;margin:4px 0 10px}.bar span{display:block;background:#315e83;height:100%}.hidden{display:none}footer{margin-top:24px;font-size:12px;color:var(--muted)}#message{min-height:24px;color:#5d4623;white-space:pre-wrap}details{margin-top:6px}summary{cursor:pointer;color:#315e83}a{color:#245a87}header img[hidden]{display:none}
</style></head><body><header><img src="/logo.png" alt="Bridgewell Advisory logo" onerror="this.hidden=true"><div><h1>Bridgewell Advisory</h1><p>Integrated Digital Transformation Research · From Insight to Impact</p></div></header><main>
<div class="notice">Local research demonstrator · Fictional policy documents only · Lexical retrieval, not generative AI · No external actions</div>
<nav aria-label="Dashboard sections"><button data-page="overview" class="active">Overview</button><button data-page="ask">Ask Organization</button><button data-page="review">Human review</button><button data-page="audit">Audit centre</button><button data-page="benchmark">Research analytics</button></nav>
<div id="message" role="status" aria-live="polite"></div>
<section id="overview" class="page"><h2>Research overview</h2><div class="grid" id="counts"></div><h2 style="margin-top:22px">Research workstreams</h2><div class="grid"><div class="card"><span class="pill">Working prototype</span><h3>Enterprise AI</h3><p>Knowledge retrieval, review and audit.</p><button data-go="ask">Open assistant</button></div><div class="card"><span class="pill">Planned</span><h3>Digital inclusion</h3><p>Connectivity, accessibility and digital skills.</p></div><div class="card"><span class="pill">Planned</span><h3>Cyber resilience</h3><p>Defensive governance and capacity development.</p></div><div class="card"><span class="pill">Planned</span><h3>Innovation ecosystems</h3><p>Stakeholder networks and policy analytics.</p></div></div></section>
<section id="ask" class="page hidden"><h2>Ask Organization</h2><div class="card"><form id="askForm"><label for="question">Ask a question about the fictional policies</label><input id="question" maxlength="1000" required placeholder="What procurement approvals are required?"><div class="row"><button type="submit" class="primary">Retrieve evidence</button><button type="button" data-query="What procurement approvals and quotations are required?">Procurement example</button><button type="button" data-query="What are the requirements for responsible AI governance and human oversight?">AI governance example</button></div></form></div><div id="answer"></div></section>
<section id="review" class="page hidden"><h2>Human review</h2><p class="small">Review the actual retrieved passages before approving or rejecting. Decisions are recorded locally only.</p><div id="drafts"></div></section>
<section id="audit" class="page hidden"><h2>Audit centre</h2><div class="card scroll"><table><thead><tr><th>Event</th><th>Draft</th><th>Action</th><th>UTC timestamp</th></tr></thead><tbody id="events"></tbody></table></div><button id="refresh">Refresh records</button></section>
<section id="benchmark" class="page hidden"><h2>Research analytics</h2><div id="metrics"></div></section>
<footer>Independent research, not commissioned or endorsed by ITU. This interface is not production-secure. Local records are not tamper-resistant. <a href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit" target="_blank" rel="noopener">Research repository</a></footer></main>
<script>
const token='__TOKEN__';const el=id=>document.getElementById(id);const make=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};const msg=t=>el('message').textContent=t;let state={drafts:[],events:[]};let busy=false;
async function api(path,body){const r=await fetch(path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-Bridgewell-Token':token},body:JSON.stringify(body)});const j=await r.json();if(!r.ok)throw Error(j.error||'Request failed');return j}
function show(id){document.querySelectorAll('.page').forEach(e=>e.classList.toggle('hidden',e.id!==id));document.querySelectorAll('[data-page]').forEach(e=>{e.classList.toggle('active',e.dataset.page===id);e.setAttribute('aria-pressed',String(e.dataset.page===id))});if(id==='benchmark')loadMetrics();else refresh()}
function evidence(parent,items){for(const h of items){const d=make('div',undefined,'evidence');d.append(make('strong',`${h.source} · paragraph ${h.paragraph}`),make('p',h.excerpt),make('div',`Lexical score: ${h.score}`, 'small'));const det=make('details');det.append(make('summary','Source SHA-256'),make('div',h.source_sha256,'small'));d.append(det);parent.append(d)}}
function draftCard(d){const c=make('div',undefined,'card');c.append(make('span',d.status,'pill'),make('h3',`Draft ${d.id}: ${d.question}`));evidence(c,d.evidence);if(d.status==='PENDING'){const row=make('div',undefined,'row');for(const decision of ['approve','reject']){const b=make('button',decision==='approve'?'Approve draft':'Reject draft',decision==='approve'?'primary':'');b.onclick=async()=>{if(busy)return;busy=true;row.querySelectorAll('button').forEach(x=>x.disabled=true);try{await api('/api/review',{id:d.id,decision});msg(`Draft ${d.id} ${decision==='approve'?'approved':'rejected'} locally.`);await refresh();el('answer').replaceChildren(draftCard(state.drafts.find(x=>x.id===d.id)))}catch(e){msg(e.message);row.querySelectorAll('button').forEach(x=>x.disabled=false)}finally{busy=false}};row.append(b)}c.append(row)}return c}
async function refresh(){try{state=await api('/api/state');const c=el('counts');c.replaceChildren();for(const [name,n] of [['Drafts',state.drafts.length],['Pending',state.drafts.filter(x=>x.status==='PENDING').length],['Approved',state.drafts.filter(x=>x.status==='APPROVED').length],['Rejected',state.drafts.filter(x=>x.status==='REJECTED').length],['Audit events',state.events.length]]){const d=make('div',undefined,'card');d.append(make('div',name,'small'),make('div',String(n),'number'));c.append(d)}const list=el('drafts');list.replaceChildren();if(!state.drafts.length)list.append(make('p','No drafts yet. Start with Ask Organization.'));for(const d of [...state.drafts].reverse())list.append(draftCard(d));const t=el('events');t.replaceChildren();for(const e of state.events){const tr=make('tr');for(const k of ['id','draft_id','action','at_utc'])tr.append(make('td',String(e[k])));t.append(tr)}}catch(e){msg(e.message)}}
async function loadMetrics(){const box=el('metrics');box.replaceChildren();try{const data=await api('/api/benchmark');if(!data.available){box.append(make('div','Run bridgewell_retrieval_benchmark.py to generate the benchmark results. No metrics are fabricated.','card'));return}box.append(make('p',`${data.cases} questions · ${data.passages} fictional passages · exploratory author-labeled benchmark`,'small'));const keys=[['precision_returned','Returned precision'],['recall_at_3','Recall@3'],['mrr_at_3','Mean reciprocal rank'],['unsupported_abstention','Unsupported abstention'],['answerable_abstention','Answerable abstention (lower is better)']];for(const [key,label] of keys){const c=make('div',undefined,'card');c.append(make('h3',label));for(const m of data.metrics){const n=m[key];if(typeof n!=='number'||!Number.isFinite(n)||n<0||n>1)continue;c.append(make('div',`${m.method}: ${(n*100).toFixed(1)}%`));const bar=make('div',undefined,'bar');const fill=make('span');fill.style.width=`${n*100}%`;bar.append(fill);c.append(bar)}box.append(c)}box.append(make('p','Small synthetic corpus; no independent validation. Filtering can trade recall for precision.','small'))}catch(e){msg(e.message)}}
document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>show(b.dataset.page));document.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>show(b.dataset.go));document.querySelectorAll('[data-query]').forEach(b=>b.onclick=()=>{el('question').value=b.dataset.query;el('question').focus()});el('refresh').onclick=refresh;el('askForm').onsubmit=async e=>{e.preventDefault();if(busy)return;busy=true;const b=e.target.querySelector('[type=submit]');b.disabled=true;msg('');try{const r=await api('/api/ask',{question:el('question').value});el('answer').replaceChildren();if(r.draft)el('answer').append(draftCard(r.draft));else el('answer').append(make('div','No matching evidence. No draft created. This does not establish that a policy is absent.','card'));await refresh()}catch(e){msg(e.message)}finally{busy=false;b.disabled=false}};refresh();
</script></body></html>'''


def make_handler(db_path, root, token):
    class Handler(BaseHTTPRequestHandler):
        def valid_host(self):
            return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'

        def send(self, data, kind='application/json', status=200):
            if not isinstance(data, bytes):
                data = json.dumps(data, ensure_ascii=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Frame-Options', 'DENY')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if not self.valid_host():
                return self.send({'error':'Local host required'}, status=403)
            path = urlsplit(self.path).path
            if path == '/':
                return self.send(HTML.replace('__TOKEN__',token).encode('utf-8'),'text/html; charset=utf-8')
            if path == '/logo.png':
                p = root / 'assets' / 'bridgewell-logo.png'
                return self.send(p.read_bytes(),'image/png') if p.is_file() else self.send({'error':'No logo'},status=404)
            if path == '/api/state':
                with closing(connect(db_path)) as db:
                    drafts=[dict(r) for r in db.execute('SELECT * FROM drafts ORDER BY id')]
                    for d in drafts: d['evidence']=json.loads(d['evidence'])
                    events=[dict(r) for r in db.execute('SELECT * FROM events ORDER BY id')]
                return self.send({'drafts':drafts,'events':events})
            if path == '/api/benchmark':
                p=root/'01_Enterprise_AI'/'benchmark_v02'/'summary.json'
                if not p.is_file(): return self.send({'available':False})
                try:
                    data=json.loads(p.read_text(encoding='utf-8-sig'))
                    return self.send({'available':True,'cases':data['cases'],'passages':data['passages'],'metrics':data['metrics']})
                except (ValueError,KeyError,TypeError): return self.send({'error':'Invalid benchmark summary'},status=422)
            return self.send({'error':'Not found'},status=404)

        def do_POST(self):
            origin=f'http://127.0.0.1:{self.server.server_port}'
            if not self.valid_host() or self.headers.get('Origin') != origin or not secrets.compare_digest(self.headers.get('X-Bridgewell-Token',''),token):
                return self.send({'error':'Local dashboard request required'},status=403)
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=8192 or self.headers.get_content_type()!='application/json': raise ValueError('Invalid request size or type')
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict): raise ValueError('Invalid request')
                path=urlsplit(self.path).path
                with closing(connect(db_path)) as db:
                    if path=='/api/ask':
                        q=data.get('question')
                        if not isinstance(q,str) or not q.strip() or len(q)>1000: raise ValueError('Enter a question of 1–1000 characters')
                        q=q.strip(); hits=retrieve(q,root/'samples'); ident=create_draft(db,q,hits)
                        return self.send({'draft':{'id':ident,'question':q,'evidence':hits,'status':'PENDING'} if ident is not None else None})
                    if path=='/api/review':
                        ident=data.get('id'); decision=data.get('decision')
                        if type(ident) is not int or ident<1 or decision not in ('approve','reject'): raise ValueError('Invalid review')
                        review(db,ident,{'approve':'APPROVED','reject':'REJECTED'}[decision])
                        return self.send({'ok':True})
                return self.send({'error':'Not found'},status=404)
            except (ValueError,TypeError,UnicodeError) as e:
                return self.send({'error':str(e)},status=400)
    return Handler


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8765)
    args=parser.parse_args()
    db_path=ROOT/'runtime'/'dashboard.sqlite3'
    db_path.parent.mkdir(exist_ok=True)
    with closing(connect(db_path)) as db: db.commit()
    with ThreadingHTTPServer(('127.0.0.1',args.port),make_handler(db_path,ROOT,secrets.token_hex(32))) as server:
        print(f'Bridgewell Advisory: http://127.0.0.1:{server.server_port}',flush=True)
        print('Local synthetic-data demo. Press Ctrl+C to stop.',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass

if __name__=='__main__': main()
