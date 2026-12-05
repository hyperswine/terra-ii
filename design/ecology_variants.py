"""Compare proposed neutral rule choices using separate development deals."""
import concurrent.futures
import itertools
import json
from pathlib import Path
import shutil
import sys
from ecology_study import OUT, ROOT, deal, match, csvout
from extended_train import stage
import os
import subprocess
import tempfile

def scenario(work, cap, half, all_columns=False):
    stage(work);shutil.copy(ROOT/'design/ecologyarena.fpr',work)
    if cap:
        p=work/'rules.fpr';s=p.read_text();key='then damageHq m s mob.atk'
        assert key in s;p.write_text(s.replace(key,'then damageHq m s 1'))
    if half:
        p=work/'hive.fpr';s=p.read_text();key='raid p = 4 * raidBoard p + p.stock.';assert key in s
        p.write_text(s.replace(key,'raid p = raidBoard p + p.stock/2.'))
    if all_columns:
        p=work/'hive.fpr';s=p.read_text();key='u.mode==0 and Int.abs (c - tc)<=1'
        assert key in s;p.write_text(s.replace(key,'u.mode==0'))
    exe=work/'arena'; subprocess.run(['fpr','build',work/'ecologyarena.fpr','-o',exe],env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache')),check=True)
    return exe

def trial(exe,level,cap,half):
    g=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    jobs=[(exe,level,g,deal(265000+j,*pair,swap),2,1,1)
          for j,pair,swap in itertools.product(range(8),itertools.combinations(range(5),2),range(2))]
    with concurrent.futures.ThreadPoolExecutor(6) as pool: rows=list(pool.map(match,jobs))
    for r in rows:r.update(cap=cap,half=half)
    return rows

if __name__=='__main__':
    for cap,half,reach in [(0,0,False),(1,0,False),(1,1,False),(1,1,True)]:
        with tempfile.TemporaryDirectory() as d:
            exe=Path(sys.argv[1]) if not cap else scenario(Path(d),cap,half,reach)
            for l in (2,3):
                rows=trial(exe,l,cap,half)
                name='any-column' if reach else f'design-{cap}-{half}'
                csvout(f'{name}-level-{l}.csv',rows)
                print(cap,half,l,sum(r['mob_hq_damage'] for r in rows)/sum(r['hq_damage'] for r in rows),flush=True)
