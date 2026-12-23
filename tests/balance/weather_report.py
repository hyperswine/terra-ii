"""Validate paired Terra II ENV trials and render a compact result ledger."""
import argparse
import csv
import itertools
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "evidence/weather-v1"
NAMES = ["Original", "Proposed", "Moderate", "Aggressive", "Proposed+", "Moderate+", "Aggressive+"]
FACTIONS = ["Republic", "Empire", "Network", "HCP", "Hiveform", "NER"]
LENGTHS = ["Standard", "Extended I", "Extended II", "Extended III"]
KEY = "tier deal first second".split()
CONFIG = "weather pressure seat candidate".split()


def read(path):
    with path.open() as f:
        return [{k: int(v) for k, v in r.items()} for r in csv.DictReader(f)]


def key(row):
    return tuple(row[k] for k in KEY)


def compare_repeat(directory):
    # Elapsed time and worst action latency depend on the host and system load.
    def deterministic(path):
        for row in read(path):
            del row["us"], row["peakUs"]
            yield row

    for name in ("curves.csv", "ecology.csv", "train.csv", "test.csv"):
        for line, (first, second) in enumerate(itertools.zip_longest(
                deterministic(DATA / name), deterministic(directory / name)), start=2):
            if first != second:
                raise ValueError(f"non-reproducible result in {name} at line {line}")


def batches(name, deals, arms):
    expected = {(t, d, x, y) for t in range(4) for d in deals
                for x, y in itertools.permutations(range(6), 2)}
    groups = {a: {} for a in arms}
    for r in read(DATA / (name + ".csv")):
        group = groups[tuple(r[k] for k in CONFIG)]
        if key(r) in group or r["winner"] not in (1, 2) or not 0 < r["actions"] <= 801:
            raise ValueError(f"{name} duplicate or unfinished match {key(r)}")
        group[key(r)] = r
    for arm, group in groups.items():
        if group.keys() != expected:
            raise ValueError(f"{name} incomplete arm {arm}")
    return groups


def total(rows, field):
    return sum(r[field] for r in rows)


def changed(group, baseline):
    return sum(r["winner"] != baseline[k]["winner"] for k, r in group.items())


def wins(rows, seat):
    return sum(r["winner"] == seat(r) + 1 for r in rows)


