"use strict";
const fs=require("fs"),vm=require("vm"),assert=require("assert"),path=require("path");
const root=__dirname, html=fs.readFileSync(process.argv[2]||path.join(root,"../../docs/cybersecurity-stress.html"),"utf8");
const vector=JSON.parse(fs.readFileSync(path.join(root,"results/browser_vectors.json"),"utf8"));
const data=html.match(/<script id="data" type="application\/json">(.*?)<\/script>/s)[1];
const elements={};
for(const id of ["data","scenario","function","status","search","budget","stats","chart","count","register","planSummary","plan","pending","download","objective","stress"]){
 elements[id]={value:id==="budget"?"24":"",textContent:id==="data"?data:"",innerHTML:"",handlers:{},attrs:{},
 add(o){if(id==="scenario"&&!this.value)this.value=o.value;},addEventListener(event,fn){this.handlers[event]=fn;},
 setAttribute(k,v){this.attrs[k]=v;},removeAttribute(k){delete this.attrs[k];}};
}
const context=vm.createContext({document:{getElementById:id=>elements[id]},Option:function(t,v){this.text=t;this.value=v;},console});
vm.runInContext(html.match(/<script>(.*?)<\/script>/s)[1],context);
for(const v of vector){
 elements.scenario.value=v.scenario;elements.budget.value=String(v.budget);elements.budget.handlers.input();
 const current=JSON.parse(vm.runInContext("JSON.stringify(current)",context));
 assert.deepEqual(current,{plan:v.plan,remaining:v.remaining,pending:v.pending,objective:v.objective,greedy:v.greedy});
}
for(const invalid of ["","-1","121","1.5","Infinity","not a number"]){
 elements.budget.value=invalid;elements.budget.handlers.input();
 assert.equal(elements.download.disabled,true);assert.equal(elements.budget.attrs["aria-invalid"],"true");assert.equal(vm.runInContext("current",context),null);
}
elements.budget.value="24";elements.budget.handlers.input();assert.equal(elements.download.disabled,false);
elements.scenario.value="A";elements.status.value="Unknown";elements.status.handlers.input();
assert.match(elements.count.textContent,/^3 of 18/);
elements.search.value="unlikely-no-match";elements.search.handlers.input();assert.match(elements.register.innerHTML,/No controls match/);
assert.equal(vm.runInContext('safeCSV("=1+1")',context),"'=1+1");
assert.equal(vm.runInContext('safeCSV("normal")',context),"normal");
console.log("JAVASCRIPT PLAN PARITY: "+vector.length+" vectors; invalid budget, search, status filter, CSV guard: PASS (mock DOM)");
