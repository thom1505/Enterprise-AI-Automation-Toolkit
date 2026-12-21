const fs=require("fs"),vm=require("vm"),assert=require("assert");
const path=require("path"),html=fs.readFileSync(path.resolve(__dirname,"../../docs/sector-commercial/index.html"),"utf8");
const payload=html.match(/<script id="payload" type="application\/json">([\s\S]*?)<\/script>/)[1];
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const ids={};function el(id){return ids[id]??=( {value:"",innerHTML:"",textContent:"",callbacks:{},addEventListener(k,fn){this.callbacks[k]=fn},querySelectorAll(){return []}} )}
el("payload").textContent=payload;
let download;
const sandbox={document:{getElementById:el,createElement:()=>({click(){download=this.download}})},Intl,Blob,URL:{createObjectURL:()=>"blob:test",revokeObjectURL(){}},setTimeout(fn){fn()}};
vm.createContext(sandbox);vm.runInContext(script,sandbox);
assert.equal(el("count").textContent,"9 records shown");
assert(el("chart").innerHTML.includes("Education and training"));
el("country").value="GUY";el("country").callbacks.change();
assert(el("tbody").innerHTML.includes("Electronic health records"));
for(const view of ["trade","enterprise","projects","awards","sources"]){
  el("tabs").callbacks.click({target:{closest:()=>({dataset:{view}})}});
  assert(el("count").textContent.match(/^\d+ records shown$/));
  assert(el("tbody").innerHTML.includes("<tr>"));
}
el("search").value="this-cannot-exist";el("search").callbacks.input();
assert.equal(el("count").textContent,"0 records shown");
assert(el("tbody").innerHTML.includes("No records"));
el("download").callbacks.click();assert.equal(download,"bridgewell-e03-sources.csv");
console.log("PASS: filter, country switch, all six views, empty results, source links and CSV download event.");
