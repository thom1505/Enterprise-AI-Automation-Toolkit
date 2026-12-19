// Node standard library: evaluate the actual dashboard script and exercise both vintages.
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const html=fs.readFileSync(path.resolve(__dirname,"../../docs/r11/index.html"),"utf8");
const source=JSON.parse(fs.readFileSync(path.join(__dirname,"results/synthetic_run/score/summary.json"),"utf8"));
const evidenceText=html.match(/<script type="application\/json" id="evidence">([\s\S]*?)<\/script>/)[1];
assert.deepEqual(JSON.parse(evidenceText).summary,source);
function el(){return {children:[],textContent:"",append(...xs){this.children.push(...xs)},replaceChildren(){this.children=[]},addEventListener(event,fn){this[event]=fn}}}
const select={...el(),value:"first"}, rows=el(),note=el();
const document={getElementById:id=>({evidence:{textContent:evidenceText},vintage:select,"metric-rows":rows,"vintage-note":note}[id]),createElement:el};
vm.runInNewContext(html.match(/<\/script><script>([\s\S]*?)<\/script>/)[1],{document});
for(const vintage of ["first","latest","first"]){
  select.value=vintage;select.change();assert.equal(rows.children.length,3);
  for(const [i,method] of ["persistence","local_drift","mean_change"].entries()){
    const row=rows.children[i];assert.equal(row.children.length,5);
    for(const [j,key] of ["mae_pp","rmse_pp","bias_pp","max_abs_pp"].entries())assert.equal(row.children[j+1].textContent,source.scores[vintage][method][key].toFixed(2));
  }
}
assert.match(html,/Fictional workflow demonstration/);assert.match(html,/floor 70% \(insufficient\)/);
console.log("Embedded JSON parity, first/latest/first interaction, all displayed metrics and fictional evidence labels: PASS");
