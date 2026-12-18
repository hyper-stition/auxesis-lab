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
// The illustration cycles through all 16 grids and all three line positions.
let world=6, line=1;
const position=['first','middle','last'];
const legalColumns=['000','011','101','110'];
function deal() {
  const row=rows[line].map(mask=>bit(world,mask)).join('');
  const col=cols[line].map(mask=>bit(world,mask)).join('');
  const possible=legalColumns.filter(value=>value[line]===row[0]);
  $('example').textContent=`The row reader knows the ${position[line]} digit of the first column is ${row[0]}. Both ${possible.join(' and ')} fit. The column reader can give the ${position[line]} column exactly: ${col}.`;
  for (const [id,family] of [['rowboard',rows],['colboard',cols]]) {
    const g=$(id); g.replaceChildren();
    g.setAttribute('aria-label',family===rows?`The ${position[line]} row is ${row}.`:`The ${position[line]} column is ${col}.`);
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
  const correct=50+h/2;
  $('percent').textContent=h+'%';
  $('fixedRow').textContent=$('anyRow').textContent=correct+'%';
  $('calculation').textContent=h===100
    ? 'The row reader now sees every digit on every round. Being allowed to choose a column no longer helps either reader beat the other.'
    : 'With one row visible, every column has two equally likely answers. '+(h===0
      ? 'Choosing a different column still leaves a 50% chance of guessing correctly.'
      : `The row reader is always right with the full grid and right half the time without it: ${h}% + ½ × ${100-h}% = ${correct}% on either test.`);
  const fmt=n=>n.toLocaleString('en-US');
  const losses=65534-wins-ties;
  $('binary').textContent=wins===65534
    ? `At ${h}%, the row reader is more likely to be right on all 65,534 questions. `+(h===100
        ? 'Both readers can still report a column of their choice without error.'
        : `Yet when each reader chooses a column, the column reader scores 100% against ${correct}%.`)
    : `At ${h}%, the row reader does better on ${fmt(wins)} questions, the column reader on ${fmt(losses)}. They tie on ${fmt(ties)}.`;
}
$('subsidy').oninput=reversal;
for(const b of document.querySelectorAll('[data-p]')) b.onclick=()=>{$('subsidy').value=b.dataset.p;reversal();};
function scale() {
  const k=+$('rank').value, h={small:2**(1-k/2),zero:0,half:0.5}[$('regime').value];
  const a=h+(1-h)*2**(2-k), out=$('large'); out.replaceChildren();$('rankvalue').textContent=k;
  const fmt=x=>Number(x.toPrecision(7)).toString();
  for(const [key,val] of [
    ['Questions to choose from',(1n<<BigInt(2*k)).toLocaleString('en-US')],
    ['A sees both numbers',fmt(h*100)+'% of rounds'],
    ['Extra information for A, on average',fmt(h*k)+(h*k===1?' bit':' bits')],
    ['A chooses a question',fmt(a*100)+'% correct'],
    ['B chooses a question','100% correct'],
    ['A beats B on every fixed nonconstant question',h>2**(-k/2)?'Guaranteed':'Not guaranteed']
  ]) {
    const div=node('div',undefined,'stat');div.append(node('span',key),node('b',val));out.append(div);
  }
}
$('rank').oninput=scale;$('regime').onchange=scale;
deal();reversal();scale();

const names={H:'Haiku',S:'Sonnet',O:'Sol'}, arms=Object.keys(names);
const label=k=>`${names[k[0]]} searched, ${names[k[1]]} wrote`;
const keys=arms.flatMap(a=>arms.map(b=>a+b));
const example={id:'sympy__sympy-15017',selected:'OS',baseline:'HS'};
let records, visible=[], selected=example.selected, current=example.id, loading=false;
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
  const head=table.insertRow();head.append(node('th','Search'),...arms.map(i=>node('th',names[i])));
  const counts={};
  for(const i of arms) {
    const row=table.insertRow();row.append(node('th',names[i]));
    for(const w of arms) {
      const k=i+w, count=cases.reduce((v,c)=>v+score(c,k),0), pct=n?100*count/n:0;
      counts[k]=count;
      const btn=node('button');btn.setAttribute('aria-pressed',k===selected);btn.setAttribute('aria-label',`${label(k)}: ${count} of ${n} passed`);
      btn.append(node('b',n?`${+pct.toFixed(1)}%`:'—'),node('span',`${count} / ${n}`));btn.style.setProperty('--shade',`hsl(156 28% ${97-pct*.23}%)`);
      btn.onclick=()=>{
        selected=k;
        matrix();
        table.querySelector('[aria-pressed=true]').focus({preventScroll:true});
      };
      row.insertCell().append(btn);
    }
  }
  $('selectedPair').textContent=`Selected: ${label(selected)}`;
  const out=$('comparison');
  if(!n) {
    out.textContent='No bugs match these filters. Choose another repository or include all bug reports.';
  } else if(base===selected) {
    out.textContent='Both selections refer to the same patches. Choose a different result to compare.';
  } else {
    const both=cases.reduce((sum,c)=>sum+(score(c,selected)&&score(c,base)?1:0),0);
    const wins=counts[selected]-both, losses=counts[base]-both;
    const diff=+((wins-losses)*100/n).toFixed(1);
    const difference=diff===0?'Same pass rate':`${diff>0?'+':''}${diff} percentage point${Math.abs(diff)===1?'':'s'}`;
    out.replaceChildren(node('strong',`${counts[selected]} vs ${counts[base]} passed out of ${n}`),node('div',difference));
    for(const [desc,value] of [['Only the selected patch passed',wins],['Only the other patch passed',losses],['Both passed',both],['Both failed',n-both-wins-losses]]) {
      const stat=node('div',undefined,'stat');stat.append(node('span',desc),node('b',value));out.append(stat);
    }
    out.append(node('p',`Exact McNemar test, two-sided: p = ${+exact(wins,losses).toPrecision(4)}`,'fine'));
  }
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
const failureText={
  pytest_regression_fail:'The patch applied but failed a test for the reported bug.',
  no_blocks:'The reply contained no edit to apply.',
  ambiguous_match:'The text to replace appeared in more than one place.',
  no_match:'The text to replace did not match the file.',
  malformed_block:'The edit was incomplete or incorrectly formatted.',
  missing_file:'The proposed edit named a file that was not found.'
};
function card(c,k,heading) {
  const info=c.readers[k[0]], x=c.cells[k], ok=score(c,k), cv=info.coverage;
  const section=node('article',undefined,'card'+(ok?'':' lost'));
  section.append(node('div',heading+' / '+(ok?'Passed':'Failed'),'flag '+(ok?'pass':'fail')),node('h3',label(k)));
  const outcome=x.failure?failureText[x.failure]:!ok?'The tests passed, but the reply failed the chosen format requirement.':'All selected tests passed.';
  section.append(node('p',outcome));
  const packet=fold('Code and test output the writer received');
  if(!info.packet.snippets.length&&!info.packet.tests.length) packet.append(node('p','Only the bug report was available to the writer.'));
  for(const s of info.packet.snippets) {
    const url=`https://github.com/${c.repo}/blob/${c.commit}/${s.path}#L${s.start}-L${s.end}`;
    packet.append(link(`${s.path}:${s.start}–${s.end} ↗`,url),node('pre',s.text));
  }
  for(const t of info.packet.tests) packet.append(node('b',`${t.target} · exit ${t.code}`,'testrow'),node('pre',t.output+(t.truncated?'\n[truncated at acquisition]':'')));
  const patch=fold(x.applied?'Applied patch':'Unapplied proposal',true), text=x.diff||x.candidate;
  if(text) {
    const pre=node('pre');for(const l of text.split('\n')) pre.append(node('span',l||' ',l.startsWith('+')?'plus':l.startsWith('-')?'minus':''));patch.append(pre);
  } else patch.append(node('p','No complete edit was available.','fine'));
  const tests=fold(x.applied?`Test outcomes · pytest exit ${x.code}`:'Tests · not run',true);
  for(const [kind,ids] of [['Regression',c.regressions],['Control',c.controls]]) for(const id of ids) {
    const state=x.states[id]||(x.applied?'no result':'not run');tests.append(node('div',`${kind} · ${state}\n${id}`,'testrow '+(state==='passed'?'pass':'fail')));
  }
  const search=fold('What did the search cover?');
  search.append(node('p',`Search turns: ${info.turns}. Files from the reference fix that ${names[k[0]]} read: ${cv.files_hit} of ${cv.files_total}. Sections of code changed in that fix that the search covered in full: ${cv.hunks_hit} of ${cv.hunks_total}. The tests also accept different solutions.`),
    node('p',`Exact reply format: search ${info.strict?'yes':'no'}, patch ${x.strict?'yes':'no'}.`,'fine'));
  section.append(packet,patch,tests,search);return section;
}
function detail() {
  current=$('case').value;const index=visible.findIndex(c=>c.id===current),c=visible[index],box=$('detail');
  $('prev').disabled=index<=0;$('next').disabled=index<0||index===visible.length-1;
  if(!c) {box.replaceChildren(node('p','No bugs match. Clear the search or change the filters.'));return;}
  const issue=node('div',undefined,'issue'),text=fold('Full issue and base revision');
  text.append(link(`${c.repo} · ${c.commit.slice(0,10)} ↗`,`https://github.com/${c.repo}/tree/${c.commit}`),node('pre',c.issue));
  issue.append(node('div',c.id,'label'),node('h3',c.issue.split('\n')[0].replaceAll('`','')),text);
  const cards=node('div',undefined,'paired');cards.append(card(c,selected,'Selected'),card(c,$('baseline').value,'Comparison'));box.replaceChildren(issue,cards);
  if(location.protocol.startsWith('http')&&!$('replay').hidden) history.replaceState(null,'',`#replay/${current}/${selected}/${$('baseline').value}`);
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
$('baseline').value=example.baseline;
$('worked').onclick=()=>{
  for(const id of ['repo','mention','strict','result']) $(id).selectedIndex=0;
  $('search').value='';current=example.id;selected=example.selected;$('baseline').value=example.baseline;
  matrix();$('detail').scrollIntoView({block:'start'});
};
for(const id of ['repo','mention','strict','baseline']) $(id).onchange=matrix;
$('search').oninput=filterCases;$('result').onchange=filterCases;$('case').onchange=detail;
$('prev').onclick=()=>{$('case').selectedIndex--;detail();};$('next').onclick=()=>{$('case').selectedIndex++;detail();};
function route() {
  const [page,id,a,b]=location.hash.slice(1).split('/');
  if(page==='papers') return location.replace('https://auxesis.feint.cc/#papers');
  const name=page==='replay'?'replay':'theorem';
  document.title=(name==='replay'?'Software repairs':'Choosing a column')+' · AUXESIS Paper 06';
  for(const tab of document.querySelectorAll('main > section')) tab.hidden=tab.id!==name;
  for(const a of document.querySelectorAll('nav a')) {if(a.hash==='#'+name) a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');}
  if(name==='replay') {
    if(id) current=id;if(keys.includes(a)) selected=a;if(keys.includes(b)) $('baseline').value=b;
    if(records) matrix();else load();
  }
  scrollTo(0,0);
}
window.addEventListener('hashchange',route);route();
