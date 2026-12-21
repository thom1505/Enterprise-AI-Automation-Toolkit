"use strict";
const $=id=>document.getElementById(id);
const esc=v=>String(v??"—").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const safeUrl=s=>{try{const u=new URL(s);return u.protocol==="https:"?u.href:null}catch{return null}};
const ext=(url,label)=>safeUrl(url)?'<a href="'+esc(safeUrl(url))+'" target="_blank" rel="noopener noreferrer">'+esc(label)+'</a>':esc(label);
const number=v=>v===""||v===null||v===undefined?"Not available":Number.isFinite(Number(v))?new Intl.NumberFormat("en",{maximumFractionDigits:2}).format(Number(v)):esc(v);
const opts=(values,all)=> (all?'<option value="">'+esc(all)+'</option>':"")+values.map(([v,l])=>'<option value="'+esc(v)+'">'+esc(l)+'</option>').join("");
const empty=(n,t="No records match this selection.")=>'<tr><td colspan="'+n+'">'+esc(t)+'</td></tr>';
const fmtStatus={"SCREENING_EVIDENCE":"Screening evidence","CONFLICT_REVIEW_REQUIRED":"Conflict review required","DOCUMENT_LINKS_ONLY":"Document links only","EVIDENCE_GAP":"Evidence gap"};
const labelStatus=(s)=>'<span class="status-label '+(s==="EVIDENCE_GAP"?"gap":s==="CONFLICT_REVIEW_REQUIRED"?"conflict":"")+'">'+esc(fmtStatus[s]||String(s).replaceAll("_"," "))+'</span>';
function csvDownload(name,headers,rows){
 // Prefix spreadsheet formula-like text fields. Numeric negative values are preserved.
 const cell=x=>{let v=String(x??"");if(/^[=+@\t\r]/.test(v)||(/^-/ .test(v)&&!/^-[0-9]+(\.[0-9]+)?$/.test(v)))v="'"+v;return '"'+v.replaceAll('"','""')+'"';};
 const content=[headers.map(cell).join(","),...rows.map(row=>row.map(cell).join(","))].join("\r\n");
 const url=URL.createObjectURL(new Blob(["\ufeff",content],{type:"text/csv;charset=utf-8"}));const a=document.createElement("a");a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function mount(D){
 const regions={...D.countries,REG:"Regional / international",BMU:"Bermuda",AIA:"Anguilla",VGB:"British Virgin Islands",CYM:"Cayman Islands",TCA:"Turks and Caicos Islands",DOM:"Dominican Republic",PRI:"Puerto Rico",ABW:"Aruba",SXM:"Sint Maarten",VIR:"US Virgin Islands",MTQ:"Martinique",GLP:"Guadeloupe",GUF:"French Guiana",MAF:"Saint Martin",BLM:"Saint Barthélemy","BES-BON":"Bonaire","BES-SAB":"Saba","BES-EUX":"Sint Eustatius"};
 const cn=c=>regions[c]||c, byKey=new Map(D.sources.map(s=>[s.key,s]));
 const countryOptions=Object.entries(D.countries).sort((a,b)=>a[1].localeCompare(b[1]));
 const sourceLink=(key,label)=>{const s=byKey.get(key);return s?ext(s.url,label||s.title):esc(label||"Source unavailable")};
 const uniqueOptions=(rows,key,transform=x=>x)=>[...new Set(rows.map(x=>x[key]))].map(v=>[v,transform(v)]).sort((a,b)=>a[1].localeCompare(b[1]));
 $("country").innerHTML=opts(countryOptions);$("country").value="TTO";
 $("compare").innerHTML=opts(countryOptions,"No comparison");$("compare").value="GUY";
 function renderCountry(){
  const c=$("country").value,b=$("compare").value; const items=D.dimension_matrix.filter(r=>r.iso3===c),other=D.dimension_matrix.filter(r=>r.iso3===b);
  const scope=D.inventory.filter(r=>r.iso3===c);
  const internet=D.internet[c],valid=internet&&internet.value!==null;
  const screening=items.filter(r=>r.status==="SCREENING_EVIDENCE").length;
  $("country-stats").innerHTML=[["Country",cn(c)],["Screening dimensions",screening+" / "+items.length],["Internet use 2024",valid?number(internet.value)+"%":"Not available"]].map(([label,v])=>'<div class="metric"><small>'+esc(label)+'</small><strong>'+esc(v)+'</strong></div>').join("");
  const cs=[c,...(b&&b!==c?[b]:[])];$("compare-chart").innerHTML='<p class="hint"><strong>Comparable indicator:</strong> individuals using the Internet, 2024 (% of population)</p>'+cs.map(code=>{const r=D.internet[code];const ok=r&&r.value!==null;return '<div class="barrow"><span>'+esc(cn(code))+'</span><div class="track" aria-hidden="true"><div class="fill" style="width:'+(ok?Math.max(0,Math.min(100,r.value)):0)+'%"></div></div><b>'+(ok?number(r.value)+"%":"Missing")+'</b></div>';}).join("");
  $("benchmark").innerHTML='Unweighted observed sovereign CARICOM mean: '+number(D.benchmark.mean)+'% ('+D.benchmark.n+' of '+D.benchmark.eligible+' in 2024). Not population weighted. '+sourceLink("R13:REG-WDI-INTERNET","World Bank / ITU indicator")+'. Source archive: '+esc(internet?.vintage||"2026-12-16")+'.';
  $("country-links").innerHTML='<a class="btn small secondary" href="https://github.com/thom1505/Enterprise-AI-Automation-Toolkit/blob/main/07_Caribbean_Evidence/R14/results/profiles/'+esc(c)+'.md">Country brief &amp; sources</a><a class="btn small secondary" href="r14/index.html">Full diagnostic dashboard</a><button class="btn small" id="show-country-sources" type="button">Find country sources</button>';
  $("show-country-sources").addEventListener("click",()=>{$("source-country").value=c;page=1;renderSources();document.getElementById("library").scrollIntoView({block:"start"});});
  $("dimensions").innerHTML=items.length?items.map(r=>{const o=other.find(x=>x.dimension===r.dimension);return '<tr><td><strong>'+esc(r.name)+'</strong></td><td>'+labelStatus(r.status)+'<small>'+r.located+' specific slots / '+r.document_slots+'</small></td><td>'+(o?labelStatus(o.status)+'<small>'+o.located+' / '+o.document_slots+'</small>':"—")+'</td><td>'+esc(r.next_step)+'</td></tr>'}).join(""):empty(4);
  const obs=D.observations.filter(r=>r.iso3===c).map(r=>({title:r.label,year:r.year+" · "+r.group,value:r.value,unit:r.unit,src:r.source_key,note:r.locator+"; "+r.definition}));
  const macro=D.macro.filter(r=>r.country===c).map(r=>({title:r.label,year:r.year,value:r.value,unit:r.unit,src:r.source_key,note:r.status+"; "+r.note}));
  const measured=[...obs,...macro];$("observations").innerHTML=measured.length?measured.map(r=>'<tr><td>'+esc(r.title)+'</td><td>'+esc(r.year)+'</td><td>'+number(r.value)+' '+esc(r.unit)+'</td><td>'+sourceLink(r.src,"Original source")+'<small>'+esc(r.note)+'</small></td></tr>').join(""):empty(4,"No selected observations in this snapshot; review the country brief.");
  $("inventory").innerHTML=scope.length?scope.map(r=>'<tr><td>'+esc(r.document)+'</td><td>'+labelStatus(r.status)+'</td><td>'+esc(r.next_step)+'</td></tr>').join(""):empty(3);
 }
 $("country").addEventListener("change",renderCountry);$("compare").addEventListener("change",renderCountry);
 $("source-country").innerHTML=opts(uniqueOptions(D.sources,"country",cn),"All geographies");$("source-category").innerHTML=opts(uniqueOptions(D.sources,"category"),"All categories");
 let page=1,sourceRows=[],projectRows=[],oppRows=[];const perPage=15;
 function renderSources(){
  const c=$("source-country").value,cat=$("source-category").value,q=$("source-search").value.toLowerCase().trim();
  sourceRows=D.sources.filter(s=>(!c||s.country===c)&&(!cat||s.category===cat)&&(!q||[s.title,s.publisher,s.note,s.kind,cn(s.country),s.period,...s.provenance.map(p=>p.id)].join(" ").toLowerCase().includes(q)));
  sourceRows.sort((a,b)=>a.title.localeCompare(b.title)||cn(a.country).localeCompare(cn(b.country)));const pages=Math.max(1,Math.ceil(sourceRows.length/perPage));page=Math.min(page,pages);
  $("sources-count").textContent=sourceRows.length+" of "+D.sources.length+" source references";
  $("source-page").textContent="Page "+page+" of "+pages;$("source-prev").disabled=page===1;$("source-next").disabled=page===pages;$("download-sources").disabled=!sourceRows.length;
  $("source-rows").innerHTML=sourceRows.length?sourceRows.slice((page-1)*perPage,page*perPage).map(s=>'<tr><td><strong>'+ext(s.url,s.title)+'</strong><small>'+esc(s.publisher)+(s.period?" · "+esc(s.period):"")+'</small></td><td>'+esc(cn(s.country))+'<small>'+esc(s.category)+'</small></td><td>'+esc(s.kind)+'<small>'+esc(s.access)+'</small></td><td>'+esc(s.provenance.map(p=>p.release+":"+p.id).join("; "))+'<small>Registry check: '+esc(s.checked||"not recorded")+' · '+esc(s.note||"Review original source.")+'</small></td></tr>').join(""):empty(4);
 }
 for(const id of ["source-country","source-category","source-search"])$(id).addEventListener(id==="source-search"?"input":"change",()=>{page=1;renderSources()});
 $("source-prev").addEventListener("click",()=>{page--;renderSources()});$("source-next").addEventListener("click",()=>{page++;renderSources()});
 $("download-sources").addEventListener("click",()=>csvDownload("bridgewell-source-register.csv",["country","category","title","publisher","url","kind","period","access","registry_checked","note","provenance"],sourceRows.map(r=>[r.country,r.category,r.title,r.publisher,r.url,r.kind,r.period,r.access,r.checked,r.note,r.provenance.map(p=>p.release+":"+p.id).join("; ")])));
 $("alignment-cards").innerHTML=D.alignment.map(r=>'<article class="card"><p class="eyebrow">Preliminary policy alignment</p><h3>'+esc(r.theme)+'</h3><p><strong>'+esc(r.priority)+'</strong></p><p>'+esc(r.evidence)+'</p><p><b>Potential service:</b> '+esc(r.service)+'</p><ul class="service-list">'+r.source_keys.map(k=>'<li>'+sourceLink(k)+'</li>').join("")+'</ul><p class="tiny">'+esc(r.caveat)+'</p><a class="text-link" href="'+esc(r.research)+'">Related Bridgewell research</a></article>').join("");
 $("project-country").innerHTML=opts(uniqueOptions(D.projects,"country",cn),"All geographies");
 function renderProjects(){const c=$("project-country").value;projectRows=D.projects.filter(r=>!c||r.country===c);$("project-count").textContent=projectRows.length+" selected operations";$("download-projects").disabled=!projectRows.length;$("project-rows").innerHTML=projectRows.length?projectRows.map(r=>'<tr><td><strong>'+esc(r.title)+'</strong><small>'+esc(r.project_id)+' · '+esc(r.sector)+'</small></td><td>'+esc(cn(r.country))+'</td><td>'+esc(r.approval_date)+'<small>'+esc(r.status)+' · '+esc(r.financing_type)+'</small></td><td>'+esc(r.currency)+' '+number(r.original_approved_amount)+'</td><td>'+sourceLink(r.source_key,"IDB project")+'<small>'+esc(r.note)+'</small></td></tr>').join(""):empty(5);}
 $("project-country").addEventListener("change",renderProjects);$("download-projects").addEventListener("click",()=>csvDownload("bridgewell-development-finance.csv",["country","project","sector","approval_date","status","currency","amount","original_source","note"],projectRows.map(r=>[r.country,r.title,r.sector,r.approval_date,r.status,r.currency,r.original_approved_amount,byKey.get(r.source_key)?.url,r.note])));
 $("opportunity-sector").innerHTML=opts(uniqueOptions(D.opportunities,"sector"),"All sectors");
 function localDate(){const t=new Date();return [t.getFullYear(),String(t.getMonth()+1).padStart(2,"0"),String(t.getDate()).padStart(2,"0")].join("-")}
 function renderOpps(){const sector=$("opportunity-sector").value,q=$("opportunity-search").value.trim().toLowerCase(),today=localDate();oppRows=D.opportunities.filter(r=>(!sector||r.sector===sector)&&(!q||[r.title,r.note,r.publisher,cn(r.country),r.sector].join(" ").toLowerCase().includes(q))).sort((a,b)=>a.deadline.localeCompare(b.deadline));$("opp-count").textContent=oppRows.length+" notices in this dated snapshot";$("download-opps").disabled=!oppRows.length;$("opp-rows").innerHTML=oppRows.length?oppRows.map(r=>'<tr><td><strong>'+ext(r.url,r.title)+'</strong><small>'+esc(r.publisher)+'</small></td><td>'+esc(cn(r.country))+'<small>'+esc(r.sector)+'</small></td><td>'+esc(r.deadline)+'<small><span class="status-label '+(r.deadline<today?"gap":"")+'">'+(r.deadline<today?"Listed date passed":"Recheck with publisher")+'</span></small></td><td>'+esc(r.note)+'</td></tr>').join(""):empty(4);}
 $("opportunity-sector").addEventListener("change",renderOpps);$("opportunity-search").addEventListener("input",renderOpps);$("download-opps").addEventListener("click",()=>csvDownload("bridgewell-opportunity-watchlist.csv",["id","country","sector","title","listed_deadline","publisher","url","notes","checked"],oppRows.map(r=>[r.id,r.country,r.sector,r.title,r.deadline,r.publisher,r.url,r.note,D.summary.as_of])));
 renderCountry();renderSources();renderProjects();renderOpps();
 $("load-status").textContent="Evidence snapshot "+D.summary.as_of+" · "+D.summary.sources+" source references · "+D.summary.country_profiles+" CARICOM profiles. No live source refresh or full-document ingestion.";
}
fetch("assets/intelligence.json",{credentials:"same-origin"}).then(r=>{if(!r.ok)throw new Error("HTTP "+r.status);return r.json()}).then(mount).catch(e=>{$("load-status").textContent="The integrated register could not be loaded. Please refresh or use the original evidence dashboards.";console.error(e)});
