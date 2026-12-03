"""Train five signed action weights against each frozen Extended Mode checkpoint."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import tempfile

from extended_train import ROOT, OUT as PREVIOUS, build, examine, schedule
from extended_confirm import interval

OUT = ROOT/'training/strategic-inputs-v1'
SEED = 511207
NAMES = ['support_income', 'cover_lane', 'save_for_heavy', 'protect_veteran', 'hq_push']


def train(exe, pool, tier):
    parent = json.loads((PREVIOUS/f'tier-{tier}.json').read_text())['weights']
    rng = random.Random(SEED+tier)
    def evaluate(weights, blocks):
        # Challenger has 25 genes, opponent has the prior 20.
        genes = parent + weights + parent
        return list(pool.map(lambda b: examine(exe,tier,genes,b),blocks))
    def mean(rows):
        return statistics.mean(x for block in rows for x,_ in block)
    zero = [0]*5
    best = zero
    peak = .5
    validation = schedule(SEED+200,16)
    history = []
    for epoch in range(10):
        deals = schedule(SEED+epoch,5)
        # End-turn competes directly with deployment scores, so explore wider steps.
        candidates = [[w+rng.randint(-r,r)*scale for w,scale in zip(best,[1,3,12,1,2])]
                      for r in [2,4,8,16]]
        candidate = max(candidates,key=lambda g:mean(evaluate(g,deals)))
        val = mean(evaluate(candidate,validation))
        history.append(dict(weights=candidate,validation=val))
        if val > peak:
            best,peak = candidate,val
    test = schedule(SEED+400,128)
    mirror = evaluate(zero,test[:3])
    assert all(block[i][0]+block[i+1][0]==1 and block[i][1]==block[i+1][1]
               for block in mirror for i in range(0,24,2))
    rows = evaluate(best,test)
    flat = [x for block in rows for x,_ in block]
    scores = [mean([b]) for b in rows]
    result = dict(tier=tier,weights=parent+best,features=dict(zip(NAMES,best)),epochs=history,
                  validation=peak,wins=flat.count(1),losses=flat.count(0),draws=flat.count(.5),
                  score=statistics.mean(scores),interval=interval(scores),deal_scores=scores)
    (OUT/f'tier-{tier}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(tier,best,result['score'],result['interval'],flush=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
        work = Path(tmp)
        exe = build(work)
        subprocess.run(['fpr','build',work/'strategiccheck.fpr','-o',work/'check'],check=True,
                       env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache')))
        subprocess.run([work/'check'],check=True)
        for tier in (1,2,3):
            train(exe,pool,tier)
