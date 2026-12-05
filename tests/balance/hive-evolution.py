"""Rerun the paired Level 1 evolution study, or replay one enabled deal."""
import ast
import csv
import itertools
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from run import GAME, HERE


def write_results(output):
    rows = [ast.literal_eval(line) for line in output.splitlines()]
    expected = set(itertools.product(range(16), range(4), range(2), range(2)))
    if len(rows) != len(expected) or {row[:4] for row in rows} != expected:
        raise ValueError("Incomplete paired deals")
    for _, _, _, enabled, winner, rounds, gene, evolutions, visits in rows:
        if (winner not in (1, 2) or rounds < 1 or min(gene, evolutions, visits) < 0
                or evolutions > gene or (not enabled and evolutions)):
            raise ValueError("Invalid match result")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("deal opponent hive_seat evolution_enabled winner rounds gene_gained evolutions scavenger_end_turn_slots".split())
    writer.writerows(rows)


def main(args):
    if len(args) not in (0, 3):
        sys.exit("Expected no arguments, or deal opponent hive_seat")
    sys.path.insert(0, str(GAME / "design"))
    from extended_train import stage
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        stage(work)
        source = shutil.copy(HERE / "hive-evolution.fpr", work)
        binary = work / "study"
        subprocess.run(["fpr", "build", source, "-o", binary], check=True,
                       env=dict(os.environ, XDG_CACHE_HOME=str(work / "cache")), stdout=sys.stderr)
        if args:
            subprocess.run([binary, *args], check=True)
        else:
            write_results(subprocess.check_output([binary], text=True))


if __name__ == "__main__":
    main(sys.argv[1:])
