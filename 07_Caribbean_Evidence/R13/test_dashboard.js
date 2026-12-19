'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const file=process.argv[2]||path.join(__dirname,'../../docs/r13/index.html');
const html=fs.readFileSync(file,'utf8'),data=JSON.parse(html.match(/<script type="application\/json" id="dataset">([\s\S]*?)<\/script>/)[1]);
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
class Elem {
 constructor(tag='div'){this.tag=tag;this.children=[];this._text='';this.value='';this.style={};this.attrs={};this.events={};this.disabled=false;this.dataset={};this.classes=new Set();this.classList={toggle:(n,b)=>b?this.classes.add(n):this.classes.delete(n)};}
 set textContent(x){this._text=String(x);this.children=[];}get textContent(){return this._text+this.children.map(x=>x.textContent).join(' ')}
 append(e){this.children.push(e);}replaceChildren(){this.children=[];this._text=''}
 addEventListener(n,fn){this.events[n]=fn}setAttribute(n,v){this.attrs[n]=v;}
 click(){if(this.onclick)this.onclick();if(this.events.click)this.events.click()}
}
const ids=new Map([...html.matchAll(/id="([^"]+)"/g)].map(x=>[x[1],new Elem()]));
ids.get('dataset').textContent=JSON.stringify(data);
for(const x of ['country','dimension','type','kind','gap-status'])ids.get(x).value='ALL';
const tabs=[...html.matchAll(/data-tab="([^"]+)"/g)].map(m=>{let e=new Elem('button');e.dataset.tab=m[1];return e});
const doc={getElementById:id=>{if(!ids.has(id))throw Error('missing element '+id);return ids.get(id)},createElement:t=>new Elem(t),querySelectorAll:s=>s==='.tab'?tabs:[]};
vm.runInNewContext(script,{document:doc,console,Map,JSON,Math,Number,String});
let checks=0;
function eq(a,b){assert.strictEqual(a,b);checks++}
function ok(a){assert.ok(a);checks++}
function change(id,v){let e=ids.get(id);e.value=v;e.events[id==='search'?'input':'change']()}
function text(id){return ids.get(id).textContent}
eq(text('source-count'),data.summary.sources+' matching source records');
eq(text('k-country'),'15');eq(text('k-observations'),String(data.summary.report_observations));
ids.get('next').click();ok(text('page-status').includes('13–24'));
ids.get('prev').click();ok(text('page-status').includes('1–12'));
change('country','TTO');change('search','MICS');ok(text('source-rows').includes('MICS'));
change('search','not_exists_x');ok(text('source-rows').includes('No source matches'));
change('search','');tabs[1].click();ok(text('diagnostics').includes('41.2 percentage points'));ok(text('observation-rows').includes('Safely managed drinking water'));
change('country','BLZ');ok(text('diagnostics').includes('25.6 percentage points'));
change('country','MSR');ok(text('census-rows').includes('Review required'));ok(text('internet-chart').includes('No archived'));
tabs[2].click();ok(text('conflict-rows').includes('Review required'));ok(ids.get('source-panel').classes.has('hidden'));
change('country','ALL');change('gap-status','not_yet_located');eq(text('gap-summary'),data.summary.not_yet_located_slots+' matching checklist entries');
ids.get('gnext').click();ok(text('gpage').includes('13–24'));
change('kind','restricted_catalog');ok(text('source-rows').includes('restricted catalog'));
change('kind','ALL');change('gap-status','ALL');
for(const c of [...data.countries.map(x=>x.iso3),'ALL','REG'])for(const dim of [...data.dimensions.map(x=>String(x.id)),'ALL']){
 change('country',c);change('dimension',dim);
 const expected=data.sources.filter(x=>(c==='ALL'||x.country===c)&&(dim==='ALL'||x.dimensions.includes(Number(dim)))).length;
 eq(text('source-count'),expected+' matching source records');
 const tt=new Map(data.types.map(x=>[x.code,x]));
 const gaps=data.gaps.filter(x=>(c==='ALL'||x.iso3===c)&&(dim==='ALL'||tt.get(x.document_type).dimensions.includes(Number(dim)))).length;
 eq(text('gap-summary'),gaps+' matching checklist entries');
}
console.log(JSON.stringify({status:'PASS',checks,scenario_combinations:17*13,limitations:'Node DOM simulation: no viewport rendering, browser accessibility, live GitHub Pages or external link click tests.'},null,2));
