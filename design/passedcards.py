"""Compare the first skipped deployment per selected card with normal live play."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import random
from statistics import median
import subprocess
import tempfile

from experiment import build_native, stage_sources, write_csv
from opening import CARDS, run, usage

FIRST_SEED = 985000
DEALS = 256
ACTIONS = [
    "end",
    "call",
    "advance",
    "retreat",
    "attack",
    "charge",
    "fire",
    "overwatch",
    "ability",
    "move",
    "recall",
    "flip",
]


def inspect(binary, outcomes, mode):
    output = subprocess.check_output([binary, str(FIRST_SEED), str(DEALS), mode], text=True)
    seen = set()
    rows = []
    for line in output.splitlines():
        tag, data = line.split(" ", 1)
        if tag == "game":
            key = tuple(map(int, data.split()))
            assert key in outcomes and key not in seen
            seen.add(key)
            seed, near, far = key
            skipped = {}
            called = set()
        elif tag == "skip":
            *numbers, action = data.split(" ", 9)
            card, seat, turn, stock, row, priority, chosen, other, forced = map(
                int, numbers
            )
            assert card not in skipped and chosen >= priority
            skipped[card] = len(rows)
            kind = ACTIONS[json.loads(action)[0]]
            pick = CARDS[other]["name"] if kind == "call" else kind
            rows.append(
                dict(
                    seed=seed,
                    near=near,
                    far=far,
                    card=card,
                    seat=seat,
                    round=turn,
                    stock=stock,
                    row=row,
                    card_score=priority,
                    chosen_score=chosen,
                    chosen_action=kind,
                    chosen_card_or_action=pick,
                    called_before=int(card in called),
                    called_later=0,
                    called_later_same_round=0,
                    ordinary_winner=outcomes[key],
                    forced_winner=forced,
                )
            )
        elif tag == "call":
            card, turn = map(int, data.split())
            called.add(card)
            if card in skipped:
                entry = rows[skipped[card]]
                entry["called_later"] = 1
                if entry["round"] == turn:
                    entry["called_later_same_round"] = 1
        elif tag == "end":
            assert int(data) == outcomes[key]
        else:
            raise ValueError(line)
    assert seen == set(outcomes)
    return rows


def score(winner, seat):
    return 0.5 if winner == 0 else int(winner == seat + 1)


def summary(rows):
    result = []
    for card in sorted({r["card"] for r in rows}):
        samples = [r for r in rows if r["card"] == card]
        pairs = defaultdict(list)
        for r in samples:
            pairs[r["seed"]].append(
                score(r["forced_winner"], r["seat"])
                - score(r["ordinary_winner"], r["seat"])
            )
        clusters = [
            (sum(pairs[s]), len(pairs[s]))
            for s in range(FIRST_SEED, FIRST_SEED + DEALS)
        ]
        rng = random.Random(3107)
        bootstrap = []
        for _ in range(2000):
            draw = rng.choices(clusters, k=DEALS)
            bootstrap.append(100 * sum(x for x, n in draw) / sum(n for x, n in draw))
        bootstrap.sort()
        diffs = [d for group in pairs.values() for d in group]
        picks = Counter(r["chosen_card_or_action"] for r in samples)
        result.append(
            dict(
                card=card,
                name=CARDS[card]["name"],
                skipped_games=len(samples),
                median_round=median(r["round"] for r in samples),
                best_call_rear=sum(r["row"] == 2 for r in samples),
                called_later=sum(r["called_later"] for r in samples),
                later_same_round=sum(r["called_later_same_round"] for r in samples),
                never_called=sum(
                    not (r["called_before"] or r["called_later"]) for r in samples
                ),
                ties=sum(r["chosen_score"] == r["card_score"] for r in samples),
                chosen_end=sum(r["chosen_action"] == "end" for r in samples),
                most_common_choice=picks.most_common(1)[0][0],
                choice_count=picks.most_common(1)[0][1],
                gained_wins=sum(d > 0 for d in diffs),
                lost_wins=sum(d < 0 for d in diffs),
                delta_pp=round(100 * sum(diffs) / len(diffs), 2),
                low95=round(bootstrap[49], 2),
                high95=round(bootstrap[1949], 2),
            )
        )
    return result


def study(out):
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage_sources(work)
        build_native(work, "openingprobe")
        games = run(work / "openingprobe", "supply", FIRST_SEED, DEALS, "all")
        build_native(work, "passedcards")
        outcomes = {(seed, a, b): w for seed, a, b, w, _, _ in games}
        for mode, prefix in [("first", ""), ("end", "end-turn-")]:
            rows = inspect(work / "passedcards", outcomes, mode)
            write_csv(out / (prefix + "first-skips.csv"), rows)
            write_csv(out / (prefix + "forced-call-results.csv"), summary(rows))
    write_csv(out / "usage.csv", usage(games))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    study(parser.parse_args().out)
