"""Matched challenger test of lane-aware overwatch and neutral clearing."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path

from ecology_behavior import simulate
from ecology_study import deal, OUT

CANDIDATES=[(0,0,0),(8,0,0),(20,0,0),(0,55,14),(8,55,14),(20,55,14)]

def study(exe,level,weights,seed,blocks,pool):
    policy=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']+list(weights)
    def game(case):
        i,opp,swap,challenger=case
        near,far,x,y=deal(seed+i,opp,4,swap)
        counts,winner=simulate(exe,level,policy,[near,far],[x,y],challenger)
        return int(winner==challenger),[near,far][challenger],counts
    metrics=Counter()
    wins=[0]*5
    for won,faction,counts in pool.map(game,product(range(blocks),range(4),range(2),range(2))):
        metrics.update(counts)
        wins[faction]+=won
    return dict(weights=weights,wins=wins,games=blocks*16,metrics=metrics)

def run(exe):
    with ThreadPoolExecutor(4) as pool:
        for level in (2,3):
            training=[study(exe,level,g,2341000,5,pool) for g in CANDIDATES]
            best=max(training,key=lambda r:sum(r['wins']))['weights']
            # Also evaluate the best policy which actually armed overwatch.
            armed=[r for r in training if r['metrics']['versus_hive_watch_turns']]
            best_armed=max(armed,key=lambda r:sum(r['wins']))['weights'] if armed else best
            finalists=list(dict.fromkeys([CANDIDATES[0],best,best_armed]))
            confirmed=[study(exe,level,g,2451000,16,pool) for g in finalists]
            result=dict(training=training,confirmation=confirmed)
            (OUT/f'tactics-level-{level}.json').write_text(json.dumps(result,indent=2)+'\n')
            print(level,[(r['weights'],sum(r['wins']),r['games'],r['metrics']['versus_hive_watch_turns']) for r in confirmed],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('binary',type=Path);run(parser.parse_args().binary)
