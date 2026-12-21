"use strict";
for(const b of document.querySelectorAll(".nav-toggle")){
 const nav=document.getElementById(b.getAttribute("aria-controls"));
 if(nav)b.addEventListener("click",()=>{const open=b.getAttribute("aria-expanded")==="true";b.setAttribute("aria-expanded",String(!open));nav.classList.toggle("open",!open);});
}

// Preserve previously shared root hash links without redirecting the new homepage sections.
if (/\/(?:index\.html)?$/.test(location.pathname)) {
 const id=location.hash.slice(1);
 if(id==="directory") location.replace("research.html#directory");
 else if(id==="home-services"||id==="services-list") location.replace("index.html#services");
 else if(id==="team-list") location.replace("index.html#team");
 else if(["scope","scope-form","scope-service","scope-sector","scope-timing","scope-issue","scope-inputs","scope-example","scope-result","portfolio","published-research","portfolio-list","template","template-form","template-name","template-sector","template-options","template-download","template-result","overview","ask","question-form","knowledge-source","question","answer","review","drafts","audit","export","reset","events","analytics","metrics"].includes(id)) location.replace("client-platform.html"+location.hash);
}
