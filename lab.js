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
const positions=['top','middle','bottom'];
const legalColumns=['000','011','101','110'];
const worlds=Array.from({length:16},(_,i)=>i);
const digits=(world,line)=>line.map(mask=>bit(world,mask)).join('');
const compatible=(world,line)=>worlds.filter(x=>digits(x,line)===digits(world,line));
function draw(grid,world,visible,highlight=visible) {
  const description=[];
  grid.replaceChildren();
  for(const row of rows) {
    const text=[];
    for(const mask of row) {
      const shown=!visible||visible.includes(mask);
      const value=shown?bit(world,mask):'·';
      const cell=node('span',value,!shown?'hidden-digit':highlight?.includes(mask)?'seen':'');
      grid.append(cell);
      text.push(shown?value:'hidden');
    }
    description.push(text.join(' '));
  }
  grid.setAttribute('aria-label','Rows from top to bottom: '+description.join('; '));
}
let world=6, line=1;
function showMatches() {
  for(const [id,clue] of [['rowMatches',rows[line]],['colMatches',cols[(line+1)%3]]]) {
    const out=$(id);out.replaceChildren();
    for(const x of compatible(world,clue)) {
      const grid=node('div',undefined,'grid');grid.setAttribute('role','img');
      draw(grid,x,null,clue);out.append(grid);
    }
  }
}
function deal() {
  // Cycle through every grid and all three positions for each kind of clue.
  const j=(line+1)%3, row=rows[line], col=cols[j];
  const first=digits(world,cols[0]), value=first[line];
  const possible=legalColumns.filter(s=>s[line]===value);
  const other=j===0?1:j;
  $('example').textContent=`If we ask for column 1 in the example below, you must answer ${first}. If you can choose after seeing the clue, “column ${other+1}: ${digits(world,cols[other])}” also counts.`;
  draw($('fullboard'),world,null,cols[0]);
  draw($('rowboard'),world,row);
  draw($('colboard'),world,col);
  $('rowExplanation').textContent=`You know the ${positions[line]} digit of column 1 is ${value}. Only ${possible.join(' and ')} have a ${value} there. You’d still have to guess between two answers if you chose column 2 or 3.`;
  $('colExplanation').textContent=j===0
    ? `This time you can see column 1. You can give the exact answer, ${first}, under either rule.`
    : `All four answers for column 1 are still possible. If you can choose, you can report column ${j+1}: ${digits(world,col)}. You know all three digits.`;
  if(!$('matches').hidden) showMatches();
}
$('deal').onclick=()=>{world=(world+5)%16;line=(line+1)%3;deal();};
$('possibilities').onclick=()=>{
  const open=$('matches').hidden;
  $('matches').hidden=!open;
  $('possibilities').setAttribute('aria-expanded',open);
  $('possibilities').textContent=open?'Hide possible grids':'Show all grids that fit each clue';
  if(open) showMatches();
};