def report():
    curves = batches("curves", range(500, 508), [(w, 0, 2, 0) for w in range(7)])
    base = curves[0, 0, 2, 0]
    published = [r for r in read(ROOT / "evidence/doctrine-v1/final.csv")
                 if r["arm"] == 5 and r["level"] == 2]
    if len(published) != len(base) or any(
        r[k] != base[key(r)][k] for r in published for k in ("winner", "round", "actions", "env")
    ):
        raise ValueError("original rules differ from the published controller")
    variants = batches("ecology", range(500, 508), [(5, p, 2, 0) for p in (1, 2)])
    print("# ENV v1 paired results\n")
    print("Each row covers 960 matches. Changes count winner flips from Original for weather "
          "or from Moderate+ for ecology. GEN and ATK count matches affected. "
          "Hits count matches and individual damage packets. Time covers action selection.\n")
    print("| Rules | Rounds | First wins | Changes | GEN | ATK | Hits | Spawns | Raid HQ | µs/action |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    arms = list(zip(NAMES + ["Stronger raids", "More raids"], [*curves.values(), *variants.values()]))
    for i, (name, group) in enumerate(arms):
        rows = group.values()
        gen, atk, hits = [sum(r[k] > 0 for r in rows) for k in ("genLost", "weakened", "hits")]
        reference = base if i < 7 else curves[5, 0, 2, 0]
        print(f"| {name} | {total(rows,'round')/len(rows):.2f} | {wins(rows,lambda r: 0)} "
              f"| {changed(group,reference)} | {gen} | {atk} | {hits} / {total(rows,'hits')} "
              f"| {total(rows,'spawns')} | {total(rows,'raidHQ')} | {total(rows,'us')/total(rows,'actions'):.1f} |")
    print("\n## Phase duration and impact\n")
    print("240 games per length. Starts count individual owner turns. Severe includes critical. "
          "Both counts require hazardous weather. ATK counts weakened unit observations at turn start.\n")
    print("| Rules | Length | Rounds | First wins | Starts | UV | Cold | Severe | Critical | GEN lost | ATK | Hits |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for name, group in arms:
        for t, label in enumerate(LENGTHS):
            rows = [r for r in group.values() if r["tier"] == t]
            data = " | ".join(str(total(rows, k)) for k in "starts uv cold severe critical genLost weakened hits".split())
            print(f"| {name} | {label} | {total(rows,'round')/len(rows):.2f} | {wins(rows,lambda r: 0)} | {data} |")
    print("\n## Faction wins out of 320\n")
    print("| Rules | " + " | ".join(FACTIONS) + " |\n|---|" + "---:|" * 6)
    for name, group in arms:
        results = [sum(r["first" if r["winner"] == 1 else "second"] == f for r in group.values())
                   for f in range(6)]
        print(f"| {name} | " + " | ".join(map(str, results)) + " |")
    train = batches("train", range(600, 604), [(5, 0, s, i) for s in (0, 1) for i in range(1, 9)])
    scores = {}
    print("\n## Training against frozen Level 2\n")
    print("960 matches per candidate. Candidate 8 is the zero-weight control. "
          "Ties prefer fewer exposure packets across both sides and then fewer active weights.\n")
    print("| Candidate | Wins | Packets |\n|---|---:|---:|")
    for i in range(1, 9):
        rows = [r for s in (0, 1) for r in train[5, 0, s, i].values()]
        score, packets = wins(rows, lambda r: r["seat"]), total(rows, "hits")
        active = {5: 4, 6: 3, 7: 1, 8: 0}.get(i, 5)
        scores[i] = (score, -packets, -active)
        print(f"| {i} | {score} | {packets} |")
    best = max(scores, key=scores.get)
    test = batches("test", range(700, 708), [(5, 0, s, best) for s in (0, 1)])
    a, b = test.values()
    rows = [*a.values(), *b.values()]
    print(f"\n## Held-out candidate {best}\n")
    print(f"{wins(rows,lambda r:r['seat'])} wins in {len(rows)} games. "
          f"The winner changed on {changed(a,b)} of {len(a)} deals when swapping controllers.\n")
    print("| Length | First seat / 240 | Second seat / 240 | Total / 480 |\n|---|---:|---:|---:|")
    for t, label in enumerate(LENGTHS):
        left, right = [wins([r for r in g.values() if r["tier"] == t], lambda r: r["seat"]) for g in (a, b)]
        print(f"| {label} | {left} | {right} | {left+right} |")

    search = batches("search", [700], [(5, 0, s, best) for s in (0, 1)])
    a, b = search.values()
    rows = [*a.values(), *b.values()]
    print("\n## Level 3 search compatibility\n")
    print(f"{wins(rows,lambda r:r['seat'])} wins in {len(rows)} games. "
          f"The winner changed on {changed(a,b)} of {len(a)} deals when swapping controllers. "
          "One seed per ordered matchup and length. Timings include both seats.\n")
    print("| Length | Wins / 60 | Mean ms/action | Slowest ms |\n|---|---:|---:|---:|")
    for t, label in enumerate(LENGTHS):
        subset = [r for r in rows if r["tier"] == t]
        print(f"| {label} | {wins(subset,lambda r:r['seat'])} | "
              f"{total(subset,'us')/total(subset,'actions')/1000:.2f} | "
              f"{max(r['peakUs'] for r in subset)/1000:.2f} |")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", nargs="?", type=Path, default=DATA)
    parser.add_argument("--repeat", type=Path, help="compare four Level 2 CSVs excluding timing")
    args = parser.parse_args()
    DATA = args.data
    if args.repeat:
        compare_repeat(args.repeat)
    report()
