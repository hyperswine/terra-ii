"""Validate the matched matrix before summarizing. No third-party dependencies."""
import csv
import itertools
from pathlib import Path
import statistics as st

OUT = Path(__file__).resolve().parents[2] / "evidence/recreators"
VERBS = "press hoist clock assemble tune ram".split()


def load(name, modes, seeds):
    matrix = {}
    with (OUT / (name + ".csv")).open() as f:
        for row in csv.DictReader(f):
            r = {k: int(v) for k, v in row.items()}
            key = (r.get("mode", 1), r["level"], r["seed"], r["rival"], r["seat"])
            assert key not in matrix, key
            assert r["winner"] in (1, 2) and 0 < r["actions"] <= 801, row
            assert 0 < r["peak"] <= r["us"] and r["full"] <= r["turns"], row
            assert key[0] not in (1, 2) or r["refit"] == 0
            assert key[0] != 1 or not any(r[k] for k in VERBS)
            r["win"] = int(r["winner"] == r["seat"] + 1)
            matrix[key] = r
    expected = {k for k in itertools.product(modes, (2, 3), range(8,16) if name in ("middle","opportunity","default") else range(seeds), range(6), range(2))
                if k[0] - 10 != k[3]}
    assert matrix.keys() == expected, (name, len(matrix), len(expected))
    return matrix


def summarize(name, matrix):
    for mode, level in sorted({key[:2] for key in matrix}):
        games = [r for key, r in matrix.items() if key[:2] == (mode, level)]
        def total(k):
            return sum(r[k] for r in games)
        uses = [sum(r[k] > 0 for r in games) for k in VERBS + ["refit"]]
        abilities = sum(r.get("abilities", sum(r[k] for k in VERBS) + r["refit"]) for r in games)
        yield [name, mode, level, len(games), total("win"), st.median(r["round"] for r in games),
               round(total("full")/total("turns"), 3), round(total("stranded")/total("turns"), 3),
               round(total("spent")/len(games), 2), round(abilities/len(games), 2),
               *uses, round(total("us")/total("actions")/1000, 3),
               max(r["peak"] for r in games)/1000]


def refit(name, matrix):
    for level in (2, 3):
        pairs = [(k, r["win"] - matrix[(2, *k[1:])]["win"])
                 for k, r in matrix.items() if k[:2] == (0, level)]
        # Same seed reused across seats and rivals. Cluster by the eight seeds.
        deltas = [st.mean(d for k, d in pairs if k[2] == seed) for seed in sorted({k[2] for k, _ in pairs})]
        print(name, level, "helped", sum(d > 0 for k, d in pairs), "hurt", sum(d < 0 for k, d in pairs),
              "mean pp", round(100 * st.mean(deltas), 2),
              "approx 95% t half-width", round(236.46 * st.stdev(deltas) / 8**0.5, 2) if st.stdev(deltas) else "no variation")


if __name__ == "__main__":
    data = {"baseline": load("baseline", [1], 8),
            "matches": load("matches", range(5), 8),
            "tuned": load("tuned", [0, 2, 3, 4], 8),
            "middle": load("middle", [0, 2, 3, 4], 8),
            "control": load("control", range(10, 16), 4),
            "default": load("default", [0], 8)}
    probe = load("opportunity", [0], 8)
    for key, r in probe.items():
        original = data["middle"][key]
        for col in original:
            if col not in ("us", "peak"):
                assert r[col] == original[col], (key, col, r[col], original[col])
        for verb in VERBS + ["refit"]:
            assert (r[verb] > 0) <= r["can_" + verb] <= 1
    for level in (2, 3):
        games = [r for r in probe.values() if r["level"] == level]
        print("Legal at least once", level, {verb: sum(r["can_" + verb] for r in games)
                                            for verb in VERBS + ["refit"]})
    for level in (2, 3):
        wins = [0]*6
        for row in data["control"].values():
            if row["level"] == level:
                wins[row["mode"] - 10 if row["win"] else row["rival"]] += 1
        print("Control wins per 80, level", level, wins)
    for name in ("matches", "tuned", "middle"):
        refit(name, data[name])
    with (OUT / "summary.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["run","mode","level","games","wins","median_round","full_fraction",
                    "stranded_per_turn","spent_per_game","abilities_per_game",
                    *VERBS,"refit","mean_ms","peak_ms"])
        for name, matrix in data.items():
            w.writerows(summarize(name, matrix))
