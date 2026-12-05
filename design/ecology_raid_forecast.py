"""Calibrate the first-raid recipient forecast and evaluate it on unseen deals."""
import ast
import csv
import json
from statistics import mean

from ecology_study import OUT

FIT_SEEDS = (1285000, 3105000)
TEST_SEED = 3651000


def observations(seed, level):
    path = OUT / f'raid-bank-4-env-confirm-{seed}-level-{level}.csv'
    games = {}
    with path.open() as file:
        for row in csv.DictReader(file):
            key = tuple(int(row[k]) for k in ('near', 'far', 'seed_near', 'seed_far'))
            assert key not in games and int(row['level']) == level
            observation = None
            if row['first_spawn']:
                seat, score, _ = ast.literal_eval(row['first_spawn'])
                observation = ((score + 100000) / 200000, int(row['winner']) == seat)
            games[key] = observation
    assert len(games) == 800
    return games


def forecast(raw, odds_multiplier):
    return odds_multiplier * raw / (1 - raw + odds_multiplier * raw)


def fit(rows):
    # One multiplicative adjustment to the trained value head's forecast odds.
    # Fit the intercept by matching the number of wins in the fitting sample.
    lo, hi = 0.01, 100.0
    wins = sum(won for _, won in rows)
    for _ in range(60):
        mid = (lo + hi) / 2
        if sum(forecast(raw, mid) for raw, _ in rows) < wins:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def metrics(rows, multiplier):
    paired = [(forecast(p, multiplier), won) for p, won in rows]
    return dict(games=len(paired), wins=sum(w for _, w in paired),
                forecast=mean(p for p, _ in paired),
                gap_points=100 * mean(p-w for p, w in paired),
                brier=mean((p-w)**2 for p, w in paired))


def evaluate(level):
    fitting = {}
    for seed in FIT_SEEDS:
        games = observations(seed, level)
        assert fitting.keys().isdisjoint(games)
        fitting.update(games)
    held_out = observations(TEST_SEED, level)
    assert held_out.keys().isdisjoint(fitting)
    train = [x for x in fitting.values() if x is not None]
    test = [x for x in held_out.values() if x is not None]
    # Only Level 3 missed the target in the decision block.
    multiplier = fit(train) if level == 3 else 1.0
    return dict(odds_multiplier=multiplier, fit=metrics(train, 1),
                held_out_raw=metrics(test, 1), held_out_adjusted=metrics(test, multiplier))


if __name__ == '__main__':
    results = dict(fit_seeds=FIT_SEEDS, test_seed=TEST_SEED,
                   levels={level:evaluate(level) for level in (2, 3)})
    (OUT/'first-raid-forecast.json').write_text(json.dumps(results, indent=2)+'\n')
