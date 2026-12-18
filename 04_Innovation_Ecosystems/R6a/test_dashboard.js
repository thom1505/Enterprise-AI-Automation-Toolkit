const fs=require("fs"),vm=require("vm"),assert=require("assert");
const html=fs.readFileSync(process.argv[2],"utf8");
const data=JSON.parse(html.match(/<script type="application\/json" id="study-data">([\s\S]*?)<\/script>/)[1]);
const code=html.match(/<script id="solver">([\s\S]*?)<\/script>/)[1];const context=vm.createContext({});vm.runInContext(code,context);
for(const v of data.parity_vectors){let result=context.selectPortfolio(data.plans,data.profiles[v.profile],v.budget,v.days,v.floor,v.objective);assert.deepStrictEqual(JSON.parse(JSON.stringify(result===null?null:result.ids)),v.ids)}
console.log("Python/JavaScript solver parity: "+data.parity_vectors.length+" cases PASS");
