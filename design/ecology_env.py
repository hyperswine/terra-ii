"""Run symmetric global ENV progression alternatives in an isolated native checkout."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations, product
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from ecology_study import OUT, ROOT, csvout, deal, match
from extended_train import stage

# Whole ENV gained for a soft or hard death, expressed as fractions.
CURVES = {"original": (1,2,1), "half": (1,2,2), "equal_half": (1,1,2),
          "soft_weighted": (2,1,3), "soft_half_hard_quarter": (2,1,4),
          "soft_one": (3,1,3), "soft_four_thirds": (4,1,3),
          "cheap_attrition": (3,1,4,1), "cheap_soft_attrition": (4,1,4,2)}

def edit(path,key,replacement):
    source=path.read_text()
    assert source.count(key)==1, (path,key)
    path.write_text(source.replace(key,replacement))

def build(work, half_bank=False, train_actions=False, tactics=False, counterfactual=False, bank_divisor=None, card_trial=None, skip_first_raid=False):
    stage(work)
    if card_trial == 'brood-income':
        edit(work/'cards.fpr', '"Brood Pool" 2 0 3 1', '"Brood Pool" 2 0 3 2')
    elif card_trial == 'spitter-cost':
        edit(work/'cards.fpr', '"Acid Spitters" 2 3 1', '"Acid Spitters" 1 3 1')
    elif card_trial == 'mother-arrival':
        edit(work/'rules.fpr', '  if z == 1 then watchFront deployed s c (0 - 1) else deployed.',
             '  arrived=if z == 1 then watchFront deployed s c (0 - 1) else deployed;\n'
             '  if u.id==93 and u.down==0 then broodSpawn arrived s else arrived.')
    elif card_trial == 'pool-respawn':
        # With no Mother present, a rear Pool can hatch only an actual returned
        # Swarmling. Fresh copies remain in the normal draw order.
        edit(work/'rules.fpr',
             'if m.over!=0 or not (L.any (fn u -> Bd.alive u and u.id==93 and u.down==0) (p.fwd+p.rear)) then m else',
             'mother=L.any (fn u -> Bd.alive u and u.id==93 and u.down==0) (p.fwd+p.rear);\n'
             '  if m.over!=0 or not (mother or (Hive.rearHas p 80 and p.respawns>0)) then m else')
        edit(work/'rules.fpr','(i,id)=pair; id==84)',
             '(i,id)=pair; id==84 and (mother or i>=List.len p.deck - p.respawns))')
    shutil.copy(ROOT/'design/ecologyarena.fpr',work)
    edit(work/'model.fpr','{ broodDeck=brood','{ earlyMutators=0,ecologyLosses=Nil,trackLosses=False,envFraction=0,envCurve=(1,2,1,0),broodDeck=brood')
    edit(work/'policy.fpr','{shell | broodDeck=', '{shell | envFraction=m.envFraction,envCurve=m.envCurve,broodDeck=')
    edit(work/'rules.fpr','''gain=if not raiseEnv or Hive.wild u then 0 else if Bd.uSoft u==1 then 3 else 1;
  total=Int.min (3 * cap) (3 * m.env + m.envThirds + gain);
  env=total / 3;''',
         '(high,low,den,metric)=m.envCurve; cheap=Cd.cCost (Bd.uCard u)<=2; weighted=if metric==1 then cheap else if metric==2 then cheap and Bd.uSoft u==1 else Bd.uSoft u==1; total=m.envFraction + (if raiseEnv and not (Hive.wild u) then (if weighted then high else low) else 0); env=Int.min cap (m.env + total/den);')
    edit(work/'rules.fpr','{ m2 | envThirds=total % 3, env = env,','{ m2 | earlyMutators=m.earlyMutators + Pr.bi (u.id==82 and env<8),ecologyLosses=if m.trackLosses and not (Hive.wild u) then (s,u.id,m.tno)::m.ecologyLosses else m.ecologyLosses,envFraction=total%den,env = env,')
    p=work/'ecologyarena.fpr'
    edit(p,'(if deck==Nil then M.deckFor level 4 else deck)','(if List.len deck<=4 then M.deckFor level 4 else L.drop 4 deck)')
    edit(p,'{init | ecology=', '{init | trackLosses=not verbose,envCurve=(L.getWithDefault 1 0 deck,L.getWithDefault 2 1 deck,L.getWithDefault 1 2 deck,L.getWithDefault 0 3 deck),ecology=')
    edit(p,'      print "end {end.over}', '      _=if not verbose then print "losses {end.ecologyLosses}" else Unit;\n      print "end {end.over}')
    edit(p,'damage,mutators,apexCount apexMask,raid);','damage,end.earlyMutators,apexCount apexMask,raid);')
    # Reproduce historical experiments; the original comparator uses whole stock.
    divisor = bank_divisor or (2 if half_bank else 1)
    edit(work/'hive.fpr','raid p = 4 * raidBoard p + p.stock.',
         f'raid p = {divisor} * raidBoard p + p.stock.')
    if skip_first_raid:
        edit(work/'model.fpr','{ earlyMutators=0','{ firstRaidSkipped=False,earlyMutators=0')
        edit(p,'  start=R.startTurn actual s;', """  normal=R.startTurn actual s;
  side=B.sideOf normal s;
  fresh=L.filter (fn c -> u=B.slotOf side 1 c; prev=B.slotOf own 1 c;
    B.alive u and H.wild u and not (B.alive prev and H.wild prev)) H.cols;
  start=case fresh of
    c::rest -> if normal.firstRaidSkipped then normal else
      _=print "skipped {s} {normal.tno} {c}";
      B.setSide {normal | firstRaidSkipped=True} s (B.setSlot side 1 c B.noU)
    | Nil -> normal;""")
    if train_actions:
        edit(work/'model.fpr','{ earlyMutators=0','{ hiveActions=Nil,earlyMutators=0')
        edit(work/'policy.fpr','{shell | envFraction=', '{shell | hiveActions=m.hiveActions,envFraction=')
        edit(p,'else L.drop 4 deck','else L.take 30 (L.drop 4 deck)')
        edit(p,'{init | trackLosses=', '{init | hiveActions=L.drop 34 deck,trackLosses=')
        policy=work/'actionpolicy.fpr'
        source=policy.read_text().replace('\nvalue g m ', '\nbaseValue g m ')
        policy.write_text(source+'\nvalue g m a = baseValue (if m.enFac==4 and m.hiveActions!=Nil then m.hiveActions else g) m a.\n')
    if tactics:
        # An eighth argument leaves curve and deck parsing independent of the trial.
        edit(p,'then g else [0,0,0,0,0]', 'then g else D.broodWeights level')
        edit(p,'L.take 5 weights','L.take 8 weights')
        edit(p,'L.drop 5 weights','L.drop 8 weights')
        policy=work/'actionpolicy.fpr'
        edit(policy,'(if u.mode == 1 then 10 else 0 - 1) + weight g 11.',
             '(if u.mode == 1 then 10 else 0 - 1) + weight g 11 + (if u.mode==0 then watchValue m c u else 0).')
        edit(policy,'42 + weight m.broodPolicy 3 * mob.atk.',
             '42 + weight m.broodPolicy 3 * mob.atk + clearValue m z c tc mob.')
        policy.write_text(policy.read_text()+(ROOT/'design/ecologytactics.fpr').read_text())
    if counterfactual:
        edit(work/'board.fpr','{ hq = hqMax, stock = 0,','{ onlyApex=0,hq = hqMax, stock = 0,')
        edit(work/'hive.fpr','and apex u.id and','and apex u.id and (p.onlyApex==0 or p.onlyApex==u.id) and')
        edit(p,'    a=Sys.arena (fn _ -> if level==3 then S.choose V.score 2 2 m s mem k else G.choose D.trainedWeights (F.observe m s));',
             '    choose=fn state -> Sys.arena (fn _ -> if level==3 then S.choose V.score 2 2 state s mem k else G.choose D.trainedWeights (F.observe state s)); original=choose m;')
        edit(p,'    _=if audit then auditAction m s a else Unit;','''
    (v1,v2,v3,v4,damage,lostMut,mask,whoLed)=stats;
    owner=B.sideOf m s;
    lock=case original of M.AEvolve _ z c bit ->
      target=B.slotOf owner z c; flag=apexFlag target.id;
      mask>0 and flag>0 and (mask/flag)%2==0
      | other -> False;
    lockedId=if mask==1 then 93 else if mask==2 then 94 else 95;
    state=if lock then B.setSide m s {owner | onlyApex=lockedId} else m;
    a=if lock then choose state else original;
    _=if lock then print "lock {s} {m.tno} {lockedId}" else Unit;
    _=if audit then auditAction state s a else Unit;''')
        edit(p,'next=F.resolve m s a;','next=F.resolve state s a;')
    exe=work/'env-arena'
    subprocess.run(['fpr','build',p,'-o',exe],env=dict(os.environ,XDG_CACHE_HOME=str(work/'cache')),check=True)
    return exe

def test(exe,level,n,split=824000,names=None,half_bank=False,output_prefix="",hive_only=False):
    policy=json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    rows=[]
    pairings = [(f,4) for f in range(4)] if hive_only else list(combinations(range(5),2))
    with ThreadPoolExecutor(6) as pool:
        for name in names or CURVES:
            curve=CURVES[name]
            jobs=[(exe,level,[*policy,*curve],deal(split+i,*pair,swap),2,1,1)
                  for i,pair,swap in product(range(n),pairings,range(2))]
            for row in pool.map(match,jobs):
                row['env_curve']=name
                rows.append(row)
    prefix='env-progression' if split==824000 else f'env-confirm-{split}'
    if half_bank:
        prefix='raid-half-'+prefix
    csvout(f'{output_prefix}{prefix}-level-{level}.csv',rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path);p.add_argument('--blocks',type=int,default=12)
    p.add_argument('--binary',type=Path);p.add_argument('--seed',type=int,default=824000)
    p.add_argument('--curves',nargs='+',choices=list(CURVES))
    p.add_argument('--train-actions',action='store_true',help='Accept a Hiveform action genome after the 30 deck slots')
    raid = p.add_mutually_exclusive_group()
    raid.add_argument('--half-bank',action='store_true',help='Build with exact half-weight banked supply for raid targeting')
    raid.add_argument('--bank-divisor',type=int,choices=(4,8),help='Give stock one quarter or one eighth weight in staged raid targeting')
    p.add_argument('--output-prefix',default='',help='Label results from a different rules revision')
    p.add_argument('--card-trial',choices=('brood-income','spitter-cost','mother-arrival','pool-respawn'),
                   help='Change one card in a private build and play only Hiveform pairings')
    args=p.parse_args()
    if args.card_trial and args.binary:
        p.error('A card trial requires a fresh private build')
    prefix = args.output_prefix
    if args.card_trial:
        prefix += args.card_trial + '-'
    if args.bank_divisor:
        prefix += f'raid-bank-{args.bank_divisor}-'
    with tempfile.TemporaryDirectory() as d:
        exe=args.binary or build(args.work or Path(d),args.half_bank,args.train_actions,bank_divisor=args.bank_divisor,card_trial=args.card_trial)
        for level in (2,3):
            test(exe,level,args.blocks,args.seed,args.curves,args.half_bank,prefix,hive_only=bool(args.card_trial))
