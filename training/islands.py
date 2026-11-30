"""Evolve independent full-action populations, exchanging only immutable selected genomes."""
import argparse
import concurrent.futures
import contextlib
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shlex
import subprocess
import sys
import tempfile
import time


def identify(weights):
    data = json.dumps(dict(schema='terra-full-policy-v1',weights=weights),sort_keys=True,
                      separators=(',',':')).encode()
    return hashlib.sha256(data).hexdigest()


def assess(binary, weights, seed, deals):
    cmd = [str(binary),'2','0',str(seed),str(deals),*map(str,weights)]
    raw = subprocess.check_output(cmd,env=dict(os.environ,FPR_HARTS='2'),text=True)
    xs = json.loads(raw)
    if len(xs)!=4*deals or any(x not in (-1,0,1) for x in xs):
        raise RuntimeError('invalid result ledger')
    return xs


def evolve(binary, job):
    rng = random.Random(job['mutation_seed'])
    parent = job['parent']
    candidates = [parent]
    if job['migrant'] is not None:
        model = job['migrant']
        if identify(model['weights'])!=model['id']:
            raise ValueError('invalid migrant digest')
        candidates.append(model['weights'])
    candidates.extend([[max(-128,min(128,w+rng.randint(-r,r))) for w in parent] for r in [2,5,9]])
    fitness = [sum(assess(binary,g,job['seed'],job['deals'])) for g in candidates]
    chosen = fitness.index(max(fitness))
    return dict(weights=candidates[chosen],id=identify(candidates[chosen]),chosen=chosen,
                fitness=fitness,seed=job['seed'],received=job['migrant'] and job['migrant']['id'])


def remote_cmd(host, argv, **kwargs):
    return subprocess.run(['ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
                           '-o','ConnectTimeout=8',host,shlex.join(argv)],check=True,**kwargs)


@contextlib.contextmanager
def remote_worker(host,binary):
    if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.@-]*',host):
        raise ValueError('invalid SSH host')
    root = remote_cmd(host,['mktemp','-d','/tmp/terra-island.XXXXXXXX'],capture_output=True,text=True).stdout.strip()
    if not re.fullmatch(r'/tmp/terra-island\.[A-Za-z0-9]+',root):
        raise ValueError('unexpected temporary path')
    try:
        for path,name in [(binary,'fullrun'),(Path(__file__),'islands.py')]:
            subprocess.run(['scp','-q','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
                            str(path),host+':'+root+'/'+name],check=True)
        remote_cmd(host,['chmod','700',root+'/fullrun'])
        def submit(job):
            res = remote_cmd(host,['python3',root+'/islands.py','worker',root+'/fullrun'],
                             input=json.dumps(job),text=True,capture_output=True,timeout=180)
            return json.loads(res.stdout)
        yield submit
    finally:
        remote_cmd(host,['rm','-f',root+'/islands.py',root+'/fullrun'])
        remote_cmd(host,['rmdir',root])


def experiment(executors, initial, migrate, seed, rounds, deals):
    states = [initial[:],initial[:]]
    previous = []
    history = []
    start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for r in range(rounds):
            jobs = []
            for i in range(2):
                other = previous[1-i] if migrate and r and r%2==0 else None
                jobs.append(dict(parent=states[i],migrant=other,seed=seed+(r*2+i)*deals,
                                 deals=deals,mutation_seed=seed+r*997+i))
            pending = [pool.submit(fn,j) for fn,j in zip(executors,jobs)]
            previous = [future.result() for future in pending]
            for result in previous:
                if identify(result['weights'])!=result['id']:
                    raise RuntimeError('worker returned inconsistent genome')
            history.append(previous)
            states = [x['weights'] for x in previous]
    return dict(seconds=time.perf_counter()-start,history=history,final=states)


def main():
    if sys.argv[1:2]==['worker']:
        print(json.dumps(evolve(Path(sys.argv[2]),json.load(sys.stdin))))
        return
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--policy',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--remote',help='SSH destination for the second island')
    p.add_argument('--remote-binary',type=Path,help='matching simulator built for the remote architecture')
    p.add_argument('--rounds',type=int,default=6)
    p.add_argument('--deals',type=int,default=32)
    p.add_argument('--seed',type=int,default=740000)
    args=p.parse_args()
    if not 3<=args.rounds<=64 or not 1<=args.deals<=64 or not 0<=args.seed<=900000:
        p.error('invalid island schedule')
    from neural import bench,fit
    initial=json.loads(args.policy.read_text())['weights']
    args.out.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory() as tmp,contextlib.ExitStack() as stack:
        work=Path(tmp)
        bench.build_simulator(work,dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache'),['fullrun'])
        binary=work/'fullrun'
        local=lambda job:evolve(binary,job)
        remote=(stack.enter_context(remote_worker(args.remote,args.remote_binary or binary)) if args.remote else local)
        # Exact agreement on independent candidate fitness before accepting migration.
        probe=dict(parent=initial,migrant=None,seed=args.seed+9000,deals=4,mutation_seed=args.seed)
        if local(probe)!=remote(probe):
            raise RuntimeError('local and remote simulator controls differ')
        report=dict(seed=args.seed,rounds=args.rounds,deals=args.deals,physical_remote=bool(args.remote))
        for name, fns, migrate in [('local_migration',[local,local],True),('isolated',[local,remote],False),
                                   ('distributed_migration',[local,remote],True)]:
            run=experiment(fns,initial,migrate,args.seed,args.rounds,args.deals)
            run['held_out_net']=[sum(assess(binary,g,args.seed+10000,256)) for g in run['final']]
            report[name]=run
        if report['local_migration']['history']!=report['distributed_migration']['history']:
            raise RuntimeError('distributed result diverged from matched local run')
        store=args.out/'models'
        store.mkdir()
        for generation in report['distributed_migration']['history']:
            for model in generation:
                path=store/(model['id']+'.json')
                if not path.exists():
                    fit.save(path,dict(schema='terra-full-policy-v1',weights=model['weights']))
        fit.save(args.out/'evaluation.json',report)
        print([(k,report[k]['held_out_net'],report[k]['seconds']) for k in ('isolated','distributed_migration')])

if __name__=='__main__':
    main()
