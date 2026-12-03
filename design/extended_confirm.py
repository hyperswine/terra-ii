"""Confirm frozen extended checkpoints on fresh matched deals and ablate extra terms."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import statistics
import tempfile

from extended_train import OUT, SEED, build, examine, schedule


def interval(values):
    rng = random.Random(SEED+9000)
    samples = sorted(sum(rng.choices(values,k=len(values)))/len(values) for _ in range(4000))
    return [samples[100],samples[3899]]


def confirm(exe, pool, tier, blocks):
    genes = json.loads((OUT/f'tier-{tier}.json').read_text())['weights']
    def play(weights):
        return list(pool.map(lambda block: examine(exe,tier,weights,block),blocks))
    full = play(genes)
    ablated = play(genes[:12]+[0]*8)
    rates = [statistics.mean(x for x,_ in block) for block in full]
    controls = [statistics.mean(x for x,_ in block) for block in ablated]
    delta = [x-y for x,y in zip(rates,controls,strict=True)]
    standard = list(pool.map(lambda block: examine(exe,tier,genes,block,level=1),blocks))
    standard_rates = [statistics.mean(x for x,_ in block) for block in standard]
    flat = [x for block in full for x,_ in block]
    return dict(tier=tier,games=len(flat),level1_score=statistics.mean(standard_rates),
                level1_interval=interval(standard_rates),level1_block_scores=standard_rates,wins=flat.count(1),draws=flat.count(.5),losses=flat.count(0),
                score=statistics.mean(rates),interval=interval(rates),
                by_seat=[statistics.mean(flat[s::2]) for s in (0,1)],
                ablated_score=statistics.mean(controls),paired_effect=statistics.mean(delta),
                paired_interval=interval(delta),block_scores=rates,ablated_block_scores=controls)


if __name__ == '__main__':
    blocks = schedule(SEED+2000,256)
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
        exe = build(Path(tmp))
        for tier in (1,2,3):
            result = confirm(exe,pool,tier,blocks)
            (OUT/f'confirmation-{tier}.json').write_text(json.dumps(result,indent=2)+'\n')
            print(tier,result['score'],result['interval'],flush=True)
