"""Run the matched H0/N0 pilot with the native match policies."""
import ast
import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from run import GAME, HERE

def main():
    sys.path.insert(0, str(GAME / "design"))
    from extended_train import stage
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        stage(work)
        shutil.copy(HERE / "hive-neutral.fpr", work)
        binary = work / "pilot"
        env = dict(os.environ, XDG_CACHE_HOME=str(work / "cache"))
        subprocess.run(["fpr", "build", work / "hive-neutral.fpr", "-o", binary],
                       env=env, stdout=sys.stderr, check=True)
        result = subprocess.run([binary], text=True, capture_output=True)
        if result.returncode:
            sys.exit(result.stderr or result.stdout or result.returncode)
        rows = [ast.literal_eval(line) for line in result.stdout.splitlines()]
        expected = {(s,a,b,n) for s in range(16) for a in range(5)
                    for b in range(5) if a != b for n in (0,1)}
        if len(rows) != len(expected) or {r[:4] for r in rows} != expected:
            raise ValueError("incomplete matched block")
        if any(winner not in (1, 2) or not 0 <= deficits <= turns or rounds < 1
               for _, _, _, _, winner, rounds, turns, deficits in rows):
            raise ValueError("invalid pilot outcome")
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow("seed first second shortfall winner rounds turns deficit_turns".split())
        writer.writerows(rows)

if __name__ == "__main__":
    main()
