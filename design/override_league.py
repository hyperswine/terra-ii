"""Paired evaluation of the frozen override gate against the seven historical policies."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from functools import lru_cache
import gzip
import csv
import hashlib
import json
from pathlib import Path
import random
import shutil
import subprocess
import tempfile

import numpy as np
from experiment import write_csv
from lookstudy import build, configure, ROOT
from draws import FACTIONS
from train_deckmix import schedule, DECKS
from neural import fit

OUT=ROOT/"evidence/level2-override-league-v1"
GATE=ROOT/"evidence/level2-override-v1"
NEURAL=ROOT/"training/neural"
SEED=20261219
BLOCKS=64
# Order and policy IDs mirror training/fullleague.py.
LEAGUE=[("greedy",0,None),("pilot",1,None),("champion",2,None),("full",3,None),
        ("small",4,NEURAL/"coreml-v1/champion.json"),("wide",4,NEURAL/"coreml-wide/champion.json.gz"),
        ("rl",4,NEURAL/"rl-pilot/candidate.json.gz")]


def setup(work):
    configure(work)
    for name in ("overrideprobe","lookmatch"):
        shutil.copy(ROOT/"design"/(name+".fpr"),work)
    shutil.copy(ROOT/"training/leagueprobe.fpr",work)
    shutil.copy(GATE/"gatefit.fpr",work)


def measure(work,entry,blocks,weights):
    name,rival,checkpoint=entry
    jobs=[(i,*job,lines[j*3:j*3+3]) for i,(lines,games) in enumerate(blocks) for j,job in enumerate(games)]
    if checkpoint:
        shape,params=fit.read_checkpoint(checkpoint)
    records=[]
    with (fit.worker(work,"coreml-cpu",shape) if checkpoint else nullcontext()) as model:
        if model:model.reset(params)
        @lru_cache(maxsize=8192)
        def pick(data):
            rows=[[v/16 for v in row] for row in json.loads(data)]
            scores=model.predict(rows)
            return max(range(len(rows)),key=scores.__getitem__)
        for policy in (0,100):
            with subprocess.Popen([work/"overrideleague",str(len(jobs)),str(policy),str(rival),*map(str,weights)],
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
                try:
                    for j,(block,a,b,s,lines) in enumerate(jobs):
                        p.stdin.write(("\n".join(lines)+"\n").encode())
                        p.stdin.flush()
                        predictions=0
                        while True:
                            line=p.stdout.readline()
                            if line.startswith(b"end "):
                                job,won,n,played,drawn,heavy,changed=json.loads(line[4:])
                                assert job==j and won in (0,1,2) and played<=drawn
                                break
                            if not line:raise RuntimeError(f"{name}: simulation ended early")
                            who,data=line.split(b" ",1)
                            assert model and int(who)==1-s
                            p.stdin.write(f"{pick(data)}\n".encode());p.stdin.flush()
                            predictions+=1
                        records.append(dict(opponent=name,policy=policy,block=block,seat=s+1,
                                            faction=FACTIONS[(a,b)[s]],opposing_faction=FACTIONS[(b,a)[s]],
                                            score=.5 if not won else int(won==s+1),rounds=n,played=played,
                                            drawn=drawn,heavy=heavy,changed=changed,target_decisions=predictions))
                    p.stdin.close()
                    if p.wait():raise RuntimeError(name)
                finally:
                    if p.poll() is None:p.kill()
    if checkpoint:assert sum(r["target_decisions"] for r in records)>0
    print(name,"complete",flush=True)
    return records


def study(work,confirm=False):
    nblocks,seed=(256,20261220) if confirm else (BLOCKS,SEED)
    out=OUT/"confirmation" if confirm else OUT
    assert json.loads((GATE/"model.json").read_text())["threshold"]==0
    decks=json.loads(DECKS.read_text())
    blocks=schedule(random.Random(seed),[decks[f] for f in FACTIONS],nblocks)
    weights=json.loads((ROOT/"training/full-v1/champion.json").read_text())["weights"]
    out.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        sets=list(pool.map(lambda e:measure(work,e,blocks,weights),LEAGUE))
    rows=[r for group in sets for r in group]
    with gzip.open(out/"matches.csv.gz","wt") as stream:
        w=csv.DictWriter(stream,rows[0],lineterminator="\n");w.writeheader();w.writerows(rows)
    resample=np.random.default_rng(840).integers(nblocks,size=(4000,nblocks))
    def summarize(label,rr):
        a=[r for r in rr if r["policy"]==0];b=[r for r in rr if r["policy"]==100]
        for x,y in zip(a,b,strict=True):
            assert all(x[k]==y[k] for k in ("block","opponent","seat","faction","opposing_faction"))
        opponents=len(set(r["opponent"] for r in a))
        changes=[y["score"]-x["score"] for x,y in zip(a,b)]
        diff=np.array(changes).reshape(opponents,nblocks,-1).mean(axis=(0,2))
        lo,hi=np.quantile(diff[resample].mean(axis=1),[.025,.975])
        ret=dict(group=label,games_per_policy=len(a),delta=diff.mean(),low=lo,high=hi)
        for policy,samples in [("level2",a),("override",b)]:
            ret[policy+"_score"]=np.mean([r["score"] for r in samples])
            ret[policy+"_heavy"]=np.mean([r["heavy"] for r in samples])
            ret[policy+"_deployment"]=sum(r["played"] for r in samples)/sum(r["drawn"] for r in samples)
        return ret
    results=[summarize("league",rows)]+[summarize(e[0],rr) for e,rr in zip(LEAGUE,sets)]
    write_csv(out/"results.csv",results)
    write_csv(out/"groups.csv",[summarize(label,[r for r in rows if r[key]==v])
                               for key,values in [("seat",[1,2]),("faction",FACTIONS)]
                               for v in values for label in [f"{key} {v}"]])
    files=[DECKS,GATE/"gatefit.fpr",ROOT/"src/difficulty.fpr",ROOT/"training/full-v1/champion.json",
           ROOT/"training/leagueprobe.fpr",*(e[2] for e in LEAGUE if e[2])]
    (out/"schedule.json").write_text(json.dumps(dict(seed=seed,blocks=nblocks,
        sha256={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=2)+"\n")
    print(results[0],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--work",type=Path)
    p.add_argument("--confirm",action="store_true")
    args=p.parse_args()
    if args.work:study(args.work,args.confirm)
    else:
        with tempfile.TemporaryDirectory() as d:
            work=Path(d);build(work,setup,"overrideleague");fit.build_worker(work);study(work,args.confirm)
