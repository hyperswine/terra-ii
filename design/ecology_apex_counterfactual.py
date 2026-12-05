"""Replay every two-apex case, withholding evolution from the second distinct card."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import subprocess

from ecology_study import OUT

def replay(job):
    binary,level,policy,row=job
    data=[row[key] for key in ('near','far','seed_near','seed_far')]
    command=[str(binary),str(level),'events','1',*map(str,policy),'3','1','3','0']
    lines=subprocess.check_output(command,input=' '.join(data+['2','1','1'])+'\n',text=True).splitlines()
    locks=[line.split() for line in lines if line.startswith('lock ')]
    assert len(locks)==1
    _,side,turn,first=locks[0]
    assert int(side)==int(row['far']=='4')
    end=lines[-1]
    head,stats=end.split('(',1)
    assert ast.literal_eval('('+stats)[6]==1
    win=int(int(head.split()[1])-1==int(side))
    return dict(**row,first_apex=int(first),counterfactual_turn=int(turn),without_second_win=win)

def run(binary,level):
    with (OUT/f'rare-events-level-{level}.csv').open() as stream:
        cases=[r for r in csv.DictReader(stream) if int(r['distinct_apexes'])>=2]
    policy=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    with ThreadPoolExecutor(4) as pool:
        results=list(pool.map(replay,[(binary,level,policy,r) for r in cases]))
    if not results: raise ValueError('no eligible cases')
    with (OUT/f'apex-counterfactual-level-{level}.csv').open('w') as stream:
        w=csv.DictWriter(stream,fieldnames=results[0],lineterminator='\n');w.writeheader();w.writerows(results)
    print(level,len(results),sum(int(r['hive_win']) for r in results),sum(r['without_second_win'] for r in results),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary',type=Path);p.add_argument('level',type=int,choices=(2,3));args=p.parse_args();run(args.binary,args.level)
