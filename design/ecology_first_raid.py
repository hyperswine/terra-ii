"""Replay first-spawn games on the same deals, removing only the first mob."""
import ast
import csv
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ecology_env import build
from ecology_raid_forecast import TEST_SEED
from ecology_study import OUT, csvout


def evaluate(exe, level):
    path = OUT/f'raid-bank-4-env-confirm-{TEST_SEED}-level-{level}.csv'
    with path.open() as stream:
        games = [r for r in csv.DictReader(stream) if r['first_spawn']]
    weights = json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    argv = [exe, str(level), 'losses', '1', *map(str, weights), '3', '1', '3', '0']

    def replay(row):
        fields = ['near','far','seed_near','seed_far']
        line = ' '.join(row[k] for k in fields) + ' 2 1 1\n'
        skipped, losses, result = subprocess.check_output(argv, input=line, text=True).splitlines()
        assert skipped.startswith('skipped ') and losses.startswith('losses ') and result.startswith('end ')
        side, turn, col = map(int, skipped.split()[1:])
        recipient, _, _ = ast.literal_eval(row['first_spawn'])
        assert side == recipient
        winner = int(result.split()[1]) - 1
        assert winner in (0,1)
        return {**{k:row[k] for k in fields}, 'recipient':side, 'round':turn,
                'column':col, 'normal_winner':int(row['winner']), 'skip_winner':winner}

    with ThreadPoolExecutor(6) as pool:
        rows=list(pool.map(replay, games))
    csvout(f'first-raid-paired-{TEST_SEED}-level-{level}.csv', rows)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        exe = build(Path(work), bank_divisor=4, skip_first_raid=True)
        for level in (2,3):
            evaluate(exe, level)
