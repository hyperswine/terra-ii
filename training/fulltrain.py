"""Train terra-full-policy-v1 on seat- and deck-balanced native tournaments."""
import argparse
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import time

from neural import bench, duel, fit

INITIAL = [16,6,10,2,2,-12,24,8]


def batch(work, env, mode, rival, seed, deals, genes):
    start = time.perf_counter()
    args = [mode,rival,seed,deals,*genes]
    outcomes = json.loads(subprocess.check_output([work/'fullrun',*map(str,args)],env=env,text=True))
    seconds = time.perf_counter()-start
    if len(outcomes) != 4*deals or not set(outcomes) <= {-1,0,1}:
        raise RuntimeError('incomplete match batch')
    return outcomes, seconds


def metrics(outcomes, seconds):
    return dict(**fit.wins(outcomes),score=(1+sum(outcomes)/len(outcomes))/2,
                score_interval=duel.score_interval(outcomes),matches_s=len(outcomes)/seconds,
                seat=[fit.wins(outcomes[i::2]) for i in range(2)])


def main(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--start',type=Path,help='extend a saved genome with trainable movement, artillery and overwatch priorities')
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--seed',default=550000,type=int)
    p.add_argument('--rounds',default=32,type=int)
    p.add_argument('--deals',default=64,type=int)
    args = p.parse_args(argv)
    if not (1<=args.rounds<=128 and 1<=args.deals<=64 and 0<=args.seed<=900000):
        p.error('invalid seed or schedule')
    args.out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),FPR_HARTS='4',XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['fullcheck','fullrun'])
        subprocess.run([work/'fullcheck'],env=env,check=True)
        seed = args.seed
        report = dict(schema='terra-full-policy-v1',seed=seed,rounds=[],deals=args.deals,
                      validation_seed=seed+10000,test_seed=seed+20000)
        for name,mode,rival in [('control',0,0),('enumerate',-1,0),('deployment',1,0),('replan_vs_deployment',2,1)]:
            report[name] = metrics(*batch(work,env,mode,rival,seed+9000,64,INITIAL))
            print(name,report[name],flush=True)
        rng = random.Random(seed)
        parent = INITIAL
        if args.start:
            parent = json.loads(args.start.read_text())['weights']
            if len(parent)==8:
                parent = parent+[0]*4
            if len(parent)!=12:
                raise ValueError('expected a full-policy checkpoint')
            report['start'] = parent
        selected = parent
        best = sum(batch(work,env,2,0,seed+10000,256,selected)[0])
        for epoch in range(args.rounds):
            candidates = [parent,selected]
            if epoch == 0 and not args.start:
                candidates.append([5,16,12,5,4,-60,18,0])
            for radius in (2,4,8,16):
                candidates.append([max(-128,min(128,w+rng.randint(-radius,radius))) for w in parent])
            fitness = [sum(batch(work,env,2,0,seed+epoch*args.deals,args.deals,g)[0]) for g in candidates]
            parent = candidates[fitness.index(max(fitness))]
            valid = sum(batch(work,env,2,0,seed+10000,256,parent)[0])
            if valid>best:
                selected,best = parent,valid
            report['rounds'].append(dict(epoch=epoch+1,genome=parent,fitness=fitness,validation_net=valid))
            print(epoch+1,fitness,valid,flush=True)
        report['selected'] = selected
        for name,g,rival in [('initial_vs_champion',INITIAL,0),('selected_vs_champion',selected,0),
                             ('selected_vs_initial',selected,2)]:
            report[name] = metrics(*batch(work,env,2,rival,seed+20000,256,g))
        fit.save(args.out/'evaluation.json',report)
        fit.save(args.out/'champion.json',dict(schema=report['schema'],weights=selected))
        print(report['selected_vs_champion'])
