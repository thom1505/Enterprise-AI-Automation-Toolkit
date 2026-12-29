import * as pdfjs from 'pdfjs-dist/build/pdf.mjs';
import mammoth from 'mammoth/mammoth.browser.js';
import { unzipSync, strFromU8 } from 'fflate';

pdfjs.GlobalWorkerOptions.workerSrc = new URL('assets/document-reader-vendor/pdf.worker.min.mjs', document.baseURI).href;
const input = document.getElementById('attachments');
const form = document.getElementById('engagement-form');
const panel = document.getElementById('document-previews');
const records = new WeakMap();
let generation = 0, busy = false, urls = [];
window.BridgewellDocuments = {get: f => records.get(f)};
const MAX_FILE = 20 * 1024 * 1024, MAX_TEXT = 80000;
function node(tag, text) {const n=document.createElement(tag); if(text!==undefined)n.textContent=text; return n;}
function safeZip(bytes) {
  let total=0, count=0;
  return unzipSync(bytes,{filter: f => {
    total+=f.originalSize; count++;
    if(total>50*1024*1024 || count>3000) throw Error('Archive exceeds the local safety limit.');
    return true;
  }});
}
function xml(bytes) {
  const doc=new DOMParser().parseFromString(strFromU8(bytes),'application/xml');
  if(doc.querySelector('parsererror'))throw Error('Invalid spreadsheet XML.');
  return doc;
}
function spreadsheet(bytes) {
  const files=safeZip(bytes);
  const shared=files['xl/sharedStrings.xml'] ? [...xml(files['xl/sharedStrings.xml']).getElementsByTagName('si')].map(n=>n.textContent) : [];
  const sheets=Object.keys(files).filter(k=>/^xl\/worksheets\/sheet\d+\.xml$/.test(k)).sort();
  if(!sheets.length)throw Error('No worksheets found.');
  return sheets.map(k=>{
    const rows=[...xml(files[k]).getElementsByTagName('row')].map(row=>[...row.getElementsByTagName('c')].map(c=>{
      const v=c.getElementsByTagName('v')[0]?.textContent||'';
      const value=c.getAttribute('t')==='s' ? (shared[Number(v)]??'') : c.getAttribute('t')==='inlineStr' ? (c.getElementsByTagName('is')[0]?.textContent||'') : v;
      return (c.getAttribute('r')||'')+': '+value;
    }).join(' | '));
    return k+'\n'+rows.join('\n');
  }).join('\n\n');
}
async function readFile(f) {
  if(f.size>MAX_FILE)throw Error('File exceeds the 20 MB limit.');
  const ext=f.name.split('.').pop().toLowerCase();
  if(['png','jpg','jpeg'].includes(ext))return {status:'Image available for preview',text:''};
  if(!['pdf','docx','xlsx','csv','txt','zip'].includes(ext))throw Error('Unsupported format.');
  const buf=await f.arrayBuffer(), bytes=new Uint8Array(buf);
  let text='', status='Text read locally';
  if(ext==='txt'||ext==='csv')text=new TextDecoder('utf-8').decode(bytes);
  if(ext==='docx') {safeZip(bytes); text=(await mammoth.extractRawText({arrayBuffer:buf})).value;}
  if(ext==='xlsx') {text=spreadsheet(bytes); status='Worksheet values read locally';}
  if(ext==='zip') {const names=[]; let total=0; unzipSync(bytes,{filter:e=>{total+=e.originalSize;if(total>50*1024*1024||names.length>=3000)throw Error('Archive exceeds the local safety limit.');names.push(e.name);return false;}});text=names.join('\n');status='Archive file list only';}
  if(ext==='pdf') {
    const task=pdfjs.getDocument({data:bytes, isEvalSupported:false});
    const pdf=await task.promise;
    try {
      const parts=[];
      for(let i=1;i<=Math.min(pdf.numPages,100);i++) {
        const page=await pdf.getPage(i), content=await page.getTextContent();
        const pageText=content.items.map(x=>x.str||'').join(' ').trim();
        if(pageText)parts.push('Page '+i+'\n'+pageText);
        if(parts.join('\n').length>=MAX_TEXT)break;
      }
      text=parts.join('\n\n'); status='PDF text read locally (up to 100 pages)';
    } finally {await pdf.destroy();}
  }
  if(!text.trim())status='No text found. Scanned pages require OCR.';
  if(text.length>MAX_TEXT) {text=text.slice(0,MAX_TEXT);status+='; text truncated';}
  return {status,text};
}
function invalidateDraft() {form.dispatchEvent(new Event('input',{bubbles:true}));}
async function refresh() {
  const run=++generation; busy=true;
  urls.forEach(u=>URL.revokeObjectURL(u)); urls=[]; panel.replaceChildren();
  for(const f of [...input.files]) {
    if(run!==generation)return;
    const card=node('section');card.append(node('h3',f.name));
    const status=node('p','Reading locally...');card.append(status);panel.append(card);
    let result;
    try {result=await readFile(f);} catch(e) {result={status:'Could not read: '+e.message,text:''};}
    if(run!==generation)return;
    records.set(f,result);status.textContent=result.status;
    if(result.text) {const details=node('details');details.append(node('summary','View extracted text'));const pre=node('pre',result.text);pre.style.cssText='white-space:pre-wrap;overflow-wrap:anywhere;max-height:24rem;overflow:auto';details.append(pre);card.append(details);}
    if(f.size<=MAX_FILE) {
      const url=URL.createObjectURL(f);urls.push(url);
      const link=node('a','Download original');link.href=url;link.download=f.name;card.append(link);
      if(f.name.split('.').pop().toLowerCase()==='pdf' && result.status.startsWith('PDF text')) {
        const pdfUrl=URL.createObjectURL(new Blob([f],{type:'application/pdf'}));urls.push(pdfUrl);
        const open=node('a','Open PDF');open.href=pdfUrl;open.target='_blank';open.rel='noopener noreferrer';card.append(document.createTextNode(' | '),open);
      }
      if(['png','jpg','jpeg'].includes(f.name.split('.').pop().toLowerCase())) {const img=node('img');img.src=url;img.alt='Selected image preview';img.style.cssText='display:block;max-width:100%;max-height:240px';card.append(img);}
    }
  }
  if(run===generation){busy=false;invalidateDraft();}
}
input.addEventListener('change',refresh);
form.addEventListener('reset',()=>setTimeout(refresh,0));
document.getElementById('sample')?.addEventListener('click',()=>setTimeout(refresh,0));
form.addEventListener('submit',e=>{if(busy){e.preventDefault();e.stopImmediatePropagation();document.getElementById('form-message').textContent='Please wait for document reading to finish.';}},true);