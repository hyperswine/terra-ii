"""Fine-tune a checkpoint ensemble from terminal rewards in balanced Terra II duels."""
import argparse
import contextlib
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import random
import tempfile

from . import bench, duel, fit


def layers(widths, weights):
    offset = 0
    network = []
    sizes = [32,*widths,1]
    for a,b in zip(sizes,sizes[1:]):
        network.append([weights[offset+j*(a+1):offset+(j+1)*(a+1)] for j in range(b)])
        offset += (a+1)*b
    if len(widths) == 1:
        # All hidden activations have passed through ReLU, so identity is exact.
        n = widths[0]
        network.insert(1,[[0.] + [float(i==j) for j in range(n)] for i in range(n)])
    return network


def combine(parents):
    a,b = [layers(*p) for p in parents]
    first, second = len(a[0])+len(b[0]), len(a[1])+len(b[1])
    if max(first,second)>2048:
        raise ValueError('combined hidden layers exceed the worker width limit')
    weights = [v for row in a[0]+b[0] for v in row]
    for row in a[1]:
        weights.extend(row+[0.]*len(b[0]))
    for row in b[1]:
        weights.extend([row[0]]+[0.]*len(a[0])+row[1:])
    left, right = a[2][0], b[2][0]
    weights.extend([(left[0]+right[0])/2]+[v/2 for v in left[1:]+right[1:]])
    return [first,second],weights


class Trajectories:
    def __init__(self, rng, temperature):
        self.rng = rng
        self.temperature = temperature
        self.pending = []
        self.rows = []
        self.derivatives = []

    def choose(self, rows, scores):
        if len(rows)==1:
            return 0
        high = max(scores)
        mass = [math.exp((s-high)/self.temperature) for s in scores]
        total = sum(mass)
        probabilities = [m/total for m in mass]
        choice = self.rng.choices(range(len(rows)),weights=probabilities)[0]
        self.pending.append((rows,probabilities,choice))
        return choice

    def finish(self, reward):
        # Gradient of minus terminal return times log probability of the
        # sampled trajectory. Only the learner explores and receives credit.
        for rows,probabilities,choice in self.pending:
            self.rows.extend(rows)
            self.derivatives.extend(reward*(p-int(i==choice))/self.temperature
                                    for i,p in enumerate(probabilities))
        self.pending.clear()


def evaluate(work, env, learner, opponents, seed, deals):
    scores = []
    for opponent in opponents:
        outcomes,_ = duel.play(work,env,[learner,opponent],seed,deals)
        scores.append(outcomes)
    return scores


def summarize(scores):
    return [dict(**fit.wins(xs),score=(1+sum(xs)/len(xs))/2,
                 interval=duel.score_interval(xs)) for xs in scores]


