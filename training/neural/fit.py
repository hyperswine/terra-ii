"""Train a dense attack scorer to reproduce the selected champion on public positions."""
import argparse
from array import array
import ast
import contextlib
import gzip
import json
import math
import os
from pathlib import Path
import random
import struct
import subprocess
import tempfile
import time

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


def parameter_count(widths, inputs=32):
    sizes = [inputs, *widths, 1]
    return sum((a+1)*b for a,b in zip(sizes,sizes[1:]))


class Client:
    def __init__(self, proc, widths, inputs=32):
        self.proc = proc
        self.inputs = inputs
        self.count = parameter_count(widths, inputs)

    def exchange(self, op, n, payload, outputs=0):
        if not 1 <= n <= 65536:
            raise ValueError('invalid batch size')
        self.proc.stdin.write(struct.pack('<II', op, n))
        self.proc.stdin.write(payload)
        self.proc.stdin.flush()
        if not outputs:
            if self.proc.stdout.read(1) != b'R':
                raise RuntimeError('missing Core ML acknowledgement')
            return
        data = self.proc.stdout.read(4*outputs)
        if len(data) != 4*outputs:
            raise RuntimeError('incomplete Core ML tensor')
        return struct.unpack(f'<{outputs}f', data)

    def __call__(self, weights, rows, targets=None):
        if len(weights) != self.count or not 0 < len(rows) <= 65536:
            raise ValueError('invalid model or batch')
        payload = array('f', weights)
        for row in rows:
            if len(row) != self.inputs:
                raise ValueError('invalid feature width')
            payload.extend(row)
        if targets is not None:
            if len(targets) != len(rows):
                raise ValueError('invalid target count')
            payload.extend(targets)
        return self.exchange(int(targets is not None),len(rows),payload,
                             self.count if targets is not None else len(rows))

    def reset(self, weights):
        if len(weights) != self.count:
            raise ValueError('invalid model')
        self.exchange(2,1,array('f',weights))

    def step(self, rows, targets, *, policy_derivative=False):
        payload = array('f')
        for row in rows:
            payload.extend(row)
        payload.extend(targets)
        if len(payload) != (1+self.inputs)*len(rows) or len(targets) != len(rows):
            raise ValueError('invalid training batch')
        self.exchange(6 if policy_derivative else 3,len(rows),payload)

    def snapshot(self):
        return self.exchange(4,1,b'',self.count)

    def predict(self, rows):
        payload = array('f')
        for row in rows:
            payload.extend(row)
        if len(payload) != self.inputs*len(rows):
            raise ValueError('invalid prediction batch')
        return self.exchange(5,len(rows),payload,len(rows))


