"""Train the 32×16 attack scorer to reproduce the selected champion on public positions."""
import argparse
from array import array
import ast
import contextlib
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import tempfile

from . import bench

SCHEMA = 'terra-neural-target-v1'
BATCH = 512


def save(path, record):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(record, indent=2, allow_nan=False) + '\n')
    tmp.replace(path)


def collect(work, env, seed, pairs):
    cmd = [work/'probe', 'teacher', str(seed*2), str(2*pairs), *map(str, bench.CHAMPION)]
    raw = subprocess.check_output(cmd, env=env, text=True)
    rows, targets, groups, outcomes = [], [], [], []
    for line in raw.splitlines():
        if line.startswith('end '):
            _, job, outcome = line.split()
            if int(job) != seed*2 + len(outcomes):
                raise ValueError('unexpected teacher match order')
            outcomes.append(int(outcome))
            continue
        features, labels = ast.literal_eval(line)
        if len(labels) != len(features) or any(len(x) != 32 for x in features):
            raise ValueError('malformed teacher observation')
        groups.append((len(rows), labels))
        rows.extend([[v/16 for v in row] for row in features])
        # Preserve lethal-HQ priority while keeping its regression target bounded.
        targets.extend(min(512, v)/128 for v in labels)
    if len(outcomes) != pairs*2 or not rows:
        raise ValueError('incomplete teacher corpus')
    return rows, targets, groups, outcomes


