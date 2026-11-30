"""Matched CPU/GPU scaling benchmark on the same teacher corpus as neural training.

Run from training/ with python3 -B -m neural.scale --out /tmp/scale.json.
"""
import argparse
import contextlib
import os
from pathlib import Path
import random
import statistics
import subprocess
import tempfile
import time

from . import bench, fit


def compare(work, train, valid, widths, batch):
    rng = random.Random(240000)
    initial = fit.initialize(rng,widths)
    cpu, gpu = 'coreml-cpu', 'coreml'
    scores = {}
    with contextlib.ExitStack() as stack:
        clients = {name:stack.enter_context(fit.worker(work,name,widths)) for name in (cpu,gpu)}
        rows, labels = train[0][:batch], train[1][:batch]
        grad_ms = {name:[] for name in clients}
        for i in range(10):
            for name in ((cpu,gpu) if i%2==0 else (gpu,cpu)):
                start = time.perf_counter()
                grad = clients[name](initial,rows,labels)
                if i:
                    grad_ms[name].append(1000*(time.perf_counter()-start))
                scores[name] = grad
        error = max(abs(x-y) for x,y in zip(scores[cpu],scores[gpu]))
        if error > 1e-4:
            raise ValueError(f'gradient disagreement: {error}')
        orders = {name:list(range(len(train[0]))) for name in clients}
        randoms = {name:random.Random() for name in clients}
        elapsed = {name:[] for name in clients}
        for name in clients:
            randoms[name].setstate(rng.getstate())
            clients[name].reset(initial)
        for i in range(11):
            for name in ((gpu,cpu) if i%2 else (cpu,gpu)):
                start = time.perf_counter()
                metric = fit.training_epoch(clients[name],train,valid,batch,randoms[name],orders[name])
                if i:
                    elapsed[name].append(1000*(time.perf_counter()-start))
                scores[name] = metric
    ratios = [x/y for x,y in zip(elapsed[cpu],elapsed[gpu])]
    return dict(hidden=widths, batch=batch, parameters=len(initial), gradient_ms=grad_ms,
                epoch_ms=elapsed, median_epoch_speedup=statistics.median(ratios),
                min_epoch_speedup=min(ratios), max_gradient_difference=error, validation=scores)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True)
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache',FPR_HARTS='4')
        bench.build_simulator(work,env,['probe'])
        subprocess.run(['swiftc','-O','-parse-as-library','-module-cache-path',tmp+'/swift',
                        bench.HERE/'CoreMLWorker.swift','-o',work/'coreml'],check=True)
        train = fit.collect(work,env,240000,256)
        valid = fit.collect(work,env,248192,64)
        results = []
        for widths,batch in [([16],512),([16],16384),([256,256],16384),([512,512],512),([512,512],16384)]:
            result = compare(work,train,valid,widths,batch)
            results.append(result)
            print(widths,batch,result['median_epoch_speedup'],flush=True)
        fit.save(args.out,dict(seed=240000,training_rows=len(train[0]),validation_rows=len(valid[0]),
                               warmup_epochs=1,measured_epochs=10,results=results))


if __name__ == '__main__':
    main()
