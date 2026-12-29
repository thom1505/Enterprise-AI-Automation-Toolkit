"use strict";
const $=id=>document.getElementById(id);
const services={
development:{lead:"International development and strategic advisory",outputs:["Policy and donor-alignment review","Proposed results and delivery framework","Stakeholder and evidence requirements"]},
engineering:{lead:"Engineering and data science",outputs:["Technical desktop diagnostic","Assumptions, alternatives and verification plan","Agree professional review and fieldwork requirements"]},
digital:{lead:"Digital transformation and data science",outputs:["Workflow and data assessment","Responsible AI or digital-readiness options","Governance, acceptance and implementation plan"]},
economic:{lead:"Economic and commercial intelligence",outputs:["Country, sector or market evidence review","Source and coverage audit","Options and decision brief"]},
inclusion:{lead:"Inclusive development",outputs:["Evidence and stakeholder review","Inclusion and accessibility considerations","Results and data-gap framework"]},
communications:{lead:"Research communication and reporting",outputs:["Professional content or audience review","Draft report / communication options","Editorial and quality review"]}
};
let draft=null,draftText="";
const defaultPrompt="Complete the form to generate your local, non-binding project brief.";
function fileRefs(){return [...$("attachments").files].map(f=>{const d=window.BridgewellDocuments?.get(f);return {name:f.name,size_bytes:f.size,type:f.type||"unspecified",read_status:d?.status||"pending",...($("include-document-text")?.checked && d?.text ? {extracted_text:d.text}: {})}})}
function renderFiles(){const list=$("attachment-list");list.replaceChildren();for(const f of fileRefs()){const li=document.createElement("li");li.textContent=f.name+" ("+Math.ceil(f.size_bytes/1024)+" KB; local file)";list.append(li)}if(!list.childElementCount){const li=document.createElement("li");li.textContent="No document references selected.";list.append(li)}}
function invalidate(){draft=null;draftText="";$("brief").textContent=defaultPrompt;$("brief-download").disabled=true;$("brief-text").disabled=true;$("form-message").textContent="";}
function renderDraft(e){e.preventDefault();if(!$("engagement-form").reportValidity())return;
 const choice=$("service").value,s=services[choice];if(!s)return;
 draft={status:"LOCAL_DRAFT_NOT_SUBMITTED",created_at:new Date().toISOString(),organization:$("org").value.trim(),contact_role:$("role").value.trim(),service:$("service").selectedOptions[0].textContent,geography:$("geography").value.trim(),challenge:$("challenge").value.trim(),timing:$("timing").value,requested_output:$("output").value,indicative_specialism:s.lead,suggested_outputs:s.outputs,document_references:fileRefs(),limitations:"Non-binding draft. Files are not transmitted. Extracted text is included in JSON only if selected; no account or server registration. Agree scope, fees, secure transfer and approvals separately."};
 if(!draft.organization||!draft.challenge){$("form-message").textContent="Please enter a working organization name and describe the challenge.";draft=null;return}
 draftText=["BRIDGEWELL ADVISORY — LOCAL PROJECT BRIEF", "Not submitted or registered with Bridgewell","Organization: "+draft.organization,"Contact role: "+(draft.contact_role||"Not specified"),"Service: "+draft.service,"Geography: "+(draft.geography||"Not specified"),"Decision or challenge: "+draft.challenge,"Timing: "+draft.timing,"Desired output: "+draft.requested_output,"Indicative lead specialism: "+s.lead,"Potential deliverables:",...s.outputs.map(x=>"• "+x),"Document references:",...(draft.document_references.length?draft.document_references.map(f=>"• "+f.name+" ("+f.size_bytes+" bytes; "+f.read_status+")") : ["None"]),"","Next step: agree scoping conversation, responsibilities, fees, secure transfer and acceptance.",draft.limitations].join("\n");
 $("brief").textContent=draftText;$("brief-download").disabled=false;$("brief-text").disabled=false;$("form-message").textContent="Local brief generated. No project registration, message or file upload has been submitted.";
}
function download(filename,body,type){if(!draft)return;const url=URL.createObjectURL(new Blob([body],{type}));const a=document.createElement("a");a.href=url;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
$("engagement-form").addEventListener("submit",renderDraft);$("engagement-form").addEventListener("input",invalidate);
$("attachments").addEventListener("change",()=>{invalidate();renderFiles()});
$("engagement-form").addEventListener("reset",()=>setTimeout(()=>{invalidate();renderFiles()},0));
$("brief-download").addEventListener("click",()=>download("bridgewell-project-registration-draft.json",JSON.stringify(draft,null,2),"application/json"));
$("brief-text").addEventListener("click",()=>download("bridgewell-project-brief.txt",draftText,"text/plain;charset=utf-8"));
$("sample").addEventListener("click",()=>{$("org").value="Example Water Utility";$("role").value="Planning team";$("service").value="engineering";$("geography").value="Caribbean";$("challenge").value="Assess options for improving a hypothetical water distribution network and document assumptions, field verification and next steps."; $("timing").value="Within one month";$("output").value="Technical assessment";$("acknowledge").checked=false;$("attachments").value="";renderFiles();invalidate();$("form-message").textContent="Sample loaded. Review the privacy acknowledgement to generate a draft.";});
const preselect=new URLSearchParams(location.search).get("service");if(Object.hasOwn(services,preselect))$("service").value=preselect;
renderFiles();
