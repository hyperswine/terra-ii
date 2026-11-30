"""Fit a public-state value model using completed games and disjoint seed splits."""
import argparse
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import time
from neural import bench, fit

INPUTS = 422
WIDTHS = [64,32]


def collect(work,env,seed,deals,genes):
    rows, labels, pending = [], [], []
    cmd = [work/'fulltrace',str(seed),str(deals),*map(str,genes)]
    matches = 0
    with subprocess.Popen(cmd,env=env,stdout=subprocess.PIPE,text=True) as proc:
        for line in proc.stdout:
            tag, data = line.split(' ',1)
            if tag == 'end':
                j,seat,outcome = map(int,data.split())
                if j != matches:
                    raise ValueError('missing match')
                labels.extend(outcome if s == seat else -outcome for s in pending)
                matches += 1
                pending.clear()
            else:
                row = json.loads(data)
                if len(row) != INPUTS:
                    raise ValueError('bad state dimension')
                rows.append([x/16 for x in row])
                pending.append(int(tag))
        if proc.wait() or pending or matches != deals*4:
            raise RuntimeError('incomplete simulation')
    return rows, labels


def metric(client, data):
    rows,labels = data
    predictions = []
    for i in range(0,len(rows),512):
        predictions.extend(client.predict(rows[i:i+512]))
    return sum((p-y)**2 for p,y in zip(predictions,labels))/len(labels)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--policy',required=True,type=Path)
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--backend',choices=['coreml','coreml-cpu'],default='coreml-cpu')
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True,exist_ok=False)
    genome = json.loads(args.policy.read_text())['weights']
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['fulltrace'])
        fit.build_worker(work)
        train = collect(work,env,600000,64,genome)
        valid = collect(work,env,610000,32,genome)
        rng = random.Random(600000)
        with fit.worker(work,args.backend,WIDTHS,INPUTS) as client:
            client.reset(fit.initialize(rng,WIDTHS,INPUTS))
            order = list(range(len(train[0])))
            losses = []
            update_seconds = 0.0
            best = float('inf')
            for epoch in range(1,101):
                started = time.perf_counter()
                rng.shuffle(order)
                for i in range(0,len(order),256):
                    indices = order[i:i+256]
                    client.step([train[0][j] for j in indices],[train[1][j] for j in indices])
                update_seconds += time.perf_counter() - started
                loss = metric(client,valid)
                losses.append(loss)
                if loss<best:
                    best, selected, weights = loss,epoch,client.snapshot()
                if epoch-selected>=8:
                    break
            client.reset(weights)
            test = collect(work,env,620000,64,genome)
            fit.save(args.out/'value.json',dict(schema='terra-full-value-v1',inputs=INPUTS,
                     hidden=WIDTHS,normalization=16,weights=weights))
            report = dict(training_seed=600000,validation_seed=610000,test_seed=620000,
                          matches=[256,128,256],rows=[len(x[0]) for x in [train,valid,test]],
                          selected=selected,validation_mse=losses,test_mse=metric(client,test),
                          training_seconds=update_seconds,
                          training_rows_s=len(order)*len(losses)/update_seconds,
                          zero_baseline=sum(y*y for y in test[1])/len(test[1]))
            fit.save(args.out/'evaluation.json',report)
            print(report)
