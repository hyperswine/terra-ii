"""Train five signed weights using live two-turn search in both seats."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import statistics
import subprocess
import tempfile

from extended_confirm import interval
from extended_train import ROOT, schedule, stage
from strategic_train import NAMES

OUT = ROOT/'training/search-weights-v1'
SEED = 731245
ZERO = [0]*5
SCALES = [1,3,12,1,2]


def run(exe, tier, weights, jobs):
    data = ''.join(' '.join(map(str,j))+'\n' for j in jobs)
    lines = subprocess.check_output([exe,str(len(jobs)),str(tier),*map(str,weights)],input=data,text=True)
    return [tuple(map(int,line.split())) for line in lines.splitlines()]


def evaluate(exe, pool, tier, weights, blocks):
    jobs = [j for block in blocks for j in block]
    chunks = [jobs[i:i+2] for i in range(0,len(jobs),2)]
    outcomes = [r for batch in pool.map(lambda c:run(exe,tier,weights,c),chunks) for r in batch]
    scores = [.5 if winner==0 else int(winner==job[2]+1)
              for job,(winner,rounds) in zip(jobs,outcomes,strict=True)]
    return outcomes,scores


def train(exe, pool, tier):
    rng=random.Random(SEED+tier)
    best=ZERO; high=-1; history=[]
    validation=schedule(SEED+100,3)
    for epoch,radius in enumerate([8,5,3,2]):
        deals=schedule(SEED+epoch,1)
        # Mirrored perturbations explore both signs of each coordinate.
        candidates=[]
        for _ in range(2):
            step=[rng.randint(-radius,radius)*s for s in SCALES]
            candidates.extend([[v+sign*d for v,d in zip(best,step)] for sign in (-1,1)])
        train_scores=[statistics.mean(evaluate(exe,pool,tier,g,deals)[1]) for g in candidates]
        challenger=candidates[train_scores.index(max(train_scores))]
        val=statistics.mean(evaluate(exe,pool,tier,challenger,validation)[1])
        if val>high:
            best,high=challenger,val
        history.append(dict(candidates=candidates,training_scores=train_scores,challenger=challenger,validation=val))
        print(tier,'epoch',epoch+1,'validation',round(val,3),flush=True)
    return dict(tier=tier,weights=best,features=dict(zip(NAMES,best)),validation_score=high,history=history)


def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2)+'\n')


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(8) as pool:
        w=Path(tmp);stage(w);shutil.copy(ROOT/'design/searchweights.fpr',w)
        exe=w/'arena'
        subprocess.run(['fpr','build',w/'searchweights.fpr','-o',exe,'--harts','1'],check=True,
                       env=dict(os.environ,XDG_CACHE_HOME=str(w/'cache')))
        for tier in range(4):
            outcomes,scores=evaluate(exe,pool,tier,ZERO,schedule(SEED+200,1))
            assert all(outcomes[i]==outcomes[i+1] and scores[i]+scores[i+1]==1 for i in range(0,24,2))
            model=train(exe,pool,tier)
            save(f'tier-{tier}.json',model)
        holdout=schedule(SEED+300,16)
        for tier in range(4):
            checkpoint=OUT/f'tier-{tier}.json'
            weights=json.loads(checkpoint.read_text())['weights']
            outcomes,scores=evaluate(exe,pool,tier,weights,holdout)
            blocks=[statistics.mean(scores[i:i+24]) for i in range(0,len(scores),24)]
            result=dict(seed=SEED+300,games=len(scores),wins=scores.count(1),draws=scores.count(.5),losses=scores.count(0),
                        score=statistics.mean(scores),interval=interval(blocks),block_scores=blocks,
                        seat_scores=[statistics.mean(scores[i::2]) for i in (0,1)],
                        checkpoint_sha256=hashlib.sha256(checkpoint.read_bytes()).hexdigest(),outcomes=outcomes)
            save(f'test-{tier}.json',result)
            print('test',tier,result['score'],result['interval'],flush=True)
