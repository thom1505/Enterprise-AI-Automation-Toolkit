/* Pure Node VM interaction checks: no browser, network or personal data. */
const fs=require("fs"),path=require("path"),vm=require("vm"),assert=require("assert");
const root=path.resolve(__dirname,"..");
const D=JSON.parse(fs.readFileSync(path.join(root,"docs/assets/intelligence.json"),"utf8"));
const nodes={};let downloads=[];
function mock(id){return nodes[id]??=( {value:"",innerHTML:"",textContent:"",files:[],checked:false,disabled:false,callbacks:{},children:[],selectedOptions:[{textContent:"Engineering & climate resilience"}],addEventListener(k,f){this.callbacks[k]=f},append(e){this.children.push(e)},replaceChildren(){this.children=[]},get childElementCount(){return this.children.length},reportValidity(){return true},scrollIntoView(){},click(){if(this.download)downloads.push(this.download)}} )}
const doc={getElementById:mock,createElement:tag=>({tagName:tag,textContent:"",click(){downloads.push(this.download)}})};
async function main(){
 const sandbox={document:doc,URL,Blob,Intl,Date,URLSearchParams,console,setTimeout:fn=>fn(),fetch:async()=>({ok:true,json:async()=>D}),location:{search:"?service=engineering"}};
 vm.createContext(sandbox);vm.runInContext(fs.readFileSync(path.join(root,"docs/assets/intelligence.js"),"utf8"),sandbox);
 await new Promise(r=>setImmediate(r));
 assert(mock("load-status").textContent.includes("224 source references"),mock("load-status").textContent);
 assert(mock("country-stats").innerHTML.includes("Trinidad and Tobago"));assert(mock("dimensions").innerHTML.includes("Population and demographics"));
 assert(mock("compare-chart").innerHTML.includes("Guyana"));
 mock("country").value="BLZ";mock("country").callbacks.change();assert(mock("country-stats").innerHTML.includes("Belize"));
 mock("source-search").value="cooperation framework";mock("source-search").callbacks.input();assert(mock("source-rows").innerHTML.toLowerCase().includes("framework"));
 mock("source-search").value="impossible-synthetic-string";mock("source-search").callbacks.input();assert(mock("source-rows").innerHTML.includes("No records"));assert(mock("download-sources").disabled);
 mock("source-search").value="";mock("source-search").callbacks.input();assert(mock("source-page").textContent.includes("Page 1 of")); mock("source-next").callbacks.click();assert(mock("source-page").textContent.includes("Page 2 of"));
 mock("project-country").value="GUY";mock("project-country").callbacks.change();assert.equal(mock("project-count").textContent,"3 selected operations");
 mock("opportunity-sector").value="Engineering & climate";mock("opportunity-sector").callbacks.change();assert.equal(mock("opp-count").textContent,"3 notices in this dated snapshot");
 mock("download-opps").callbacks.click();assert(downloads.includes("bridgewell-opportunity-watchlist.csv"));
 console.log("PASS: intelligence country comparison, evidence search, empty results, pagination, project and opportunity filters, CSV event.");
 const sandbox2={document:doc,URL,Blob,Date,URLSearchParams,location:{search:"?service=engineering"},setTimeout:fn=>fn(),console};
 vm.createContext(sandbox2);vm.runInContext(fs.readFileSync(path.join(root,"docs/assets/engagement.js"),"utf8"),sandbox2);
 assert.equal(mock("service").value,"engineering");
 mock("sample").callbacks.click();assert(mock("challenge").value.includes("hypothetical"));
 mock("attachments").files=[{name:"sample.pdf",size:1024,type:"application/pdf"}];mock("attachments").callbacks.change();assert(mock("attachment-list").children[0].textContent.includes("sample.pdf"));mock("acknowledge").checked=true;
 mock("engagement-form").callbacks.submit({preventDefault(){}});
 assert(mock("brief").textContent.includes("LOCAL PROJECT BRIEF")&&mock("brief").textContent.includes("sample.pdf"));
 assert(mock("form-message").textContent.includes("No project registration"));
 mock("brief-download").callbacks.click();assert(downloads.includes("bridgewell-project-registration-draft.json"));
 mock("engagement-form").callbacks.input();assert(mock("brief-download").disabled);
 console.log("PASS: scoping sample, local file metadata, generated draft, extraction-free JSON export and invalidation on edit.");
}
main().catch(e=>{console.error(e);process.exitCode=1})
