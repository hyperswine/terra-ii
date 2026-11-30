"""Benchmark one-step, beam and UCT policies and collect action-level diagnostics."""
import argparse
import ast
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from fulltrain import metrics
from neural import bench, fit


def profile(work,env,mode,seed,deals,weights):
    args=[work/'diagnostics',str(mode),str(seed),str(deals),*map(str,weights)]
    count=alternatives=nodes=disagree=stock=alive=env_sum=0
    actions=Counter()
    rounds=[]
    max_turn=0
    start=time.perf_counter()
    with subprocess.Popen(args,env=env,stdout=subprocess.PIPE,text=True) as proc:
        for line in proc.stdout:
            if line.startswith('end '):
                rounds.append(max_turn)
                max_turn=0
                continue
            side,fac,turn,weather,supply,hq,units,options,expanded,action,prior=ast.literal_eval(line)
            count+=1
            max_turn=max(turn,max_turn)
            stock+=supply
            alive+=units
            env_sum+=weather
            actions[str(action[0])]+=1
            alternatives+=options
            nodes+=expanded
            disagree+=action!=prior
        _,status,usage=os.wait4(proc.pid,0)
        proc.returncode=os.waitstatus_to_exitcode(status)
        if proc.returncode or len(rounds)!=4*deals:
            raise ValueError('incomplete instrumentation')
    seconds=time.perf_counter()-start
    return dict(games=len(rounds),decisions=count,actions=actions,legal_options=alternatives,
                nodes=nodes,nodes_s=nodes/seconds,decisions_s=count/seconds,seconds=seconds,
                disagreement=disagree/count,mean_turns=sum(rounds)/len(rounds),mean_stock=stock/count,
                mean_env=env_sum/count,mean_units=alive/count,
                peak_rss_bytes=usage.ru_maxrss*(1 if sys.platform=='darwin' else 1024))


def main(argv):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--policy',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--deals',type=int,default=16)
    args=parser.parse_args(argv)
    if not 1<=args.deals<=256:
        parser.error('expected 1 to 256 deals')
    weights=json.loads(args.policy.read_text())['weights']
    args.out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        env=dict(os.environ,FPR_HOME=str(bench.FPR),FPR_HARTS='4',XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['searchrun','diagnostics'])
        report=dict(seed=670000,deals=args.deals,matches={})
        for a,b in [(2,2),(3,2),(4,3),(4,2),(5,4),(5,2)]:
            cmd=[work/'searchrun',str(a),str(b),'670000',str(args.deals),*map(str,weights)]
            start=time.perf_counter()
            xs=json.loads(subprocess.check_output(cmd,env=env,text=True))
            row=metrics(xs,time.perf_counter()-start)
            report['matches'][f'{a}_vs_{b}']=row
            print(a,b,row,flush=True)
        report['diagnostics']={str(mode):profile(work,env,mode,670000,2,weights) for mode in (2,5)}
        fit.save(args.out/'evaluation.json',report)
