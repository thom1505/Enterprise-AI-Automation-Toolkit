"""Reproducible local HTTP acceptance checks for Bridgewell; no live DB writes."""
import hashlib
import json
import secrets
import tempfile
import threading
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import bridgewell_dashboard as dashboard

ROOT = dashboard.ROOT


def main():
    passed = []
    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        passed.append(name)
        print('PASS:', name)

    with tempfile.TemporaryDirectory() as tmp:
        token = secrets.token_hex(32)
        with ThreadingHTTPServer(('127.0.0.1', 0), dashboard.make_handler(Path(tmp)/'acceptance.sqlite3', ROOT, token)) as server:
            base = f'http://127.0.0.1:{server.server_port}'
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            def request(path, body=None, authorized=True, origin=None):
                headers = {} if body is None else {'Content-Type':'application/json', 'Origin':origin or base}
                if body is not None and authorized:
                    headers['X-Bridgewell-Token'] = token
                req = Request(base+path, data=None if body is None else json.dumps(body).encode(), headers=headers)
                try:
                    with urlopen(req, timeout=10) as r:
                        return r.status, r.read()
                except HTTPError as e:
                    return e.code, e.read()
            def api(path, body=None, expected=200, **kw):
                status, data = request(path, body, **kw)
                if status != expected:
                    raise AssertionError(f'{path}: expected {expected}, got {status}')
                return json.loads(data)
            try:
                status, page = request('/')
                check('Dashboard HTML and navigation served', status == 200 and all(x in page for x in [b'Bridgewell Advisory',b'Ask Organization',b'Human review',b'Audit centre',b'Research analytics']))
                status, logo = request('/logo.png')
                check('Corporate logo served', status == 200 and logo.startswith(b'\x89PNG\r\n\x1a\n'))
                check('Isolated database initially empty', api('/api/state') == {'drafts':[], 'events':[]})
                p = api('/api/ask',{'question':'What procurement approvals and quotations are required?'})['draft']
                check('Procurement evidence and pending draft', p['status']=='PENDING' and {2,3} <= {r['paragraph'] for r in p['evidence'] if r['source']=='procurement.md'})
                check('Evidence hashes match source files', all(r['source_sha256']==hashlib.sha256((ROOT/'samples'/r['source']).read_bytes()).hexdigest() for r in p['evidence']))
                api('/api/review',{'id':p['id'],'decision':'approve'},expected=403,authorized=False)
                check('Missing write token rejected', api('/api/state')['drafts'][0]['status']=='PENDING')
                api('/api/review',{'id':p['id'],'decision':'approve'},expected=403,origin='http://example.invalid')
                check('Foreign origin rejected', api('/api/state')['drafts'][0]['status']=='PENDING')
                api('/api/review',{'id':p['id'],'decision':'approve'})
                check('Approval recorded', api('/api/state')['drafts'][0]['status']=='APPROVED')
                api('/api/review',{'id':p['id'],'decision':'reject'},expected=400)
                check('Repeat review blocked', api('/api/state')['drafts'][0]['status']=='APPROVED')
                g=api('/api/ask',{'question':'What are the requirements for responsible AI governance and human oversight?'})['draft']
                check('Governance evidence and pending draft', g['status']=='PENDING' and {2,3} <= {r['paragraph'] for r in g['evidence'] if r['source']=='ai_governance.md'})
                api('/api/review',{'id':g['id'],'decision':'reject'})
                check('Rejection recorded', api('/api/state')['drafts'][1]['status']=='REJECTED')
                check('Unsupported query creates no draft', api('/api/ask',{'question':'zebra astrophysics'})['draft'] is None and len(api('/api/state')['drafts'])==2)
                check('Four expected audit events', [(e['draft_id'],e['action']) for e in api('/api/state')['events']]==[(p['id'],'DRAFT_CREATED'),(p['id'],'APPROVED'),(g['id'],'DRAFT_CREATED'),(g['id'],'REJECTED')])
                summary=json.loads((ROOT/'01_Enterprise_AI'/'benchmark_v02'/'summary.json').read_text(encoding='utf-8-sig'))
                check('Benchmark data matches saved summary', api('/api/benchmark')=={'available':True,'cases':summary['cases'],'passages':summary['passages'],'metrics':summary['metrics']})
                check('Benchmark input hashes match current files', all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in summary['sha256'].items()))
            finally:
                server.shutdown()
                thread.join(timeout=10)
    dest=ROOT/'01_Enterprise_AI'/'DASHBOARD_ACCEPTANCE.md'
    lines=['# Bridgewell Advisory — Dashboard HTTP acceptance checks','', 'Executed UTC: '+datetime.now(timezone.utc).isoformat(), '', 'Synthetic policy data; isolated temporary database and loopback HTTP server. Existing runtime records were not used.', '', '| Check | Result |','| --- | --- |']
    lines += [f'| {name} | PASS |' for name in passed]
    lines += ['', f'**{len(passed)}/{len(passed)} checks passed.**','', 'These checks exercise the HTTP backend, not browser JavaScript, accessibility or production security. The benchmark measures a small author-labeled fictional corpus. The live dashboard still uses lexical retrieval; no generative AI or agentic orchestration is implemented.', '']
    dest.write_text('\n'.join(lines),encoding='utf-8')
    print(f'DASHBOARD ACCEPTANCE PASSED: {len(passed)} checks')
    print('Evidence:', dest.relative_to(ROOT))

if __name__=='__main__':
    main()
