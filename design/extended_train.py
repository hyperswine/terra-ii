"""Train separate Extended Mode action scorers against frozen Level 2."""
import concurrent.futures
import itertools
import json
import os
from pathlib import Path
import random
import shutil
import statistics
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'training/extended-mode-v1'
SEED = 20261203
BASE = json.loads((ROOT / 'training/deck-mix-v1/champion.json').read_text())['weights'] + [0] * 8


def stage(work):
    shutil.copytree(ROOT/'src', work, dirs_exist_ok=True)
    shutil.copytree(ROOT/'native/mods', work/'mods')
    for path in (ROOT/'training').glob('*.fpr'):
        shutil.copy(path, work)
    shutil.copy(ROOT/'design/extendedarena.fpr', work)
    path = work/'mods/sfx.fpr'
    src = path.read_text()
    start = src.index('H = use "../gamehost".')
    end = src.index('\n', src.index('= H.tone', start))
    path.write_text(src[:start] + 'sndPlay tone = error "unexpected playback".' + src[end:])


def build(work):
    stage(work)
    exe = work/'arena'
    subprocess.run(['fpr','build',work/'extendedarena.fpr','-o',exe],check=True,
                   env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache')))
    return exe


def schedule(seed, blocks):
    rng = random.Random(seed)
    return [[(a,b,seat,seeds[a],seeds[b]) for a,b in itertools.permutations(range(4),2)
             for seat in range(2)] for seeds in
            [[rng.randrange(1,2**30) for _ in range(4)] for _ in range(blocks)]]


def examine(exe, tier, genes, block, level=2):
    data = ''.join(' '.join(map(str,row))+'\n' for row in block)
    lines = subprocess.check_output([exe,str(len(block)),str(tier),str(level),*map(str,genes)],
                                    input=data,text=True).splitlines()
    results = []
    for job,line in zip(block,lines,strict=True):
        winner,rounds = map(int,line.split())
        results.append((0.5 if not winner else int(winner==1+job[2]),rounds))
    return results


def run(exe, pool, tier):
    rng = random.Random(SEED+tier)
    def evaluate(genes, blocks):
        return list(pool.map(lambda b: examine(exe,tier,genes,b),blocks))
    def score(rows):
        return statistics.mean(x for block in rows for x,_ in block)
    best = BASE
    validation = schedule(SEED+500,8)
    top = .5
    history = []
    for epoch in range(8):
        deals = schedule(SEED+20+epoch,4)
        candidates = [best] + [[w+rng.randint(-r,r) for w in best] for r in [2,5,9,16]]
        scores = [score(evaluate(g,deals)) for g in candidates]
        candidate = candidates[scores.index(max(scores))]
        val = score(evaluate(candidate,validation))
        if val > top:
            top,best = val,candidate
        history.append(dict(epoch=epoch+1,train_scores=scores,validation=val,selected_score=top))
        print('tier',tier,'epoch',epoch+1,'validation',round(top,3),flush=True)
    test = schedule(SEED+1000,64)
    control = evaluate(BASE,test[:2])
    assert all(b[i][0]+b[i+1][0]==1 for b in control for i in range(0,24,2))
    rows = evaluate(best,test)
    flat = [pair for block in rows for pair in block]
    block_scores = [score([b]) for b in rows]
    boot = random.Random(SEED)
    samples = sorted(statistics.mean(boot.choices(block_scores,k=len(rows))) for _ in range(4000))
    result = dict(tier=tier, weights=best, training=history, validation_score=top,
                  heldout_games=len(flat), wins=sum(x==1 for x,_ in flat),draws=sum(x==.5 for x,_ in flat),
                  losses=sum(x==0 for x,_ in flat),score=score(rows),block_bootstrap_95=[samples[100],samples[3899]],
                  seat_scores=[statistics.mean(x for x,_ in flat[seat::2]) for seat in range(2)],
                  median_rounds=statistics.median(r for _,r in flat),seed_block_scores=block_scores)
    (OUT/f'tier-{tier}.json').write_text(json.dumps(result,indent=2)+'\n')
    print(tier,result['score'],result['block_bootstrap_95'],flush=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, concurrent.futures.ThreadPoolExecutor(4) as pool:
        exe = build(Path(tmp))
        for tier in (1,2,3):
            run(exe,pool,tier)
