"""Summarise and validate the matched Level 2 reserve trial CSV files."""
import csv
from pathlib import Path
from decimal import Decimal
from statistics import mean

ROOT = Path(__file__).resolve().parents[2] / "evidence"
FACTIONS = ["Republic VI", "Southern Empire", "Automaton Network", "HCP", "Hiveform", "NER"]


def read(filename, column, value):
    rows = {}
    with (ROOT / filename).open() as f:
        for row in csv.DictReader(f):
            if row[column] != value:
                continue
            key = tuple(int(row[k]) for k in ("tier", "deal", "first", "second"))
            assert key not in rows, key
            rows[key] = row
    return rows


def outcome(row):
    return row["winner"], row["round"]


def counts(sides):
    return [sum(r[k+str(i)] == "True" for r, i in sides)
            for k in ("reached", "legal", "called", "fired")]


def report(filename, baseline):
    control = read(filename, "arm", "5")
    trial = read(filename, "arm", "10")
    assert trial.keys() == control.keys() == {
        (length, seed, a, b) for length in range(4) for seed in range(500, 504)
        for a in range(6) for b in range(6) if a != b}
    assert all(outcome(r) == outcome(baseline[k]) for k, r in control.items())
    print(filename, "baseline matched", len(trial))
    print("Faction / reached / legal / called / attacked / control wins / trial wins")
    for f, name in enumerate(FACTIONS):
        seats = [(k, i) for k in trial for i in (0, 1) if k[2+i] == f]
        wins = [sum(int(run[k]["winner"]) == i+1 for k, i in seats) for run in (control, trial)]
        print(name, *counts([(trial[k], i) for k, i in seats]), *wins)
    print("Length / control rounds / trial rounds / reached / legal / called / attacked")
    for tier in range(4):
        keys = [k for k in trial if k[0] == tier]
        rounds = [mean(Decimal(run[k]["round"]) for k in keys) for run in (control, trial)]
        print(tier, *(f"{n:.2f}" for n in rounds), *counts([(trial[k], i) for k in keys for i in (0, 1)]))
    for event in ("called", "fired"):
        print("Games with reserve", event, sum("True" in (r[event+"0"], r[event+"1"]) for r in trial.values()))
    print("Changed winners", sum(trial[k]["winner"] != r["winner"] for k, r in control.items()))


if __name__ == "__main__":
    original = read("weather-v1/curves.csv", "weather", "0")
    for name in ("six-supply", "paired"):
        report(f"reserves-v1/{name}.csv", original)
