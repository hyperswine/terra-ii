"""Count containment and two-apex outcomes on a prespecified set of complete deals."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import csv
from itertools import product
import json
from pathlib import Path
import subprocess

from ecology_study import deal, OUT


def block(args):
    exe,level,policy,start,end=args
    cases=[deal(i,opp,4,swap) for i,opp,swap in product(range(start,end),range(4),range(2))]
    command=[str(exe),str(level),'events',str(len(cases)),*map(str,policy),'3','1','3','0']
    data=''.join(' '.join(map(str,(*case,2,1,1)))+'\n' for case in cases)
    lines=subprocess.check_output(command,input=data,text=True).splitlines()
    summaries=[line for line in lines if line.startswith('end ')]
    assert len(summaries)==len(cases)
    rows=[]
    for case,line in zip(cases,summaries):
        head,stats=line.split('(',1)
        winner,rounds,h0,h1,d0,d1,env=map(int,head.split()[1:])
        _,_,_,_,_,mutators,apexes,_=ast.literal_eval('('+stats)
        assert 0<=mutators<=2 and 0<=apexes<=3
        near,far,x,y=case
        rows.append(dict(near=near,far=far,seed_near=x,seed_far=y,hive_win=int(winner-1==int(far==4)),
                         rounds=rounds,env=env,early_mutators=mutators,distinct_apexes=apexes))
    return rows

def run(exe,level,seed,blocks,workers):
    policy=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    with ThreadPoolExecutor(workers) as pool:
        rows=[row for batch in pool.map(block,[(exe,level,policy,i,min(i+4,seed+blocks)) for i in range(seed,seed+blocks,4)]) for row in batch]
    with (OUT/f'rare-events-level-{level}.csv').open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator='\n');writer.writeheader();writer.writerows(rows)
    for name,group in [('all',rows),('two apexes',[r for r in rows if r['distinct_apexes']>=2]),('both mutators lost',[r for r in rows if r['early_mutators']==2])]:
        print(level,name,sum(r['hive_win'] for r in group),len(group),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('binary',type=Path)
    parser.add_argument('--blocks',type=int,default=400);parser.add_argument('--seed',type=int,default=2600000)
    parser.add_argument('--workers',type=int,default=4);args=parser.parse_args()
    for level in (2,3): run(args.binary,level,args.seed,args.blocks,args.workers)
