"""Train the memory policy and its paired memoryless control on identical deals."""
import argparse
import json
import numpy as np
from pathlib import Path
import shutil
import subprocess

import value_scale as study
from experiment import build_native


def setup(work):
    study.setup(work)
    for source in ["design/valuematches.fpr", "training/cardmemory.fpr"]:
        shutil.copy(study.ROOT/source,work)


def report(work):
    memory=study.ROOT/"training/memory-value-v3"
    control=study.ROOT/"training/public-value-v2"
    study.WIDTHS[0]=985
    metrics={}
    for split in ("train","validation","test"):
        x,m=study.dataset(work,split)
        with_known=0
        with_history=0
        for offset in range(0,len(x),4096):
            tail=x[offset:offset+4096,955:]
            with_known+=int(np.any(tail[:,:10],axis=1).sum())
            with_history+=int(np.any(tail[:,10:],axis=1).sum())
        metrics[split]=dict(matches=int(m[-1,0])+1,positions=len(x),
                            known_concealed=with_known,seen_card_types=with_history)
    test,labels=study.dataset(work,"test")
    errors=np.load(work/"errors-50000.npy")
    baseline=np.load(work/"control"/"errors-50000.npy")
    concealed=np.any(test[:,955:965],axis=1)
    metrics["prediction"]={}
    for name,mask in [("all",np.ones(len(test),dtype=bool)),("known_concealed",concealed)]:
        if mask.any():
            metrics["prediction"][name]=dict(positions=int(mask.sum()),
                memory_mse=float(errors[mask].mean()),control_mse=float(baseline[mask].mean()))
    for series in ("league","confirmation"):
        def outcomes(directory):
            raw=json.loads((directory/f"{series}-50000.json").read_text())
            return np.asarray(raw)
        a,b=outcomes(memory),outcomes(control)
        assert a.shape==b.shape and a.shape[1]==24
        indices=np.random.default_rng(391109).integers(0,len(a),(10000,len(a)))
        def interval(block_scores):
            return np.quantile(block_scores[indices].mean(axis=1),[.025,.975]).tolist()
        mem=(a+1)/2
        base=(b+1)/2
        metrics[series]=dict(games=a.size,memory_wins=int((a==1).sum()),
            memory_draws=int((a==0).sum()),control_wins=int((b==1).sum()),
            control_draws=int((b==0).sum()),memory_score=float(mem.mean()),
            memory_interval=interval(mem.mean(axis=1)),difference=float((mem-base).mean()),
            difference_interval=interval((mem-base).mean(axis=1)))
    (memory/"comparison.json").write_text(json.dumps(metrics,indent=2)+"\n")


def run(work):
    work.mkdir(parents=True,exist_ok=True)
    study.build(work,setup,"memorymatches")
    build_native(work,"valuematches")
    shutil.copy(study.ROOT/"training/cardmemorycheck.fpr",work)
    build_native(work,"cardmemorycheck")
    subprocess.run([work/"cardmemorycheck"],check=True)
    control=work/"control"
    control.mkdir()
    shutil.copy(work/"valuematches",control)
    study.WIDTHS[0]=985
    for split,n,seed in [("train",50000,641109),("validation",1200,741109),("test",2400,841109)]:
        study.collect(work,split,n,seed)
        x,m=study.dataset(work,split)
        with (control/(split+".x")).open("wb") as f:
            for offset in range(0,len(x),4096):
                x[offset:offset+4096,:955].tofile(f)
        shutil.copy(work/(split+".meta"),control)
    for width,directory,output in [(985,work,"memory-value-v3"),(955,control,"public-value-v2")]:
        study.WIDTHS[0]=width
        study.OUT=study.ROOT/"training"/output
        study.OUT.mkdir(exist_ok=True)
        study.train(directory,50000)
        study.league(directory,50000)
        study.league(directory,50000,1041109,128,"confirmation")
    report(work)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True)
    run(parser.parse_args().work)
