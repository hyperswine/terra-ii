"""Report matched trials with whole-deal block resampling (Python stdlib)."""
from pathlib import Path
import csv
from random import Random
from statistics import mean

ROOT = Path(__file__).resolve().parents[2] / "evidence/doctrine-v1"


def rows(name, count):
    with (ROOT / (name + ".csv")).open() as f:
        data = [list(map(int, row)) for row in list(csv.reader(f))[1:]]
    assert len(data) == count
    return data


def paired(data, score, deal_index):
    blocks = {}
    for a, b in zip(data[::2], data[1::2]):
        assert a[:5] == b[:5] and a[5] == 0 and b[5] in (5, 6)
        blocks.setdefault(a[deal_index], []).append(int(score(b)) - int(score(a)))
    effects = [mean(v) * 100 for v in blocks.values()]
    if len(effects) == 1:
        return "1 deal"
    rng = Random(1213)
    samples = sorted(mean(rng.choices(effects, k=len(effects))) for _ in range(5000))
    return f"{mean(effects):+.2f} pp [{samples[125]:+.2f}, {samples[4874]:+.2f}]"


def main():
    pilot = rows("pilot", 2240)
    for f, arms in enumerate([[1], [2, 6], [4, 7, 8, 9], [3]]):
        print("pilot", f, {a: sum(r[1+r[5]] == f for r in pilot
                                   if r[4] == a and f in r[2:4]) for a in [0, *arms, 5]})
    train = rows("train", 2800)
    held = rows("held", 2560)
    assert not {r[1] for r in train} & {r[1] for r in held}
    print("training", [sum(r[6] == r[4]+1 for r in train if r[5] == k) for k in range(7)])
    for f in [-1, *range(4)]:
        subset = [r for r in held if f == -1 or r[r[4]+2] == f]
        print("held-out", f, [sum(r[6] == r[4]+1 for r in subset if r[5] == k)
                              for k in (0, 6)], paired(subset, lambda r: r[6] == r[4]+1, 1))
    games = rows("final", 2160)
    for level in [2, 3]:
        group = [r for r in games if r[0] == level]
        for arm in [0, 5]:
            part = [r for r in group if r[5] == arm]
            print("level,arm,seat1,rounds", level, arm, sum(r[6] == 1 for r in part),
                  round(mean(r[7] for r in part), 2), "HCP games with metrics",
                  [sum(r[i] > 0 for r in part) for i in range(9, 16)])
        for f in range(6):
            subset = [r for r in group if f in r[3:5]]
            print("faction", f, [sum(r[2+r[6]] == f for r in subset if r[5] == k)
                                 for k in (0, 5)], paired(subset, lambda r: r[2+r[6]] == f, 2))


if __name__ == "__main__":
    main()
