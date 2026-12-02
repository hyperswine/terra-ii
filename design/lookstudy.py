"""Matched depth-two and depth-three Level 2 policy lookahead tournament."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import shutil
import subprocess
import tempfile

import numpy as np
from drawmatches import build, ROOT
from draws import FACTIONS
from experiment import write_csv
from train_deckmix import schedule, DECKS

OUT = ROOT/"evidence/level2-lookahead-v1"


def configure(work):
    for name in ["fullsearch","fullpolicy","trainingmatch"]:
        shutil.copy(ROOT/"training"/(name+".fpr"),work)
    shutil.copy(ROOT/"design/deckusage.fpr",work)


def batch(binary,mode,blocks):
    jobs=[j for _,group in blocks for j in group]
    inputs="\n".join(s for lines,_ in blocks for s in lines)+"\n"
    out=subprocess.check_output([binary,str(len(jobs)),str(mode)],input=inputs,text=True)
    rows=[]
    for job,line in zip(jobs,out.splitlines(),strict=True):
        a,b,s=job
        stats,own,rival=map(json.loads,line.split("~"))
        won,n,h,k,played,drawn,other,seen,searched,changed=stats
        score=.5 if won==0 else int(won==s+1)
        assert min(own+rival)>=0 and 0<=changed<=searched<=len(own)
        rows.append((dict(seat=s,faction=(a,b)[s],opponent=(b,a)[s],score=score,rounds=n,
                          heavy=h,live_heavy=k,played=played,drawn=drawn,other_played=other,
                          other_drawn=seen,decisions=len(own),searched=searched,changed=changed),own,rival))
    return rows


def study(binary):
    decks=json.loads(DECKS.read_text())
    rng=random.Random(20261207)
    decks=[decks[f] for f in FACTIONS]
    discovery=schedule(rng,decks,24)
    confirmation=schedule(rng,decks,96)
    report=[]; groups=[]; ledger=[]
    def run(pool,stage,mode,blocks):
        rr=[]; times=[]; live=[]
        for chunk in pool.map(lambda b:batch(binary,mode,b),[blocks[j:j+2] for j in range(0,len(blocks),2)]):
            for row,t,u in chunk:
                ledger.append(dict(stage=stage,mode=mode,block=len(rr)//24,**row))
                rr.append(row); times.extend(t); live.extend(u)
        def total(k):return sum(r[k] for r in rr)
        scores=np.array([r["score"] for r in rr]).reshape(-1,24).mean(axis=1)
        sims=np.random.default_rng(71).choice(scores,(2000,len(blocks))).mean(axis=1)
        lo,hi=np.quantile(sims,[.025,.975])
        result=dict(stage=stage,mode=mode,games=len(rr),wins=sum(r["score"]==1 for r in rr),
                    draws=sum(r["score"]==.5 for r in rr),score=scores.mean(),low=lo,high=hi,
                    heavy=total("heavy")/len(rr),live_heavy=total("live_heavy")/len(rr),
                    deployment=total("played")/total("drawn"),live_deployment=total("other_played")/total("other_drawn"),
                    searched=total("searched")/total("decisions"),disagreement=total("changed")/total("decisions"),
                    median_us=np.median(times),p95_us=np.percentile(times,95),p99_us=np.percentile(times,99),
                    live_p95_us=np.percentile(live,95))
        if mode==0:
            assert all(rr[i]["score"]+rr[i+1]["score"]==1 and rr[i]["heavy"]==rr[i+1]["live_heavy"]
                       for i in range(0,len(rr),2))
        for col in ["seat","faction"]:
            for k in sorted({r[col] for r in rr}):
                xs=[r for r in rr if r[col]==k]
                groups.append(dict(stage=stage,mode=mode,group=col,label=FACTIONS[k] if col=="faction" else k+1,
                                   games=len(xs),score=sum(r["score"] for r in xs)/len(xs)))
        report.append(result)
        print(stage,mode,"games",len(rr),"score",round(result["score"],4),"p95",result["p95_us"],flush=True)
        return result
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        run(pool,"parity",0,discovery[:2])
        candidates=[run(pool,"discovery",m,discovery) for m in (2,3,4)]
        best=max(candidates,key=lambda r:(r["score"],-r["p95_us"]))["mode"]
        run(pool,"confirmation",best,confirmation)
        tactical=schedule(rng,decks,32)
        finalists=[run(pool,"tactical-discovery",m,tactical) for m in (5,6)]
        selected=max(finalists,key=lambda r:(r["score"],-r["mode"]))["mode"]
        run(pool,"tactical-confirmation",selected,schedule(rng,decks,256))
    write_csv(OUT/"results.csv",report)
    write_csv(OUT/"groups.csv",groups)
    write_csv(OUT/"matches.csv",ledger)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path)
    args=parser.parse_args()
    if args.binary:
        study(args.binary)
    else:
        with tempfile.TemporaryDirectory() as d:
            build(Path(d),configure,"lookmatch")
            study(Path(d)/"lookmatch")
