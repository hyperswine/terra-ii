"""Compare Hiveform casualties to each faction on the same 40 seat-swapped deals."""
import csv
import json
from statistics import mean, median

from ecology_study import OUT

SEED = 3651000


def read(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    games = {(r['near'], r['far'], r['seed_near'], r['seed_far']):r for r in rows}
    assert len(games) == len(rows)
    return games


def metrics(games):
    deaths = [[] for _ in range(5)]
    rounds = []
    hive_wins = [0]*4
    for row in games.values():
        for side in ('near', 'far'):
            deaths[int(row[side])].append(int(row['deaths_'+side]))
        factions = [int(row['near']), int(row['far'])]
        if 4 in factions:
            hive_seat = factions.index(4)
            rounds.append(int(row['rounds']))
            hive_wins[factions[1-hive_seat]] += int(row['winner']) == hive_seat
    assert all(len(samples) == 320 for samples in deaths)
    return dict(deaths_per_game=list(map(mean, deaths)), hive_wins_per_80=hive_wins,
                hive_median_rounds=median(rounds))


def evaluate(level):
    name = f'raid-bank-4-env-confirm-{SEED}-level-{level}.csv'
    baseline = read(OUT/name)
    assert len(baseline) == 800
    hive = {k for k in baseline if '4' in k[:2]}
    results = {'catalogue':metrics(baseline)}
    for trial in ('mother-arrival','pool-respawn'):
        changes = read(OUT/(trial+'-'+name))
        assert changes.keys() == hive and len(changes) == 320
        # The other six pairings cannot deploy Hiveform cards.
        results[trial] = metrics(baseline | changes)
    return results


if __name__ == '__main__':
    summary = {level:evaluate(level) for level in (2, 3)}
    (OUT/'hive-swarm-attrition.json').write_text(json.dumps(summary,indent=2)+'\n')
