"""Retrieve approved aggregate facts and source metadata; no generative answer claims."""
import argparse,json,re
from pathlib import Path
from evidence import BASE,load
def retrieve(d,country,terms='',dimension=None,limit=20):
 cc={x['iso3'] for x in d['countries']}
 if country not in cc:raise ValueError('Choose one CARICOM ISO3 code')
 if dimension is not None and dimension not in range(1,13):raise ValueError('Dimension must be 1–12')
 if not 1<=limit<=100:raise ValueError('Limit must be 1–100')
 tokens=set(re.findall(r'\w+',terms.casefold()))
 def rank(text):return len(tokens & set(re.findall(r'\w+',text.casefold())))
 facts=[x for x in d['observations'] if x['iso3']==country and (dimension is None or x['dimension']==dimension)]
 facts=sorted(facts,key=lambda x:(-rank(x['label']+' '+x['definition']),x['indicator'],x['year'],x['group']))
 if tokens:facts=[x for x in facts if rank(x['label']+' '+x['definition'])]
 links=[x for x in d['sources'] if x['country'] in (country,'REG') and (dimension is None or dimension in x['dimensions'])]
 links=sorted(links,key=lambda x:(x['country']!=country,-rank(x['title']+' '+x['notes']),x['id']))
 if tokens:links=[x for x in links if rank(x['title']+' '+x['notes'])]
 refs={x['id']:x for x in d['sources']}
 facts=[dict(**x,source_url=refs[x['source_id']]['url'],publisher=refs[x['source_id']]['publisher']) for x in facts[:limit]]
 missing=[x for x in d['gaps'] if x['iso3']==country and x['status']!='publication_or_results_located' and (dimension is None or any(t['code']==x['document_type'] and dimension in t['dimensions'] for t in d['types']))]
 return dict(country=country,state='FACTS_FOUND' if facts else 'NO_MATCHING_EXTRACTED_FACTS',facts=facts,links=links[:limit],missing_document_types=[x['document_type'] for x in missing],note='Keyword search over manually extracted report observations and source titles/metadata only. No full-text PDF retrieval, unsupported inference, AI generation, or restricted microdata.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--country',required=True);p.add_argument('--terms',default='');p.add_argument('--dimension',type=int);p.add_argument('--limit',type=int,default=20);a=p.parse_args();print(json.dumps(retrieve(load(BASE/'results/dashboard_data.json'),a.country.upper(),a.terms,a.dimension,a.limit),indent=2,ensure_ascii=False))
