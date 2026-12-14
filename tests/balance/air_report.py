"""Check pairing and summarize native air-study CSVs. Python standard library only."""
import csv
from pathlib import Path
from statistics import mean

DIR = Path(__file__).resolve().parents[2] / "evidence/air-ii"
KEY = ("level", "tier", "seed", "first", "second")


def load(name):
    rows = {}
    with (DIR / (name + "-study.csv")).open() as f:
        for record in csv.DictReader(f):
            r = {k: int(v) for k, v in record.items()}
            key = tuple(r[k] for k in KEY)
            if key in rows or r["winner"] not in (1, 2):
                raise ValueError(f"invalid result {key}")
            rows[key] = r
    expected = {(level, tier, seed, x, y)
                for level in (1, 2, 3) for tier in range(4)
                for seed in range(1 if level == 3 else 8)
                for x in range(6) for y in range(6)
                if x != y and (level < 3 or (x-y) % 6 in (1, 5))}
    if rows.keys() != expected:
        raise ValueError(f"{name}: unmatched schedule")
    return rows


def summarize(name, label, rows):
    def total(k):
        return sum(r[k] for r in rows)
    wins = [sum(r["winner"] == seat for r in rows
                for seat, side in enumerate(("first", "second"), 1) if r[side] == f)
            for f in range(6)]
    return [name, label, len(rows), sum(r["winner"] == 1 for r in rows),
            round(mean(r["round"] for r in rows), 2), max(r["round"] for r in rows),
            *(total(k) for k in ("air_calls", "sorties", "rear_strikes", "cancelled",
                                 "aa", "counters", "watch_orders", "counter_orders")),
            round(total("decision_us") / total("actions"), 1), max(r["max_us"] for r in rows),
            *wins]


if __name__ == "__main__":
    studies = {name: load(name) for name in ("control", "candidate", "final")}
    with (DIR / "summary.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow("arm,group,games,first_wins,mean_round,max_round,calls,sorties,rear,cancelled,aa,counters,watch_orders,counter_orders,mean_us,max_us,rep,emp,net,hcp,hive,ner".split(","))
        for name, matches in studies.items():
            all_rows = list(matches.values())
            fast = [r for r in all_rows if r["level"] <= 2]
            writer.writerow(summarize(name, "levels1-2", fast))
            for level in (1, 2, 3):
                writer.writerow(summarize(name, f"level{level}", [r for r in all_rows if r["level"] == level]))
            for tier in range(4):
                writer.writerow(summarize(name, f"tier{tier}", [r for r in fast if r["tier"] == tier]))

    with (DIR / "paired.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["arm", "level", "tier", "games", "first_to_second", "second_to_first",
                         "mean_air_alive", "mean_support_alive", "mean_income", "mean_spent",
                         "mean_env", "mean_winner_hp", "games_over_30", "p95_match_mean_us"])
        for name, matches in studies.items():
            for level in (1, 2, 3):
                for tier in range(4):
                    pairs = [(studies["control"][k], r) for k, r in matches.items()
                             if k[:2] == (level, tier)]
                    rows = [r for _, r in pairs]
                    latency = sorted(r["decision_us"] / r["actions"] for r in rows)
                    writer.writerow([name, level, tier, len(rows),
                                     *(sum(a["winner"] == w and b["winner"] != w for a, b in pairs)
                                       for w in (1, 2)),
                                     *(round(mean(r[k] for r in rows), 3)
                                       for k in ("air_alive", "support_alive", "income", "spent", "env")),
                                     round(mean(r["hq" + str(r["winner"])] for r in rows), 3),
                                     sum(r["round"] > 30 for r in rows),
                                     round(latency[(95 * len(rows) - 1) // 100], 2)])
