const fs=require("fs"),vm=require("vm"),assert=require("assert");
const html=fs.readFileSync(process.argv[2],"utf8");
class E{constructor(){this.children=[];this.events={};this.style={};this.value="";this.textContent="";this.dataset={};this.attrs={};this.hidden=false}append(...v){this.children.push(...v)}replaceChildren(...v){this.children=v}addEventListener(n,f){this.events[n]=f}event(n){this.events[n]()}click(){this.events.click?.()}setAttribute(k,v){this.attrs[k]=v}}
const nodes={};for(const m of html.matchAll(/<\w+[^>]*\bid="([^"]+)"[^>]*>/g))nodes[m[1]]=new E();
const tabs=[...html.matchAll(/data-tab="([^"]+)"/g)].map(m=>{const e=new E();e.dataset.tab=m[1];return e});
nodes.study.textContent=html.match(/<script type="application\/json" id="study">([\s\S]*?)<\/script>/)[1];let exported;
const ctx=vm.createContext({document:{getElementById:x=>nodes[x],querySelectorAll:()=>tabs,createElement:()=>new E()},Blob:class{constructor(p){exported=p.join("")}},URL:{createObjectURL:()=>"blob:test",revokeObjectURL:()=>{}},setTimeout:f=>f()});
vm.runInContext(html.match(/<script>\s*([\s\S]*?)<\/script>/)[1],ctx);
assert.equal(nodes["ai-recall"].textContent,"86.7%");assert.equal(nodes.internet.textContent,"82%");assert.equal(nodes["gii"].textContent,"107/139");assert.equal(nodes["schedule-rows"].children.length,14);assert.equal(nodes["alternative-rows"].children.length,15);assert.equal(nodes["evidence-rows"].children.length,14);
nodes["stream"].value="innovation";nodes["stream"].event("change");assert.equal(nodes["evidence-rows"].children.length,5);
nodes["type"].value="PUBLISHED_DESCRIPTIVE";nodes["type"].event("change");assert.equal(nodes["evidence-rows"].children.length,4);
nodes["export"].click();assert.equal(JSON.parse(exported).status,"UNREVIEWED_PUBLIC_DEMONSTRATION");assert.equal(JSON.parse(exported).records.length,14);
nodes["go-calendar"].click();assert(nodes.mission.hidden&&!nodes.calendar.hidden);
nodes.horizon.value="20";nodes.horizon.event("change");assert.equal(nodes["alternative-rows"].children.length,3);
tabs.find(t=>t.dataset.tab==="validation").click();assert(!nodes.validation.hidden&&nodes.calendar.hidden);
console.log("R7a mocked DOM acceptance: four metrics, evidence filtering, 14 timeline rows, 15 alternative cases, navigation and unreviewed export PASS");
