"""Train the full-action generalist on the four selected AI decks."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import re
import subprocess
import tempfile

import numpy as np
from drawmatches import build
from draws import FACTIONS, ROOT, shuffle
from experiment import write_csv

DECKS = ROOT/"evidence/deck-mix-v1/selected-decks.json"
OUT = ROOT/"training/deck-mix-v1"
SEED = 20261206


def schedule(rng,decks,n):
    blocks=[]
    for _ in range(n):
        orders=[shuffle(rng.randrange(2**31),d) for d in decks]
        lines=[]
        jobs=[]
        for a,b in combinations(range(4),2):
            for near,far in ((a,b),(b,a)):
                for seat in (0,1):
                    jobs.append((near,far,seat))
                    lines.extend([f"{near} {far} {seat}"," ".join(map(str,orders[near])),
                                  " ".join(map(str,orders[far]))])
        blocks.append((lines,jobs))
    return blocks


def batch(binary,genes,blocks):
    jobs=[j for _,group in blocks for j in group]
    data="\n".join(line for group,_ in blocks for line in group)+"\n"
    out=subprocess.check_output([binary,str(len(jobs)),*map(str,genes)],input=data,text=True)
    rows=[]
    for (near,far,s),line in zip(jobs,out.splitlines(),strict=True):
        header,n,f=map(json.loads,line.split("~"))
        win,rounds,d0,d1,h0,h1=header
        score=.5 if win==0 else int(win==s+1)
        mine,other=(n,f) if s==0 else (f,n)
        d,e=(d0,d1) if s==0 else (d1,d0)
        h,k=(h0,h1) if s==0 else (h1,h0)
        assert len(mine)<=d and len(other)<=e
        rows.append((score,len(mine),d,len(other),e,h,k,(near,far)[s],(far,near)[s],s))
    return rows


def evaluate(pool,binary,genes,blocks):
    return np.array([r for group in pool.map(lambda b:batch(binary,genes,b),
                        [blocks[i:i+4] for i in range(0,len(blocks),4)]) for r in group])


def summary(data):
    return dict(score=data[:,0].mean(),played=data[:,1].sum()/data[:,2].sum(),
                rival_played=data[:,3].sum()/data[:,4].sum(),heavy=data[:,5].mean(),rival_heavy=data[:,6].mean())


def train(binary):
    decks=json.loads(DECKS.read_text())
    assert set(decks)==set(FACTIONS) and all(len(d)==30 for d in decks.values())
    source=(ROOT/"src/actionpolicy.fpr").read_text()
    base=[int(x.replace("0 - ","-")) for x in re.search(r"liveWeights = \[(.*?)\]",source)[1].split(", ")]
    rng=random.Random(SEED)
    schedules=random.Random(SEED+1)
    ordered=[decks[f] for f in FACTIONS]
    validation=schedule(schedules,ordered,96)
    holdout=schedule(schedules,ordered,512)
    parent=selected=base
    high=(.5,0.0)
    history=[]
    with ThreadPoolExecutor(4) as pool:
        for epoch in range(16):
            trainset=schedule(schedules,ordered,16)
            candidates=[parent,selected]
            for radius in (2,4,8,16):
                candidates.append([min(128,max(-128,w+rng.randint(-radius,radius))) for w in parent])
            fitness=[]
            for g in candidates:
                r=summary(evaluate(pool,binary,g,trainset))
                fitness.append((r["score"],r["played"]-r["rival_played"]))
            parent=candidates[max(range(len(candidates)),key=fitness.__getitem__)]
            val=summary(evaluate(pool,binary,parent,validation))
            usage=val["played"]-val["rival_played"]
            eligible=usage>=-.01 and val["heavy"]-val["rival_heavy"]>=-.02
            if eligible and (val["score"],usage)>high:
                high=(val["score"],usage)
                selected=parent
            history.append(dict(epoch=epoch+1,parent=parent,selected=selected,validation=val,eligible=bool(eligible)))
            print(epoch+1,round(val["score"],3),eligible,flush=True)
        test=evaluate(pool,binary,selected,holdout)
        # Live-vs-live parity: identical draws, seats and rules must reproduce the same outcome on swap.
        control=evaluate(pool,binary,base,holdout[:8])
        assert np.allclose(control[::2,0]+control[1::2,0],1)
        assert np.array_equal(control[::2,1:3],control[1::2,3:5])
    OUT.mkdir(exist_ok=True)
    save=lambda filename,obj:(OUT/filename).write_text(json.dumps(obj,indent=2)+"\n")
    save("champion.json",dict(schema="terra-full-policy-v1",weights=selected))
    report=summary(test)
    draws=np.random.default_rng(SEED).integers(len(holdout),size=(2000,len(holdout)))
    score=test[:,0].reshape(-1,24).mean(axis=1)
    report.update(games=len(test),wins=int((test[:,0]==1).sum()),draws=int((test[:,0]==.5).sum()),
                  score_ci=np.quantile(score[draws].mean(axis=1),[.025,.975]).tolist(),
                  first_seat=summary(test[test[:,9]==0])["score"],second_seat=summary(test[test[:,9]==1])["score"])
    # Compare both policies on the same faction (their roles swap across matched games).
    factions=[]
    for i,f in enumerate(FACTIONS):
        a=test[test[:,7]==i]; b=test[test[:,8]==i]
        factions.append(dict(faction=f,games=len(a),score=a[:,0].mean(),live_score=1-b[:,0].mean(),
                       played=a[:,1].sum()/a[:,2].sum(),live_played=b[:,3].sum()/b[:,4].sum(),
                       heavy=a[:,5].mean(),live_heavy=b[:,6].mean()))
    write_csv(OUT/"factions.csv",factions)
    save("evaluation.json",dict(seed=SEED,start=base,deck_sha256=hashlib.sha256(DECKS.read_bytes()).hexdigest(),
                                policy_sha256=hashlib.sha256(source.encode()).hexdigest(),epochs=history,holdout=report))
    print(report,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path)
    args=p.parse_args()
    if args.binary:
        train(args.binary)
    else:
        with tempfile.TemporaryDirectory() as d:
            build(Path(d),program="deckusage")
            train(Path(d)/"deckusage")
