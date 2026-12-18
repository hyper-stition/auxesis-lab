'use strict';
const $ = id => document.getElementById(id);
const node = (tag, text, cls) => {
  const el = document.createElement(tag);
  if (text !== undefined) el.textContent = text;
  if (cls) el.className = cls;
  return el;
};
function link(text, url) { const a = node('a',text); a.href=url; return a; }
function option(value,label) { return new Option(label,value); }
const rows=[[1,2,3],[4,8,12],[5,10,15]], cols=rows.map((_,i)=>rows.map(r=>r[i]));
const pc = new Uint8Array(65536);
for (let i=1;i<pc.length;i++) pc[i]=pc[i>>1]+(i&1);
const bit=(world,cell)=>pc[world&cell]%2;
function groups(lines) {
  return lines.flatMap(([a,b])=>{
    const masks=[0,0,0,0];
    for (let x=0;x<16;x++) masks[bit(x,a)*2+bit(x,b)] |= 1<<x;
    return masks;
  });
}
function errors(masks,f) {
  let mistakes=0;
  for (const mask of masks) { const c=pc[mask&f]; mistakes+=Math.min(c,4-c); }
  return mistakes;
}
const histogram=new Map(), A=groups(rows), B=groups(cols);
for (let f=1;f<65535;f++) {
  const key=errors(A,f)*64+errors(B,f);
  histogram.set(key,1+(histogram.get(key)||0));
}
let world=9, line=0;
function deal() {
  for (const [id,family] of [['rowboard',rows],['colboard',cols]]) {
    const g=$(id); g.replaceChildren();
    for (const mask of rows.flat()) {
      const i=family[line].indexOf(mask);
      const cell=node('span',i<0?'·':bit(world,mask),i<0?'':i===2?'inferred':'seen');
      cell.title=i<0?'Unobserved':i===2?'Deduced by parity':'Observed'; g.append(cell);
    }
  }
}
$('deal').onclick=()=>{world=(world+5)%16;line=(line+1)%3;deal();};
function reversal() {
  const h=+$('subsidy').value; let wins=0,ties=0;
  for(const [key,n] of histogram) {
    const diff=100*(key%64)-(100-h)*(key>>6);
    if(diff>0) wins+=n;
    if(!diff) ties+=n;
  }
  $('percent').textContent=h+'%';$('wins').textContent=wins.toLocaleString('en-US');
  $('split').textContent=`B wins ${(65534-wins-ties).toLocaleString('en-US')} · ${ties.toLocaleString('en-US')} tied`;
  $('bars').replaceChildren();
  for(const [name,value] of [['A',50+h/2],['B',100]]) {
    const bar=node('div',undefined,'bar '+name.toLowerCase()), track=node('div'), fill=node('i');
    fill.style.width=value+'%'; track.append(fill);bar.append(node('b',name),track,node('b',value+'%'));$('bars').append(bar);
  }
}
$('subsidy').oninput=reversal;
for(const b of document.querySelectorAll('[data-p]')) b.onclick=()=>{$('subsidy').value=b.dataset.p;reversal();};
function scale() {
  const k=+$('rank').value, h={small:2**(1-k/2),zero:0,half:0.5}[$('regime').value];
  const a=h+(1-h)*2**(2-k), out=$('large'); out.replaceChildren();$('rankvalue').textContent=k;
  const fmt=x=>Number(x.toPrecision(7)).toString();
  for(const [key,val] of [['Extra information',fmt(h*k)+' bits'],['A on B’s menu',fmt(a*100)+'%'],['B on its menu','100%'],['All single-answer tests',h>2**(-k/2)?'A wins':'No guarantee']]) {
    const div=node('div',undefined,'stat');div.append(node('span',key),node('b',val));out.append(div);
  }
}
$('rank').oninput=scale;$('regime').onchange=scale;
deal();reversal();scale();

