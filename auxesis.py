"""Cross every evidence source with every fresh writer. Python 3.10+, no packages."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from math import comb
import os
from pathlib import Path
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parent
ARMS = {'H':'Haiku', 'S':'Sonnet', 'O':'Sol'}


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def load_cases():
    return json.loads((ROOT/'data'/'cases.json').read_text(encoding='utf-8'))


def packet(reads, tests=()):
    """Project onto observable fields; merge identical/adjacent source spans."""
    files = defaultdict(dict)
    for read in reads:
        start = read['start']
        lines = read['text'].split('\n')
        if start < 1 or read.get('end', start+len(lines)-1) != start+len(lines)-1:
            raise ValueError('inconsistent line range')
        out = files[read['path']]
        for n, line in enumerate(lines, start):
            if out.setdefault(n, line) != line:
                raise ValueError('different snapshots of the same line')
    snippets = []
    for path, source in sorted(files.items()):
        numbers = sorted(source)
        for n in numbers:
            if n-1 not in source:
                start = n
            if n+1 not in source:
                snippets.append(dict(path=path, start=start, end=n,
                                     text='\n'.join(source[j] for j in range(start,n+1))))
    traces = {}
    for test in tests:
        record = {k:test[k] for k in ('target','code','output')}
        record['truncated'] = test.get('truncated', False)
        if traces.setdefault(record['target'],record) != record:
            raise ValueError('conflicting test outputs')
    return dict(snippets=snippets, tests=[traces[k] for k in sorted(traces)])


def prompt(issue, evidence):
    parts = ['ISSUE',issue,'EVIDENCE']
    for s in evidence['snippets']:
        parts.extend((f"FILE: {s['path']}", f"Lines {s['start']}–{s['end']} (inclusive):",s['text']))
    for test in evidence['tests']:
        parts.extend((f"TEST: {test['target']} (exit {test['code']}, truncated={test['truncated']})",test['output']))
    return '\n'.join(parts)


def command(argv, timeout=90):
    """One fresh process per call. No shell expansion or silent error-to-score conversion."""
    def write(text):
        r = subprocess.run(argv, input=text.encode(), capture_output=True, timeout=timeout, check=True)
        reply = r.stdout.decode('utf-8')
        if not reply.strip():
            raise ValueError('command returned an empty reply')
        return reply
    return write


def chat(model, base_url='http://localhost:11434/v1', key_env=None, timeout=90, **options):
    """Stateless OpenAI-compatible chat/completions adapter; no requests until called."""
    def write(text):
        headers = {'Content-Type':'application/json'}
        if key_env:
            if not base_url.startswith(('https://','http://localhost:','http://127.0.0.1:')):
                raise ValueError('use HTTPS for remote credentials')
            headers['Authorization'] = 'Bearer '+os.environ[key_env]
        body = dict(options, model=model, messages=[dict(role='user',content=text)])
        request = urllib.request.Request(base_url.rstrip('/')+'/chat/completions',
                                         data=canonical(body).encode(),headers=headers)
        with urllib.request.urlopen(request,timeout=timeout) as response:
            reply = json.load(response)['choices'][0]['message']['content']
        if not isinstance(reply,str) or not reply.strip():
            raise ValueError('model returned no text')
        return reply
    return write


def replay(tasks, investigators, writers, grade, *, instruction=''):
    """Yield one result per task × investigator × writer. Tool access belongs to the host."""
    seen = set()
    for task in tasks:
        key = task['id']
        if key in seen:
            raise ValueError('duplicate task ID: '+key)
        seen.add(key)
        # Acquisition is complete before any answer is graded. Do not give investigator
        # callbacks the test labels, reference patch or hidden state in task.
        prompts = {}
        for name, read in investigators.items():
            raw = read({'id':key, 'issue':task['issue']})
            evidence = packet(raw['snippets'], raw.get('tests',()))
            prompts[name] = instruction + prompt(task['issue'],evidence)
        for name, text in prompts.items():
            for writer, write in writers.items():
                answer = write(text)
                result = grade(task,answer)
                if type(result) not in (int,bool) or result not in (0,1):
                    raise ValueError('grader must return a binary outcome')
                yield dict(id=key, investigator=name, writer=writer, passed=int(result),
                           prompt_sha256=sha256(text.encode()).hexdigest(), answer=answer)


def matrix(rows):
    by_cell = defaultdict(dict)
    for row in rows:
        key = row['investigator'],row['writer']
        if row['id'] in by_cell[key] or type(row['passed']) not in (bool,int) or row['passed'] not in (0,1):
            raise ValueError('duplicate cell or invalid outcome')
        by_cell[key][row['id']] = int(row['passed'])
    sources = sorted({i for i,w in by_cell})
    writers = sorted({w for i,w in by_cell})
    if not by_cell or len(by_cell)!=len(sources)*len(writers) or len({frozenset(d) for d in by_cell.values()})!=1:
        raise ValueError('a complete paired matrix is required')
    return {i:{w:dict(passes=sum(by_cell[i,w].values()), n=len(by_cell[i,w]),
                         rate=sum(by_cell[i,w].values())/len(by_cell[i,w])) for w in writers} for i in sources}


def compare(cases,left,right):
    diffs = [c['cells'][left]['pass_test'] - c['cells'][right]['pass_test'] for c in cases]
    wins, losses = diffs.count(1), diffs.count(-1)
    n = wins+losses
    p = min(1,2*sum(comb(n,j) for j in range(min(wins,losses)+1))/2**n)
    return dict(wins=wins, losses=losses, ties=len(diffs)-n, difference=sum(diffs)/len(diffs), mcnemar_p=p)


def published(cases):
    for c in cases:
        for k,v in c['cells'].items():
            passed = bool(v['applied'] and v['code']==0 and v['states']==dict.fromkeys(c['regressions']+c['controls'],'passed'))
            if passed!=v['pass_test'] or v['applied']!=bool(v['diff']):
                raise ValueError(f"inconsistent grade: {c['id']} {k}")
            yield dict(id=c['id'], investigator=k[0], writer=k[1], passed=int(passed))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',nargs='?',choices=['verify','export','score'],default='verify')
    cli.add_argument('--file',type=Path,help='input for score, output for export (JSONL)')
    cli.add_argument('--id',help='export one issue')
    args = cli.parse_args()
    if args.mode=='score':
        if not args.file:
            cli.error('score needs --file')
        with args.file.open(encoding='utf-8') as f:
            print(json.dumps(matrix(json.loads(line) for line in f),indent=2))
        return
    cases=load_cases()
    if args.mode=='export':
        if not args.file:
            cli.error('export needs --file')
        if args.id:
            cases=[x for x in cases if x['id']==args.id]
            if not cases:
                cli.error('unknown issue ID')
        with args.file.open('x',encoding='utf-8') as f:
            for case in cases:
                for arm,item in case['readers'].items():
                    # Keep routing metadata outside the model input.
                    print(canonical(dict(id=case['id'], investigator=arm,
                                         prompt=prompt(case['issue'],item['packet']))),file=f)
        return
    m = matrix(published(cases))
    ref=json.loads((ROOT/'data/recovery.json').read_text(encoding='utf-8'))
    for i in ARMS:
        for w in ARMS:
            if m[i][w]['passes']!=ref['matrix'][i+w]['count'] or m[i][w]['n']!=100:
                raise ValueError('matrix differs from the reported results')
    for pair,expected in ref['contrasts'].items():
        outcome=compare(cases,*pair.split(' - '))
        if any(outcome[k]!=expected[k] for k in ('wins','losses','ties')) or outcome['mcnemar_p']!=expected['p']:
            raise ValueError('paired contrast mismatch: '+pair)
    print('Verified 900 archived grades and 18 single-role switches. Rows: evidence; columns: writer.')
    print('             Haiku  Sonnet     Sol')
    for i,name in ARMS.items():
        print(f'{name:<10}'+''.join(f"{m[i][w]['rate']:8.0%}" for w in ARMS))
    print('Sol vs Haiku evidence, Sonnet writer:',compare(cases,'OS','HS'))


if __name__=='__main__':
    main()
