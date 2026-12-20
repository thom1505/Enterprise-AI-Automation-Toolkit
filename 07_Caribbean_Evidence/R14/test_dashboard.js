'use strict';
const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync(process.argv[2],'utf8');
const raw=html.match(/<script id="dataset" type="application\/json">([\s\S]*?)<\/script>/)[1],js=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1],d=JSON.parse(raw);
const elements={};const document={getElementById(id){return elements[id]??=(id==='dataset'?{textContent:raw}:{innerHTML:'',textContent:'',value:'',href:'',events:{},addEventListener(e,f){this.events[e]=f}})}};
let prints=0;const window={addEventListener(){},print(){prints++}},location={hash:'#TTO'};
const ctx=vm.createContext({document,window,location,URL});vm.runInContext(js,ctx);
let checks=0;function check(x){assert.ok(x);checks++}
for(const p of d.profiles){
 for(const f of ['all','SCREENING_EVIDENCE','CONFLICT_REVIEW_REQUIRED','DOCUMENT_LINKS_ONLY','EVIDENCE_GAP']){
  vm.runInContext('draw('+JSON.stringify(p.iso3)+','+JSON.stringify(f)+')',ctx);
  check(elements.countryName.textContent===p.name+' | '+p.iso3);
  check(elements.report.href.endsWith('/'+p.iso3+'.md'));
  check((elements.dimensions.innerHTML.match(/<article>/g)||[]).length===p.dimensions.filter(x=>f==='all'||f===x.status).length);
  check((elements.documents.innerHTML.match(/<tr>/g)||[]).length===43);
  check((elements.sources.innerHTML.match(/class="source"/g)||[]).length===p.sources.length);
  check(p.conflicts.length?elements.hold.innerHTML.includes('review required'):!elements.hold.innerHTML);
  check(p.internet?elements.internet.innerHTML.includes('All 25 archived years'):elements.internet.innerHTML.includes('No internet-use series'));
 }
}
elements.country.value='MSR';elements.filter.value='EVIDENCE_GAP';elements.print.events.click();check(prints===1);check(elements.filter.value==='EVIDENCE_GAP');check(elements.countryName.textContent.includes('Montserrat'));
check(vm.runInContext('safeUrl("javascript:alert(1)")',ctx)==='#');check(vm.runInContext('esc("<script>")',ctx)==='&lt;script&gt;');
console.log(JSON.stringify({status:'PASS',scenario_combinations:75,checks,limitations:'Node DOM simulation; not live browser rendering or accessibility conformance.'},null,2));
