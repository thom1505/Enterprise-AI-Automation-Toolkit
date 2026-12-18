// Execute the exact published JS with DOM doubles; not a rendered browser certification.
const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(process.argv[2],'utf8');
const script=src.match(/<script>([\s\S]*?)<\/script>/)[1];
function el(tag='div'){return {tag,children:[],style:{},textContent:'',value:'',listeners:{},append(...xs){this.children.push(...xs)},replaceChildren(...xs){this.children=xs},addEventListener(event,fn){this.listeners[event]=fn}}}
const nodes={};
for(const id of ['design','metric','country','year']){
 const opts=src.match(new RegExp('<select id="'+id+'">([\\s\\S]*?)</select>'))[1];
 nodes[id]=el('select');nodes[id].options=Array.from(opts.matchAll(/<option value="([^"]+)">([^<]+)<\/option>/g),m=>({value:m[1],textContent:m[2]}));nodes[id].value=nodes[id].options[0].value;
}
for(const id of ['coverage','finding','bars','filterRows'])nodes[id]=el();
const ctx={document:{getElementById:id=>nodes[id],createElement:el},console};
vm.createContext(ctx);vm.runInContext(script,ctx);
const results={};
for(const a of nodes.design.options)for(const b of nodes.metric.options)for(const c of nodes.country.options)for(const d of nodes.year.options){
 const combo=[a.value,b.value,c.value,d.value];['design','metric','country','year'].forEach((id,i)=>nodes[id].value=combo[i]);nodes.year.listeners.change();
 const rows=nodes.filterRows.children.map(r=>r.children.map(x=>x.textContent));
 results[combo.join('|')]={coverage:nodes.coverage.textContent,finding:nodes.finding.textContent,rows};
}
fs.writeFileSync(process.argv[3],JSON.stringify({results,labels:nodes.country.options.map(o=>o.textContent)}));
