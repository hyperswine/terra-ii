"""Scale the archived 422-64-32-1 Terra II value architecture on Level 2 self-play."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
import json
from pathlib import Path
import random
import shutil
import subprocess
import time

import numpy as np
from lookstudy import configure,ROOT,build
from neural import fit

OUT=ROOT/"training/value-scale-v1"
SIZES=(1000,5000,50000)
WIDTHS=[422,64,32,1]


def setup(w):
    configure(w)
    shutil.copy(ROOT/"design/lookmatch.fpr",w)
    shutil.copy(ROOT/"training/fullfeatures.fpr",w)
    shutil.copy(ROOT/"training/publicfeatures.fpr",w)


def specs(n,seed):
    rng=random.Random(seed)
    result=[]
    while len(result)<n:
        pairs=list(permutations(range(4),2))
        rng.shuffle(pairs)
        for a,b in pairs:
            result.append((a,b,rng.randrange(2**31),rng.randrange(2**31),-1))
    return result[:n]


def simulator(work,count):
    if WIDTHS[0]==985:
        return [work/"memorymatches",str(count)]
    args=[work/"valuematches",str(count)]
    return args if WIDTHS[0]==422 else args+["public-v2"]


def observation_lines(lines):
    parts=[]
    for line in lines:
        if line.startswith(b"part "):
            parts.append(line[6:line.rindex(b"]")])
        elif parts:
            prefix,raw=line.split(b"[",1)
            yield prefix+b"["+b",".join(parts+[raw])
            parts.clear()
        else:
            yield line
    if parts:
        raise ValueError("Incomplete public observation")


def collect(work,split,n,seed):
    prefix=work/split
    deals=specs(n,seed)
    def chunk(start):
        group=deals[start:start+100]
        data="".join(" ".join(map(str,g))+"\n" for g in group)
        proc=subprocess.run(simulator(work,len(group)),input=data.encode(),capture_output=True,check=True)
        rows=[];meta=[];seats=[];j=0
        for line in observation_lines(proc.stdout.splitlines()):
            if line.startswith(b"end "):
                idx,won=map(int,line.split()[1:])
                assert idx==j
                meta.extend((start+j,s,0 if won==0 else 1 if won==s+1 else -1) for s in seats)
                seats=[];j+=1
            else:
                seat,raw=line.split(b" ",1)
                x=np.fromstring(raw[1:-1],dtype=np.int16,sep=",")
                assert x.shape==(WIDTHS[0],)
                rows.append(x);seats.append(int(seat))
        assert j==len(group) and not seats
        return np.stack(rows),np.array(meta,dtype=np.int32)
    with ThreadPoolExecutor(4) as pool, open(str(prefix)+".x","wb") as xf,open(str(prefix)+".meta","wb") as mf:
        # Bounded groups keep completed batches from accumulating in memory.
        for start in range(0,n,2000):
            for x,m in pool.map(chunk,range(start,min(n,start+2000),100)):
                x.tofile(xf);m.tofile(mf)
            if start%10000==0:print("collect",split,min(n,start+2000),flush=True)


def dataset(work,split):
    m=np.memmap(str(work/split)+".meta",dtype=np.int32,mode="r").reshape(-1,3)
    x=np.memmap(str(work/split)+".x",dtype=np.int16,mode="r").reshape(-1,WIDTHS[0])
    assert len(x)==len(m)
    return x,m


def unpack(flat):
    weights=[];k=0
    for i,o in zip(WIDTHS,WIDTHS[1:]):
        n=o*(i+1);v=np.asarray(flat[k:k+n],dtype=np.float32).reshape(o,i+1)
        weights.extend((v[:,1:].T.copy(),v[:,0].copy()));k+=n
    return weights


def forward(w,x):
    a=np.maximum(x@w[0]+w[1],0)
    b=np.maximum(a@w[2]+w[3],0)
    return a,b,(b@w[4]+w[5]).ravel()


def predict(w,x):
    return np.concatenate([forward(w,x[i:i+4096].astype(np.float32)/16)[2] for i in range(0,len(x),4096)])


def checkpoint(w):
    flat=np.concatenate([np.column_stack((b,a.T)).ravel() for a,b in zip(w[::2],w[1::2])])
    return dict(schema=("terra-full-value-v1" if WIDTHS[0]==422 else "terra-full-value-v3" if WIDTHS[0]==985 else "terra-full-value-v2"),inputs=WIDTHS[0],hidden=[64,32],normalization=16,weights=flat.tolist())


def train(work,size,fixed_updates=None):
    x,m=dataset(work,"train");end=m[:,0].searchsorted(size)
    x,m=x[:end],m[:end]
    vx,vm=dataset(work,"validation")
    y=m[:,2].astype(np.float32);vy=vm[:,2].astype(np.float32)
    w=unpack(fit.initialize(random.Random(600000),WIDTHS[1:-1],WIDTHS[0]))
    first=[np.zeros_like(a) for a in w];second=[np.zeros_like(a) for a in w]
    rng=np.random.default_rng(600000);step=0;best=np.inf;history=[]
    start=time.monotonic()
    for epoch in range(1,101):
        order=rng.permutation(len(x))
        for offset in range(0,len(x),512):
            ids=order[offset:offset+512];batch=x[ids].astype(np.float32)/16
            a,b,p=forward(w,batch)
            dz=(2/len(ids)*(p-y[ids]))[:,None]
            db=(dz@w[4].T)*(b>0);da=(db@w[2].T)*(a>0)
            grads=(batch.T@da,da.sum(axis=0),a.T@db,db.sum(axis=0),b.T@dz,dz.sum(axis=0))
            step+=1
            lr=.003*np.sqrt(1-.999**step)/(1-.9**step)
            for j,g in enumerate(grads):
                first[j]*=.9;first[j]+=.1*g;second[j]*=.999;second[j]+=.001*g*g
                w[j]-=lr*first[j]/(np.sqrt(second[j])+1e-8)
            if step==fixed_updates:
                tx,tm=dataset(work,"test")
                mse=float(np.mean((predict(w,tx)-tm[:,2])**2))
                (OUT/f"fixed-{size}.json").write_text(json.dumps(dict(updates=step,test_mse=mse))+"\n")
                return
        loss=float(np.mean((predict(w,vx)-vy)**2));history.append(loss)
        if loss<best:best=loss;selected=epoch;bestw=[a.copy() for a in w]
        if epoch==1 or epoch%10==0:print(size,epoch,round(loss,5),flush=True)
        if fixed_updates is None and epoch-selected>=8:break
    model=checkpoint(bestw)
    assert np.allclose(predict(unpack(model["weights"]),vx[:64]),predict(bestw,vx[:64]))
    (OUT/f"value-{size}.json").write_text(json.dumps(model,separators=(",",":"))+"\n")
    tx,tm=dataset(work,"test");pred=predict(bestw,tx)
    mse=(pred-tm[:,2])**2
    np.save(work/f"errors-{size}",mse)
    result=dict(matches=size,positions=len(y),epochs=len(history),selected_epoch=selected,
                validation_mse=best,test_mse=float(mse.mean()),
                accuracy=float(np.mean((pred>0)==(tm[:,2]>0))),seconds=time.monotonic()-start,history=history)
    (OUT/f"fit-{size}.json").write_text(json.dumps(result,indent=2)+"\n")
    print({k:v for k,v in result.items() if k!="history"},flush=True)


def prepare(work):
    OUT.mkdir(exist_ok=True)
    for split,n,seed in [("train",50000,641109),("validation",1200,741109),("test",2400,841109)]:
        collect(work,split,n,seed)
    for size in SIZES:
        train(work,size)
        train(work,size,1024)


def league(work,size,seed=941109,block_count=32,series="league"):
    weights=unpack(json.loads((OUT/f"value-{size}.json").read_text())["weights"])
    rng=random.Random(seed)
    blocks=[[rng.randrange(2**31) for _ in range(4)] for _ in range(block_count)]
    def play(block):
        deals=[(a,b,seat) for a,b in permutations(range(4),2) for seat in (0,1)]
        results=[]
        with subprocess.Popen(simulator(work,len(deals)),stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as proc:
            for j,(a,b,seat) in enumerate(deals):
                proc.stdin.write(f"{a} {b} {block[a]} {block[b]} {seat}\n".encode())
                proc.stdin.flush()
                rows=[]
                for line in observation_lines(proc.stdout):
                    if line.startswith(b"end "):
                        idx,win=map(int,line.split()[1:])
                        assert idx==j
                        results.append(0 if win==0 else 1 if win==seat+1 else -1)
                        break
                    if line.startswith(b"["):
                        rows.append(np.fromstring(line[1:line.rindex(b"]")],dtype=np.float32,sep=","))
                        continue
                    assert line.strip()==b"q" and rows,line[:80]
                    active=[i for i,r in enumerate(rows) if len(r)==WIDTHS[0]]
                    scores=np.array([2*r[0] if len(r)==1 else 0 for r in rows])
                    assert all(len(r) in (1,WIDTHS[0]) for r in rows)
                    if active:
                        scores[active]=-np.clip(forward(weights,np.stack([rows[i] for i in active])/16)[2],-1,1)
                    proc.stdin.write(f"{np.argmax(scores)}\n".encode())
                    rows=[]
                    proc.stdin.flush()
                else:
                    raise RuntimeError("Simulator stopped before match end")
            proc.stdin.close()
            assert proc.wait()==0
        return results
    with ThreadPoolExecutor(4) as pool:
        results=list(pool.map(play,blocks))
    (OUT/f"{series}-{size}.json").write_text(json.dumps(results)+"\n")
    print(size,"league score",(np.mean(results)+1)/2,flush=True)


def summarize(work):
    import matplotlib.pyplot as plt
    tx,meta=dataset(work,"test")
    ids=meta[:,0]
    counts=np.bincount(ids)
    rng=np.random.default_rng(341109)
    samples=rng.integers(0,len(counts),(2000,len(counts)))
    blocks=rng.integers(0,32,(4000,32))
    previous=None
    summary=[]
    for size in SIZES:
        result=json.loads((OUT/f"fit-{size}.json").read_text())
        error=np.load(work/f"errors-{size}.npy")
        game=np.array(json.loads((OUT/f"league-{size}.json").read_text()))
        assert game.shape==(32,24)
        score=(game+1)/2
        row={key:value for key,value in result.items() if key!="history"}
        row.update(test_matches=len(counts),test_positions=len(ids),
                   fixed_updates_mse=json.loads((OUT/f"fixed-{size}.json").read_text())["test_mse"],
                   opening_mse=float(error[np.r_[True,np.diff(ids)!=0]].mean()),
                   wins=int((game>0).sum()),draws=int((game==0).sum()),losses=int((game<0).sum()),
                   score=float(score.mean()),score_ci=np.quantile(score.mean(axis=1)[blocks].mean(axis=1),[.025,.975]).tolist())
        if previous is not None:
            diff=np.bincount(ids,weights=error-previous[0])
            row["mse_change_ci"]=np.quantile(diff[samples].sum(axis=1)/counts[samples].sum(axis=1),[.025,.975]).tolist()
            delta=(score-previous[1]).mean(axis=1)
            row["score_change_ci"]=np.quantile(delta[blocks].mean(axis=1),[.025,.975]).tolist()
        previous=(error,score)
        summary.append(row)
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    fig,axes=plt.subplots(1,2,figsize=(8.5,3.6),layout="constrained")
    for key,label in [("test_mse","Validation-selected"),("fixed_updates_mse","1,024 updates")]:
        axes[0].plot(SIZES,[r[key] for r in summary],"o-",label=label)
    axes[0].set_ylabel("Held-out mean squared error")
    axes[0].legend(frameon=False)
    for size,row in zip(SIZES,summary):
        lo,hi=row["score_ci"]
        axes[1].errorbar(size,100*row["score"],yerr=[[100*(row["score"]-lo)],[100*(hi-row["score"])]],fmt="o",color="#2d668c",capsize=4)
    axes[1].axhline(50,color="grey",ls="--",lw=1)
    axes[1].set_ylabel("Score against Level 2 (%)")
    for ax in axes:
        ax.set_xscale("log")
        ax.set_xticks(SIZES,["1k","5k","50k"])
        ax.set_xlabel("Training matches")
        ax.grid(axis="y",alpha=.2)
    fig.savefig(OUT/"scaling.png",dpi=165)
    plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work",type=Path,required=True,help="Directory for builds and datasets")
    parser.add_argument("--league-only",action="store_true")
    parser.add_argument("--sizes",type=int,nargs="+",choices=SIZES,default=SIZES)
    parser.add_argument("--public-v2",action="store_true",help="Train using explicit public card and battlefield features")
    args=parser.parse_args()
    global OUT
    if args.public_v2:
        WIDTHS[0]=955
        OUT=ROOT/"training/public-value-v2"
    if not args.league_only:
        args.work.mkdir(exist_ok=True,parents=True)
        build(args.work,setup,"valuematches")
        if args.public_v2:
            OUT.mkdir(exist_ok=True)
            for split,n,seed in [("train",max(args.sizes),641109),("validation",1200,741109),("test",2400,841109)]:
                collect(args.work,split,n,seed)
            for size in args.sizes:
                train(args.work,size)
        else:
            prepare(args.work)
    for size in args.sizes:
        league(args.work,size)
    if not args.public_v2 and all((OUT/f"league-{size}.json").exists() for size in SIZES):
        summarize(args.work)


if __name__=="__main__":
    main()