// Pick the grid and the clue independently. Changing the question keeps both.
let puzzle, clue;
const target=()=>$('rule').value==='free'?Number($('target').value):0;
function ask() {
  $('targetLabel').hidden=$('rule').value==='fixed';
  $('ask').textContent=`What are the digits in column ${target()+1}, from top to bottom?`;
}
function newRound() {
  puzzle=Math.floor(Math.random()*16);
  const lines=$('clue').value==='col'?cols:rows;
  clue=lines[Math.floor(Math.random()*3)];
  draw($('puzzle'),puzzle,clue);
  $('feedback').textContent='';
  $('target').value='0';
  $('rule').disabled=$('target').disabled=false;
  for(const b of $('answers').children) b.disabled=false;
  ask();
}
function submit(answer) {
  const col=cols[target()], correct=digits(puzzle,col);
  const options=new Set(compatible(puzzle,clue).map(x=>digits(x,col)));
  const why=options.size===1?'The clue showed the entire column.':
    options.size===2?'Two answers fit the clue: '+[...options].sort().join(' and ')+'.':'All four answers fit the clue.';
  $('feedback').textContent=`${answer===correct?'1 point':'0 points'}. You chose ${answer}. The full grid is now visible, with column ${target()+1} highlighted (${correct}). ${why}`;
  draw($('puzzle'),puzzle,null,col);
  $('rule').disabled=$('target').disabled=true;
  for(const b of $('answers').children) b.disabled=true;
  $('nextRound').focus({preventScroll:true});
}
for(const value of legalColumns) {
  const button=node('button',value);button.onclick=()=>submit(value);$('answers').append(button);
}
$('rule').onchange=$('target').onchange=ask;
$('clue').onchange=$('nextRound').onclick=newRound;
newRound();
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
    ? 'You see the whole grid every time, so you can answer for any column.'
    : h===0?'You always see just one row. You have two possible answers for each column.'
    : `Per 100 rounds, expect ${h} points from seeing the full grid and ${(100-h)/2} from guessing on the other ${100-h} rounds.`;
  $('verdict').textContent=h===0
    ? 'When we assign the column, the two clues give the same score. When you choose, seeing one column doubles your score.'
    : h===100?'The full grid gives you a higher score when we assign a column. When you choose, either option guarantees a point.'
    : `If we specify column 1, 2 or 3 in advance, you do better with the row or full grid (${correct}% versus 50%). If you choose after seeing the clue, you do better with one column (100% versus ${correct}%).`;
  const fmt=n=>n.toLocaleString('en-US');
  const losses=65534-wins-ties;
  $('binary').textContent=wins===65534
    ? `With a ${h}% chance of seeing the full grid instead of a row, you do better with that option on all 65,534 yes-or-no questions whose answers vary across grids.`
    : `At the current setting, seeing a column is better on ${fmt(losses)} questions. The row${h?' or full grid':''} is better on ${fmt(wins)}. The scores are equal on ${fmt(ties)}.`;
}
$('subsidy').oninput=reversal;
for(const b of document.querySelectorAll('[data-p]')) b.onclick=()=>{$('subsidy').value=b.dataset.p;reversal();};
// Paper VI §8: arithmetic on bytes in the same polynomial basis as check_phase2.py.
function multiply(a,b) {
  let value=0;
  while(b) {
    if(b&1) value^=a;
    b>>=1;
    a=(a<<1)^((a&128)?0x11b:0);
  }
  return value;
}
const powers64=new Uint8Array(256);
const powers128=new Uint8Array(256);
for(let y=0;y<256;y++) {
  let power=y;
  for(let i=0;i<6;i++) power=multiply(power,power);
  powers64[y]=power;
  powers128[y]=multiply(power,power);
}
const fields=[$('cellRow'),$('cellCol'),$('cellGuess')];
function predictCell() {
  const out=$('cellResult');
  if(fields.some(f=>!f.validity.valid)) {
    out.textContent='Use a whole number from 0 to 255 in each box.';
    return;
  }
  const [a,b,guess]=fields.map(f=>f.valueAsNumber);
  const matches=[], counts=new Uint16Array(256);
  let distinct=0;
  for(let y=0;y<256;y++) {
    const v=37^multiply(a,y)^powers128[multiply(b,y)]^powers64[y];
    if(counts[v]===0) distinct++;
    counts[v]++;
    if(v===guess) matches.push(y);
  }
  const list=matches.length?' Matching second numbers: '+matches.join(', ')+'.':'';
  out.replaceChildren(node('strong',`${matches.length} of 256 cases ${matches.length===1?'matches':'match'} your guess.`),
    node('span',`${list} There are ${distinct} possible answers, each equally likely. Your best chance is 1 in ${distinct}.`));
}
for(const field of fields) field.oninput=predictCell;
for(const button of document.querySelectorAll('[data-cell]')) {
  button.onclick=()=>{
    const values=button.dataset.cell.split(',');
    fields[0].value=values[0];fields[1].value=values[1];fields[2].value=37;
    predictCell();
  };
}
const numberFormat=new Intl.NumberFormat('en-US');
function percent(p) {
  const value=100*p;
  return Number(value>=0.1&&value<10?value.toFixed(4):value.toPrecision(4))+'%';
}
function scale() {
  const k=Number($('rank').value), q=2**k, interval=Math.sqrt(q)/2;
  const h={small:1/interval,zero:0,half:0.5}[$('regime').value];
  const fixed=(2*q-1)/(q*q);
  const withHelp=p=>h+(1-h)*p;
  $('rankvalue').textContent=k;
  $('regime').options[0].textContent=`Once in ${numberFormat.format(interval)} rounds`;
  const side=numberFormat.format(q), cells=numberFormat.format(BigInt(q)**2n);
  $('dimensions').textContent=`Each sheet has ${side} rows and ${side} columns: ${cells} questions.`;
  const even=percent(withHelp(0.5));
  $('evenA').textContent=h>0&&even==='50%'?'>50%':even;
  $('fixedA').textContent=percent(withHelp(fixed));
  $('fixedB').textContent=percent(fixed);
  $('choiceA').textContent=percent(withHelp(4/q));
  $('comparisonRule').textContent=h===0
    ? 'Both clues give the same amount of information. The scores tie on these two assigned questions. When you choose, you can always score with B.'
    : `With A you get both numbers on ${percent(h)} of rounds, an extra ${Number((h*k).toPrecision(6))} ${h*k===1?'bit':'bits'} on average. That’s enough to do better on every assigned question whose answer varies. With free choice, B is still better.`;
}
$('rank').oninput=scale;$('regime').onchange=scale;
$('resetScale').onclick=()=>{$('rank').value=8;$('regime').value='small';scale();};
deal();reversal();predictCell();scale();

