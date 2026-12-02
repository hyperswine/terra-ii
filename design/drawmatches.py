"""Matched current-shuffle, uniform-shuffle and Republic convoy self-play study."""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import io
from itertools import combinations
import json
from pathlib import Path
import random
import shutil
import subprocess
import tempfile

import matplotlib.pyplot as plt
import numpy as np

from draws import catalogue, shuffle, FACTIONS, ROOT
from experiment import build_native, write_csv

OUT = ROOT / "evidence/draw-matches-v1"
PROFILES = ("current", "uniform", "convoy")
COUNT = 512


def printed_income_only(work):
    p = work / "actionpolicy.fpr"
    old = "weight g 2 * Cd.cGen cd * (if rate < 3 then 2 else 1)"
    # Round only the half-income contribution. The other factions keep their live AI.
    new = ("(weight g 2 * (2 * Cd.cGen cd + Pr.bi (Cd.cId cd == 0 and Bal.delivery (Cd.cId cd)))"
           " * (if rate < 3 then 2 else 1)) / 2")
    s = p.read_text()
    assert s.count(new) == 1
    p.write_text(s.replace(new, old))


def build(work, configure=None, program="drawmatch"):
    shutil.copytree(ROOT / "src", work, dirs_exist_ok=True)
    shutil.copytree(ROOT / "native/mods", work / "mods")
    sfx = work / "mods/sfx.fpr"
    text = sfx.read_text()
    host = 'H = use "../gamehost".\nsndPlay (w, f0, f1, ms, vol, delay) = H.tone w f0 f1 ms vol delay.'
    assert text.count(host) == 1
    sfx.write_text(text.replace(host, 'sndPlay tone = error "unexpected hosted playback".'))
    shutil.copy(ROOT / "training/targetprobe.fpr", work)
    shutil.copy(ROOT / "design" / (program + ".fpr"), work)
    if configure is not None:
        configure(work)
    build_native(work, program)


def batch(binary, decks, cards, profile, deals):
    jobs, lines = [], []
    for key, seeds in deals:
        orders = []
        for f, seed in enumerate(seeds):
            deck = decks[f].copy()
            if profile == "convoy" and f == 0:
                deck[deck.index(1)] = 0  # Change just one Field Depot slot.
            if profile == "current":
                deck = shuffle(seed, deck)
            else:
                random.Random(seed).shuffle(deck)
            orders.append(deck)
        for a, b in combinations(range(4), 2):
            for near, far in [(a,b),(b,a)]:
                accessible = [any(cards[i][2] > 0 and cards[i][0] <= stock for i in orders[f][:6])
                              for f,stock in [(near,2),(far,3)]]
                jobs.append((key,near,far,accessible))
                lines.append(f"{near} {far}")
                lines.extend(" ".join(map(str, orders[f])) for f in (near,far))
    proc = subprocess.run([binary, str(len(jobs))], input="\n".join(lines)+"\n",
                          capture_output=True, text=True, check=True)
    rows = []
    for (deal,a,b,accessible), line in zip(jobs,proc.stdout.splitlines(),strict=True):
        winner, rounds, *stats = json.loads(line)
        for seat, (f, opponent) in enumerate(((a,b),(b,a)),1):
            gen, deploy, act, convoy = stats[(seat-1)*4:seat*4]
            assert 0 <= gen <= rounds and 0 <= deploy <= rounds
            assert not act or 0 < deploy <= act <= rounds
            rows.append(dict(profile=profile,deal=deal,faction=f,opponent=opponent,seat=seat,
                             score=0.5 if not winner else int(winner==seat),rounds=rounds,
                             first_convoy=convoy,opening_generator=int(accessible[seat-1]),generator=gen,heavy=deploy,attack=act))
    return rows


def report(rows):
    OUT.mkdir(exist_ok=True)
    data = io.StringIO()
    writer = csv.DictWriter(data,rows[0],lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (OUT / "games.csv.gz").write_bytes(gzip.compress(data.getvalue().encode(),mtime=0))
    # Each deal contributes the same six games per faction. Resample complete deals.
    resample = np.random.default_rng(503).integers(COUNT,size=(2000,COUNT))
    summary, paired = [], []
    by = defaultdict(list)
    for r in rows:
        by[r["profile"],r["faction"]].append(r)
    for f in range(4):
        prev = {}
        for profile in PROFILES:
            rr = by[profile,f]
            metrics = {"score":("score",None),"seat1":("score",1),"seat2":("score",2),
                       "opening_generator":("opening_generator",None),"generator_r1":("generator",None),"generator":("generator",None),
                       "heavy":("heavy",None),"attack":("attack",None)}
            row = dict(faction=FACTIONS[f],profile=profile,sides=len(rr))
            for name,(column,seat) in metrics.items():
                v = np.array([r[column] for r in rr if seat is None or seat==r["seat"]])
                if name=="generator_r1":
                    v = v==1
                elif column in ("generator","heavy","attack"):
                    v = v>0
                    hits = [r[column] for r in rr if r[column]]
                    row[column+"_median_round"] = float(np.median(hits)) if hits else None
                means = v.reshape(COUNT,-1).mean(axis=1)
                row[name] = means.mean()
                if name in prev:
                    diff = means-prev[name]
                    lo,hi = np.quantile(diff[resample].mean(axis=1),[.025,.975])
                    paired.append(dict(faction=FACTIONS[f],profile=profile,metric=name,
                                       delta=diff.mean(),low=lo,high=hi))
                prev[name] = means
            summary.append(row)
    write_csv(OUT/"summary.csv",summary)
    write_csv(OUT/"paired.csv",paired)
    fig,axes = plt.subplots(2,2,figsize=(12,7),layout="constrained")
    for ax,(metric,title) in zip(axes.flat,[("score","Match score"),("generator_r1","Generator deployed on turn one"),
                                           ("heavy","Ground heavy deployed"),("attack","Ground heavy attacked or used an ability")]):
        for j,(profile,label,color) in enumerate(zip(PROFILES,["Current","Uniform","Uniform + convoy"],["#677582","#38779b","#dd8c3a"])):
            ax.bar(np.arange(4)+(j-1)*.24,[r[metric]*100 for r in summary if r["profile"]==profile],width=.23,color=color,label=label)
        ax.set(title=title,ylim=(0,100),ylabel="Percent",xticks=range(4),xticklabels=["Republic","Empire","Network","HCP"])
        ax.grid(axis="y",alpha=.18)
    axes[0,0].legend(fontsize=8)
    fig.suptitle(f"Matched self-play · {COUNT*12:,} games per setup")
    fig.savefig(OUT/"comparison.png",dpi=150)


def study(binary):
    decks,cards = catalogue()
    rng = random.Random(20261204)
    deals = [(k,rng.sample(range(2**31),4)) for k in range(COUNT)]
    rows = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for profile in PROFILES:
            batches = [deals[i:i+8] for i in range(0,COUNT,8)]
            for result in pool.map(lambda d: batch(binary,decks,cards,profile,d),batches):
                rows.extend(result)
            print(profile,"complete",flush=True)
    # The Republic-only edit must reproduce every game between other factions exactly.
    controls = [[tuple(r.values())[1:] for r in rows if r["profile"]==p and 0 not in (r["faction"],r["opponent"])] for p in PROFILES[1:]]
    assert controls[0]==controls[1]
    report(rows)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path)
    args = parser.parse_args()
    if args.binary:
        study(args.binary)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            build(work, printed_income_only)
            study(work/"drawmatch")
