"""Matched opening and card-usage study with the live generalist in both seats."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import random
from statistics import mean, median
import subprocess
import tempfile

from experiment import build_native, stage_sources, write_csv, GAME

COLUMNS = (
    "drawn",
    "affordable",
    "legal",
    "deployed",
    "acted",
    "attacked",
    "ability",
    "present",
)
CARDS = {
    int(r["id"]): r
    for r in csv.DictReader(
        (GAME / "evidence/faction-design-v1/card-credit-audit.csv").open()
    )
    if r["profile"] == "common"
}
HEAVY = {i for i, r in CARDS.items() if r["supply"] == "5" and r["kind"] == "0"}


def side():
    return {k: set() for k in COLUMNS} | dict(
        heavy=0, calls=Counter(), hqhit=0, boards={}
    )


def parse(stream):
    games = []
    for line in stream:
        tag, data = line.rstrip().split(" ", 1)
        if tag == "game":
            seed, a, b, hands = data.split(" ", 3)
            states = [side(), side()]
            for st, hand in zip(states, hands.split("~")):
                st["drawn"].update(json.loads(hand))
        elif tag == "turn":
            n, s, draw = data.split(" ", 2)
            turn, seat = int(n), int(s)
            st = states[seat]
            st["drawn"].update(json.loads(draw))
        elif tag == "choice":
            legal, cash, action, card = data.split("~")
            st["legal"].update(json.loads(legal))
            st["affordable"].update(json.loads(cash))
            k = json.loads(action)[0]
            i = int(card)
            if k == 1:
                st["deployed"].add(i)
                st["calls"][i] += 1
            elif k:
                st["acted"].add(i)
                if k in (4, 6):
                    st["attacked"].add(i)
                if k == 8:
                    st["ability"].add(i)
                if i in HEAVY and not st["heavy"]:
                    st["heavy"] = turn
        elif tag == "board":
            hp, enemy, stock, gen, boards = data.split(" ", 4)
            own, op = map(json.loads, boards.split("~"))
            st["present"].update(own)
            st["boards"][turn] = (
                int(hp),
                int(enemy),
                len(own),
                len(op),
                int(stock),
                int(gen),
            )
        elif tag == "end":
            winner, duration, states[0]["hqhit"], states[1]["hqhit"] = map(
                int, data.split()
            )
            games.append((int(seed), int(a), int(b), winner, duration, states))
        else:
            raise ValueError(tag)
    if not games:
        raise ValueError("empty schedule")
    return games


def ledger(games):
    rows = []
    for seed, a, b, winner, duration, states in games:
        for seat, state in enumerate(states):
            score = 0.5 if not winner else int(winner == seat + 1)
            rows.append(
                dict(
                    seed=seed,
                    near=a,
                    far=b,
                    seat=seat,
                    faction=[a, b][seat],
                    opponent=[b, a][seat],
                    score=score,
                    rounds=duration,
                    first_heavy=state["heavy"],
                    first_hq=state["hqhit"],
                )
            )
    return rows


def usage(games):
    rows = []
    for i, card in CARDS.items():
        samples = [
            s
            for _, a, b, _, _, states in games
            for fac, s in zip([a, b], states)
            if fac == i // 20
        ]
        if not samples:
            continue
        count = {key: sum(i in s[key] for s in samples) for key in COLUMNS}
        assert (
            count["acted"]
            <= count["deployed"]
            <= count["legal"]
            <= count["affordable"]
            <= count["drawn"]
        )
        rows.append(
            dict(
                id=i,
                name=card["name"],
                faction=card["faction"],
                supply=card["supply"],
                kind=card["kind"],
                copies=card["copies"],
                eligible_games=len(samples),
                **count,
                calls=sum(s["calls"][i] for s in samples),
            )
        )
    return rows


def describe(games):
    rows = ledger(games)
    heavy = [r["first_heavy"] for r in rows if r["first_heavy"]]
    return dict(
        games=len(games),
        first_seat=mean(r["score"] for r in rows if r["seat"] == 0),
        median_rounds=median(r["rounds"] for r in rows),
        heavy_act_rate=len(heavy) / len(rows),
        median_first_heavy_act=median(heavy) if heavy else None,
    )


def paired(base, test, faction=None):
    groups = defaultdict(list)
    for x, y in zip(ledger(base), ledger(test), strict=True):
        assert all(x[k] == y[k] for k in ("seed", "near", "far", "seat"))
        if x["seat"] == 0 if faction is None else x["faction"] == faction:
            groups[x["seed"]].append(y["score"] - x["score"])
    values = [mean(xs) for xs in groups.values()]
    rng = random.Random(95)
    sims = sorted(mean(rng.choices(values, k=len(values))) for _ in range(2000))
    return [mean(values), sims[49], sims[1949]]


def matchup(games):
    buckets = defaultdict(list)
    for _, a, b, winner, _, states in games:
        if {a, b} != {0, 3}:
            continue
        s = int(b == 0)
        for n, row in states[s]["boards"].items():
            buckets[n, winner == s + 1].append(row)
    return [
        dict(
            round=n,
            republic_won=won,
            observed=len(rows),
            **{
                k: round(mean(v[j] for v in rows), 2)
                for j, k in enumerate(
                    (
                        "rep_hq",
                        "project_hq",
                        "rep_units",
                        "project_units",
                        "rep_stock",
                        "rep_gen",
                    )
                )
            },
        )
        for (n, won), rows in sorted(buckets.items())
    ]


def run(binary, profile, seed, count, scope):
    with subprocess.Popen(
        [binary, profile, str(seed), str(count), scope],
        stdout=subprocess.PIPE,
        text=True,
    ) as p:
        result = parse(p.stdout)
        if p.wait() or len(result) != count * {"all": 12, "empire": 6}.get(scope, 2):
            raise RuntimeError("incomplete tournament")
    return result


def study(out):
    out.mkdir(parents=True, exist_ok=True)
    scenarios = {}
    ledgers = []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage_sources(work)
        build_native(work, "openingprobe")
        binary = work / "openingprobe"
        for split, seed, deals in [("discovery", 965000, 64), ("holdout", 975000, 256)]:
            names = (
                ["baseline"]
                if split == "discovery"
                else ["baseline", "supply", "card", "recon"]
            )
            for name in names:
                if name == "recon":
                    f = work / "cards.fpr"
                    old = 'Card 9 "Recon Section" 1 1 1 0 0 0 1.'
                    source = f.read_text()
                    assert source.count(old) == 1
                    f.write_text(source.replace(old, old.replace("1 1 1 0", "1 1 2 0")))
                    build_native(work, "openingprobe")
                games = run(binary, name, seed, deals, "all")
                if name == "baseline":
                    base = games
                result = describe(games)
                result["first_seat_delta_95"] = paired(base, games)
                matchup_base = [g for g in base if {g[1], g[2]} == {0, 3}]
                versus = [g for g in games if {g[1], g[2]} == {0, 3}]
                result["republic_project_score"] = mean(
                    r["score"] for r in ledger(versus) if r["faction"] == 0
                )
                result["republic_project_delta_95"] = paired(matchup_base, versus, 0)
                scenarios[split + "-" + name] = result
                write_csv(out / f"{split}-{name}-cards.csv", usage(games))
                write_csv(out / f"{split}-{name}-matchup.csv", matchup(games))
                ledgers.extend(
                    dict(split=split, profile=name, **r) for r in ledger(games)
                )
                print(split, name, result, flush=True)
    import io

    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(ledgers[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(ledgers)
    (out / "matched-games.csv.gz").write_bytes(
        gzip.compress(buf.getvalue().encode(), mtime=0)
    )
    (out / "summary.json").write_text(json.dumps(scenarios, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    study(parser.parse_args().out)