@contextlib.contextmanager
def worker(work, backend):
    with subprocess.Popen([work/'coreml',backend], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        try:
            if p.stdout.read(1) != b'R':
                raise RuntimeError('Core ML worker failed to start')

            def request(weights, rows, targets=None):
                train = targets is not None
                count = len(rows)
                if not 0 < count <= 65536 or len(weights) != 545:
                    raise ValueError('invalid model or batch')
                payload = array('f', weights)
                for row in rows:
                    payload.extend(row)
                if train:
                    payload.extend(targets)
                p.stdin.write(struct.pack('<II', int(train), count))
                p.stdin.write(payload.tobytes())
                p.stdin.flush()
                size = 545 if train else count
                data = p.stdout.read(4*size)
                if len(data) != 4*size:
                    raise RuntimeError(f'{backend} returned an incomplete tensor')
                return struct.unpack(f'<{size}f', data)
            yield request
        finally:
            p.stdin.close()
            if p.wait():
                raise RuntimeError(f'Core ML worker exited {p.returncode}')


def validate(request, weights, corpus):
    rows, targets, groups, _ = corpus
    scores = []
    for i in range(0,len(rows),BATCH):
        scores.extend(request(weights, rows[i:i+BATCH]))
    correct = total = 0
    for start, labels in groups:
        if len(labels) > 1:
            total += 1
            best = max(range(len(labels)), key=lambda i: scores[start+i])
            correct += labels[best] == max(labels)
    return dict(correct=correct, decisions=total, agreement=correct/total,
                mse=sum((x-y)**2 for x,y in zip(scores,targets))/len(scores))


def verify(work, env, request, weights, corpus):
    rows, targets = corpus[:2]
    sample, target = rows[:64], targets[:64]
    model_rows = [weights[i:i+33] for i in range(0,528,33)] + [weights[528:]]
    (work/'model').write_text('\n'.join(' '.join(map(str,row)) for row in model_rows))
    sol, _ = bench.sol_scores(work,env,sample,1)
    error = max(abs(a-b) for a,b in zip(sol,request(weights,sample)))
    # Independent scalar derivative of mean squared error, including both biases.
    expected = [0.0]*545
    for x, y in zip(sample,target):
        h = [max(0, weights[i]+sum(a*b for a,b in zip(weights[i+1:i+33],x)))
             for i in range(0,528,33)]
        pred = weights[528]+sum(a*b for a,b in zip(weights[529:],h))
        dy = 2*(pred-y)/len(sample)
        expected[528] += dy
        for j, value in enumerate(h):
            expected[529+j] += dy*value
            if value > 0:
                dh = dy*weights[529+j]
                expected[33*j] += dh
                for k, v in enumerate(x):
                    expected[33*j+k+1] += dh*v
    actual = request(weights,sample,target)
    grad_error = max(abs(a-b) for a,b in zip(actual,expected))
    if error > 1e-4 or grad_error > 1e-4:
        raise ValueError(f'failed accelerator parity: score {error}, gradient {grad_error}')
    return dict(sol_score_error=error, scalar_gradient_error=grad_error)


def wins(outcomes):
    return dict(wins=outcomes.count(1), losses=outcomes.count(-1), draws=outcomes.count(0))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend', choices=['coreml','coreml-cpu'], default='coreml')
    p.add_argument('--seed', type=int, default=240000)
    p.add_argument('--pairs', type=int, default=256)
    p.add_argument('--max-epochs', type=int, default=240)
    p.add_argument('--patience', type=int, default=16)
    p.add_argument('--evaluate', type=Path, metavar='CHECKPOINT',
                   help='evaluate saved weights on both seats from --seed without fitting')
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args(argv)
    if not (2 <= args.pairs <= 4096 and 0 <= args.seed <= 900000 and
            1 <= args.patience <= args.max_epochs):
        p.error('invalid seed, pair count or stopping schedule')
    args.out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache',
                   SOL_CACHE_DIR=tmp+'/sol',XDG_STATE_HOME=tmp+'/state',
                   SOL_GPU='0',SOL_JIT='0',SOL_TABLE='0',FPR_HARTS='4')
        bench.build_simulator(work,env,['probe'])
        subprocess.run(['swiftc','-O','-parse-as-library','-module-cache-path',tmp+'/swift',
                        bench.HERE/'CoreMLWorker.swift','-o',work/'coreml'],check=True)
        if args.evaluate:
            checkpoint = json.loads(args.evaluate.read_text())
            weights = checkpoint.get('weights', [])
            if (checkpoint.get('schema') != SCHEMA or
                    checkpoint.get('features') != 'terra-target-features-v1' or
                    len(weights) != 545 or not all(type(x) in (float,int) and math.isfinite(x) for x in weights)):
                p.error('incompatible neural checkpoint')
            corpus = collect(work,env,args.seed,args.pairs)
            with worker(work,args.backend) as request:
                parity = verify(work,env,request,weights,corpus)
                _, ends, _ = bench.play(work,env,lambda xs: request(weights,xs),args.seed,args.pairs)
                report = dict(backend=args.backend, seed=args.seed, pairs=args.pairs, parity=parity,
                              agreement=validate(request,weights,corpus), games=wins(list(ends.values())),
                              teacher=wins(corpus[3]))
                save(args.out/'evaluation.json',report)
                print(report)
            return
        valid_seed, test_seed = args.seed+8192, args.seed+16384
        valid_pairs, test_pairs = max(16,args.pairs//4), max(64,args.pairs)
        train = collect(work,env,args.seed,args.pairs)
        valid = collect(work,env,valid_seed,valid_pairs)
        rng = random.Random(args.seed)
        initial = list(array('f', (rng.uniform(-.25,.25) for _ in range(545))))
        weights, first, second = initial[:], [0.0]*545, [0.0]*545
        history = []
        step = significant_epoch = 0
        order = list(range(len(train[0])))
        with worker(work,args.backend) as request:
            parity = verify(work,env,request,initial,train)
            baseline = validate(request,initial,valid)
            best = dict(schema=SCHEMA, features='terra-target-features-v1',
                        epoch=0, weights=initial, validation=baseline)
            anchor = baseline['agreement']
            for epoch in range(1,args.max_epochs+1):
                rng.shuffle(order)
                for start in range(0,len(order),BATCH):
                    idx = order[start:start+BATCH]
                    gradient = request(weights,[train[0][i] for i in idx],[train[1][i] for i in idx])
                    step += 1
                    rate = .003 * math.sqrt(1-.999**step)/(1-.9**step)
                    for k, g in enumerate(gradient):
                        first[k] = .9*first[k]+.1*g
                        second[k] = .999*second[k]+.001*g*g
                        weights[k] -= rate*first[k]/(math.sqrt(second[k])+1e-8)
                    weights = list(array('f',weights))
                metric = validate(request,weights,valid)
                history.append(dict(epoch=epoch,**metric))
                if (metric['agreement'],-metric['mse']) > (best['validation']['agreement'],-best['validation']['mse']):
                    best = dict(best,epoch=epoch,weights=weights[:],validation=metric)
                save(args.out/'champion.json',best)
                if metric['agreement'] >= anchor+.001:
                    anchor, significant_epoch = metric['agreement'], epoch
                print(f"epoch {epoch}: validation {metric['agreement']:.3%}, mse {metric['mse']:.5f}",flush=True)
                if epoch-significant_epoch >= args.patience:
                    break
            reason = 'plateau' if epoch-significant_epoch >= args.patience else 'max_epochs'
            # Only open the test split after checkpoint selection.
            test = collect(work,env,test_seed,test_pairs)
            outcomes = {}
            for name,model in [('initial',initial),('selected',best['weights'])]:
                _, ends, _ = bench.play(work,env,lambda xs: request(model,xs),test_seed,test_pairs)
                outcomes[name] = wins(list(ends.values()))
            outcomes['teacher'] = wins(test[3])
            report = dict(schema=SCHEMA,backend=args.backend,seed=args.seed,training_pairs=args.pairs,
                training_rows=len(train[0]),validation_seed=valid_seed,validation_pairs=valid_pairs,
                test_seed=test_seed,test_pairs=test_pairs,initial_validation=baseline,initial_parity=parity,
                selected_parity=verify(work,env,request,best['weights'],test),stop=reason,
                patience=args.patience,min_gain=.001,best_epoch=best['epoch'],rounds=history,
                held_out=validate(request,best['weights'],test),games_vs_greedy=outcomes)
            save(args.out/'evaluation.json',report)
            print(reason, 'selected epoch',best['epoch'],outcomes,flush=True)
