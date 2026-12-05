"""Compare 30-card Hiveform compositions on common deals and confirm on fresh ones."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import sys

from ecology_study import OUT, csvout, deal, match

BASE = (3,2,2,2,3,2,2,2,2,2,2,2,1,1,1,1)
# Each transfer is one copy, indexed by catalogue ID.
TRANSFERS = {
    "catalogue": [], "pressure": [(81,86),(83,89),(88,87)],
    "armour": [(84,90),(85,91),(88,86)],
    "infrastructure": [(84,82),(85,83),(87,81)],
    "apex_support": [(84,82),(85,91),(87,89)],
}

def composition(changes):
    counts = list(BASE)
    for source, target in changes:
        counts[source-80] -= 1
        counts[target-80] += 1
    assert sum(counts)==30 and min(counts)>=1 and max(counts)<=3
    return [80+i for i,n in enumerate(counts) for _ in range(n)]

def measure(exe,level,name,split,n):
    weights=json.loads((OUT/f"policy-level-{level}.json").read_text())["weights"]
    deck=composition(TRANSFERS[name])
    jobs=[(exe,level,weights+deck,deal(split+j,opp,4,swap),2,1,1)
          for j,opp,swap in product(range(n),range(4),range(2))]
    with ThreadPoolExecutor(5) as pool:
        rows=list(pool.map(match,jobs))
    for r in rows:
        r.update(deck=name,split=split)
    return rows

def loss(rows):
    gaps=[]
    for opponent in range(4):
        games=[r for r in rows if opponent in (r['near'],r['far'])]
        wins=sum(r['winner']==int(r['far']==4) for r in games)
        gaps.append(abs(wins/len(games)-0.5))
    return max(gaps),sum(gaps)

if __name__=='__main__':
    exe=Path(sys.argv[1]); level=int(sys.argv[2])
    runs={name:measure(exe,level,name,440000,12) for name in TRANSFERS}
    selected=min(runs,key=lambda name:loss(runs[name]))
    rows=[r for batch in runs.values() for r in batch]
    for name in dict.fromkeys(('catalogue',selected)):
        rows.extend(measure(exe,level,name,510000,24))
    csvout(f'decks-level-{level}.csv',rows)
    print(level,selected,{name:loss(batch) for name,batch in runs.items()})
