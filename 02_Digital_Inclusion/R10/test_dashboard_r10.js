'use strict';
// Executes the actual inline script in a small DOM shim. Not an accessibility or real-browser test.
const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const repo=process.argv[2]||'.';
const dashboard=process.argv[3]||path.join(repo,'docs/r9-2/dashboard.html');
const src=fs.readFileSync(dashboard,'utf8');
const code=src.match(/<script>([\s\S]*?)<\/script>/)[1];
const match=code.match(/const q=(\[.*?\]), s=(\[.*?\]), names=(\{.*?\});/s);
assert(match);
const [q,bands,names]=match.slice(1).map(JSON.parse);
assert(src.includes('<label for="weight">Weight on worst-country error</label>'));
assert(src.includes('aria-valuetext="0%"'));
assert(!src.includes('<label>Weight on worst-country error:'));
function node(){return {children:[],listeners:{},attrs:{},value:'',textContent:'',
 append(...xs){this.children.push(...xs)},replaceChildren(...xs){this.children=xs},
 addEventListener(k,f){this.listeners[k]=f},setAttribute(k,v){this.attrs[k]=v}}}
const n={};
for(const k of ['design','weight','weightText','best','regretBest','method','rows','bands']) n[k]=node();
n.design.value='caribbean_rolling';n.weight.value='0';
const ctx={document:{getElementById:k=>n[k],createElement:()=>node()}};
vm.createContext(ctx);vm.runInContext(code,ctx);
const riskRows=fs.readFileSync(path.join(repo,'02_Digital_Inclusion/R9_2/country_weight_metrics.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(line=>{
 const [design,method,countries,macro,worst]=line.split(',');
 return {design,method,countries:+countries,macro:+macro,worst:+worst};
});
const regretRows=fs.readFileSync(path.join(repo,'02_Digital_Inclusion/R10/results/decision_regret.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(line=>{
 const [design,method,regretA,regretB,max]=line.split(',');
 return {design,method,max:+max};
});
function cells(x){return x.children.map(c=>c.textContent)}
let count=0,methodChecks=0,renderedRows=0;
for(const d of ['caribbean_rolling','caribbean_loco']){
 n.design.value=d;n.design.listeners.change();
 const rs=riskRows.filter(r=>r.design===d);
 const g=regretRows.filter(r=>r.design===d).sort((a,b)=>a.max-b.max);
 assert(n.regretBest.textContent.includes(names[g[0].method]));
 assert(n.regretBest.textContent.includes(g[0].max.toFixed(3)+' pp'));
 for(let w=0;w<=100;w++){
  n.weight.value=String(w);n.weight.listeners.input();
  const scores=rs.map(r=>({...r,score:(1-w/100)*r.macro+(w/100)*r.worst})).sort((a,b)=>a.score-b.score||a.method.localeCompare(b.method));
  assert.equal(n.weight.attrs['aria-valuetext'],w+'%');
  assert.equal(n.weightText.textContent,w+'%');
  assert.equal(n.rows.children.length,11);
  for(let i=0;i<11;i++){
   const [name,macro,worst,score]=cells(n.rows.children[i]);
   assert.equal(name,names[scores[i].method]);
   assert.equal(macro,scores[i].macro.toFixed(3));
   assert.equal(worst,scores[i].worst.toFixed(3));
   assert.equal(score,scores[i].score.toFixed(3));
  }
  assert(n.best.textContent.includes(scores[0].score.toFixed(3)+' pp'));
  assert(n.best.textContent.includes(names[scores[0].method]));
  count++;renderedRows+=11;
 }
 for(const m of Object.keys(names)){
  n.method.value=m;n.method.listeners.change();
  const bs=bands.filter(r=>r.design===d&&r.method===m);
  assert.equal(bs.length,3);
  assert.equal(n.bands.children.length,3);
  for(let i=0;i<3;i++){
   const c=cells(n.bands.children[i]);assert.equal(c[0],bs[i].prior_band);
   assert.equal(+c[1],bs[i].n);assert.equal(+c[2],bs[i].countries);
   assert.equal(c[3],bs[i].mae.toFixed(3));assert.equal(c[4],(100*bs[i].large_error_rate).toFixed(1)+'%');
  }
  methodChecks++;
 }
}
console.log(JSON.stringify({status:'PASS',mode:'Node VM; simulated DOM (no real browser or accessibility certification)',risk_weight_scenarios:count,risk_score_rows:renderedRows,method_band_filter_combinations:methodChecks,stable_label_markup:true,dynamic_aria_valuetext:true},null,2));
