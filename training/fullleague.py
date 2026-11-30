"""Run balanced cross-generation tournaments and select full-action mutations against archived opponents."""
import argparse
import contextlib
import itertools
import json
import os
from pathlib import Path
import random
import tempfile
import time
from neural import bench, duel, fit


def main(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--policy',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--deals',type=int,default=16)
    p.add_argument('--seed',type=int,default=680000)
    args = p.parse_args(argv)
    if not 1<=args.deals<=1024 or not 0<=args.seed<=900000:
        p.error('invalid seed schedule')
    args.out.mkdir(parents=True,exist_ok=False)
    genome = json.loads(args.policy.read_text())['weights']
    with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['leagueprobe'])
        fit.build_worker(work)
        entries = [('greedy',0,None),('pilot',1,None),('champion',2,None),('full',3,None)]
        for name,filename in [('small','coreml-v1/champion.json'),('wide','coreml-wide/champion.json.gz'),
                              ('rl','rl-pilot/candidate.json.gz')]:
            shape,weights = fit.read_checkpoint(bench.HERE/filename)
            model = stack.enter_context(fit.worker(work,'coreml-cpu',shape))
            model.reset(weights)
            entries.append((name,4,model))

        def run(a,b,g,seed,deals):
            left,am,ac = a
            right,bm,bc = b
            started = time.perf_counter()
            xs,decisions = duel.play(work,env,[ac,bc],seed,deals,native=[am,bm,*g])
            seconds = time.perf_counter()-started
            return dict(left=left,right=right,**fit.wins(xs),net=sum(xs),seconds=seconds,
                        seat=[fit.wins(xs[i::2]) for i in range(2)],neural_decisions=decisions,
                        faction_net=[sum(xs[i] for i in range(len(xs)) if (seed+i//4)%16==pair)
                                     for pair in range(16)])
        matrix = [run(a,b,genome,args.seed,args.deals) for a,b in itertools.combinations(entries,2)]
        fit.save(args.out/'matrix.json',dict(seed=args.seed,deals=args.deals,matches=matrix))
        rng = random.Random(args.seed)
        selected = genome[:]
        history = []
        pool = [entry for entry in entries if entry[0]!='full']
        for epoch in range(6):
            other = pool[epoch]
            seed = args.seed+2048+epoch*16
            candidates = [selected,[w+rng.randint(-4,4) for w in selected]]
            scores = [run(entries[3],other,g,seed,16)['net'] for g in candidates]
            selected = candidates[scores.index(max(scores))]
            history.append(dict(opponent=other[0],scores=scores,selected=selected))
        # Independent paired comparison across the same frozen league.
        test = [[run(entries[3],op,g,args.seed+4096,args.deals) for op in pool]
                for g in (genome,selected)]
        fit.save(args.out/'evolution.json',dict(schema='terra-full-policy-v1',initial=genome,
                 candidate=selected,rounds=history,test_seed=args.seed+4096,test=test))
        print([(r['left'],r['right'],r['wins']) for r in matrix])
