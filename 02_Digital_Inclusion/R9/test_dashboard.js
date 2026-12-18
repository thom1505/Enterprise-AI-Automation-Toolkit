const fs=require('fs'),vm=require('vm'),assert=require('assert');
const src=fs.readFileSync(process.argv[2],'utf8');
const code=src.match(/<script>([\s\S]*?)<\/script>/)[1];
const data=JSON.parse(code.match(/const records=(\[.*?\]), names=/s)[1]);
function node(){return {children:[],listeners:{},value:'',textContent:'',append(...xs){this.children.push(...xs)},replaceChildren(...xs){this.children=xs},addEventListener(k,f){this.listeners[k]=f}}}
const n={};for(const k of ['kind','design','setting','rows','description'])n[k]=node();
n.design.value=data[0].design;n.kind.value='tail';
const ctx={document:{getElementById:k=>n[k],createElement:()=>node()}};vm.createContext(ctx);vm.runInContext(code,ctx);
const results={};let count=0;
const combos=[...new Set(data.map(r=>[r.design,r.kind,r.setting].join('|')))];
for(const combo of combos){
 const [design,kind,setting]=combo.split('|');n.design.value=design;n.kind.value=kind;n.kind.listeners.change();n.setting.value=setting;n.setting.listeners.change();
 const q=data.filter(r=>r.design===design&&r.kind===kind&&r.setting===setting).sort((a,b)=>a.value-b.value||a.method.localeCompare(b.method));
 assert.equal(n.rows.children.length,q.length);
 for(let i=0;i<q.length;i++){
 const cells=n.rows.children[i].children.map(x=>x.textContent);
 assert.equal(cells[1],String(q[i].n));assert.equal(parseFloat(cells[2]),parseFloat(q[i].value.toFixed(2)));assert.equal(cells[3],q[i].detail);
 }
 results[combo]=n.rows.children.map(x=>x.children.map(c=>c.textContent));count++;
}
fs.writeFileSync(process.argv[3],JSON.stringify({combinations:count,rendered_rows:Object.values(results).reduce((a,b)=>a+b.length,0),status:'PASS',mode:'simulated DOM, not real-browser accessibility certification'}));