const library=[
 ['capacity','The Capacity to Return','What has to survive material renewal for a tissue to recover the ability to recover again?'],
 ['mathematics','Stationary Shielding, Exact Reduction, and Regeneration in Finite Markov Systems','A stationary census can conceal the difference between a repaired system and one with a different future.'],
 ['evidence','Conditional Value of Information in Finite Sequential Decision Problems','When can an observation worth nothing on its own change which observation to buy next?'],
 ['monitor','Finite-Sample Audit Threshold Calibration and the Safety of AI-Control Monitoring','An audit budget fixed in expectation and one enforced on a particular batch give different guarantees.'],
 ['observation','Scheduled and Event-Triggered Observation','Two observers share a hard read budget. One sets a clock; the other can react to an event. Which records distinguish the underlying processes?'],
 ['vi','From Return to Auxesis','How could a temporary episode leave a lasting capacity to acquire further capacities? A decision-theoretic test, a separation theorem and a proposed experiment.']
];
library.forEach(([dir,title,description],i)=>{
  const item=node('div',undefined,'paper'), text=node('div');text.append(node('h2',title),node('p',description));
  item.append(node('span','0'+(i+1),'eyebrow'),text,link('PDF ↗',(i===5?'research/paper-vi':'papers/'+dir)+'/paper.pdf'));$('library').append(item);
});
const names={H:'Haiku',S:'Sonnet',O:'Sol'}, arms=Object.keys(names);
const label=k=>`${names[k[0]]} → ${names[k[1]]}`;
const keys=arms.flatMap(a=>arms.map(b=>a+b));
let records, visible=[], selected='OS', current='sympy__sympy-15017', loading=false;
function score(c,k) {
  const rule=$('strict').value, cell=c.cells[k];
  if(['both','action'].includes(rule)&&!c.readers[k[0]].strict) return 0;
  if(['both','patch'].includes(rule)&&!cell.strict) return 0;
  return cell.pass_test;
}
function exact(w,l) {
  const n=w+l; let term=2**(-n),p=term;
  for(let k=1;k<=Math.min(w,l);k++) {term*=(n-k+1)/k;p+=term;}
  return Math.min(1,2*p);
}
function subset() {
  return records.filter(c=>(!$('repo').value||$('repo').value===c.repo)&&(!$('mention').value||$('mention').value===String(c.mentioned)));
}
function matrix() {
  const base=$('baseline').value, cases=subset(), n=cases.length, table=$('matrix');
  while(table.rows.length) table.deleteRow(0);
  const head=table.insertRow();head.append(node('th','Source'),...arms.map(i=>node('th',names[i])));
  for(const i of arms) {
    const row=table.insertRow();row.append(node('th',names[i]));
    for(const w of arms) {
      const k=i+w, count=cases.reduce((v,c)=>v+score(c,k),0), pct=n?Math.round(count*100/n):0;
      const btn=node('button');btn.setAttribute('aria-pressed',k===selected);btn.setAttribute('aria-label',`${label(k)}: ${count} of ${n}`);
      btn.append(node('b',n?pct+'%':'—'),node('span',`${count} / ${n}`));btn.style.setProperty('--shade',`hsl(156 28% ${97-pct*.23}%)`);
      btn.onclick=()=>{selected=k;matrix();};row.insertCell().append(btn);
    }
  }
  const diffs=cases.map(c=>score(c,selected)-score(c,base)), wins=diffs.filter(x=>x>0).length, losses=diffs.filter(x=>x<0).length;
  const d=n?(wins-losses)*100/n:0;
  const count=(v,word)=>`${v} ${word}${v===1?'':word==='loss'?'es':'s'}`;
  $('comparison').replaceChildren(node('b',label(selected)),node('div',n?`${d>0?'+':''}${+d.toFixed(1)} pp`:'—','big'),node('div',`${count(wins,'win')} · ${count(losses,'loss')} · ${count(n-wins-losses,'tie')}`),node('div',n?`p = ${+exact(wins,losses).toPrecision(4)}`:'No matched tasks'));
  filterCases();
}
function filterCases() {
  const q=$('search').value.trim().toLowerCase(), base=$('baseline').value;
  visible=subset().filter(c=>{
    const s=score(c,selected), diff=s-score(c,base);
    return (c.id+' '+c.issue).toLowerCase().includes(q)&&({'':true,win:diff>0,loss:diff<0,tie:!diff,fail:!s})[$('result').value];
  });
  $('case').replaceChildren(...visible.map(c=>option(c.id,c.id+' · '+c.issue.split('\n')[0].slice(0,75))));
  $('found').textContent=visible.length+(visible.length===1?' matching bug':' matching bugs');
  $('case').value=visible.some(x=>x.id===current)?current:visible[0]?.id||'';
  detail();
}
function fold(title,open=false) {
  const d=node('details');d.open=open;d.append(node('summary',title));return d;
}
function card(c,k,heading) {
  const info=c.readers[k[0]], x=c.cells[k], ok=score(c,k), cv=info.coverage;
  const section=node('article',undefined,'card'+(ok?'':' lost'));
  section.append(node('div',heading+' / '+(ok?'Pass':'Fail'),'flag '+(ok?'pass':'fail')),node('h3',label(k)),node('p',`${info.turns} turns · files ${cv.files_hit}/${cv.files_total} · hunks ${cv.hunks_hit}/${cv.hunks_total}`,'fine'));
  const outcome=x.failure?x.failure.replaceAll('_',' '):!ok?'Passed pytest; excluded by strict scoring':'All selected tests passed';
  section.append(node('p',outcome),node('p',`Strict actions: ${info.strict?'yes':'no'} · Strict patch: ${x.strict?'yes':'no'}`,'fine'));
  const packet=fold(`Evidence · ${info.packet.snippets.length} spans, ${info.packet.tests.length} traces`);
  for(const s of info.packet.snippets) {
    const url=`https://github.com/${c.repo}/blob/${c.commit}/${s.path}#L${s.start}-L${s.end}`;
    packet.append(link(`${s.path}:${s.start}–${s.end} ↗`,url),node('pre',s.text));
  }
  for(const t of info.packet.tests) packet.append(node('b',`${t.target} · exit ${t.code}`,'testrow'),node('pre',t.output+(t.truncated?'\n[truncated at acquisition]':'')));
  const patch=fold(x.applied?'Applied patch':'Unapplied proposal',true), text=x.diff||x.candidate;
  if(text) {
    const pre=node('pre');for(const l of text.split('\n')) pre.append(node('span',l||' ',l.startsWith('+')?'plus':l.startsWith('-')?'minus':''));patch.append(pre);
  } else patch.append(node('p','No complete edit block returned.','fine'));
  const tests=fold(x.applied?`Test outcomes · pytest exit ${x.code}`:'Tests · not run',true);
  for(const [kind,ids] of [['Regression',c.regressions],['Control',c.controls]]) for(const id of ids) {
    const state=x.states[id]||(x.applied?'no result':'not run');tests.append(node('div',`${kind} · ${state}\n${id}`,'testrow '+(state==='passed'?'pass':'fail')));
  }
  section.append(packet,patch,tests);return section;
}
function detail() {
  current=$('case').value;const index=visible.findIndex(c=>c.id===current),c=visible[index],box=$('detail');
  $('prev').disabled=index<=0;$('next').disabled=index<0||index===visible.length-1;
  if(!c) {box.replaceChildren(node('p','No bugs match. Clear the search or change the filters.'));return;}
  const issue=node('div',undefined,'issue'),text=fold('Full issue and base revision');
  text.append(link(`${c.repo} · ${c.commit.slice(0,10)} ↗`,`https://github.com/${c.repo}/tree/${c.commit}`),node('pre',c.issue));
  issue.append(node('div',c.id,'label'),node('h3',c.issue.split('\n')[0]),text);
  const cards=node('div',undefined,'paired');cards.append(card(c,selected,'Selected'),card(c,$('baseline').value,'Comparison'));box.replaceChildren(issue,cards);
  if(location.protocol.startsWith('http')) history.replaceState(null,'',`#replay/${current}/${selected}/${$('baseline').value}`);
}
function ready(data) {
  records=data;$('loading').hidden=true;$('local').hidden=true;$('study').hidden=false;
  for(const repo of [...new Set(data.map(x=>x.repo))].sort()) $('repo').append(option(repo,repo));
  matrix();
}
async function load() {
  if(loading||records) return;
  loading=true;
  try {
    if(location.protocol==='file:') throw new Error('Choose the downloaded case file to inspect the replays.');
    const response=await fetch('data/cases.json');if(!response.ok) throw new Error('Could not load the case file.');ready(await response.json());
  } catch(e) { $('loading').textContent=e.message;$('local').hidden=false; }
  finally {loading=false;}
}
$('json').onchange=async e=>{if(e.target.files[0]) ready(JSON.parse(await e.target.files[0].text()));};
for(const k of keys) $('baseline').append(option(k,label(k)));
$('baseline').value='HS';
for(const id of ['repo','mention','strict','baseline']) $(id).onchange=matrix;
$('search').oninput=filterCases;$('result').onchange=filterCases;$('case').onchange=detail;
$('prev').onclick=()=>{$('case').selectedIndex--;detail();};$('next').onclick=()=>{$('case').selectedIndex++;detail();};
function route() {
  const [page,id,a,b]=location.hash.slice(1).split('/');
  const name=['replay','papers'].includes(page)?page:'theorem';
  for(const tab of document.querySelectorAll('main > section')) tab.hidden=tab.id!==name;
  for(const a of document.querySelectorAll('nav a')) {if(a.hash==='#'+name) a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');}
  if(name==='replay') {
    if(id) current=id;if(keys.includes(a)) selected=a;if(keys.includes(b)) $('baseline').value=b;
    if(records) matrix();else load();
  }
  scrollTo(0,0);
}
window.addEventListener('hashchange',route);route();
