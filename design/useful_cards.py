"""Card opportunity audit under current draws, with two private arrival-effect trials."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
from drawmatches import build
from draws import catalogue, ROOT, FACTIONS
from experiment import write_csv

OUT = ROOT / "evidence/card-opportunities-v1"
START, BLOCKS = 185000, 128
NAMES = {int(r["id"]): r["name"] for r in csv.DictReader(
    (ROOT / "evidence/air-wing-v1/catalogue.csv").open())}


def change(path, old, new):
    s = path.read_text()
    assert s.count(old) == 1, old
    path.write_text(s.replace(old,new))


def configure(work, profile):
    shutil.copy(ROOT / "training/fullfeatures.fpr",work)
    rules = work / "rules.fpr"
    effect = profile.split("_")[0]
    if profile.endswith("_aware"):
        # Use the live healing valuation of 8 points per HP. The unused ward is worth at most one HP.
        value = ("if Cd.cId cd == 53 and z == 1 then 8 * L.count (fn t -> Bd.alive t and Bd.uSoft t == 0 and t.hp < Bd.uMax t) m.en.fwd else 0"
                 if effect=="wing" else
                 "if Cd.cId cd == 62 and m.en.ward == 0 and not (L.any (fn t -> Bd.alive t and t.hp < Bd.uMax t) (m.en.fwd + m.en.rear)) then 8 else 0")
        change(work/"actionpolicy.fpr","  weight g 0 + weight g 1 * Cd.cAtk cd",
               "  arrival = "+value+";\n  arrival + weight g 0 + weight g 1 * Cd.cAtk cd")
    if effect == "wing":
        # Face-up arrival repairs each damaged hard forward ally by one.
        change(rules, "  if z == 1 then watchFront deployed", """  arrived = if u.id == 53 and u.down == 0 then
    L.fold (fn state col -> t = Bd.slotOf (Bd.sideOf state s) 1 col;
      if Bd.alive t and Bd.uSoft t == 0 and t.hp < Bd.uMax t then
        _ = print "benefit wing"; healUnit state s 1 col 1 else state) deployed [0,1,2,3,4]
    else deployed;
  if z == 1 then watchFront arrived""")
    if effect == "ward":
        change(work/"board.fpr","{ hq = hqMax, stock = 0","{ ward = 0, hq = hqMax, stock = 0")
        change(rules,"  p2 = Bd.setSlot { p | stock","""  healthy = not (L.any (fn t -> Bd.alive t and t.hp < Bd.uMax t) (p.fwd + p.rear));
  guarded = if u.id == 62 and healthy then {p | ward=1} else p;
  p2 = Bd.setSlot { guarded | stock""")
        change(rules,"  dmg2 = Int.max 1 (dmg - arm);","""  incoming = Int.max 1 (dmg - arm);
  dmg2 = incoming - p.ward;
  _ = if p.ward > 0 then print "benefit ward" else Unit;""")
        change(rules,"(Bd.setSide m1 s (Bd.setSlot p z c u2))","(Bd.setSide m1 s (Bd.setSlot {p | ward=0} z c u2))")
        change(rules,"  p1 = { p | fwd = readyRow","  p1 = { p | ward=0, fwd = readyRow")


def run(binary, start):
    result = []
    lines = subprocess.check_output([binary,"supply",str(start),"4","all"],text=True)
    for line in lines.splitlines():
        tag,data = line.split(" ",1)
        if tag == "game":
            seed,a,b,hands = data.split(" ",3)
            fac = list(map(int,(a,b)))
            states = [dict(drawn=set(json.loads(h)),afford=set(),legal=set(),calls=[],passes={},turn=0,
                           opening=set(),follow=set()) for h in hands.split("~")]
            benefit = 0
        elif tag == "turn":
            turn,s,draw = data.split(" ",2)
            turn,seat = int(turn),int(s)
            st = states[seat]
            st["turn"] = turn
            st["drawn"].update(json.loads(draw))
        elif tag == "benefit":
            benefit += 1
        elif tag == "choice":
            legal,cash,action,id_text = data.split("~")
            legal,cash,action = map(json.loads,(legal,cash,action))
            ident,kind = int(id_text),action[0]
            called = ident if kind==1 else -1
            st["afford"].update(cash)
            st["legal"].update(legal)
            if turn == 1:
                st["opening"].update(legal)
            if turn == 2:
                st["follow"].update(legal)
            for card in legal:
                if card!=called and card not in st["passes"]:
                    st["passes"][card] = (turn,len(st["calls"]),called,kind)
            if called>=0:
                st["calls"].append((turn,called))
        elif tag == "end":
            winner,rounds,*_ = map(int,data.split())
            for seat,st in enumerate(states):
                st.update(seed=int(seed),f=fac[seat],opp=fac[1-seat],seat=seat+1,
                          score=.5 if not winner else int(winner==seat+1),rounds=rounds,benefit=benefit)
                result.append(st)
    assert len(result)==96
    return result


def card_audit(rows):
    counts = defaultdict(Counter)
    choices = defaultdict(Counter)
    for st in rows:
        called = {i for t,i in st["calls"]}
        for card in st["drawn"]:
            c = counts[card]
            c["drawn"]+=1
            c["affordable"]+=card in st["afford"]
            c["legal"]+=card in st["legal"]
            c["deployed"]+=card in called
            if card not in st["passes"]:
                continue
            t,index,other,kind = st["passes"][card]
            c["passed"]+=1
            choices[card][NAMES[other] if kind==1 else ACTIONS[kind]]+=1
            later = next((n-t for n,i in st["calls"][index:] if i==card),None)
            if later is not None:
                c["same_turn" if later==0 else "next_two" if later<=2 else "later"]+=1
            else:
                c["unplayed_at_end"]+=1
                if st["turn"]<t+2:
                    c["ended_before_two_more_turns"]+=1
    fields="drawn affordable legal deployed passed same_turn next_two later unplayed_at_end ended_before_two_more_turns".split()
    write_csv(OUT/"cards.csv",[dict(faction=FACTIONS[i//20],card=NAMES[i],**{k:c[k] for k in fields}) for i,c in sorted(counts.items())])
    write_csv(OUT/"chosen-instead.csv",[dict(card=NAMES[i],chosen=k,count=n) for i,alts in sorted(choices.items()) for k,n in alts.most_common()])
    assert set(counts)==set(NAMES)
    assert all(c["passed"]==sum(c[k] for k in ("same_turn","next_two","later","unplayed_at_end")) for c in counts.values())


ACTIONS = {0:"End turn",2:"Advance",3:"Retreat",4:"Attack",5:"Charge",6:"Fire",7:"Overwatch",
           8:"Use ability",9:"Move",10:"Recall",11:"Flip"}


def empire(rows,cards):
    def complements(a,b):
        # Economy plus an attacker, or Commissar paired with another attacking unit.
        return ((cards[a][2]>0 and cards[b][1]>0) or (cards[b][2]>0 and cards[a][1]>0)
                or (29 in (a,b) and a!=b and min(cards[a][1],cards[b][1])>0))
    result=[]
    for seat in (1,2):
        rr=[r for r in rows if r["f"]==1 and r["seat"]==seat]
        eligible=taken=0
        for r in rr:
            first=[i for n,i in r["calls"] if n==1]
            eligible+=any(complements(a,b) for a in first for b in r["follow"])
            taken+=any(complements(a,b) for a in first for n,b in r["calls"] if n==2)
        result.append(dict(seat=seat,games=len(rr),legal_followup=eligible,played_followup=taken))
    write_csv(OUT/"empire.csv",result)


def main():
    _,cards=catalogue()
    OUT.mkdir(exist_ok=True)
    outputs={}
    for profile in ("live","wing","ward","wing_aware","ward_aware"):
        with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
            w=Path(tmp)
            build(w,lambda p:configure(p,profile),"openingprobe")
            outputs[profile]=[r for group in pool.map(lambda k:run(w/"openingprobe",k),
                                range(START,START+BLOCKS,4)) for r in group]
            print(profile,"complete",flush=True)
    live=outputs["live"]
    card_audit(live)
    empire(live,cards)
    results=[]
    sample=np.random.default_rng(81).integers(BLOCKS,size=(2000,BLOCKS))
    for profile,card in [("wing",53),("ward",62),("wing_aware",53),("ward_aware",62)]:
        a,b=[],[]
        for x,y in zip(live,outputs[profile],strict=True):
            assert all(x[k]==y[k] for k in ("seed","f","opp","seat"))
            if card//20 not in (x["f"],x["opp"]):
                assert x==y
            if x["f"]==card//20:
                for target,st in [(a,x),(b,y)]:
                    target.append([st["score"],any(i==card for t,i in st["calls"]),st["benefit"]>0,st["benefit"]])
        base,test=np.array(a),np.array(b)
        for j,name in enumerate(["win_score","card_deployed","benefit_in_match","benefit_points"]):
            diff=(test[:,j]-base[:,j]).reshape(BLOCKS,-1).mean(axis=1)
            lo,hi=np.quantile(diff[sample].mean(axis=1),[.025,.975])
            results.append(dict(variant=profile,metric=name,games=len(a),base=base[:,j].mean(),trial=test[:,j].mean(),delta=diff.mean(),low=lo,high=hi))
    write_csv(OUT/"trials.csv",results)
    from opportunity_plot import plot
    plot(OUT)


if __name__=="__main__":
    main()
