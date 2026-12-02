"""Reproduce the faction draw study with Python, matplotlib and fpr on PATH."""
import csv
import json
import math
import os
import random
import subprocess
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "evidence/draws-v1"
N = 20000
FACTIONS = ["Republic VI", "Southern Empire", "Automaton Network", "Human Continuity Project"]
COLORS = ["#1e658c", "#ad4a38", "#357855", "#765090"]


def shuffle(seed, deck):
    left, drawn = list(deck), []
    while left:
        seed = (1103515245 * seed + 12345) % (2**31)
        drawn.append(left.pop(seed % len(left)))
    return drawn[::-1]


def catalogue():
    output = subprocess.check_output(
        ["fpr", "run", "design/drawprobe.fpr"], cwd=ROOT, text=True,
        env=dict(os.environ, FPR_PATH=str(ROOT / "src")),
    )
    decks, cards = {}, {}
    for line in output.splitlines():
        tag, key, raw = line.split(" ", 2)
        key, values = int(key), json.loads(raw)
        if tag == "deck":
            deck = decks[key] = values
        elif tag == "card":
            cards[key] = values
        elif tag == "check":
            assert shuffle(key, deck) == values
        else:
            raise ValueError(line)
    return decks, cards


def write(name, rows):
    with (OUT / name).open("w") as stream:
        writer = csv.DictWriter(stream, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    decks, cards = catalogue()
    # Disjoint seeds sampled once and reused across factions and both seats.
    seeds = random.Random(20261203).sample(range(2**31), N)
    series, openings = [], []
    tests = {
        "Cheap attacker": lambda cost, atk, gen, kind, heavy: cost <= 2 and atk > 0,
        "Supply generator": lambda cost, atk, gen, kind, heavy: gen > 0,
        "Ground heavy": lambda cost, atk, gen, kind, heavy: heavy,
        "Five-supply card": lambda cost, atk, gen, kind, heavy: cost == 5,
    }
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True, sharey=True)
    for f, deck in decks.items():
        groups = {label: {i for i in deck if test(*cards[i])} for label, test in tests.items()}
        first = {label: Counter() for label in groups}
        opening = Counter()
        choices = []
        for stock in (2, 3):
            legal = {i for i in deck if cards[i][0] - int(cards[i][3] != 1) <= stock}
            attack = {i for i in deck if cards[i][0] <= stock and cards[i][1] > 0}
            income = legal & groups["Supply generator"]
            choices.append(dict(any_call=legal, attack_up=attack, income=income))
        for seed in seeds:
            order = shuffle(seed, deck)
            for label, group in groups.items():
                first[label][next(j for j, i in enumerate(order, 1) if i in group)] += 1
            hand = set(order[:6])
            for seat, options in enumerate(choices):
                available = {key: bool(hand & ids) for key, ids in options.items()}
                available["both_options"] = available["attack_up"] and available["income"]
                for key, yes in available.items():
                    opening[seat, key] += yes
        def chance(ids):
            missing = sum(i not in ids for i in deck)
            return 1 - math.comb(missing, 6) / math.comb(len(deck), 6)
        for seat, options in enumerate(choices):
            uniform = {k: chance(ids) for k, ids in options.items()}
            uniform["both_options"] = (uniform["attack_up"] + uniform["income"]
                - chance(options["attack_up"] | options["income"]))
            openings.append(dict(faction=FACTIONS[f], seat=seat+1, deals=N,
                                 **{k: opening[seat,k]/N for k in uniform},
                                 **{"uniform_"+k: v for k,v in uniform.items()}))
        for ax, (label, group) in zip(axes.flat, groups.items()):
            copies = sum(i in group for i in deck)
            live, fair = [], []
            for turn in range(11):
                n = 5 + turn
                observed = sum(count for j, count in first[label].items() if j <= n) / N
                uniform = 1 - math.comb(len(deck)-copies,n) / math.comb(len(deck),n)
                series.append(dict(faction=FACTIONS[f], metric=label, turn=turn, cards_seen=n,
                                   copies=copies, deck=len(deck), deals=N, live=observed, uniform=uniform))
                live.append(observed)
                fair.append(uniform)
            ax.plot(range(11), live, color=COLORS[f], label=FACTIONS[f], lw=2)
            ax.plot(range(11), fair, color=COLORS[f], ls=":", lw=1.6)
            ax.set_title(label, loc="left")
    OUT.mkdir(parents=True, exist_ok=True)
    write("draws.csv", series)
    write("opening.csv", openings)
    for ax in axes.flat:
        ax.grid(axis="y", alpha=.2)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.set_ylim(0,1.03)
        ax.set_xticks(range(0,11,2))
    for ax in axes[-1]:
        ax.set_xlabel("Own turn (0 = five-card opening hand)")
    fig.suptitle("Chance of having seen at least one matching card", fontsize=19)
    fig.text(.5,.925,"Solid = current shuffle, 20,000 matched seeds per faction    ·    Dotted = exact uniform draw from the same deck",ha="center")
    fig.legend(*axes[0,0].get_legend_handles_labels(), loc="lower center", ncols=4, frameon=False)
    fig.tight_layout(rect=(0,.055,1,.91))
    fig.savefig(OUT/"draw-curves.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
