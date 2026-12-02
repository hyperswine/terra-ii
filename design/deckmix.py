"""Matched replication trials for the live generalist. Run with the draw-study dependencies."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from itertools import combinations
import json
from pathlib import Path
import random
import subprocess
import tempfile

import numpy as np
from draws import catalogue, FACTIONS, ROOT, shuffle
from drawmatches import build
from experiment import write_csv

OUT = ROOT / "evidence/deck-mix-v1"
# Each pair replaces a specific physical slot, leaving all other slots in place.
SWAPS = [
    [(2,7),(6,4),(8,5),(2,11),(6,0)],
    [(21,24),(22,25),(28,26),(21,30),(22,20)],
    [(41,46),(48,44),(51,47),(41,50),(48,40)],
    [(62,66),(69,65),(71,67),(62,70),(69,63)],
]
PLANS = {"original":[], "infantry":[0], "early_pair":[0,1], "early_trio":[0,1,2],
         "heavy":[3], "logistics":[4], "combined":[3,4], "mixed":[0,4]}
NAMES = {int(r["id"]):r["name"] for r in csv.DictReader((ROOT/"evidence/air-wing-v1/catalogue.csv").open())}


def variant(base,f,plan):
    deck=base.copy()
    for j in PLANS[plan]:
        old,new=SWAPS[f][j]
        deck[deck.index(old)]=new
    assert len(deck)==30 and set(deck)==set(base) and max(Counter(deck).values())<=4
    return deck


def run(binary, pool, decks, blocks, focus=None):
    def batch(seeds):
        games=[]
        lines=[]
        for seed in seeds:
            order=[shuffle(k,d) for k,d in zip(seed,decks)]
            for a,b in combinations(range(4),2):
                if focus is not None and focus not in (a,b):
                    continue
                for n,f in [(a,b),(b,a)]:
                    games.append((n,f,order[n],order[f]))
                    lines.extend([f"{n} {f}", " ".join(map(str,order[n])), " ".join(map(str,order[f]))])
        output=subprocess.check_output([binary,str(len(games))],input="\n".join(lines)+"\n",text=True)
        sides=defaultdict(list)
        for (a,b,d0,d1),line in zip(games,output.splitlines(),strict=True):
            header,near,far=map(json.loads,line.split("~"))
            won,rounds,n0,n1,h0,h1=header
            for seat,(f,deck,n,used,h) in enumerate([(a,d0,n0,near,h0),(b,d1,n1,far,h1)],1):
                if focus is not None and f!=focus:
                    continue
                drawn=deck[:n]
                assert not (Counter(used)-Counter(drawn))
                sides[f].append((drawn,used,h,.5 if not won else int(won==seat),rounds,seat))
        return sides
    merged=defaultdict(list)
    for result in pool.map(batch,[blocks[i:i+8] for i in range(0,len(blocks),8)]):
        for f,r in result.items():
            merged[f].extend(r)
    return merged


def metrics(rows):
    return np.array([[len(u),len(d),h,w,len(set(u)),r] for d,u,h,w,r,_ in rows]).reshape(-1,6,6).mean(axis=1)


def rates(x):
    return np.concatenate([(x[...,0]/x[...,1])[...,None],x[...,2:]],axis=-1)


LABELS=["copies_played_per_draw","heavy_acted","score","types_played_per_match","rounds"]
def summarize(stage,f,name,rows,reference,summary):
    x,y=map(metrics,(rows,reference))
    a,b=rates(x.mean(axis=0)),rates(y.mean(axis=0))
    idx=np.random.default_rng(490).integers(len(x),size=(1200,len(x)))
    diff=rates(x[idx].mean(axis=1))-rates(y[idx].mean(axis=1))
    row=dict(stage=stage,faction=FACTIONS[f],deck=name,games=len(rows))
    for j,key in enumerate(LABELS):
        lo,hi=np.quantile(diff[:,j],[.025,.975])
        row.update({key:a[j],key+"_delta":a[j]-b[j],key+"_lo":lo,key+"_hi":hi})
    summary.append(row)
    return row


def study(binary):
    raw,_=catalogue()
    originals=[raw[f] for f in range(4)]
    rng=random.Random(20261205)
    def seeds(n):
        return [rng.sample(range(2**31),4) for _ in range(n)]
    discovery,holdout=seeds(128),seeds(512)
    summary,recipes,coverage=[],[],[]
    winners=[]
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        base=run(binary,pool,originals,discovery)
        for f in range(4):
            candidates=[]
            for name in PLANS:
                decks=originals.copy()
                decks[f]=variant(originals[f],f,name)
                rows=base[f] if name=="original" else run(binary,pool,decks,discovery,f)[f]
                r=summarize("discovery",f,name,rows,base[f],summary)
                if r["score_delta"]>=-.02 and r["heavy_acted_delta"]>=-.02:
                    candidates.append((r["copies_played_per_draw"],-len(PLANS[name]),name))
                for i,n in sorted(Counter(decks[f]).items()):
                    recipes.append(dict(faction=FACTIONS[f],deck=name,card=NAMES[i],copies=n))
            winners.append(max(candidates)[2])
        print("Discovery finalists",winners,flush=True)
        base=run(binary,pool,originals,holdout)
        final=list(originals)
        for f,name in enumerate(winners):
            decks=originals.copy()
            decks[f]=variant(originals[f],f,name)
            rows=run(binary,pool,decks,holdout,f)[f] if name!="original" else base[f]
            r=summarize("holdout",f,name,rows,base[f],summary)
            keep=(r["copies_played_per_draw_lo"]>0 and r["score_delta"]>=-.02 and r["heavy_acted_delta"]>=-.02)
            final[f]=decks[f] if keep else originals[f]
            for label,rr in [("original",base[f]),(name,rows)]:
                drawn,played=Counter(),Counter()
                for d,u,*_ in rr:
                    drawn.update(d);played.update(u)
                for i in sorted(drawn):
                    coverage.append(dict(faction=FACTIONS[f],deck=label,card=NAMES[i],drawn=drawn[i],played=played[i],
                                         fraction=played[i]/drawn[i]))
        joint=run(binary,pool,final,holdout)
        for f in range(4):
            name=winners[f] if final[f]!=originals[f] else "original"
            summarize("joint",f,name,joint[f],base[f],summary)
        # Two follow-ups after the Network heavy-activity miss and inconclusive HCP result.
        # Compare against fresh opposing stock lists, then seat the selected revisions together.
        confirmation=seeds(512)
        base=run(binary,pool,originals,confirmation)
        for f,name,old,new in [(2,"mixed",None,None),(3,"second_sustaining",62,63)]:
            decks=originals.copy()
            decks[f]=variant(originals[f],f,name) if old is None else originals[f].copy()
            if old is not None:
                decks[f][decks[f].index(old)]=new
                assert set(decks[f])==set(originals[f]) and max(Counter(decks[f]).values())<=4
                for i,n in sorted(Counter(decks[f]).items()):
                    recipes.append(dict(faction=FACTIONS[f],deck=name,card=NAMES[i],copies=n))
            rows=run(binary,pool,decks,confirmation,f)[f]
            r=summarize("followup",f,name,rows,base[f],summary)
            if r["copies_played_per_draw_lo"]>0 and r["score_delta"]>=-.02 and r["heavy_acted_delta"]>=-.02:
                final[f]=decks[f]
                winners[f]=name
            for label,rr in [("original",base[f]),(name,rows)]:
                drawn,played=Counter(),Counter()
                for d,u,*_ in rr:
                    drawn.update(d);played.update(u)
                for i in sorted(drawn):
                    coverage.append(dict(faction=FACTIONS[f],deck=label,card=NAMES[i],drawn=drawn[i],played=played[i],
                                         fraction=played[i]/drawn[i],stage="followup"))
        joint=run(binary,pool,final,confirmation)
        for f in range(4):
            name=winners[f] if final[f]!=originals[f] else "original"
            summarize("final_table",f,name,joint[f],base[f],summary)
        (OUT/"selected-decks.json").write_text(json.dumps(dict(zip(FACTIONS,final)),indent=2)+"\n")
    for row in coverage:
        row.setdefault("stage","holdout")
    write_csv(OUT/"results.csv",summary)
    write_csv(OUT/"copies.csv",recipes)
    write_csv(OUT/"card-usage.csv",coverage)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--binary",type=Path)
    args=p.parse_args()
    if args.binary:
        study(args.binary)
    else:
        with tempfile.TemporaryDirectory() as d:
            build(Path(d),program="deckusage")
            study(Path(d)/"deckusage")
