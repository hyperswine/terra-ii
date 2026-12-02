"""Distill root-sampled MCTS decisions and verify a logical replay against the native rules."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
from neural import bench, fit

# 422 public fields, nine action types and five parameters, plus local source
# and target features, so a small dense model can identify the selected slots.
INPUTS = 422+9+5+17+17+8


def features(state, action):
    kind,idx,z,c,tz,tc = action
    def slot(side, zone, col):
        if zone not in (1,2):
            return [0.]*17
        start = 17*(10*side+5*(zone-1)+col)
        return state[start:start+17]
    src = slot(0,z,c)
    # Ally healers and all-team support encode allied targets; movement also targets own side.
    ally = kind in (1,2,3,7,9,11) or (kind==8 and round(src[1]*16)-1 in (6,54,62))
    card = state[340+8*idx:348+8*idx] if kind==1 else [0.]*8
    # Frozen checkpoints group flips with stance changes, moves with advance, and recalls with withdrawal.
    move_kind = {9: 2, 10: 3, 11: 7}.get(kind, kind)
    return state+[float(i==move_kind) for i in range(9)]+[v/16 for v in action[1:]]+src+slot(int(not ally),tz,tc)+card


def run(work,env,mode,seed,deals,weights,choose=None,replay=None):
    args = [work/'decisionprobe',mode,str(seed),str(deals),*map(str,weights)]
    groups, outcomes, records = [],[],[]
    with subprocess.Popen(args,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        try:
            for line in proc.stdout:
                tag,data = line.split(' ',1)
                if tag=='state':
                    raw = json.loads(data)
                    state = [v/16 for v in raw]
                elif tag=='legal':
                    actions=json.loads(data)
                    successors=[]
                elif tag=='prior':
                    prior=actions.index(json.loads(data))
                    if mode=='predict':
                        scores=choose([features(state,a) for a in actions])
                        choice=max(range(len(actions)),key=scores.__getitem__)
                        proc.stdin.write(f'{choice}\n')
                        proc.stdin.flush()
                    elif mode=='replay':
                        entry=replay[len(records)]
                        if entry['job']!=len(outcomes) or entry['digest']!=digest(raw,actions):
                            raise ValueError('replay public state or legal list diverged')
                        choice=actions.index(entry['action'])
                        records.append(entry)
                        proc.stdin.write(f'{choice}\n')
                        proc.stdin.flush()
                elif tag=='after':
                    successors.append([v/16 for v in json.loads(data)])
                    if len(successors)<len(actions):
                        continue
                    scores=choose(successors)
                    choice=max(range(len(actions)),key=scores.__getitem__)
                    proc.stdin.write(f'{choice}\n')
                    proc.stdin.flush()
                elif tag=='pick':
                    action=json.loads(data)
                    choice=actions.index(action)
                    if len(actions)>1:
                        groups.append((state,actions,choice,prior))
                    if deals==1:
                        records.append(dict(job=len(outcomes),action=action,digest=digest(raw,actions)))
                elif tag=='end':
                    j,outcome=map(int,data.split())
                    if j!=len(outcomes):
                        raise ValueError('match index mismatch')
                    outcomes.append(outcome)
                else:
                    raise ValueError(f'unknown probe event {tag}')
        finally:
            proc.stdin.close()
        if proc.wait() or len(outcomes)!=4*deals:
            raise RuntimeError('incomplete simulation')
    return groups,outcomes,records


def digest(raw,actions):
    return hashlib.sha256(json.dumps([raw,actions],separators=(',',':')).encode()).hexdigest()


def agreement(client,groups):
    correct = prior_correct = 0
    for state,actions,best,prior in groups:
        scores=client.predict([features(state,a) for a in actions])
        correct += max(range(len(actions)),key=scores.__getitem__)==best
        prior_correct += best==prior
    return dict(correct=correct,decisions=len(groups),prior_correct=prior_correct)


def main(argv):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--policy',type=Path,required=True)
    p.add_argument('--value',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args(argv)
    args.out.mkdir(parents=True,exist_ok=False)
    g=json.loads(args.policy.read_text())['weights']
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        env=dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['decisionprobe'])
        fit.build_worker(work)
        train=run(work,env,'search',700000,16,g)[0]
        valid=run(work,env,'search',710000,8,g)[0]
        rng=random.Random(700000)
        shape=[64,32]
        with fit.worker(work,'coreml-cpu',shape,INPUTS) as client:
            client.reset(fit.initialize(rng,shape,INPUTS))
            best=-1
            for epoch in range(1,41):
                rng.shuffle(train)
                rows,targets=[],[]
                for state,actions,chosen,_ in train:
                    negatives=[i for i in range(len(actions)) if i!=chosen]
                    indices=[chosen]+rng.sample(negatives,min(3,len(negatives)))
                    for i in indices:
                        rows.append(features(state,actions[i]))
                        targets.append(float(i==chosen))
                    if len(rows)>=256:
                        client.step(rows,targets)
                        rows,targets=[],[]
                if rows:
                    client.step(rows,targets)
                metric=agreement(client,valid)['correct']
                if metric>best:
                    best,selected,weights=metric,epoch,client.snapshot()
                if epoch-selected>=6:
                    break
            client.reset(weights)
            test,outcomes,_=run(work,env,'search',720000,16,g)
            _,student,_=run(work,env,'predict',720000,16,g,client.predict)
            report=dict(train_decisions=len(train),valid_decisions=len(valid),epoch=selected,
                        test=agreement(client,test),teacher_matches=fit.wins(outcomes),
                        student_matches=fit.wins(student),seeds=[700000,710000,720000])
            fit.save(args.out/'policy.json',dict(schema='terra-full-imitation-v1',inputs=INPUTS,
                     hidden=shape,weights=weights))
        value=json.loads(args.value.read_text())
        with fit.worker(work,'coreml-cpu',value['hidden'],value['inputs']) as client:
            client.reset(value['weights'])
            _,results,_=run(work,env,'value',720000,16,g,client.predict)
            report['value_one_step_matches']=fit.wins(results)
        _,results,records=run(work,env,'search',730000,1,g)
        _,replayed,seen=run(work,env,'replay',730000,1,g,replay=records)
        if results!=replayed or seen!=records:
            raise RuntimeError('logical replay mismatch')
        fit.save(args.out/'replay.json',dict(seed=730000,genome=g,
                 opponent='terra-full-policy-v1',outcomes=results,decisions=records))
        report['replay_decisions']=len(records)
        fit.save(args.out/'evaluation.json',report)
        print(report)


def evaluate(argv):
    parser = argparse.ArgumentParser(description="Play a frozen neural policy or value model against a full-policy checkpoint.")
    parser.add_argument('model', type=Path)
    parser.add_argument('--opponent', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=720000)
    parser.add_argument('--deals', type=int, default=16)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    if not (0 <= args.seed <= 900000 and 1 <= args.deals <= 1024):
        parser.error('invalid seed schedule')
    if args.out.exists():
        parser.error('output already exists')
    saved = json.loads(args.model.read_text())
    schema = saved.get('schema')
    if schema == 'terra-full-value-v1' and saved['inputs'] == 422:
        mode = 'value'
    elif schema == 'terra-full-imitation-v1' and saved['inputs'] == INPUTS:
        mode = 'predict'
    else:
        parser.error('unsupported model schema or input dimension')
    opponent = json.loads(args.opponent.read_text())['weights']
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ, FPR_HOME=str(bench.FPR), XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work, env, ['decisionprobe'])
        fit.build_worker(work)
        with fit.worker(work, 'coreml-cpu', saved['hidden'], saved['inputs']) as client:
            client.reset(saved['weights'])
            _, outcomes, _ = run(work, env, mode, args.seed, args.deals, opponent, client.predict)
    from neural.duel import score_interval
    report = dict(schema=schema, model_sha256=hashlib.sha256(args.model.read_bytes()).hexdigest(),
                  opponent=opponent, seed=args.seed, deals=args.deals, **fit.wins(outcomes),
                  seat=[fit.wins(outcomes[i::2]) for i in range(2)],
                  score_interval=score_interval(outcomes), outcomes=outcomes)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    fit.save(args.out, report)
    print(fit.wins(outcomes))
