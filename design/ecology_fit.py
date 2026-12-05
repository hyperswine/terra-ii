"""Fit and validate an additive value head on disjoint complete match deals."""
import argparse
import ast
import concurrent.futures
import itertools
import json
from pathlib import Path
import subprocess

import numpy as np
from ecology_study import OUT, ROOT, deal

def run(job):
    exe,level,args,g=job
    lines=subprocess.check_output([exe,str(level),*map(str,args),*map(str,g)],text=True).splitlines()
    winner=int(lines[-1].split()[1])-1
    states=[]
    for line in lines[:-1]:
        head,tail=line.split('[',1);_,seat,base=head.split()
        states.append(([1,int(base)/100000,*ast.literal_eval('['+tail)],float(int(seat)==winner)))
    return states


def dataset(exe,split,blocks,weights):
    jobs=[]
    for j, pair, swap in itertools.product(range(blocks),itertools.combinations(range(5),2),range(2)):
        level=3 if j%5==0 else 2
        jobs.append((exe,level,deal(split+j,*pair,swap),weights[level]))
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        rows=[row for game in pool.map(run,jobs) for row in game]
    return len(jobs),np.array([x for x,y in rows]),np.array([y for x,y in rows])


def main(exe):
    weights={l:json.loads((OUT/f'policy-level-{l}.json').read_text())['weights'] for l in (2,3)}
    games,x,y=dataset(exe,155000,32,weights)
    # Fit expected outcome in native score units; ridge regularizes sparse events.
    regular=np.eye(x.shape[1])*12;regular[0,0]=0
    co=np.linalg.solve(x.T@x+regular,x.T@(2*y-1))
    check,xx,yy=dataset(exe,177000,10,weights)
    baseline=np.clip((xx[:,1]+1)/2,0,1); pred=np.clip((xx@co+1)/2,0,1)
    mse=lambda arr:float(np.mean((arr-yy)**2))
    record=dict(train_games=games,train_positions=len(y),validation_games=check,validation_positions=len(yy),
        base_brier=mse(baseline),candidate_brier=mse(pred),coefficients=[int(round(v*100000)) for v in co])
    (OUT/'value-head.json').write_text(json.dumps(record,indent=2)+'\n')
    print(record,flush=True)
    if record['candidate_brier']>=record['base_brier']:raise RuntimeError('held-out forecast did not improve')
    ints=lambda n:str(n) if n>=0 else f'0 - {-n}'
    (ROOT/'src/ecologyweights.fpr').write_text('# Fitted by design/ecology_fit.py; expected outcome scaled by 100000.\ncoefficients = ['+', '.join(map(ints,record['coefficients']))+'].\n')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary',type=Path);main(p.parse_args().binary)
