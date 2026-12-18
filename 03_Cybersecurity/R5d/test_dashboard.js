"use strict";
const fs=require("fs"),vm=require("vm"),assert=require("assert"),path=require("path");
const html=fs.readFileSync(process.argv[2]||path.join(__dirname,"../../docs/cybersecurity-schedule.html"),"utf8");
const embedded=html.match(/<script id="data" type="application\/json">(.*?)<\/script>/s)[1];
const data=JSON.parse(embedded),expected=JSON.parse(fs.readFileSync(path.join(__dirname,"results/summary.json"),"utf8"));assert.deepEqual(data,expected);
const elements={};
for(const id of ["data","scenario","preset","variant","stats","status","extensionNote","extend","export","gantt","register","roleLoad","checks","research"])elements[id]={value:"",textContent:id==="data"?embedded:"",innerHTML:"",handlers:{},add(o){if(!this.value)this.value=o.value;},addEventListener(event,fn){this.handlers[event]=fn;}};
let downloaded=null;
const context=vm.createContext({document:{getElementById:id=>elements[id],createElement:()=>({click(){}})},Option:function(t,v){this.text=t;this.value=v;},Blob:class{constructor(parts){downloaded=parts.join("");}},URL:{createObjectURL:()=> "blob:fixture",revokeObjectURL:()=>{}},setTimeout:fn=>fn(),console});
vm.runInContext(html.match(/<script>(.*?)<\/script>/s)[1],context);
function check(r){
 const actual=JSON.parse(vm.runInContext("JSON.stringify(active.result)",context));assert.deepEqual(actual,r);
 const feasible=r.status==="FEASIBLE";assert.equal(elements.export.disabled,!feasible);
 if(feasible){elements.export.handlers.click();assert.equal(downloaded.trim().split("\r\n").length,r.assignments.length+1);assert.equal((elements.register.innerHTML.match(/<tr>/g)||[]).length,r.assignments.length);assert(!downloaded.includes("undefined"));}
 else{downloaded=null;elements.export.handlers.click();assert.equal(downloaded,null);}
}
for(const p of expected.fixed_cases){
 elements.scenario.value=p.scenario;elements.preset.value=p.preset;elements.variant.value=p.variant;elements.variant.handlers.change();check(p.r5d);
 if(p.extension){assert.equal(elements.extend.hidden,false);elements.extend.handlers.click();check(p.extension);elements.extend.handlers.click();check(p.r5d);}
 else assert.equal(elements.extend.hidden,true);
}
assert.equal(vm.runInContext('safeCSV("=1+1")',context),"'=1+1");
console.log("R5D MOCK-DOM: 27 calendar variants, 9 extensions, schedule/CSV parity and export guard PASS");
