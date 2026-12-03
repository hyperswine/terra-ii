"""Play whole-turn minimax search against Level 2 with the frozen 50k value net."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import tempfile
import time

from extended_train import ROOT, schedule, stage
from extended_confirm import interval

MODEL = ROOT/'training/memory-value-v3/value-50000.json'


def build(work):
    stage(work)
    for name in ['turnsearch','memorymatches','valuematches','deckusage','lookmatch']:
        shutil.copy(ROOT/f'design/{name}.fpr',work)
    shutil.copy(ROOT/'design/turnvalue.c',work)
    model = json.loads(MODEL.read_text())
    assert (model['inputs'],model['hidden'],model['normalization']) == (985,[64,32],16)
    weights = model['weights']
    assert len(weights)==986*64+65*32+33
    (work/'turnweights.h').write_text('static const float turn_weights[]={\n'+
        ',\n'.join(','.join(map(str,weights[i:i+64])) for i in range(0,len(weights),64))+'};\n')
    exe = work/'turnsearch'
    flags = ['--cflag','-ffixed-x27','--cflag','-ffixed-x28','--cflag','-DFPR_HART_X28'] if platform.machine() in ('aarch64','arm64') else []
    subprocess.run(['fpr','build',work/'turnsearch.fpr','-o',exe,'--with',work/'turnvalue.c',*flags],
                   env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache')),check=True)
    # Independent checkpoint decoder, including scaling, activation and output sign.
    row = [(i%13-6)/16 for i in range(985)]
    k = 0
    for size in [64,32,1]:
        layer=[]
        for _ in range(size):
            y=weights[k]+sum(a*b for a,b in zip(row,weights[k+1:k+1+len(row)],strict=True))
            layer.append(max(0,y) if size>1 else y)
            k+=len(row)+1
        row=layer
    assert abs(int(subprocess.check_output([exe,'probe']))-int(max(-1,min(1,row[0]))*100000))<=2
    subprocess.run([exe,"checks"],check=True)
    return exe


def play(exe,depth,samples,tier,block):
    data=''.join(' '.join(map(str,job))+'\n' for job in block)
    out=subprocess.check_output([exe,str(len(block)),str(depth),str(samples),str(tier)],input=data,text=True)
    return [(.5 if win==0 else int(win==job[2]+1),rounds)
            for job,(win,rounds) in zip(block,(map(int,line.split()) for line in out.splitlines()),strict=True)]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blocks',type=int,default=8)
    parser.add_argument('--depths',type=int,nargs='+',choices=range(1,5),default=[1,3])
    parser.add_argument('--samples',type=int,choices=range(1,9),default=1)
    parser.add_argument('--tiers',type=int,nargs='+',choices=range(4),default=[0,1,2,3])
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    if args.blocks<1: parser.error('positive block count required')
    blocks=schedule(621209,args.blocks)
    report=dict(seed=621209,samples=args.samples,checkpoint_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest(),results=[])
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(4) as pool:
        exe=build(Path(tmp))
        for tier in args.tiers:
            for depth in args.depths:
                started=time.monotonic()
                jobs=[b[i:i+6] for b in blocks for i in range(0,24,6)]
                flat=[r for chunk in pool.map(lambda b: play(exe,depth,args.samples,tier,b),jobs) for r in chunk]
                scores=[s for s,_ in flat]
                rates=[statistics.mean(scores[i:i+24]) for i in range(0,len(flat),24)]
                row=dict(tier=tier,depth=depth,games=len(flat),wins=scores.count(1),draws=scores.count(.5),
                         score=statistics.mean(scores),ci=interval(rates),deal_scores=rates,seconds=time.monotonic()-started)
                report['results'].append(row)
                args.out.write_text(json.dumps(report,indent=2)+'\n')
                print(tier,depth,row['score'],round(row['seconds'],1),flush=True)
