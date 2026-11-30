"""Compare the frozen movement checkpoint to both champions on the same held-out deals."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

from fulltrain import batch, metrics
from neural import bench, fit


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    args.out.parent.mkdir(exist_ok=True, parents=True)
    if args.out.exists():
        parser.error('the output file already exists')
    models = Path(__file__).parent / 'full-v1'
    reference, candidate = [
        json.loads((models / path).read_text())['weights']
        for path in ('champion.json', 'movement/champion.json')
    ]
    seed, deals = 840000, 256
    report = dict(seed=seed, deals=deals)

    def summarize(outcomes, elapsed):
        row = metrics(outcomes, elapsed)
        by_faction = [[] for _ in range(4)]
        for job, result in enumerate(outcomes):
            deal = seed + job // 4
            deck_a = job % 2 == (job // 2) % 2
            faction = deal % 4 if deck_a else (deal // 4) % 4
            by_faction[faction].append(result)
        row['by_own_faction'] = [fit.wins(group) for group in by_faction]
        return row

    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        env = dict(os.environ, FPR_HOME=str(bench.FPR), FPR_HARTS='4', XDG_CACHE_HOME=temp+'/cache')
        bench.build_simulator(work, env, ['fullrun'])
        batch(work, env, 0, 0, seed, 4, reference)
        control, elapsed = batch(work, env, 0, 0, seed, deals, reference)
        report['control'] = summarize(control, elapsed)
        enumerated, elapsed = batch(work, env, -1, 0, seed, deals, reference)
        if enumerated != control:
            raise RuntimeError('legal enumeration changed champion match outcomes')
        report['enumerate'] = summarize(enumerated, elapsed)
        report['movement_vs_target'] = summarize(*batch(work, env, 2, 0, seed, deals, candidate))
        command = [work/'fullrun', 'compare', *map(str, [seed, deals, len(candidate), *candidate, *reference])]
        start = time.perf_counter()
        outcomes = json.loads(subprocess.check_output(command, env=env, text=True))
        if len(outcomes) != 4 * deals:
            raise RuntimeError('incomplete checkpoint comparison')
        report['movement_vs_full'] = summarize(outcomes, time.perf_counter()-start)
    fit.save(args.out, report)
