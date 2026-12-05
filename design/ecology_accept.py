"""Evaluate full production rules and isolated upkeep on fresh seat-swapped deals."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import itertools
import json
import statistics
from pathlib import Path

from ecology_study import OUT, deal, match, csvout

def collect(exe,level,blocks,seed=689000,prefix=""):
    policy=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    all_rows=[]
    with ThreadPoolExecutor(5) as pool:
        for label,mobs,shortfall in [('full',1,1),('original',0,0),('upkeep',0,1)]:
            field=range(5) if mobs else range(4)
            jobs=[(exe,level,policy,deal(seed+j,*pair,swap),2,mobs,shortfall)
                  for j,pair,swap in itertools.product(range(blocks),itertools.combinations(field,2),range(2))]
            for row in pool.map(match,jobs):
                row['variant']=label
                all_rows.append(row)
    csvout(f'{prefix}acceptance-level-{level}.csv',all_rows)
    return all_rows

def report(rows):
    def wins(batch,f):
        return [sum(r['winner']==int(r['far']==f) for r in batch),len(batch)]
    full=[r for r in rows if r['variant']=='full']
    hive=[r for r in full if 4 in (r['near'],r['far'])]
    others=[r for r in full if 4 not in (r['near'],r['far'])]
    pairs={opp:[r for r in hive if opp in (r['near'],r['far'])] for opp in range(4)}
    spawned=[r for r in full if r['first_spawn'] is not None]
    def winp(f,label):
        games=[r for r in rows if r['variant']==label and f in (r['near'],r['far'])]
        w,n=wins(games,f);return w/n
    return dict(games=len(full),win_counts={f:wins(rr,4) for f,rr in pairs.items()},
        evolutions={f:[sum(r[name] for r in rr) for name in ('plating','acid','spores','metabolism')] for f,rr in pairs.items()},
        evolved_two=wins([r for r in hive if r['first_evolutions']>=2],4),
        two_mutators_lost=wins([r for r in hive if r['early_mutator_losses']>=2],4),
        other_hive=wins([r for r in hive if r['early_mutator_losses']<2],4),
        deaths_per_game={f:statistics.mean(r['deaths_near'] if r['near']==f else r['deaths_far'] for r in full if f in (r['near'],r['far'])) for f in range(5)},
        env8_hive=statistics.mean(r['env']>=8 for r in hive),env8_others=statistics.mean(r['env']>=8 for r in others),
        median_rounds=statistics.median(r['rounds'] for r in full),
        original_median=statistics.median(r['rounds'] for r in rows if r['variant']=='original'),
        shortfall=sum(r['deficits'] for r in full)/sum(r['turns'] for r in full),
        original_faction_swing_pp={f:100*(winp(f,'upkeep')-winp(f,'original')) for f in range(4)},
        mob_hq=sum(r['mob_hq_damage'] for r in full)/sum(r['hq_damage'] for r in full),
        initial_leader=sum(r['leader_spawns'] for r in full)/sum(r['eligible_spawns'] for r in full),
        spawned=len(spawned),recipient_wins=statistics.mean(r['winner']==r['first_spawn'][0] for r in spawned),
        recipient_forecast=statistics.mean((r['first_spawn'][1]/100000+1)/2 for r in spawned))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary',type=Path);p.add_argument('level',type=int);p.add_argument('--blocks',type=int,default=24)
    p.add_argument('--adopted',action='store_true',help='Use the production verification deals and evidence paths')
    args=p.parse_args()
    prefix='adopted-' if args.adopted else ''
    seed=3651000 if args.adopted else 689000
    stats=report(collect(args.binary,args.level,args.blocks,seed,prefix))
    if args.adopted:
        # Rare-event acceptance uses the distinct-apex and actual Mutator death ledger.
        for field in ('two_mutators_lost','other_hive','evolved_two'):
            del stats[field]
        stats=dict(seed=seed,**stats)
    (OUT/f'{prefix}acceptance-level-{args.level}.json').write_text(json.dumps(stats,indent=2)+'\n')
