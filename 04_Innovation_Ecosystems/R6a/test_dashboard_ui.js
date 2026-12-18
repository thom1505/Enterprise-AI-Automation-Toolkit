/* Mocked DOM interaction test. Does not test rendering, accessibility or real download. */
const fs=require("fs"),vm=require("vm"),assert=require("assert");const html=fs.readFileSync(process.argv[2],"utf8");
class E{constructor(tag="div"){this.tag=tag;this.children=[];this.handlers={};this.style={};this.value="";this.textContent="";this.disabled=false}append(...xs){for(const x of xs){this.children.push(x);if(this.tag==="select"&&this.children.length===1)this.value=x.value}}replaceChildren(...xs){this.children=[];this.append(...xs)}addEventListener(n,f){this.handlers[n]=f}click(){this.handlers.click?.()}event(n){this.handlers[n]()}}
const elems={};for(const m of html.matchAll(/<(\w+)[^>]*\bid="([^"]+)"[^>]*>/g)){elems[m[2]]=new E(m[1])}
const s=html.match(/<script type="application\/json" id="study-data">([\s\S]*?)<\/script>/)[1];elems["study-data"].textContent=s;
elems["group"].append(new E("option"));elems["objective"].value="low";elems["budget"].value="70";elems["days"].value="36";elems["floor"].value="3";
let exported=null;const c=vm.createContext({document:{getElementById:x=>elems[x],createElement:t=>new E(t)},Blob:class{constructor(parts){exported=parts.join("")}},URL:{createObjectURL:()=>"blob:test",revokeObjectURL:()=>{}},setTimeout:f=>f()});
const solver=html.match(/<script id="solver">([\s\S]*?)<\/script>/)[1];const ui=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];vm.runInContext(solver,c);vm.runInContext(ui,c);
assert.equal(elems["rank-rows"].children.length,4);assert.equal(elems["stake-rows"].children.length,6);assert.equal(elems["selection-list"].children.length,4);
assert.equal(elems.used.textContent,"$64k");elems.group.value="Finance";elems.group.event("change");assert.equal(elems["stake-rows"].children.length,1);
elems.search.value="unlikely matches";elems.search.event("input");assert.equal(elems["match-count"].textContent,"0 of 6 desk candidates");
elems.budget.value=0;elems.budget.event("input");assert(elems.export.disabled);assert(elems.status.textContent.includes("Infeasible"));
elems.reset.click();assert(!elems.export.disabled);elems.export.click();assert.deepEqual(JSON.parse(exported).plan.ids,["A","D","E","G"]);assert.equal(JSON.parse(exported).status,"SYNTHETIC_EXERCISE_ONLY");
console.log("Mocked DOM: ranking rows, group/search, infeasible guard, reset and export payload PASS");
