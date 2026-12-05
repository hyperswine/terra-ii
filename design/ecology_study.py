"""Reproducible native matched-deal policy selection and acceptance measurements."""
import argparse
import ast
import concurrent.futures
import csv
import itertools
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import tempfile

from extended_train import ROOT, stage

OUT = ROOT / "evidence/hive-ecology-v2"
PROFILES = [(0,0,0,0,0), (15,24,24,8,32), (30,8,48,18,48),
            (-12,36,72,6,24), (4,16,-12,30,16), (48,32,12,-6,55)]


def build(work):
    stage(work)
    src = shutil.copy(ROOT / "design/ecologyarena.fpr", work)
    exe = work / "arena"
    subprocess.run(["fpr","build",src,"-o",exe],env=dict(os.environ,XDG_CACHE_HOME=str(work/"cache")),check=True)
    return exe


def deal(seed,a,b,reverse):
    rng=random.Random(seed)
    seeds=[rng.randrange(1,1000000000) for _ in range(5)]
    near,far=(b,a) if reverse else (a,b)
    return near,far,seeds[near],seeds[far]


def match(job):
    exe,level,weights,dealt,seat,mobs,unpaid=job
    row=" ".join(map(str,(*dealt,seat,mobs,unpaid)))
    lines=subprocess.check_output([exe,str(level),"trace","1",*map(str,weights)],input=row+"\n",text=True).splitlines()
    turns=[]
    for line in lines[:-1]:
        vals, features=line.split("[")
        turns.append((list(map(int,vals.split()[1:])),ast.literal_eval("["+features)))
    vals,stats=lines[-1].split("(")
    winner,rounds,h0,h1,d0,d1,env=map(int,vals.split()[1:])
    e1,e2,e4,e8,mobhq,mutators,apexes,leader=ast.literal_eval("("+stats)
    assert winner in (1,2)
    leader=None if leader==2 else leader
    at_spawn=next(((fields[0],fields[8],x) for fields,x in turns if fields[6]),None)
    return dict(level=level,near=dealt[0],far=dealt[1],seed_near=dealt[2],seed_far=dealt[3],
        winner=winner-1,rounds=rounds,env=env,turns=len(turns),deficits=sum(f[7] for f,_ in turns),
        deaths_near=d0,deaths_far=d1,hq_damage=44-h0-h1,mob_hq_damage=mobhq,
        spawns=sum(f[6] for f,_ in turns),eligible_spawns=sum(f[6] for f,_ in turns if leader is not None),
        leader_spawns=sum(f[6] for f,_ in turns if leader==f[0]),
        plating=e1,acid=e2,spores=e4,metabolism=e8,early_mutator_losses=mutators,
        first_spawn=at_spawn,first_evolutions=apexes)


def csvout(name,rows):
    path=OUT/name
    with path.open("w") as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n");w.writeheader();w.writerows(rows)


def study(exe,level,workers):
    OUT.mkdir(exist_ok=True,parents=True)
    with concurrent.futures.ThreadPoolExecutor(workers) as pool:
        training=[]
        for i,g in enumerate(PROFILES):
            jobs=[(exe,level,g,deal(74000+j,opp,4,swap),1-swap,1,1)
                  for j,opp,swap in itertools.product(range(8 if level==2 else 2),range(4),range(2))]
            rows=list(pool.map(match,jobs))
            for r in rows:r['profile']=i
            training+=rows
            print('training',level,i,sum(r['winner']==(r['far']==4) for r in rows),'/',len(rows),flush=True)
        csvout(f'train-level-{level}.csv',training)
        wins=[sum(r['winner']==(r['far']==4) for r in training if r['profile']==i) for i in range(len(PROFILES))]
        best=max(range(len(wins)),key=wins.__getitem__);g=PROFILES[best]
        (OUT/f'policy-level-{level}.json').write_text(json.dumps(dict(weights=g,wins=wins,candidates=PROFILES,training_seed=74000),indent=2)+'\n')
        out=[]
        for pair in itertools.combinations(range(5),2):
            n=16 if level==2 else 8
            variants=[('full',1,1)] if 4 in pair else [('full',1,1),('upkeep',0,1),('original',0,0)]
            for label,mobs,penalty in variants:
                jobs=[(exe,level,g,deal(95000+j,*pair,swap),2,mobs,penalty) for j,swap in itertools.product(range(n),range(2))]
                rs=list(pool.map(match,jobs))
                for r in rs:r['variant']=label
                out+=rs
            csvout(f'confirmation-level-{level}.csv',out)
            print('confirmed',level,pair,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("level",type=int,choices=[2,3]);p.add_argument("--binary",type=Path);p.add_argument("--workers",type=int,default=6);args=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        study(args.binary or build(Path(tmp)),args.level,args.workers)
