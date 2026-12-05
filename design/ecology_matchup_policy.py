"""Evolve a general Hiveform action scorer with fixed cards, rules and rival policies."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random

from ecology_matchup_decks import BASE, OUT, evaluate

CHAMPION = (38,15,21,-1,11,-52,4,17,6,2,-18,-15)
SCALES = (36,16,18,10,6,35,13,16,20,16,20,22)

def family(rng, parents, count):
    genomes=list(parents)
    while len(genomes)<count:
        genome=list(rng.choice(parents))
        for i,scale in enumerate(SCALES):
            if rng.random()<.45:
                genome[i]+=rng.randint(-scale,scale)
        if tuple(genome) not in genomes:
            genomes.append(tuple(genome))
    return genomes

def rank(row):
    # Improve the weakest matchup, with total wins as the tie-breaker.
    return min(row['wins']), sum(row['wins'])

def score(pool,exe,genomes,seed,n,level):
    rows=[]
    for genome in genomes:
        row=evaluate(pool,exe,level,BASE,seed,n,actions=genome)
        row['actions']=genome
        rows.append(row)
    return rows

def main(exe,workers):
    rng=random.Random(1955000)
    with ThreadPoolExecutor(workers) as pool:
        parents=[CHAMPION]
        history=[]
        for generation in range(4):
            genomes=family(rng,parents,24)
            rows=score(pool,exe,genomes,1955000+generation*1000,10,2)
            history.append(rows)
            parents=[r['actions'] for r in sorted(rows,key=rank,reverse=True)[:4]]
        finalists=list(dict.fromkeys([CHAMPION,*parents]))
        (OUT/'env-action-training.json').write_text(json.dumps(history)+'\n')
        for level in (2,3):
            validation=score(pool,exe,finalists,2055000,16,level)
            selected=max(validation,key=rank)['actions']
            fresh=score(pool,exe,list(dict.fromkeys([CHAMPION,selected])),2155000,48,level)
            result=dict(validation=validation,confirmation=fresh,selected=selected)
            (OUT/f'env-action-confirm-level-{level}.json').write_text(json.dumps(result,indent=2)+'\n')
            print(level,[r['wins'] for r in fresh],flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('binary',type=Path);parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args();main(args.binary,args.workers)
