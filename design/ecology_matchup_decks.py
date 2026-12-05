"""Select Hiveform decks for the confirmed 1 / ⅓ ENV curve on seat-swapped deals."""
import argparse
import ast
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import random
import subprocess

from ecology_decks import BASE
from ecology_study import OUT, deal

ENV = [3, 1, 3, 0]

def decks():
    rng = random.Random(1452000)
    choices = [BASE]
    # Preserve both containment targets, each unique late card, and all 16 IDs.
    eligible = [i for i in range(12) if i != 2]
    while len(choices) < 64:
        counts = list(BASE)
        for _ in range(rng.randint(2, 10)):
            source = rng.choice([i for i in eligible if counts[i] > 1])
            dest = rng.choice([i for i in eligible if i != source and counts[i] < 3])
            counts[source] -= 1
            counts[dest] += 1
        if tuple(counts) not in choices:
            choices.append(tuple(counts))
    return choices

def play(job):
    argv, board = job
    row = ' '.join(map(str, (*board, 2, 1, 1)))
    losses, result = subprocess.check_output(argv, input=row+'\n', text=True).splitlines()
    _,winner,rounds,_,_,near_deaths,far_deaths,*_ = result.split()
    events = ast.literal_eval(losses.removeprefix('losses '))
    assert len(events) == int(near_deaths)+int(far_deaths)
    hive = int(board[1]==4)
    return int(winner)-1==hive, int(rounds), [card for side,card,turn in events if side==hive]

def evaluate(pool, exe, level, counts, start, blocks, detail=False, actions=()):
    weights=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    cards=[i+80 for i,n in enumerate(counts) for _ in range(n)]
    assert len(cards)==30 and len(set(cards))==16
    argv=[str(exe),str(level),'losses','1',*map(str,[*weights,*ENV,*cards,*actions])]
    outcomes=[]
    kills=Counter()
    for faction in range(4):
        jobs=[(argv,deal(start+i,faction,4,s)) for i,s in product(range(blocks),range(2))]
        wins=0
        for won,rounds,deaths in pool.map(play,jobs):
            wins+=won
            if detail and faction==1:
                kills.update((str(won),id) for id in deaths)
        outcomes.append(wins)
    return {'counts':counts,'wins':outcomes,'games_per_opponent':2*blocks,
            'empire_casualties':{f'{result}/{card}':n for (result,card),n in sorted(kills.items())}}

def rank(row):
    n=row['games_per_opponent']
    gaps=[abs(w/n-.5) for w in row['wins']]
    return (max(gaps),sum(gaps),sum(abs(a-b) for a,b in zip(BASE,row['counts'])))

def run(exe,workers):
    with ThreadPoolExecutor(workers) as pool:
        candidates=decks()
        screened=[evaluate(pool,exe,2,c,1452000,8) for c in candidates]
        finalists=[BASE]+[r['counts'] for r in sorted(screened,key=rank) if r['counts']!=BASE][:5]
        (OUT/'env-deck-screen.json').write_text(json.dumps(screened)+'\n')
        for level in (2,3):
            tuning=[evaluate(pool,exe,level,c,1553000,16) for c in finalists]
            selected=min(tuning,key=rank)['counts']
            confirmed=[evaluate(pool,exe,level,c,1754000,48,True) for c in dict.fromkeys([BASE,selected])]
            (OUT/f'env-deck-confirm-level-{level}.json').write_text(json.dumps(
                dict(tuning=tuning,confirmation=confirmed,selected=selected),indent=2)+'\n')
            print(level, [r['wins'] for r in confirmed],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('binary',type=Path)
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args();run(args.binary,args.workers)
