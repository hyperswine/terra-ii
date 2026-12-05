"""Audit real AI choices by owner turn and compare each replay to the archived result."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess

from ecology_study import OUT

def play(job):
    exe, level, policy, reference, production = job
    sides=[int(reference[k]) for k in ('near','far')]
    seeds=[int(reference[k]) for k in ('seed_near','seed_far')]
    counts, winner=simulate(exe,level,policy,sides,seeds,2,reference,production)
    return counts

def simulate(exe, level, policy, sides, seeds, seat, reference=None, production=False):
    command=[str(exe),str(level),'behavior','1',*map(str,policy)] + ([] if production else ['3','1','3','0'])
    row=' '.join(map(str,[*sides,*seeds,seat,1,1]))
    lines=subprocess.check_output(command,input=row+'\n',text=True).splitlines()
    counts=Counter()
    actor=None
    for line in lines:
        kind,*fields=line.split()
        if kind=='begin':
            assert actor is None
            actor,old,current=map(int,fields)
            new=current & ~old
            can_clear=did_clear=can_recall=recalled=can_watch=armed=0
        elif kind=='support':
            opportunity, chosen = map(int,fields)
            assert chosen<=opportunity
            if sides[1-actor]==4 and (actor==seat or seat==2):
                counts.update(dict(support_options=opportunity,support_attacks=chosen))
        elif kind=='risk':
            env, before, after = map(int,fields)
            if 6<=env<8 and (actor==seat or seat==2):
                counts.update(dict(warning_turns=1,below_at_start=int(before<0),below_at_end=int(after<0)))
        elif kind=='decision':
            legal,clear,recall_option,recall,watch_option,watch=map(int,fields)
            assert actor is not None and (clear & legal)==clear
            assert recall<=recall_option and watch<=watch_option
            can_clear |= legal
            did_clear |= clear
            can_recall |= recall_option
            recalled |= recall
            can_watch |= watch_option
            armed |= watch
        elif kind=='finish':
            assert actor is not None
            survivors=int(fields[0])
            if actor!=seat and seat!=2:
                actor=None
                continue
            counts.update(dict(spawned=new.bit_count(),reachable=(new & can_clear).bit_count(),
                               attacked=(new & did_clear).bit_count(),removed=(new & ~survivors).bit_count(),
                               recall_opportunity_turns=can_recall,recall_turns=recalled,turns=1))
            if sides[1-actor]==4:
                counts.update(dict(versus_hive_watch_opportunity_turns=can_watch,
                                   versus_hive_watch_turns=armed))
            actor=None
        elif kind=='end':
            actual=list(map(int,fields[:7]))
            winner=actual[0]-1
            if reference is not None:
                expected=[int(reference[k]) for k in ('winner','rounds','deaths_near','deaths_far','env')]
                assert [winner,actual[1],*actual[4:7]]==expected
        elif kind!='losses':
            raise ValueError(kind)
    assert actor is None
    if reference is not None:
        assert counts['turns']==int(reference['turns'])
        assert counts['spawned']==int(reference['spawns'])
    return counts,winner

def audit(exe,level,workers,production=False):
    ref=OUT/f'env-confirm-1285000-level-{level}.csv'
    if production:
        ref=OUT/f'raid-bank-4-env-confirm-3651000-level-{level}.csv'
    with ref.open() as stream:
        records=list(csv.DictReader(stream))
    policy=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    total=Counter()
    with ThreadPoolExecutor(workers) as pool:
        for counts in pool.map(play,[(exe,level,policy,r,production) for r in records]):
            total.update(counts)
    result={'level':level,'games':len(records),**total}
    (OUT/(('adopted-' if production else '')+f'behavior-level-{level}.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('binary',type=Path)
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--production',action='store_true')
    args=p.parse_args()
    for level in (2,3):
        audit(args.binary,level,args.workers,args.production)
