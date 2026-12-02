"""Compare Republic's current deployment scorer with a half-income convoy bonus."""
import csv
import gzip
import random
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from drawmatches import batch, build, COUNT, OUT as PREVIOUS, PROFILES, printed_income_only
from draws import catalogue, ROOT
import matplotlib.pyplot as plt
from experiment import write_csv

OUT = ROOT / "evidence/convoy-delivery-v1"


def key(r):
    return (r["profile"], *(int(r[k]) for k in ("deal","faction","opponent","seat")))


def plot(rows):
    fig, axes = plt.subplots(1,3,figsize=(12,4.2),sharey=True,layout="constrained")
    for ax,profile,title in zip(axes,PROFILES,["Current game","Uniform shuffle","Uniform + convoy swap"]):
        points = [r for r in rows if r["profile"]==profile and int(r["seat"])==0]
        for i,r in enumerate(points):
            mid,low,high = [100*float(r[k]) for k in ("delta","low","high")]
            ax.errorbar(mid,4-i,xerr=[[mid-low],[high-mid]],fmt="o",color="#276585",capsize=3)
        ax.axvline(0,color="#777",lw=1)
        ax.grid(axis="x",alpha=.2)
        ax.set(title=title,xlabel="Percentage-point change",yticks=range(5),
               yticklabels=["Win rate","Heavy acted","Heavy deployed","Generator on turn one","Convoy on turn one"])
    limits = [ax.get_xlim() for ax in axes]
    for ax in axes:
        ax.set_xlim(min(lo for lo,hi in limits),max(hi for lo,hi in limits))
    fig.suptitle("Republic VI · effect of valuing recurring convoy income",fontsize=16)
    fig.savefig(OUT/"policy-effect.png",dpi=150)
    plt.close(fig)


def main():
    rng = random.Random(20261204)
    deals = [(k,rng.sample(range(2**31),4)) for k in range(COUNT)]
    decks,cards = catalogue()
    with gzip.open(PREVIOUS/"games.csv.gz","rt") as stream:
        prior = {key(r):r for r in csv.DictReader(stream)}
    rows = {}
    output = []
    for policy,configure in [("live",printed_income_only),("delivery",None)]:
        with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
            work = Path(tmp)
            build(work,configure)
            for profile in PROFILES:
                def run(start):
                    return batch(work/"drawmatch",decks,cards,profile,deals[start:start+8])
                for group in pool.map(run,range(0,COUNT,8)):
                    for r in group:
                        k = key(r)
                        if policy=="live" or 0 not in (r["faction"],r["opponent"]):
                            assert all(float(prior[k][c])==r[c] for c in
                                       ("score","rounds","opening_generator","generator","heavy","attack"))
                        rows[policy,k] = r
                        output.append(dict(policy=policy,**r))
    assert len(rows)==2*len(prior)==len(output)
    OUT.mkdir(exist_ok=True)
    with gzip.open(OUT/"games.csv.gz","wt") as stream:
        writer = csv.DictWriter(stream, output[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    result = []
    blocks = np.random.default_rng(503).integers(COUNT,size=(2000,COUNT))
    for profile in PROFILES:
        for seat in (0,1,2):
            pairs = [(rows["live",k],rows["delivery",k]) for k in sorted(prior)
                     if k[0]==profile and k[2]==0 and (seat==0 or k[4]==seat)]
            for metric, fn in [
                ("convoy_turn1",lambda r:r["first_convoy"]==1),
                ("generator_turn1",lambda r:r["generator"]==1),
                ("heavy_deployed",lambda r:r["heavy"]>0),
                ("heavy_acted",lambda r:r["attack"]>0),
                ("win_score",lambda r:r["score"]),
            ]:
                data = np.array([[fn(a),fn(b)] for a,b in pairs],dtype=float)
                diff = (data[:,1]-data[:,0]).reshape(COUNT,-1).mean(axis=1)
                low,high = np.quantile(diff[blocks].mean(axis=1),[.025,.975])
                result.append(dict(profile=profile,seat=seat,metric=metric,games=len(pairs),
                                   live=data[:,0].mean(),delivery=data[:,1].mean(),delta=diff.mean(),low=low,high=high))
    write_csv(OUT/"results.csv",result)
    plot(result)


if __name__=="__main__":
    main()
