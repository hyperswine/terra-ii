"""Fit a disagreement gate from paired terminal rollouts, then play fresh Level 2 games."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import hashlib
from itertools import permutations
import json
from pathlib import Path
import random
import shutil
import subprocess

import numpy as np
import value_scale as value
from memory_study import setup as stage_memory
from override_study import fit, NAMES

OUT=value.ROOT/"training/memory-preferences-v1"
PARENT=value.ROOT/"training/memory-value-v3/value-50000.json"
FEATURES=NAMES+["level2_leaf_value_milli","memory_leaf_value_milli"]


def setup(work):
    stage_memory(work)
    for name in ["memorymatches","overrideprobe"]:
        shutil.copy(value.ROOT/"design"/(name+".fpr"),work)
    shutil.copy(value.ROOT/"evidence/level2-override-v1/gatefit.fpr",work)


def prediction(tree,x):
    while "prediction" not in tree:
        observed=x[tree["feature"]]
        left=observed==tree["cut"] if tree["equals"] else observed<=tree["cut"]
        tree=tree["left"] if left else tree["right"]
    return tree["prediction"]


def schedule(seed,count):
    rng=random.Random(seed)
    return [([rng.randrange(2**31) for _ in range(4)],rng.randrange(2**31)) for _ in range(count)]


def play(binary,weights,block,collect,tree=None,threshold=0):
    deals,seed=block
    rng=random.Random(seed)
    games=[]
    samples=[]
    with subprocess.Popen([binary,"24",str(int(collect))],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        def send(*items):
            proc.stdin.write((" ".join(map(str,items))+"\n").encode())
            proc.stdin.flush()
        for a,b in permutations(range(4),2):
            for seat in (0,1):
                send(a,b,deals[a],deals[b],seat)
                rows=[]
                decisions=changed=overrides=0
                pending=None
                for line in value.observation_lines(proc.stdout):
                    if line.startswith(b"["):
                        rows.append(np.fromstring(line[1:line.rindex(b"]")],dtype=np.float32,sep=","))
                    elif line.strip()==b"q":
                        assert rows and pending is None
                        active=[i for i,r in enumerate(rows) if len(r)==985]
                        assert all(len(r) in (1,985) for r in rows)
                        scores=np.array([2*r[0] if len(r)==1 else 0 for r in rows])
                        if active:
                            scores[active]=-np.clip(value.forward(weights,np.stack([rows[i] for i in active])/16)[2],-1,1)
                        best=int(np.argmax(scores))
                        margin=[round(1000*float(scores[i])) for i in (0,best)]
                        decisions+=1
                        rows.clear()
                        send(best)
                    elif line.startswith(b"pair "):
                        assert best!=0
                        x=json.loads(line[5:])+margin
                        changed+=1
                        take=rng.randrange(2) if collect else (tree is None or prediction(tree,x)>threshold)
                        overrides+=int(take)
                        rollout_seed=rng.randrange(2**31)
                        send(int(take),rollout_seed)
                        if collect:
                            pending=(len(games),changed,rollout_seed,x)
                    elif line.startswith(b"labels "):
                        pairs=json.loads(line[7:])
                        assert pending is not None and len(pairs)==8 and all(len(p)==2 and set(p)<= {-1,0,1} for p in pairs)
                        samples.append((*pending,pairs))
                        pending=None
                    else:
                        tag,job,won=line.split()
                        assert tag==b"end" and int(job)==len(games) and not rows and pending is None
                        score=.5 if int(won)==0 else int(int(won)==seat+1)
                        games.append([a,b,seat,score,decisions,changed,overrides])
                        break
                else:
                    raise RuntimeError("Simulator stopped before match end")
        proc.stdin.close()
        assert proc.wait()==0
    return samples,games


def run(work):
    value.WIDTHS[0]=985
    weights=value.unpack(json.loads(PARENT.read_text())["weights"])
    OUT.mkdir(exist_ok=True)
    binary=work/"memorybranches"
    tree=None
    with ThreadPoolExecutor(4) as pool:
        xs=[];ys=[]
        def trial(blocks,collect=False,gate=None,threshold=0):
            return pool.map(lambda b:play(binary,weights,b,collect,gate,threshold),blocks)
        with gzip.open(OUT/"rollouts.jsonl.gz","wt") as out:
            for i,(samples,_) in enumerate(trial(schedule(187421,48),True)):
                for game,decision,seed,x,pairs in samples:
                    out.write(json.dumps([i,game,decision,seed,x,pairs],separators=(",",":"))+"\n")
                    xs.append(x)
                    ys.append(sum(b-a for a,b in pairs)/16)
        tree=fit(np.array(xs),np.array(ys))
        print("trained",len(xs),"positions",flush=True)
        def evaluate(name,blocks,gate,threshold):
            games=np.array([rows for _,rows in trial(blocks,gate=gate,threshold=threshold)])
            (OUT/(name+".json")).write_text(json.dumps(games.tolist(),separators=(",",":"))+"\n")
            print(name,round(games[:,:,3].mean(),5),flush=True)
            return games
        validation=schedule(187422,24)
        thresholds=[0,20,50]
        scores=[evaluate(f"validation-{t}",validation,tree,t)[:,:,3].mean() for t in thresholds]
        chosen=max(zip(scores,thresholds))[1]
        checkpoint=dict(schema="terra-memory-preferences-v1",features=FEATURES,threshold=chosen,tree=tree,
                        parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest())
        (OUT/"model.json").write_text(json.dumps(checkpoint,indent=2)+"\n")
        test=schedule(187423,128)
        trained=evaluate("test-trained",test,tree,chosen)
        parent=evaluate("test-parent",test,None,0)
        scores=trained[:,:,3]
        blocks=np.random.default_rng(104).integers(0,len(test),(10000,len(test)))
        def interval(matrix):
            return np.quantile(matrix.mean(axis=1)[blocks].mean(axis=1),[.025,.975]).tolist()
        delta=scores-parent[:,:,3]
        summary=dict(training_games=48*24,disagreements=len(xs),pairs=8*len(xs),
                     favorable=int(np.sum(np.array(ys)>0)),tied=int(np.sum(np.array(ys)==0)),
                     unfavorable=int(np.sum(np.array(ys)<0)),threshold=chosen,
                     test_games=scores.size,wins=int((scores==1).sum()),draws=int((scores==.5).sum()),
                     score=float(scores.mean()),score_interval=interval(scores),
                     parent_wins=int((parent[:,:,3]==1).sum()),parent_draws=int((parent[:,:,3]==.5).sum()),
                     difference=float(delta.mean()),difference_interval=interval(delta),
                     disagreements_encountered=int(trained[:,:,5].sum()),overrides=int(trained[:,:,6].sum()))
        (OUT/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
        print(summary,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True)
    parser.add_argument("--built",action="store_true")
    args=parser.parse_args()
    if not args.built:
        args.work.mkdir(parents=True,exist_ok=True)
        value.build(args.work,setup,"memorybranches")
    run(args.work)
