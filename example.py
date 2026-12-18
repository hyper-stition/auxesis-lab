"""Run an exact board replay, optionally with a command or HTTP model as a writer."""
import argparse
import json
import re
from itertools import product

from auxesis import chat, command, matrix, replay
from demo import ROWS, COLS, answers

INSTRUCTION = '''Four independent fair bits fill the top left 2 by 2 block of a binary 3 by 3 grid.
Every row and column has even parity, giving 16 equally likely grids. Indices are 1, 2, 3.
The observation gives two readings in order, starting from the left of a row or top of a column.
Name and complete ANY one column. Output exactly its index, a space and three bits from top to bottom.
For example, 2 101 means column two is 101. Never explain your answer.\n'''


def tasks():
    for world,line in product(range(16),range(3)):
        yield {'id':f'{world}:{line}', 'issue':'Complete any one column.', 'world':world}


def reader(axis):
    def acquire(task):
        world,line = map(int,task['id'].split(':'))
        family = ROWS if axis=='row' else COLS
        bits = ''.join(map(str,answers(world,family[line][:2])))
        return {'snippets':[{'path':'observation','start':1,'text':f'{axis} {line+1} {bits}'}]}
    return acquire


def parity_writer(prompt):
    axis,i,bits = prompt.splitlines()[-1].split()
    a,b = map(int,bits)
    if axis=='column':
        return f'{i} {a}{b}{a^b}'
    # Column one is known at just one position. Choose the first compatible completion.
    pattern = next(p for p in ['000','011','101','110'] if int(p[int(i)-1])==a)
    return '1 '+pattern


def grade(task,reply):
    m = re.fullmatch(r'([123]) ([01]{3})',reply.strip())
    if not m:
        return False
    return tuple(map(int,m[2]))==answers(task['world'],COLS[int(m[1])-1])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',default='http://localhost:11434/v1')
    parser.add_argument('--key-env')
    parser.add_argument('--limit',type=int,choices=range(1,49),default=48,metavar='1..48')
    parser.add_argument('--jsonl',action='store_true')
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--model')
    group.add_argument('--cmd',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    writers={'parity':parity_writer,'constant':lambda text:'1 000'}
    if args.model:
        writers[args.model]=chat(args.model,args.base_url,args.key_env)
    if args.cmd is not None:
        if not args.cmd:
            parser.error('supply an executable after --cmd')
        writers['command']=command(args.cmd)
    investigators={axis:reader(axis) for axis in ['row','column']}
    results=replay(list(tasks())[:args.limit],investigators,writers,grade,instruction=INSTRUCTION)
    if args.jsonl:
        for result in results:
            print(json.dumps(result),flush=True)
    else:
        print(json.dumps(matrix(results),indent=2))


if __name__=='__main__':
    main()
