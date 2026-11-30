"""Stage the shipping rules for the Sol or native training entry and save its champion."""
import argparse
import ast
import importlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
GAME = HERE.parent
sys.path.insert(0, str(GAME / "tests/balance"))
from run import adapt


def main():
    commands = {
        "neural": "neural.fit", "duel": "neural.duel", "reinforce": "neural.reinforce",
        "full": "fulltrain", "value": "fullvalue", "search": "searchbench", "league": "fullleague",
        "distill-search": "fullimitation", "replay": "fullreplay", "confirm": "fullconfirm",
    }
    if sys.argv[1:2] == ["play-full-model"]:
        from fullimitation import evaluate
        return evaluate(sys.argv[2:])
    if len(sys.argv) > 1 and sys.argv[1] in commands:
        return importlib.import_module(commands[sys.argv[1]]).main(sys.argv[2:])
    parser = argparse.ArgumentParser(description=__doc__, epilog="Additional commands: " + ", ".join([*commands, "play-full-model"]))
    parser.add_argument("--backend", choices=["sol", "native"], required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--pairs", type=int, default=16)
    parser.add_argument("--generations", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--resume", type=Path, help="Continue a checkpoint into a fresh output directory")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not (1 <= args.workers <= 64 and 1 <= args.pairs <= 4096 and
            1 <= args.generations <= 1000 and 0 <= args.seed < 1000000):
        parser.error("invalid worker, population batch, generation or seed range")
    initial = [8, 1, 4, 1, 2]
    weights, first = initial, 0
    if args.resume:
        saved = json.loads(args.resume.read_text())
        first, weights = saved["generation"], saved["weights"]
        if not (saved["schema"] == "terra-target-v1" and saved["pairs"] == args.pairs and
                0 < first < args.generations and saved["seed"] == args.seed + (first-1)*args.pairs and
                len(weights) == 5 and all(type(w) is int and abs(w) <= 128 for w in weights)):
            parser.error("checkpoint and requested training schedule differ")
    args.out.mkdir(parents=True, exist_ok=False)
    compiler = GAME.parent / "fprisc"
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        env = dict(os.environ, FPR_HOME=str(compiler), XDG_CACHE_HOME=str(work / "cache"),
                   SOL_CACHE_DIR=str(work / "sol-cache"), XDG_STATE_HOME=str(work / "state"),
                   SOL_JIT="0", SOL_GPU="0", SOL_TABLE="0", FPR_HARTS=str(args.workers))
        shutil.copytree(GAME / "src", work, dirs_exist_ok=True)
        shutil.copytree(GAME.parent / "qos/programs/mods", work / "mods")
        with (work / "mods/sfx.fpr").open("a") as stream:
            stream.write('\nsndPlay tone = error "unexpected hosted playback".\n')
        for path in HERE.glob("*.fpr"):
            shutil.copy(path, work)
        if args.backend == "sol":
            adapt(work, "trainer")
            cmd = [compiler / "fpr", "sol", work / "trainer.sol"]
            suffix = ["+RTS", f"-N{args.workers}", "-RTS"]
        else:
            cmd = [work / "trainer"]
            suffix = []
            subprocess.run([compiler / "fpr", "build", work / "trainer.fpr",
                            "--harts", str(args.workers), "-o", cmd[0]], env=env, check=True)

        def run(op, seed, weights):
            mode = "serial" if args.workers == 1 else "parallel"
            result = subprocess.check_output([*cmd, op, mode, str(seed), str(args.pairs),
                                              *map(str, weights), *suffix], env=env, text=True)
            return [ast.literal_eval(line) for line in result.splitlines()]

        def write(name, data):
            target = args.out / name
            tmp = target.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, indent=2) + "\n")
            tmp.replace(target)

        subprocess.run([*cmd, "check", *suffix], env=env, check=True)
        for gen in range(first, args.generations):
            seed = args.seed + gen * args.pairs
            started = time.monotonic()
            *scores, weights = run("train", seed, weights)
            if len(scores) != 4 or any(sum(row[1:]) != 2 * args.pairs for row in scores):
                raise RuntimeError("incomplete generation")
            checkpoint = dict(schema="terra-target-v1", generation=gen + 1, seed=seed,
                              pairs=args.pairs, weights=weights, scores=scores)
            write(f"generation-{gen+1:03}.json", checkpoint)
            print(f"generation {gen+1}: {weights}, {scores}, {time.monotonic()-started:.2f}s", flush=True)
        held = args.seed + args.generations * args.pairs + 65536
        results = dict(schema="terra-target-v1", seed=held, pairs=args.pairs,
                       initial=run("eval", held, initial)[0], champion=run("eval", held, weights)[0])
        write("held-out.json", results)
        print(results)


if __name__ == "__main__":
    main()
