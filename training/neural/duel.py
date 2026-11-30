"""Play two neural attack-target checkpoints directly on both sides of matched deals."""
import argparse
from collections import Counter
import contextlib
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from . import bench, fit


def play(work, env, models, seed, deals, sample=None, native=None):
    results = []
    decisions = [0, 0]
    # seat changes also within a match. Each request carries the acting seat.
    first = 4 * seed
    job = first
    command = ([work/'probe','duel',str(first),str(4*deals)] if native is None else
               [work/'leagueprobe',str(first),str(4*deals),*map(str,native)])
    with subprocess.Popen(command, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        try:
            for line in proc.stdout:
                if line.startswith(b'end '):
                    _, completed, result = line.split()
                    if int(completed) != job or int(result) not in (-1,0,1):
                        raise ValueError('invalid match result')
                    if sample is not None:
                        sample.finish(int(result))
                    results.append(int(result))
                    job += 1
                    continue
                seat, data = line.split(b' ',1)
                if seat not in (b'0',b'1'):
                    raise ValueError('invalid acting seat')
                policy = 0 if int(seat) == job % 2 else 1
                rows = [[v/16 for v in row] for row in json.loads(data)]
                scores = models[policy].predict(rows)
                best = (sample.choose(rows,scores) if sample is not None and policy == 0
                        else max(range(len(rows)), key=scores.__getitem__))
                proc.stdin.write(f'{best}\n'.encode())
                proc.stdin.flush()
                decisions[policy] += 1
        finally:
            proc.stdin.close()
        if proc.wait() or len(results) != 4*deals:
            raise RuntimeError('incomplete duel schedule')
    return results, decisions


def score_interval(results):
    # Resample four-game deals together to preserve within-deal correlation.
    scores = [(4+sum(results[i:i+4]))/8 for i in range(0,len(results),4)]
    rng = random.Random(0)
    samples = sorted(sum(rng.choices(scores,k=len(scores)))/len(scores) for _ in range(4000))
    return [samples[99],samples[3899]]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('a',type=Path)
    parser.add_argument('b',type=Path)
    parser.add_argument('--seed',type=int,default=320000)
    parser.add_argument('--deals',type=int,default=256)
    parser.add_argument('--backend',choices=['coreml-cpu','coreml'],default='coreml-cpu')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args(argv)
    if not 1 <= args.deals <= 4096 or not 0 <= args.seed <= 900000:
        parser.error('invalid deal count or seed')
    if args.out.resolve() in (args.a.resolve(),args.b.resolve()):
        parser.error('choose a result path separate from the input checkpoints')
    with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['probe'])
        fit.build_worker(work)
        players, specs = [], []
        for path in (args.a,args.b):
            widths, weights = fit.read_checkpoint(path)
            worker = stack.enter_context(fit.worker(work,args.backend,widths))
            worker.reset(weights)
            players.append(worker)
            specs.append(dict(file=path.name,hidden=widths,sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        # Identical models must give opposite results when only their names swap.
        mirror, _ = play(work,env,[players[0],players[0]],args.seed,2)
        if any(mirror[i] != -mirror[i+1] for i in range(0,len(mirror),2)):
            raise RuntimeError('mirror seat control failed')
        results, decisions = play(work,env,players,args.seed,args.deals)
        # Swap checkpoint arguments on one complete deal to check real policy routing.
        reverse, reverse_decisions = play(work,env,players[::-1],args.seed,1)
        if any(reverse[i] != -results[i^1] for i in range(4)) or not all(reverse_decisions):
            raise RuntimeError('reversed checkpoint control failed')
    totals = fit.wins(results)
    report = dict(models=specs,backend=args.backend,first_seed=args.seed,deals=args.deals,
                  games=len(results),model_a=totals,decisions=decisions,
                  model_a_score=(1+sum(results)/len(results))/2,
                  deal_bootstrap_95=score_interval(results),
                  model_a_by_seat=[fit.wins(results[s::2]) for s in (0,1)],
                  deal_net_results=dict(sorted(Counter(sum(results[i:i+4])
                      for i in range(0,len(results),4)).items())),
                  outcomes_by_deal=[results[i:i+4] for i in range(0,len(results),4)])
    args.out.parent.mkdir(parents=True,exist_ok=True)
    fit.save(args.out,report)
    print(totals,'score',report['model_a_score'],'95% interval',report['deal_bootstrap_95'])
