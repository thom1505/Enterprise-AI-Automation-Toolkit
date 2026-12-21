"""Validate release invariants and the correspondence of CSV data to dashboard JSON."""
import csv,json,math,re
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    return list(csv.DictReader((root/'data'/f'{name}.csv').open(encoding='utf-8',newline='')))
rows,src,var,cov=[read(n) for n in ('observations','sources','variance','coverage')]
summary=json.loads((root/'data/summary.json').read_text())
s={r['source_id']:r for r in src}
assert len(s)==len(src)==summary['source_tables']
assert len(rows)==summary['observations'] and len(var)==summary['variance_pairs']
idx={}
for r in rows:
    k=tuple(r[x] for x in ('country','year','metric','status','source_id'))
    assert k not in idx and math.isfinite(float(r['value']))
    idx[k]=r
    assert r['source_url']==s[r['source_id']]['url'] and r['scope']==s[r['source_id']]['scope']
for r in var:
    c,y,m=r['country'],r['year'],r['metric']
    p=idx[c,y,m,r['plan_status'],r['plan_source']]
    a=idx[c,y,m,r['actual_status'],r['actual_source']]
    assert p['value']==r['plan'] and a['value']==r['actual']
    assert a['scope']==p['scope'] and a['unit']==p['unit'] and a['period_basis']==p['period_basis']
    assert abs(float(r['execution_pct'])-100*float(r['actual'])/float(r['plan']))<=.00501
    assert abs(float(r['variance'])-(float(r['actual'])-float(r['plan'])))<.001
for r in cov:
    sets=[set(r[k].split(';'))-{''} for k in ('historical_years','nonhistorical_only_years','uncovered_years')]
    assert sum(map(len,sets))==len(set.union(*sets))==14
    assert len(sets[0])==int(r['historical_year_count'])
page=(root.parents[1]/'docs/economic-history/index.html').read_text()
d=json.loads(re.search(r'<script id="dataset" type="application/json">(.*?)</script>',page,re.S).group(1))
assert len(d['rows'])==len(rows) and len(d['variance'])==len(var)
assert all(tuple(v)==(r['country'],int(r['year']),r['period'],r['metric'],r['status'],float(r['value']),r['source_id']) for v,r in zip(d['rows'],rows))
assert d['summary']==summary
print(f"PASS: {len(rows)} observations, {len(src)} source table entries, {len(var)} paired comparisons, {len(cov)} coverage records; dashboard payload matches data.")