def save_model(path, widths, weights, epoch, parents):
    record = dict(schema=fit.SCHEMA if widths==[16] else 'terra-neural-target-v2',features='terra-target-features-v1',
                  hidden=widths,weights=weights,round=epoch,parents=parents)
    data = json.dumps(record,separators=(',',':'),allow_nan=False).encode()
    tmp = path.with_suffix('.tmp')
    tmp.write_bytes(gzip.compress(data,compresslevel=2,mtime=0))
    tmp.replace(path)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--parents',nargs=2,type=Path,default=[
        bench.HERE/'coreml-v1/champion.json',bench.HERE/'coreml-wide/champion.json.gz'])
    p.add_argument('--start',type=Path,help='warm-start these policy weights with fresh Adam state')
    p.add_argument('--rounds',type=int,default=12)
    p.add_argument('--deals',type=int,default=12)
    p.add_argument('--validation-deals',type=int,default=16)
    p.add_argument('--test-deals',type=int,default=128)
    p.add_argument('--seed',type=int,default=400000)
    p.add_argument('--backend',choices=['coreml','coreml-cpu'],default='coreml')
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args(argv)
    if (not 0<=args.seed<=800000 or not 1<=args.rounds<=256 or not 1<=args.deals<=32
            or not 1<=args.validation_deals<=4096 or not 1<=args.test_deals<=4096):
        p.error('invalid seed, round count or deal count')
    args.out.mkdir(parents=True,exist_ok=False)
    parents = [fit.read_checkpoint(path) for path in args.parents]
    hashes = [hashlib.sha256(path.read_bytes()).hexdigest() for path in args.parents]
    widths,initial = fit.read_checkpoint(args.start) if args.start else combine(parents)
    rng = random.Random(args.seed)
    validation_seed, test_seed = args.seed+10000,args.seed+20000
    report = dict(seed=args.seed,rounds=args.rounds,deals_per_round=args.deals,parents=hashes,
                  hidden=widths,parameters=len(initial),temperature=.20,learning_rate=.0001,
                  validation_seed=validation_seed,validation_deals=args.validation_deals,
                  test_seed=test_seed,test_deals=args.test_deals,backend=args.backend,history=[])
    with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['probe'])
        fit.build_worker(work)
        opponents = []
        for shape,weights in parents:
            client = stack.enter_context(fit.worker(work,'coreml-cpu',shape))
            client.reset(weights)
            opponents.append(client)
        policy = stack.enter_context(fit.worker(work,'coreml-cpu',widths))
        trainer = stack.enter_context(fit.worker(work,args.backend,widths))
        policy.reset(initial)
        trainer.reset(initial)
        rows = [[rng.uniform(-1,1) for _ in range(32)] for _ in range(32)]
        if args.start:
            report['start_sha256'] = hashlib.sha256(args.start.read_bytes()).hexdigest()
            expected = trainer.predict(rows)
        else:
            expected = [(a+b)/2 for a,b in zip(*(o.predict(rows) for o in opponents))]
        error = max(abs(x-y) for x,y in zip(expected,policy.predict(rows)))
        if error>1e-4:
            raise RuntimeError('initial score parity failed')
        report['initial_score_error'] = error
        validation = evaluate(work,env,policy,opponents,validation_seed,args.validation_deals)
        report['initial_validation'] = summarize(validation)
        best_score = None
        for epoch in range(1,args.rounds+1):
            trajectories = Trajectories(rng,report['temperature'])
            opponent = (epoch-1)%2
            outcomes,_ = duel.play(work,env,[policy,opponents[opponent]],
                                   args.seed+(epoch-1)*args.deals,args.deals,trajectories)
            # One on-policy update per rollout. All derivatives refer to the
            # same frozen rollout weights and are averaged over complete games.
            trainer.step(trajectories.rows,[d/len(outcomes) for d in trajectories.derivatives],
                         policy_derivative=True)
            weights = trainer.snapshot()
            policy.reset(weights)
            row = dict(round=epoch,opponent=opponent,games=len(outcomes),
                       candidates=len(trajectories.rows),reward=sum(outcomes)/len(outcomes))
            if epoch%4==0 or epoch==args.rounds:
                scores = evaluate(work,env,policy,opponents,validation_seed,args.validation_deals)
                row['validation'] = summarize(scores)
                score = sum(map(sum,scores))
                if best_score is None or score>best_score:
                    best_score = score
                    report['selected_round'] = epoch
                    save_model(args.out/'candidate.json.gz',widths,weights,epoch,hashes)
            report['history'].append(row)
            fit.save(args.out/'evaluation.json',report)
            print(row,flush=True)
        # Compare the selected learner and its exact initialization on fresh deals.
        _,selected = fit.read_checkpoint(args.out/'candidate.json.gz')
        for key,weights in [('initial_test',initial),('selected_test',selected)]:
            policy.reset(weights)
            report[key] = summarize(evaluate(work,env,policy,opponents,test_seed,args.test_deals))
        if hashes != [hashlib.sha256(path.read_bytes()).hexdigest() for path in args.parents]:
            raise RuntimeError('parent checkpoint digest changed')
        fit.save(args.out/'evaluation.json',report)
        print(report['selected_test'],flush=True)
