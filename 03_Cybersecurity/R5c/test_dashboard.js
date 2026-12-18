"use strict";
const fs=require("fs"),vm=require("vm"),assert=require("assert"),path=require("path");
const html=fs.readFileSync(process.argv[2]||path.join(__dirname,"../../docs/cybersecurity-delivery.html"),"utf8");
const embedded=html.match(/<script id="data" type="application\/json">(.*?)<\/script>/s)[1];
const data=JSON.parse(embedded),expected=JSON.parse(fs.readFileSync(path.join(__dirname,"results/summary.json"),"utf8"));assert.deepEqual(data,expected);
const elements={};
for(const id of ["data","scenario","preset","download","stats","roles","utility","sequenceStatus","work","blockedCount","blocked","unscheduled","comparison","stress","rates"]){
 elements[id]={value:"",textContent:id==="data"?embedded:"",innerHTML:"",handlers:{},add(o){if(!this.value)this.value=o.value;},addEventListener(event,fn){this.handlers[event]=fn;}};
}
let downloaded=null;
const context=vm.createContext({document:{getElementById:id=>elements[id],createElement:()=>({click(){}})},Option:function(t,v){this.text=t;this.value=v;},Intl,
 Blob:class{constructor(parts){downloaded=parts.join("");}},URL:{createObjectURL:()=> "blob:fixture",revokeObjectURL:()=>{}},setTimeout:fn=>fn(),console});
vm.runInContext(html.match(/<script>(.*?)<\/script>/s)[1],context);
for(const p of expected.plans){
 elements.scenario.value=p.scenario;elements.preset.value=p.preset;elements.preset.handlers.change();
 const actual=JSON.parse(vm.runInContext("JSON.stringify(current)",context));assert.deepEqual(actual,p);
 assert.equal(elements.download.disabled,false);assert.match(elements.sequenceStatus.textContent,new RegExp("^"+p.selected.length+" selected"));
 assert.equal((elements.work.innerHTML.match(/<tr>/g)||[]).length,Math.max(1,p.selected.length));
 elements.download.handlers.click();assert.equal(downloaded.trim().split("\r\n").length,p.selected.length+1);
 assert.match(downloaded,/"classification","scenario","preset"/);assert(!downloaded.includes("undefined"));
}
assert.equal(vm.runInContext('safeCSV("=1+1")',context),"'=1+1");
console.log("R5C DASHBOARD MOCK-DOM: 9 preset results, embedded-data parity, CSV and formula guard PASS");
