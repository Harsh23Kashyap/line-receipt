import {transform, classify} from './receipt.mjs?v=8e889deb2822';
const $ = id => document.getElementById(id);
let data, bases, selected, filtered = [], page = 0, arm = 'source';
const pageSize = 8;
function original() { return bases.get(selected.case); }
function changed() { return transform(original().lines, selected.sites, arm === 'candidate'); }
function noteKey() { return 'line-receipt-v1/' + selected.id; }
function loadNote() {
  try { $('note').value = localStorage.getItem(noteKey()) || ''; $('notestatus').textContent = ''; }
  catch { $('note').value = ''; $('notestatus').textContent = 'Device storage is unavailable. Include your note in the export.'; }
}
function codeView(target, lines, label, expected) {
  target.replaceChildren();
  const centers = [label, expected].filter(Number.isInteger);
  const indices = new Set();
  for (const center of centers) for(let i=Math.max(1,center-4);i<=Math.min(lines.length,center+4);i++) indices.add(i);
  if (!indices.size) for(let i=1;i<=Math.min(lines.length,12);i++) indices.add(i);
  let previous = 0;
  for(const i of [...indices].sort((a,b)=>a-b)) {
    if(previous && i>previous+1) target.append(document.createTextNode('       ⋯\n'));
    const line=document.createElement('span');line.className='code-line';
    if(i===label) line.classList.add('returned');
    if(i===expected) line.classList.add('expected');
    line.textContent=`${i===expected?'◆':' '} ${i===label?'●':' '} ${String(i).padStart(4)}  ${lines[i-1]}`;
    target.append(line);previous=i;
  }
}
function renderSelected() {
  const r=selected[arm], state=classify(r);
  $('caseid').textContent=selected.id;
  $('verdict').textContent=state==='aligned'?'The label follows the fault.':state==='drift'?'The label and fault have separated.':'The receipt cannot certify this transformation.';
  $('receipt').textContent=`Returned line ${r.label}. ${r.expected_line===null?'No verified token anchor.':`Expected line ${r.expected_line}. Difference ${Math.abs(r.label-r.expected_line)}.`} ${r.outside_tolerance?'Outside the evaluator’s two-line tolerance.':''}`;
  codeView($('before'),original().lines,selected.original_label,selected.original_label);
  codeView($('after'),changed().split('\n'),r.label,r.expected_line);
  $('checks').textContent=JSON.stringify({helper:arm==='source'?'Unchanged archived helper':'Position-preserving repair',insertion_sites:selected.sites,receipt:r},null,2);
  loadNote();renderList();
}
function renderList() {
  $('selection-status').textContent=filtered.some(r=>r.id===selected.id)?'Selected saved transformation.':'Pinned comparison: this selected case is outside the current filter. Choose another case to replace it.';
  $('count').textContent=`${filtered.length} matching · page ${page+1} of ${Math.max(1,Math.ceil(filtered.length/pageSize))}`;
  $('cases').replaceChildren();
  for(const row of filtered.slice(page*pageSize,(page+1)*pageSize)) {
    const button=document.createElement('button');button.textContent=`${row.fault} · ${row.case.split('/').at(-1)} · ${row.strength} comments · seed ${row.seed}`;
    button.setAttribute('aria-pressed',String(row.id===selected.id));
    button.onclick=()=>{selected=row;renderSelected();};$('cases').append(button);
  }
  if(!filtered.length) $('cases').textContent='No matching cases. Try another search or filter.';
  $('prev').disabled=page===0;$('next').disabled=(page+1)*pageSize>=filtered.length;
}
function filter() {
  const query=$('search').value.trim().toLowerCase(),mode=$('filter').value;
  filtered=data.rows.filter(r=>r.id.toLowerCase().includes(query)&&(mode==='all'||classify(r[arm])===mode));page=0;renderList();
}
function chart() {
  const ns='http://www.w3.org/2000/svg',svg=$('chart');
  function add(tag,attributes,text) {const el=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attributes))el.setAttribute(k,v);if(text)el.textContent=text;svg.append(el);}
  [1,2,4,8].forEach((n,i)=>{const errors=data.strengths[n].strict_errors,x=50+i*130,height=errors*1.8;
    add('rect',{x,y:190-height,width:65,height:Math.max(height,2),fill:'#174ed1'});
    add('text',{x:x+32,y:178-height,'text-anchor':'middle',fill:'#172b40','font-size':18},String(errors));
    add('text',{x:x+32,y:220,'text-anchor':'middle',fill:'#536476','font-size':14},`${n} comment${n===1?'':'s'}`);
  });
}
async function start() {
  $('load').textContent='Loading saved evidence…';$('retry').hidden=true;
  try {
    const response=await fetch('data.json');if(!response.ok)throw new Error(`HTTP ${response.status}`);
    data=await response.json();if(data.rows?.length!==1536||data.cases?.length!==128)throw new Error('Unexpected evidence shape');
    bases=new Map(data.cases.map(c=>[c.id,c]));selected=data.rows.find(r=>r.strength===4&&r.seed===11);
    $('load').textContent='Saved evidence loaded. No live model calls.';$('app').hidden=false;$('export').disabled=false;
    chart();filter();renderSelected();
  } catch(error) {$('load').textContent=`Evidence could not be loaded (${error.message}). Retry to continue.`;$('retry').hidden=false;}
}
$('retry').onclick=start;$('search').oninput=filter;$('filter').onchange=filter;
for(const input of document.querySelectorAll('[name=arm]'))input.onchange=()=>{arm=input.value;filter();renderSelected();};
$('prev').onclick=()=>{page--;renderList();};$('next').onclick=()=>{page++;renderList();};
$('save').onclick=()=>{try{localStorage.setItem(noteKey(),$('note').value);$('notestatus').textContent='Note saved on this device.';}catch{$('notestatus').textContent='Could not save. Export the receipt to retain your note.';}};
$('cancel').onclick=loadNote;
$('clear').onclick=()=>{try{localStorage.removeItem(noteKey());$('note').value='';$('notestatus').textContent='Saved note cleared.';}catch{$('notestatus').textContent='Could not clear device storage.';}};
$('export').onclick=()=>{
  const receipt={case:selected.id,helper:arm,original_source:original().code,transformed_source:changed(),insertion_sites:selected.sites,receipt:selected[arm],note:$('note').value,scope:'Saved static comment-only receipt; no program execution, model accuracy result or general semantic-equivalence proof.',source:'https://doi.org/10.5281/zenodo.18803969'};
  const url=URL.createObjectURL(new Blob([JSON.stringify(receipt,null,2)],{type:'application/json'}));
  const link=document.createElement('a');link.href=url;link.download='line-receipt-'+selected.id.replaceAll('/','-')+'.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
start();