@contextlib.contextmanager
def worker(work, backend, widths=(16,), inputs=32):
    cmd = [work/'coreml',backend,','.join(map(str,widths)),str(inputs)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        try:
            if proc.stdout.read(1) != b'R':
                raise RuntimeError('Core ML worker failed to start')
            yield Client(proc,widths,inputs)
        finally:
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError(f'{backend} worker exited {proc.returncode}')


def validate(predict, corpus, batch):
    rows, targets, groups, _ = corpus
    scores = []
    for i in range(0,len(rows),batch):
        scores.extend(predict(rows[i:i+batch]))
    correct = total = 0
    for start, labels in groups:
        if len(labels) > 1:
            total += 1
            best = max(range(len(labels)), key=lambda i: scores[start+i])
            correct += labels[best] == max(labels)
    return dict(correct=correct, decisions=total, agreement=correct/total,
                mse=sum((x-y)**2 for x,y in zip(scores,targets))/len(scores))


def verify(work, env, request, weights, corpus, widths):
    sizes = [32, *widths, 1]
    layers = []
    offset = 0
    for a,b in zip(sizes,sizes[1:]):
        layers.append([weights[i:i+a+1] for i in range(offset,offset+(a+1)*b,a+1)])
        offset += (a+1)*b
    # Bound the scalar reference workload as parameter count grows.
    n = max(2,min(64,65536//len(weights)))
    sample, target = corpus[0][:n], corpus[1][:n]
    (work/'model').write_text('\n'.join(' '.join(map(str,row)) for layer in layers for row in layer))
    sol, _ = bench.sol_scores(work,env,sample,1,first_width=widths[0])
    error = max(abs(a-b) for a,b in zip(sol,request(weights,sample)))
    expected = [0.0]*len(weights)
    for x, y in zip(sample,target):
        activations = [x]
        for i,layer in enumerate(layers):
            values = [w[0]+sum(a*b for a,b in zip(w[1:],activations[-1])) for w in layer]
            activations.append([max(0,v) for v in values] if i<len(layers)-1 else values)
        delta = [2*(activations[-1][0]-y)/len(sample)]
        end = len(weights)
        for i in reversed(range(len(layers))):
            incoming = activations[i]
            start = end-(len(incoming)+1)*len(delta)
            previous = [0.0]*len(incoming)
            for j,(d,w) in enumerate(zip(delta,layers[i])):
                pos = start+j*len(w)
                expected[pos] += d
                for k,v in enumerate(incoming):
                    expected[pos+k+1] += d*v
                    previous[k] += d*w[k+1]
            delta = [d if v>0 else 0.0 for d,v in zip(previous,incoming)]
            end = start
    actual = request(weights,sample,target)
    grad_error = max(abs(a-b) for a,b in zip(actual,expected))
    if error > 1e-4 or grad_error > 1e-4:
        raise ValueError(f'failed accelerator parity: score {error}, gradient {grad_error}')
    return dict(sol_score_error=error, scalar_gradient_error=grad_error)


def wins(outcomes):
    return dict(wins=outcomes.count(1), losses=outcomes.count(-1), draws=outcomes.count(0))


def initialize(rng, widths, inputs=32):
    weights = []
    sizes = [inputs,*widths,1]
    for a,b in zip(sizes,sizes[1:]):
        scale = .25 if list(widths) == [16] else math.sqrt(6/(a+b))
        weights.extend(array('f',(rng.uniform(-scale,scale) for _ in range((a+1)*b))))
    return weights


def training_epoch(client, train, valid, batch, rng, order):
    rng.shuffle(order)
    for start in range(0,len(order),batch):
        idx = order[start:start+batch]
        client.step([train[0][i] for i in idx],[train[1][i] for i in idx])
    return validate(client.predict,valid,batch)


def read_checkpoint(path):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path,'rt') as stream:
        checkpoint = json.load(stream)
    widths = checkpoint.get('hidden',[16])
    if (not isinstance(widths,list) or not 1 <= len(widths) <= 2
            or any(type(w) is not int or not 1 <= w <= 2048 for w in widths)):
        raise ValueError('invalid checkpoint architecture')
    schema = SCHEMA if widths == [16] else 'terra-neural-target-v2'
    weights = checkpoint.get('weights', [])
    if (checkpoint.get('schema') != schema or checkpoint.get('features') != 'terra-target-features-v1'
            or len(weights) != parameter_count(widths)
            or not all(type(x) in (float,int) and math.isfinite(x) for x in weights)):
        raise ValueError('incompatible neural checkpoint')
    return widths, weights


def build_worker(work):
    subprocess.run(['swiftc','-O','-parse-as-library','-module-cache-path',work/'swift',
                    bench.HERE/'CoreMLWorker.swift','-o',work/'coreml'],check=True)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--backend', choices=['coreml','coreml-cpu'], default='coreml')
    p.add_argument('--seed', type=int, default=240000)
    p.add_argument('--hidden', default=None, help='one or two hidden widths, e.g. 512,512')
    p.add_argument('--batch-size', type=int, default=BATCH)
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
    widths, weights = read_checkpoint(args.evaluate) if args.evaluate else ([16],None)
    saved_widths = widths
    if args.hidden is not None:
        try:
            widths = [int(w) for w in args.hidden.split(',')]
        except ValueError:
            p.error('invalid hidden widths')
    if (not isinstance(widths,list) or not 1 <= len(widths) <= 2
            or any(type(w) is not int or not 1 <= w <= 2048 for w in widths)
            or not 1 <= args.batch_size <= 65536):
        p.error('expected one or two widths from 1 to 2048 and batch size from 1 to 65536')
    schema = SCHEMA if widths == [16] else 'terra-neural-target-v2'
    if args.evaluate and widths != saved_widths:
        p.error('hidden widths differ from the checkpoint')
    args.out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache',
                   SOL_CACHE_DIR=tmp+'/sol',XDG_STATE_HOME=tmp+'/state',
                   SOL_GPU='0',SOL_JIT='0',SOL_TABLE='0',FPR_HARTS='4')
        bench.build_simulator(work,env,['probe'])
        build_worker(work)
        if args.evaluate:
            corpus = collect(work,env,args.seed,args.pairs)
            with worker(work,args.backend,widths) as request:
                parity = verify(work,env,request,weights,corpus,widths)
                request.reset(weights)
                _, ends, _ = bench.play(work,env,request.predict,args.seed,args.pairs)
                report = dict(backend=args.backend, seed=args.seed, pairs=args.pairs, parity=parity,
                              agreement=validate(request.predict,corpus,args.batch_size), games=wins(list(ends.values())),
                              teacher=wins(corpus[3]))
                save(args.out/'evaluation.json',report)
                print(report)
            return
        valid_seed, test_seed = args.seed+8192, args.seed+16384
        valid_pairs, test_pairs = max(16,args.pairs//4), max(64,args.pairs)
        train = collect(work,env,args.seed,args.pairs)
        valid = collect(work,env,valid_seed,valid_pairs)
        rng = random.Random(args.seed)
        initial = initialize(rng,widths)
        history = []
        significant_epoch = 0
        order = list(range(len(train[0])))
        with worker(work,args.backend,widths) as request:
            parity = verify(work,env,request,initial,train,widths)
            request.reset(initial)
            baseline = validate(request.predict,valid,args.batch_size)
            best = dict(schema=schema,
                        hidden=widths, features='terra-target-features-v1',
                        epoch=0, weights=initial, validation=baseline)
            anchor = baseline['agreement']
            for epoch in range(1,args.max_epochs+1):
                started = time.perf_counter()
                metric = training_epoch(request,train,valid,args.batch_size,rng,order)
                if (metric['agreement'],-metric['mse']) > (best['validation']['agreement'],-best['validation']['mse']):
                    best = dict(best,epoch=epoch,weights=request.snapshot(),validation=metric)
                history.append(dict(epoch=epoch,seconds=time.perf_counter()-started,**metric))
                if widths == [16]:
                    save(args.out/'champion.json',best)
                if metric['agreement'] >= anchor+.001:
                    anchor, significant_epoch = metric['agreement'], epoch
                print(f"epoch {epoch}: validation {metric['agreement']:.3%}, mse {metric['mse']:.5f}",flush=True)
                if epoch-significant_epoch >= args.patience:
                    break
            save(args.out/'champion.json',best)
            reason = 'plateau' if epoch-significant_epoch >= args.patience else 'max_epochs'
            # Only open the test split after checkpoint selection.
            test = collect(work,env,test_seed,test_pairs)
            outcomes = {}
            for name,model in [('initial',initial),('selected',best['weights'])]:
                request.reset(model)
                _, ends, _ = bench.play(work,env,request.predict,test_seed,test_pairs)
                outcomes[name] = wins(list(ends.values()))
            outcomes['teacher'] = wins(test[3])
            report = dict(schema=best['schema'],hidden=widths,batch_size=args.batch_size,backend=args.backend,seed=args.seed,training_pairs=args.pairs,
                training_rows=len(train[0]),validation_seed=valid_seed,validation_pairs=valid_pairs,
                test_seed=test_seed,test_pairs=test_pairs,initial_validation=baseline,initial_parity=parity,
                selected_parity=verify(work,env,request,best['weights'],test,widths),stop=reason,
                patience=args.patience,min_gain=.001,best_epoch=best['epoch'],rounds=history,
                held_out=validate(request.predict,test,args.batch_size),games_vs_greedy=outcomes)
            save(args.out/'evaluation.json',report)
            print(reason, 'selected epoch',best['epoch'],outcomes,flush=True)
