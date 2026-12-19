// Tests the deployed script against its embedded evidence using a minimal DOM.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const page=fs.readFileSync(path.join(__dirname,'../../docs/r12/index.html'),'utf8');
const json=page.match(/<script type="application\/json" id="evidence">([\s\S]*?)<\/script>/)[1];
const data=JSON.parse(json);
function element(){return {children:[],style:{},textContent:'',append(...v){this.children.push(...v)},replaceChildren(){this.children=[]},addEventListener(e,f){this[e]=f}}}
const ids=Object.fromEntries(['case','dimension','open-only','applicable','met','blockers','gate','bars','result-count','rows'].map(k=>[k,element()]));
ids.evidence={textContent:json};ids.case.value='NGO';ids.dimension.value='All';ids['open-only'].checked=true;
vm.runInNewContext(page.match(/<\/script><script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:k=>ids[k],createElement:element}});
let checks=0;
for(const c of data){
 const r=JSON.parse(fs.readFileSync(path.join(__dirname,'results',c.case_id+'.json'),'utf8'));
 assert.deepEqual(c.counts,r.counts);assert.deepEqual(c.dimensions,r.dimensions);
 ids.case.value=c.case_id;
 for(const d of ['All','Infrastructure','Governance','Capacity','Finance','Trust']){
  ids.dimension.value=d;
  for(const b of [true,false]){
    ids['open-only'].checked=b;ids.case.change();
    const count=r.controls.filter(x=>(d==='All'||x.dimension===d)&&(!b||!x.meets_declared_evidence)).length;
    assert.equal(ids.applicable.textContent,r.counts.applicable);
    assert.equal(ids.met.textContent,r.counts.declared_requirements_met);
    assert.equal(ids.blockers.textContent,r.counts.unresolved_blockers);
    assert.equal(ids.bars.children.length,5);
    assert.equal(ids.rows.children.length,count||1);
    assert.ok(ids['result-count'].textContent.startsWith(count+' controls shown'));
    checks++;
  }
 }
}
assert.match(page,/Fictional consultancy demonstrations/);
console.log(checks+' case/dimension/filter combinations: PASS; dashboard evidence/count parity: PASS');
