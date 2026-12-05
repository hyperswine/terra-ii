"""Summarise each curve and bootstrap the ENV-frequency difference by deal block."""
import argparse
import csv
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path


def summarize(rows):
    # Arena emits the ten faction pairings in both seats for each common seed.
    n=20
    assert len(rows)%n==0
    def is_hive(r):
        return 4 in (int(r['near']),int(r['far']))
    def rate(group):
        return statistics.mean(int(r['env'])>=8 for r in group)
    def gap(group):
        return rate([r for r in group if is_hive(r)])-rate([r for r in group if not is_hive(r)])
    hive=[r for r in rows if is_hive(r)]
    other=[r for r in rows if not is_hive(r)]
    gaps=[gap(rows[i:i+n]) for i in range(0,len(rows),n)]
    rng=random.Random(733)
    estimates=sorted(statistics.mean(rng.choices(gaps,k=len(gaps))) for _ in range(2000))
    matchup=[]
    for opp in range(4):
        pair=[r for r in hive if opp in (int(r['near']),int(r['far']))]
        matchup.append(sum(int(r['winner'])==int(r['far']=='4') for r in pair)/len(pair))
    leader_spawns=sum(int(r['leader_spawns']) for r in rows)
    eligible_spawns=sum(int(r['eligible_spawns']) for r in rows)
    return dict(matches=len(rows),hive=rate(hive),others=rate(other),difference=gap(rows),
                leader_spawns=leader_spawns,eligible_spawns=eligible_spawns,
                leader_share=leader_spawns/eligible_spawns if eligible_spawns else None,
                interval=[estimates[49],estimates[1949]],matchups=matchup,
                rounds=statistics.median(int(r['rounds']) for r in rows),
                mob_hq=sum(int(r['mob_hq_damage']) for r in rows)/sum(int(r['hq_damage']) for r in rows))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('files',type=Path,nargs='+');args=p.parse_args()
    for path in args.files:
        groups=defaultdict(list)
        with path.open() as stream:
            for row in csv.DictReader(stream):
                groups[row['env_curve']].append(row)
        results={name:summarize(games) for name,games in groups.items()}
        path.with_suffix('.json').write_text(json.dumps(results,indent=2)+'\n')
        for name,r in results.items():
            print(path.stem,name,*(round(r[key],3) for key in ('hive','others','difference','mob_hq','rounds')))
