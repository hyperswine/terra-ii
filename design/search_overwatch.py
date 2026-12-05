"""Replay the frozen Level 3 tournament and count real Overwatch decisions and fire."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from extended_train import ROOT, schedule, stage
from train_searchweights import OUT, SEED

FIELDS = ['decisions','legal_entry','shortlisted_entry','entered','exited','deployment_hits','attack_hits']


def replay(exe,tier,weights,jobs):
    data=''.join(' '.join(map(str,j))+'\n' for j in jobs)
    lines=subprocess.check_output([exe,'audit',str(len(jobs)),str(tier),*map(str,weights)],input=data,text=True).splitlines()
    games=[]
    for log,result in zip(lines[::2],lines[1::2],strict=True):
        assert log.startswith('audit ')
        counts=[json.loads(x) for x in log[6:].split('~')]
        assert all(len(row)==len(FIELDS) and row[1]>=row[2]>=row[3] for row in counts)
        games.append((list(map(int,result.split())),counts))
    assert len(games)==len(jobs)
    return games


def audit(exe,pool,tier):
    test=json.loads((OUT/f'test-{tier}.json').read_text())
    checkpoint=json.loads((OUT/f'tier-{tier}.json').read_text())
    jobs=[j for block in schedule(SEED+300,16) for j in block]
    groups=[jobs[i:i+2] for i in range(0,len(jobs),2)]
    rows=[r for batch in pool.map(lambda group: replay(exe,tier,checkpoint['weights'],group),groups) for r in batch]
    assert [outcome for outcome,_ in rows]==test['outcomes']
    def report(seat):
        values=[counts[seat] for _,counts in rows]
        stats=dict(zip(FIELDS,map(sum,zip(*values))))
        stats.update(games_with_entry=sum(row[3]>0 for row in values),
                     games_with_hit=sum(row[5]+row[6]>0 for row in values))
        return stats
    return dict(tier=tier,games=len(rows),challenger=report(0),level3=report(1))


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(8) as pool:
        w=Path(tmp);stage(w);shutil.copy(ROOT/'design/searchweights.fpr',w)
        exe=w/'arena'
        subprocess.run(['fpr','build',w/'searchweights.fpr','-o',exe,'--harts','1'],check=True,
                       env=dict(os.environ,XDG_CACHE_HOME=str(w/'cache')))
        subprocess.run([exe,"checks"],check=True)
        for tier in range(4):
            result=audit(exe,pool,tier)
            (OUT/f'overwatch-{tier}.json').write_text(json.dumps(result,indent=2)+'\n')
            print(result,flush=True)
