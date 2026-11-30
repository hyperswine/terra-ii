"""Run from any directory with the FP-RISC and QOS sibling checkouts present."""
import argparse
import ast
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]


OPERATIONS = {
    "List.fold": "balFold",
    "List.take": "balTake",
    "List.drop": "balDrop",
    "Int.min": "balMin",
    "Int.max": "balMax",
    "Int.abs": "balAbs",
    "Vec.iota": "balIota",
    "Vec.axpb": "balAxpb",
    "Sys.arena": "balArena",
    "Sys.args": "args",
}
DEFINITIONS = {
    "balFold": "balFold f z xs = foldl (fn acc x -> f x acc) z xs.",
    "balTake": "balTake xs n = List.take n xs.",
    "balDrop": "balDrop xs n = List.drop n xs.",
    "balMin": "balMin a b = if a < b then a else b.",
    "balMax": "balMax a b = if a > b then a else b.",
    "balAbs": "balAbs a = if a < 0 then 0 - a else a.",
    "balIota": "balIota n = Vec.range 0 (n - 1).",
    "balAxpb": "balAxpb a b v = Vec.map (fn x -> a * x + b) v.",
    "balArena": "balArena f = f Unit.",
}


def adapt(work: Path, entry_name="matches"):
    # Native and Sol convenience structs differ in callback/argument order.
    pattern = re.compile(r"\b(" + "|".join(map(re.escape, OPERATIONS)) + r")\b")
    for path in work.rglob("*.fpr"):
        source = path.read_text()
        ops = {OPERATIONS[m[0]] for m in pattern.finditer(source)}
        if ops:
            source = pattern.sub(lambda m: OPERATIONS[m[0]], source)
            path.write_text(source + "\n" + "\n".join(DEFINITIONS[k] for k in sorted(ops) if k in DEFINITIONS) + "\n")
    entry = work / (entry_name + ".fpr")
    shutil.copy(entry, entry.with_suffix(".sol"))


def build(work, fpr, probe):
    binary = work / ("probe" if probe else "matches")
    env = dict(os.environ, FPR_HOME=str(fpr), FPR_COST_PROBE=str(int(probe)))
    if not probe:
        env.pop("FPR_COST_PROBE")
    subprocess.run([fpr / "fpr", "build", work / "matches.fpr", "--harts", "4",
                    "-o", binary], env=env, check=True)
    return binary


def measure(work, binary, mode, harts, count, probe):
    env = dict(os.environ, FPR_HARTS=str(harts))
    if probe:
        env["FPR_COST_REPORT"] = "1"
    with (work / "out").open("w+") as out, (work / "err").open("w+") as err:
        start = time.monotonic()
        with subprocess.Popen([binary, mode, str(count)], stdout=out, stderr=err, env=env) as proc:
            _, status, usage = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(status)
        seconds = time.monotonic() - start
        err.seek(0)
        log = err.read()
        if proc.returncode:
            raise RuntimeError(log)
        out.seek(0)
        rows = [ast.literal_eval(line) for line in out]
    if len(rows) != count or any(row[0] != i or row[1] not in (1, 2)
                                 for i, row in enumerate(rows)):
        raise ValueError("incomplete or unordered simulation output")
    rss = usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    copies = next((json.loads(line.removeprefix("[fpr cost] "))["copy_bytes"]
                   for line in log.splitlines() if line.startswith("[fpr cost] ")), None)
    if probe and copies is None:
        raise ValueError("missing cost counters")
    return rows, seconds, rss, copies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sol", action="store_true", help="compare Sol CPU workers against native serial")
    parser.add_argument("--matches", type=int, default=512)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--fprisc", type=Path, default=GAME.parent / "fprisc")
    parser.add_argument("--qos", type=Path, default=GAME.parent / "qos")
    args = parser.parse_args()
    if min(args.matches, args.repeats) < 1:
        parser.error("matches and repeats must be positive")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(GAME / "src", work, dirs_exist_ok=True)
        shutil.copytree(args.qos / "programs/mods", work / "mods")
        # QOS supplies the synthesizer primitive. The hosted workload only queues cues.
        with (work / "mods/sfx.fpr").open("a") as sound:
            sound.write('\nsndPlay tone = error "unexpected hosted playback".\n')
        shutil.copy(HERE / "matches.fpr", work)
        if args.sol:
            compiler = args.fprisc.resolve()
            reference = measure(work, build(work, compiler, False), "serial", 1, args.matches, False)[0]
            adapt(work)
            # Match worker bytecode evaluation for the serial control as well.
            env = dict(os.environ, FPR_HOME=str(compiler), SOL_PAR_TRACE="1",
                       SOL_JIT="0", SOL_GPU="0", SOL_TABLE="0",
                       SOL_CACHE_DIR=str(work / "cache"), XDG_STATE_HOME=str(work / "state"))
            for mode, workers in [("serial", 1), ("parallel", 1), ("parallel", 2), ("parallel", 4)]:
                cmd = [compiler / "fpr", "sol", work / "matches.sol", mode, str(args.matches),
                       "+RTS", f"-N{workers}", "-RTS"]
                timings = []
                for sample in range(args.repeats + 1):
                    start = time.monotonic()
                    result = subprocess.run(cmd, env=env, check=True, text=True, capture_output=True)
                    elapsed = time.monotonic() - start
                    rows = [ast.literal_eval(line) for line in result.stdout.splitlines()]
                    if rows != reference:
                        raise ValueError(f"Sol {mode}/{workers}: results differ from native")
                    lanes = min(workers, args.matches // 128) if mode == "parallel" else 1
                    if lanes > 1 and f"[sol parallel] workers={lanes}" not in result.stderr:
                        raise ValueError("missing worker dispatch")
                    if sample:
                        timings.append(elapsed)
                print(json.dumps(dict(mode=mode, workers=max(1, lanes), matches=args.matches,
                                      median_seconds=statistics.median(timings))), flush=True)
            return
        binaries = [build(work, args.fprisc.resolve(), probe) for probe in (False, True)]
        reference = None
        for mode, harts in [("serial", 1), ("parallel", 1), ("parallel", 2), ("parallel", 4)]:
            times, memory = [], []
            for binary in binaries:
                probe = binary == binaries[1]
                for _ in range(1 if probe else args.repeats):
                    rows, seconds, rss, copies = measure(work, binary, mode, harts, args.matches, probe)
                    if reference is None:
                        reference = rows
                    if rows != reference:
                        raise ValueError(f"{mode}/{harts}: results differ from serial")
                    if not probe:
                        times.append(seconds)
                        memory.append(rss)
            print(json.dumps(dict(mode=mode, harts=harts, matches=args.matches,
                                  median_seconds=statistics.median(times), peak_rss_bytes=max(memory),
                                  copy_bytes=copies, digest=hashlib.sha256(repr(rows).encode()).hexdigest())),
                  flush=True)


if __name__ == "__main__":
    main()
