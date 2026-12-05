"""Test separately selected deck and action changes together on fresh matched deals."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path

from ecology_matchup_decks import BASE, OUT, evaluate
from ecology_matchup_policy import CHAMPION

def joint(exe,level,blocks):
    deck=json.loads((OUT/f'env-deck-confirm-level-{level}.json').read_text())['selected']
    actions=json.loads((OUT/f'env-action-confirm-level-{level}.json').read_text())['selected']
    rows=[]
    with ThreadPoolExecutor(4) as pool:
        for cards,weights in product(dict.fromkeys([BASE,tuple(deck)]),dict.fromkeys([CHAMPION,tuple(actions)])):
            r=evaluate(pool,exe,level,cards,2255000,blocks,True,weights)
            r['actions']=weights
            rows.append(r)
    (OUT/f'env-joint-level-{level}.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(level,[r['wins'] for r in rows],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary',type=Path);p.add_argument('level',type=int,choices=(2,3));p.add_argument('--blocks',type=int,default=48)
    args=p.parse_args();joint(args.binary,args.level,args.blocks)
