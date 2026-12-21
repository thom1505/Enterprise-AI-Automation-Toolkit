// Test DOM-facing behavior without a real browser or visual renderer.
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'../docs/economic-intelligence/index.html'),'utf8');
class Element{
 constructor(tag='div'){this.tag=tag;this.children=[];this.attrs={};this.handlers={};this.value='';this.textContent='';this.style={setProperty(){}};}
 append(...xs){for(const x of xs){if(this.tag==='select'&&this.children.length===0)this.value=x.value;this.children.push(x);}}
 replaceChildren(...xs){this.children=[];this.append(...xs)}
 setAttribute(k,v){this.attrs[k]=v} getAttribute(k){return this.attrs[k]}
 addEventListener(k,f){this.handlers[k]=f} focus(){this.focused=true}
 dispatch(k){this.handlers[k]()}
}
const map=new Map(),get=id=>{if(!map.has(id))map.set(id,new Element());return map.get(id)};
for(const id of ['country','indicator','year','fiscalStage','sourceScope','domain'])map.set(id,new Element('select'));
get('fiscalStage').append(Object.assign(new Element('option'),{value:''}));
get('sourceScope').append(Object.assign(new Element('option'),{value:'all'}));
const tabs=['overview','fiscal','registry','coverage','methods'].map(id=>{let x=get('tab-'+id);x.setAttribute('aria-controls',id);return x});
get('dataset').textContent=html.match(/<script id="dataset" type="application\/json">([\s\S]*?)<\/script>/)[1];
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const dataset=JSON.parse(get('dataset').textContent);
vm.runInNewContext(script,{document:{getElementById:get,createElement:t=>new Element(t),querySelectorAll:()=>tabs},Node:Element});
assert.equal(get('stats').children.length,4);assert.equal(get('country').children.length,35);
assert.equal(get('kpis').children.length,5);assert.equal(get('sourceRows').children.length,81);
assert.equal(get('coverageRows').children.length,35);assert.equal(get('workRows').children.length,12);
assert.equal(get('fiscalRows').children.length,dataset.fiscal.filter(x=>x.country==='TTO').length);
get('country').value='GUY';get('country').dispatch('change');
assert.equal(get('fiscalRows').children.length,dataset.fiscal.filter(x=>x.country==='GUY').length);
const stage=dataset.fiscal.find(x=>x.country==='GUY').stage;get('fiscalStage').value=stage;get('fiscalStage').dispatch('change');
assert.equal(get('fiscalRows').children.length,dataset.fiscal.filter(x=>x.country==='GUY'&&x.stage===stage).length);
get('sourceSearch').value='CEPALSTAT';get('sourceSearch').dispatch('input');
assert.ok(get('registryCount').textContent.startsWith('1 of'));
tabs[1].dispatch('click');assert.equal(get('overview').hidden,true);assert.equal(get('fiscal').hidden,false);
get('country').value='CUB';get('country').dispatch('change');
assert.match(get('fiscalRows').children[0].children[0].textContent,/No matching/);
console.log('PASS: dashboard initialization, counts, country and stage filters, source search, tab navigation and missing-data state.');
