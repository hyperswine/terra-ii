"""Learn when three-action lookahead should replace Level 2's chosen action."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from pathlib import Path
import random
import shutil
import subprocess
import tempfile

import numpy as np
from draws import FACTIONS, ROOT
from experiment import build_native, write_csv
from lookstudy import build, configure, batch
from train_deckmix import schedule, DECKS

OUT=ROOT/"evidence/level2-override-v1"
SEED=20261208
NAMES="base_action alternative_action base_zone alternative_zone base_call alternative_call base_priority alternative_priority round own_hq enemy_hq stock income hand own_front enemy_front faction opponent".split()
CATEGORICAL={0,1,2,3,4,5,16,17}


def setup(work):
    configure(work)
    shutil.copy(ROOT/"design/lookmatch.fpr",work)
    (work/"gatefit.fpr").write_text("score xs = 0.\n")


def collect(binary,block):
    lines,jobs=block
    raw=subprocess.check_output([binary,str(len(jobs)),"7"],input="\n".join(lines)+"\n",text=True)
    samples=[]; pending=[]; game=0
    for line in raw.splitlines():
        if line.startswith("label "):
            x,pair=map(json.loads,line[6:].split("~"))
            pending.append((x,*pair))
        else:
            won=json.loads(line.split("~")[0])[0]
            seat=jobs[game][2]
            reward=0 if not won else 1 if won==seat+1 else -1
            assert all(old==reward for _,old,_ in pending), "baseline branch failed to replay"
            samples.extend((game,*row) for row in pending)
            pending=[]; game+=1
    assert game==len(jobs) and not pending
    return samples


def fit(x,y,depth=0):
    # CART regression on paired changes in match score, with shrinkage toward zero.
    n=len(y); total=y.sum()
    leaf=dict(n=n,prediction=int(round(1000*total/(n+40))))
    if depth==5 or n<160:
        return leaf
    best=0; split=None
    for j,col in enumerate(x.T):
        values=np.unique(col)
        if len(values)>24 and j not in CATEGORICAL:
            values=np.unique(np.quantile(col,np.linspace(.03,.97,23)).astype(int))
        for k in values:
            mask=col==k if j in CATEGORICAL else col<=k
            left=mask.sum(); right=n-left
            if min(left,right)<80:
                continue
            a=y[mask].sum()
            gain=a*a/left+(total-a)**2/right-total**2/n
            if gain>best:
                best=gain; split=j,int(k),mask
    if split is None:return leaf
    j,k,mask=split
    return dict(feature=j,cut=k,equals=j in CATEGORICAL,left=fit(x[mask],y[mask],depth+1),
                right=fit(x[~mask],y[~mask],depth+1))


def emit(node):
    def number(k):return str(k) if k>=0 else f"(0 - {-k})"
    if "prediction" in node:return number(node["prediction"])
    op="==" if node["equals"] else "<="
    return (f'(if L.getWithDefault 0 {node["feature"]} xs {op} {number(node["cut"])} then '
            +emit(node["left"])+" else "+emit(node["right"])+")")


def audit(binary,tree,threshold,decks):
    # Independent counterfactual labels for diagnosing the gate, after threshold selection.
    blocks=schedule(random.Random(20261218),decks,48)
    counts=np.zeros((2,3),dtype=int)
    with ThreadPoolExecutor(4) as pool:
        for samples in pool.map(lambda b:collect(binary,b),blocks):
            for _,x,base,alt in samples:
                leaf=tree
                while "prediction" not in leaf:
                    v=x[leaf["feature"]]
                    left=(v==leaf["cut"]) if leaf["equals"] else (v<=leaf["cut"])
                    leaf=leaf["left" if left else "right"]
                accept=int(leaf["prediction"]>threshold)
                counts[accept,1+int(np.sign(alt-base))]+=1
    write_csv(OUT/"branch-audit.csv",[dict(decision=decision,worse=int(row[0]),same=int(row[1]),better=int(row[2]))
                                     for decision,row in zip(["keep","override"],counts)])


def run(work):
    rng=random.Random(SEED)
    decks=json.loads(DECKS.read_text())
    decks=[decks[f] for f in FACTIONS]
    train,valid,test=[schedule(rng,decks,n) for n in (192,48,256)]
    OUT.mkdir(exist_ok=True)
    binary=work/"overrideprobe"
    rows=[]; reports=[]; groups=[]
    def evaluate(stage,mode,blocks):
        rr=[]; times=[]; other=[]
        for chunk in pool.map(lambda b:batch(binary,mode,b),[blocks[j:j+2] for j in range(0,len(blocks),2)]):
            for r,t,u in chunk:
                rows.append(dict(stage=stage,threshold=mode-100,block=len(rr)//24,**r))
                rr.append(r);times.extend(t);other.extend(u)
        def total(k):return sum(r[k] for r in rr)
        scores=np.array([r["score"] for r in rr]).reshape(-1,24).mean(axis=1)
        lo,hi=np.quantile(np.random.default_rng(83).choice(scores,(2000,len(scores))).mean(axis=1),[.025,.975])
        result=dict(stage=stage,threshold=mode-100,games=len(rr),score=scores.mean(),low=lo,high=hi,
                    wins=sum(r["score"]==1 for r in rr),draws=sum(r["score"]==.5 for r in rr),
                    overrides=total("changed"),decisions=total("decisions"),p95_us=np.percentile(times,95),
                    live_p95_us=np.percentile(other,95),heavy=total("heavy")/len(rr),live_heavy=total("live_heavy")/len(rr),
                    deployed=total("played")/total("drawn"),live_deployed=total("other_played")/total("other_drawn"))
        reports.append(result)
        for key in ("seat","faction"):
            for k in sorted({r[key] for r in rr}):
                subset=[r for r in rr if r[key]==k]
                groups.append(dict(stage=stage,threshold=mode-100,group=key,label=FACTIONS[k] if key=="faction" else k+1,
                                   games=len(subset),score=sum(r["score"] for r in subset)/len(subset)))
        print(stage,mode,result["score"],result["overrides"],flush=True)
        return result
    with ThreadPoolExecutor(4) as pool:
        feature_rows=[]; outcomes=[]
        with gzip.open(OUT/"branches.jsonl.gz","wt") as stream:
            for block,samples in enumerate(pool.map(lambda b:collect(binary,b),train)):
                for game,x,a,b in samples:
                    stream.write(json.dumps([block,game,x,a,b],separators=(",",":"))+"\n")
                    feature_rows.append(x);outcomes.append((b-a)/2)
        y=np.array(outcomes)
        tree=fit(np.array(feature_rows),y)
        source='L = use "std/list".\nscore xs = '+emit(tree)+'.\n'
        (work/"gatefit.fpr").write_text(source)
        build_native(work,"overrideprobe")
        trials=[evaluate("validation",k,valid) for k in (100,120,150)]
        chosen=max(trials,key=lambda r:(r["score"],r["threshold"]))["threshold"]
        checkpoint=dict(schema="terra-level2-override-v1",features=NAMES,score_scale=1000,threshold=chosen,tree=tree)
        (OUT/"model.json").write_text(json.dumps(checkpoint,indent=2)+"\n")
        (OUT/"gatefit.fpr").write_text(source)
        evaluate("test",100+chosen,test)
    counts=dict(training_games=len(train)*24,samples=len(y),improved=int((y>0).sum()),
                worsened=int((y<0).sum()),tied=int((y==0).sum()),selected_threshold=chosen,seed=SEED)
    (OUT/"training.json").write_text(json.dumps(counts,indent=2)+"\n")
    write_csv(OUT/"evaluation.csv",reports)
    write_csv(OUT/"groups.csv",groups)
    write_csv(OUT/"games.csv",rows)
    audit(binary,tree,chosen,decks)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,help="already staged collector build")
    args=parser.parse_args()
    if args.work:run(args.work)
    else:
        with tempfile.TemporaryDirectory() as d:
            build(Path(d),setup,"overrideprobe")
            run(Path(d))
