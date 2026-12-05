"""Matched sensitivity to the policy score for clearing a neutral."""
import concurrent.futures
import itertools
import json
import sys
from pathlib import Path
from ecology_study import OUT, deal, match, csvout

def measure(exe,level):
    weights=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    development=[]
    for weight in (weights[3],60,150):
        g=list(weights);g[3]=weight
        jobs=[(exe,level,g,deal(310000+j,*pair,swap),2,1,1)
              for j,pair,swap in itertools.product(range(8),itertools.combinations(range(5),2),range(2))]
        with concurrent.futures.ThreadPoolExecutor(5) as pool: rows=list(pool.map(match,jobs))
        for row in rows:row['clear_weight']=weight
        development.extend(rows)
        print(level,weight,sum(r['mob_hq_damage'] for r in rows)/sum(r['hq_damage'] for r in rows),flush=True)
        csvout(f'clearance-level-{level}.csv',development)

if __name__=='__main__':
    measure(Path(sys.argv[1]),int(sys.argv[2]))
