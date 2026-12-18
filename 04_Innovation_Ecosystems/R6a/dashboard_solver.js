function points(plan,w,field){return plan[field].reduce((s,v,i)=>s+v*w[i],0)}
function compareIds(a,b){for(let i=0;i<Math.min(a.length,b.length);i++){if(a[i]!==b[i])return a[i]<b[i]?-1:1}return a.length-b.length}
function selectPortfolio(plans,w,budget,days,floor,objective){
  let best=null;
  for(const p of plans){
    if(p.cost>budget||p.days>days||p.low[5]<floor)continue;
    if(best===null){best=p;continue}
    const delta=points(p,w,objective)-points(best,w,objective);
    if(delta>0||(delta===0&&(p.cost<best.cost||(p.cost===best.cost&&(p.days<best.days||(p.days===best.days&&compareIds(p.ids,best.ids)<0))))))best=p;
  }
  return best
}
