"""Test tactical evolution scoring on the accepted rules and archived paired deals."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ecology_study import OUT, ROOT, build as catalogue_build, csvout, deal, match
from extended_train import stage

SEED=3651000

def build(work, reserve):
    stage(work)
    path=work/'actionpolicy.fpr'
    source=path.read_text()
    key='  lean=weight m.broodPolicy 2;'
    assert source.count(key)==1
    source=source.replace(key,'''  apex=Bd.slotOf m.en z c;
  exposure=m.env - Bal.envDelay m.extended;
  danger=exposure>=Bal.maxEnv or (exposure>=Bal.softEnv and Bd.uSoft apex==1 and not (H.rearHas m.en 82));
  splash=z==1 and L.any (fn col -> Ru.targetOk m 1 c 1 col and
    L.any (fn k -> k>=0 and k<5 and H.fighter (Bd.slotOf m.me 1 k)) [col - 1,col+1]) H.cols;
  lean=weight m.broodPolicy 2;''')
    key='else if bit==8 and m.env>=Bal.softEnv then 53'
    assert source.count(key)==1
    source=source.replace(key, 'else if bit==4 and splash then 64 else if bit==8 and danger then 53')
    if reserve:
        source=source.replace('  lean + (if bit==1', '  if bit==8 and not danger then 0 - 1 else lean + (if bit==1')
    path.write_text('H=use "hive".\n'+source)
    entry=shutil.copy(ROOT/'design/ecologyarena.fpr',work)
    exe=work/'arena'
    subprocess.run(['fpr','build',entry,'-o',exe],env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache')),check=True)
    return exe

def evaluate(exe, level, name, seed):
    deals=[deal(seed+i,opponent,4,seat) for i in range(40) for opponent in range(4) for seat in (0,1)]
    assert len(set(deals))==len(deals)==320
    if seed==SEED:
        with (OUT/f'raid-bank-4-env-confirm-{SEED}-level-{level}.csv').open() as stream:
            refs=[r for r in csv.DictReader(stream) if '4' in (r['near'],r['far'])]
        assert deals==[tuple(int(r[k]) for k in ('near','far','seed_near','seed_far')) for r in refs]
    weights=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    with ThreadPoolExecutor(6) as pool:
        rows=list(pool.map(match,[(exe,level,weights,d,2,1,1) for d in deals]))
    csvout(f'evolution-{name}-{seed}-level-{level}.csv', rows)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--reserve',action='store_true',help='Save GENE when metabolism prevents no current damage')
    p.add_argument('--seed',type=int,default=SEED)
    p.add_argument('--catalogue',action='store_true',help='Run the production policy as a matched control')
    args=p.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        exe=catalogue_build(Path(folder)) if args.catalogue else build(Path(folder),args.reserve)
        for level in (2,3):
            evaluate(exe,level,'catalogue' if args.catalogue else 'reserve' if args.reserve else 'tactical',args.seed)
