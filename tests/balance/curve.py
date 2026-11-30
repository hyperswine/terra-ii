"""Rebuild each cumulative balance pass and run the same faction/seed matrix."""
import argparse
import ast
import csv
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile

from run import GAME, HERE

PASSES = ["baseline", "economy", "environment", "plus2", "double"]
METRICS = "held affordable reserve deployed acted env_hit frontline_calls first_vets abilities supplied_hand_by6 supplied_reserve_by6".split()


def set_pass(work, number):
    path = work / "balance.fpr"
    text, changed = re.subn(r"^pass = \d+\.$", f"pass = {number}.", path.read_text(), flags=re.M)
    if changed != 1:
        raise ValueError("Missing balance pass in staged source")
    path.write_text(text)


def prepare_games(output, seed):
    output.mkdir(parents=True, exist_ok=False)
    for label in ("plus2", "double"):
        project = output / label
        shutil.copytree(GAME / "src", project / "src")
        shutil.copytree(GAME / "models", project / "models")
        shutil.copy2(GAME / "qos.toml", project)
        set_pass(project / "src", PASSES.index(label))
        model = project / "src/model.fpr"
        text = model.read_text()
        for original, value in [("s0", 8675309 + seed * 1973), ("s1", 4242 + seed * 997)]:
            call = f"Cd.shuffle {original} "
            if text.count(call) != 1:
                raise ValueError("Could not locate the deck shuffle")
            text = text.replace(call, f"Cd.shuffle {value} ")
        model.write_text(text)
        subprocess.run(["qos", "build", "."], cwd=project, check=True)
        print(f"Seed {seed}, {label}: cd {project.resolve()} && qos run .", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seeds", type=int, default=36, help="seeds per ordered faction pairing")
    parser.add_argument("--prepare-games", type=int, metavar="SEED",
                        help="build both playable HP variants into a new output directory for this seed")
    args = parser.parse_args()
    if args.prepare_games is not None:
        if args.prepare_games < 0:
            parser.error("seed must be nonnegative")
        prepare_games(args.output, args.prepare_games)
        return
    if args.seeds < 1:
        parser.error("seed count must be positive")
    compiler = GAME.parent / "fprisc"
    with tempfile.TemporaryDirectory() as folder, args.output.open("w") as out:
        work = Path(folder)
        shutil.copytree(GAME / "src", work, dirs_exist_ok=True)
        shutil.copytree(GAME.parent / "qos/programs/mods", work / "mods")
        with (work / "mods/sfx.fpr").open("a") as sound:
            sound.write('\nsndPlay tone = error "unexpected hosted playback".\n')
        for name in ["curve.fpr", "matches.fpr"]:
            shutil.copy(HERE / name, work)
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["pass", "seed", "faction", "opponent", "seat", "winner", "rounds", *METRICS])
        for number, label in enumerate(PASSES):
            set_pass(work, number)
            subprocess.run([compiler / "fpr", "build", work / "curve.fpr", "-o", work / "sim"],
                           env=dict(os.environ, FPR_HOME=str(compiler)), check=True)
            count = 12 * args.seeds
            result = subprocess.run([work / "sim", str(count)], text=True, capture_output=True, check=True)
            rows = [ast.literal_eval(line) for line in result.stdout.splitlines()]
            assert len(rows) == count
            for index, (i, winner, rounds, a, b) in enumerate(rows):
                assert index == i and winner in (0, 1, 2)
                f = i % 4
                g = (f + 1 + (i % 12) // 4) % 4
                for seat, faction, opponent, stats in [(0, f, g, a), (1, g, f, b)]:
                    writer.writerow([label, i // 12, faction, opponent, seat, winner, rounds, *stats])
            out.flush()
            print(label, count, "matches complete", flush=True)


if __name__ == "__main__":
    main()
