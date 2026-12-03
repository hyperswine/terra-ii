"""Measure the shipping Level 3 decision function, one native match at a time."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import tempfile

from extended_train import ROOT, schedule, stage


def summary(samples):
    values=sorted(samples)
    return dict(count=len(values),median_ms=statistics.median(values)/1000,
                p95_ms=values[math.ceil(.95*len(values))-1]/1000,max_ms=max(values)/1000)


def measure(exe,tier,deals):
    data=''.join(f'{a} {b} {x} {y}\n' for a,b,_,x,y in deals)
    lines=subprocess.check_output([exe,str(tier),str(len(deals))],input=data,text=True).splitlines()
    return parse_results(tier,deals,lines)


def parse_results(tier,deals,lines):
    turns=[]; games=[]
    for line in lines:
        kind,tail=line.split(' ',1)
        if kind=='turn': turns.append(json.loads(tail))
        elif kind=='end': games.append(tuple(map(int,tail.split())))
        else: raise ValueError(line)
    assert len(games)==len(deals) and all(x>=0 for t in turns for x in t)
    return dict(tier=tier,matches=len(games),decisions=summary([x for t in turns for x in t]),
                turns=summary([sum(t) for t in turns]),rounds=[r for w,r in games])


def portable(work,deals):
    # The QOS monotonic clock has ten ticks per microsecond.
    shutil.copytree(ROOT/'src',work/'src')
    harness=(ROOT/'design/level3timing.fpr').read_text()
    begin=harness.index('G = use')
    end=harness.index('one tier u =')
    harness=harness[begin:end].replace('Q = use "targetprobe".','')
    harness=harness.replace('Sys.timeUs Unit','(Sys.mtime Unit / 10)')
    specs=','.join(f'({a},{b},{x},{y})' for a,b,_,x,y in deals)
    harness+='\none tier (a,b,x,y) = base=M.initWithMode 3 tier a b x y;\n'
    harness+='  (_,end)=Sys.loop (0,{base | title=0,screen=M.scrPlay}) turn; print "end {end.over} {end.tno}".\n'
    harness+=f'deals=[{specs}].\n'
    harness+='main=L.fold (fn u tier -> _=print "tier {tier}"; L.fold (fn p deal -> Sys.arena (fn _ -> one tier deal)) Unit deals) Unit [0,1,2,3].\n'
    (work/'src/timing.fpr').write_text('unsafe program.\n'+harness)
    manifest=(ROOT/'tests/headless/qos.toml').read_text().replace('entry = "game.fpr"','entry = "src/timing.fpr"').replace('terra-ii-headless','terra-ii-level3-bench')
    (work/'qos.toml').write_text(manifest)
    env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache'))
    subprocess.run(['qos','build'],cwd=work,check=True,env=env)
    output=subprocess.check_output(['qos','run','--disk',str(work/'timing.disk')],cwd=work,env=env,text=True)
    results=[]
    for tier in range(4):
        batch=output.split(f'tier {tier}\n',1)[1].split('tier ',1)[0]
        results.append(parse_results(tier,deals,[s for s in batch.splitlines() if s.startswith(('turn ','end '))]))
    return results


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--portable',action='store_true');args=p.parse_args()
    deals=[g for b in schedule(321997,2) for g in b if g[2]==1]
    results=dict(machine=platform.machine(),platform=platform.platform(),compiler=subprocess.check_output(['fpr','--version'],text=True).strip(),
                 seed=321997,results=[])
    with tempfile.TemporaryDirectory() as d:
        w=Path(d)
        if args.portable:
            results['backend']='QOS Portable'
            results['results']=portable(w,deals)
            args.out.write_text(json.dumps(results,indent=2)+'\n')
            raise SystemExit(0)
        results['backend']='native'
        stage(w);shutil.copy(ROOT/'design/level3timing.fpr',w);exe=w/'timing'
        subprocess.run(['fpr','build',w/'level3timing.fpr','-o',exe,'--harts','1'],check=True,
                       env=dict(os.environ,XDG_CACHE_HOME=str(w/'cache')))
        for tier in range(4):
            results['results'].append(measure(exe,tier,deals))
            args.out.write_text(json.dumps(results,indent=2)+'\n')
            print(results['results'][-1],flush=True)