const names={H:'Haiku',S:'Sonnet',O:'Sol'}, arms=Object.keys(names);
const label=k=>`${names[k[0]]} searched, ${names[k[1]]} wrote the fix`;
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
  $('selectedPair').textContent=`First: ${label(selected)}`;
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
    for(const [desc,value] of [['Only the first attempt passed',wins],['Only the second attempt passed',losses],['Both passed',both],['Both failed',n-both-wins-losses]]) {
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
  const packet=fold(`Code and test output given to ${names[k[1]]}`);
  if(!info.packet.snippets.length&&!info.packet.tests.length) packet.append(node('p',`${names[k[1]]} received only the bug report.`));
  for(const s of info.packet.snippets) {
    const url=`https://github.com/${c.repo}/blob/${c.commit}/${s.path}#L${s.start}-L${s.end}`;
    packet.append(link(`${s.path}:${s.start}–${s.end} ↗`,url),node('pre',s.text));
  }
  for(const t of info.packet.tests) packet.append(node('b',`${t.target} · exit ${t.code}`,'testrow'),node('pre',t.output+(t.truncated?'\n[truncated at acquisition]':'')));
  const patch=fold(x.applied?'Code changes':'Proposed edit',true), text=x.diff||x.candidate;
  if(text) {
    const pre=node('pre');for(const l of text.split('\n')) pre.append(node('span',l||' ',l.startsWith('+')?'plus':l.startsWith('-')?'minus':''));patch.append(pre);
  } else patch.append(node('p','No complete edit was available.','fine'));
  const tests=fold(x.applied?`Test outcomes · pytest exit ${x.code}`:'Tests · not run',true);
  for(const [kind,ids] of [['Regression',c.regressions],['Control',c.controls]]) for(const id of ids) {
    const state=x.states[id]||(x.applied?'no result':'not run');tests.append(node('div',`${kind} · ${state}\n${id}`,'testrow '+(state==='passed'?'pass':'fail')));
  }
  const search=fold('Compare the search with the original fix');
  search.append(node('p',`In ${info.turns} search steps, ${names[k[0]]} read ${cv.files_hit} of the ${cv.files_total} files in the original fix. The excerpts included ${cv.hunks_hit} of ${cv.hunks_total} changed sections in full, including surrounding lines. A different fix can also pass the tests.`),
    node('p',`Exact reply format: search ${info.strict?'yes':'no'}, patch ${x.strict?'yes':'no'}.`,'fine'));
  section.append(packet,patch,tests,search);return section;
}
function detail() {
  current=$('case').value;const index=visible.findIndex(c=>c.id===current),c=visible[index],box=$('detail');
  $('prev').disabled=index<=0;$('next').disabled=index<0||index===visible.length-1;
  if(!c) {box.replaceChildren(node('p','No bugs match. Clear the search or change the filters.'));return;}
  const issue=node('div',undefined,'issue'),text=fold('Bug report and original code');
  text.append(link(`${c.repo} · ${c.commit.slice(0,10)} ↗`,`https://github.com/${c.repo}/tree/${c.commit}`),node('pre',c.issue));
  issue.append(node('div',c.id,'label'),node('h3',c.issue.split('\n')[0].replaceAll('`','')),text);
  const cards=node('div',undefined,'paired');cards.append(card(c,selected,'First attempt'),card(c,$('baseline').value,'Second attempt'));box.replaceChildren(issue,cards);
  if(location.protocol.startsWith('http')&&!$('replay').hidden) history.replaceState(null,'',`#replay/${current}/${selected}/${$('baseline').value}`);
}
function showStudy() {
  const [,id,a,b]=location.hash.slice(1).split('/');
  if(id&&records.some(c=>c.id===id)) {
    current=id;
    if(keys.includes(a)) selected=a;
    if(keys.includes(b)) $('baseline').value=b;
    resetFilters();
    matrix();
    $('detail').scrollIntoView({block:'start'});
  } else matrix();
}
function ready(data) {
  records=data;$('loading').hidden=true;$('local').hidden=true;$('study').hidden=false;
  for(const repo of [...new Set(data.map(x=>x.repo))].sort()) $('repo').append(option(repo,repo));
  showStudy();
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
function resetFilters() {
  for(const id of ['repo','mention','strict','result']) $(id).selectedIndex=0;
  $('search').value='';
}
$('worked').onclick=()=>{
  resetFilters();
  current=example.id;selected=example.selected;$('baseline').value=example.baseline;
  matrix();$('detail').scrollIntoView({block:'start'});
};
for(const id of ['repo','mention','strict','baseline']) $(id).onchange=matrix;
$('search').oninput=filterCases;$('result').onchange=filterCases;$('case').onchange=detail;
$('prev').onclick=()=>{$('case').selectedIndex--;detail();};$('next').onclick=()=>{$('case').selectedIndex++;detail();};
function route() {
  const [page]=location.hash.slice(1).split('/');
  if(page==='papers') return location.replace('https://auxesis.feint.cc/#papers');
  const name=page==='replay'?'replay':'theorem';
  const chapter=page==='questions'?'questions':name;
  document.title=(chapter==='questions'?$('sheetTitle'):$(name).querySelector('h1')).textContent+' · AUXESIS';
  for(const tab of document.querySelectorAll('main > section')) tab.hidden=tab.id!==name;
  for(const a of document.querySelectorAll('.site-nav a')) {
    if(a.hash==='#'+chapter) a.setAttribute('aria-current','location');
    else a.removeAttribute('aria-current');
  }
  if(chapter==='questions') $('questions').scrollIntoView({block:'start'});
  else scrollTo(0,0);
  if(name==='replay') {
    if(records) showStudy();else load();
  }
}
window.addEventListener('hashchange',route);route();
