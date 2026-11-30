"""Paired confirmation of faction balance after the new AI has finished training."""

from collections import defaultdict
import json
from pathlib import Path
import random
from statistics import mean
import subprocess
import tempfile

from experiment import build_native, CHAMP, stage_sources
from profiles import overlay


def matchup_scores(xs, first):
    pairs = defaultdict(list)
    for job, result in enumerate(xs):
        deal = first + job // 4
        a, b = deal % 4, deal // 4 % 4
        if a == b:
            continue
        if job % 2 != job // 2 % 2:
            result = -result
        k = tuple(sorted((a, b)))
        pairs[k].append((1 + (result if a < b else -result)) / 2)
    return {f"{a}-{b}": mean(v) for (a, b), v in sorted(pairs.items())}


def rms(matrix):
    return mean((s - 0.5) ** 2 for s in matrix.values()) ** 0.5


def validate(out):
    profile = json.loads((out / "selection.json").read_text())["training_profile"]
    models = out / "models" / profile
    trained = json.loads((models / "evolution/champion.json").read_text())["weights"]
    seed, deals = 440000, 256
    ledgers = {}
    report = {
        "seed": seed,
        "deals": deals,
        "candidate_genome": trained,
        "rival_genome": CHAMP,
        "profiles": {},
    }
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("baseline", profile):
            work = Path(tmp) / name
            work.mkdir()
            stage_sources(work)
            overlay(work, name)
            binary = work / "fullrun"
            build_native(work, "fullrun", parallel=True)
            args = ["compare", seed, deals, len(trained), *trained, *CHAMP]
            xs = json.loads(
                subprocess.check_output([binary, *map(str, args)], text=True)
            )
            if len(xs) != deals * 4:
                raise ValueError("incomplete paired schedule")
            ledgers[name] = xs
            matrix = matchup_scores(xs, seed)
            report["profiles"][name] = dict(
                matchups=matrix,
                matchup_rms=rms(matrix),
                new_policy_wins=xs.count(1),
                draws=xs.count(0),
                outcomes=xs,
            )
    # Resample the same whole deals within each of the 16 faction assignments.
    rng = random.Random(440000)
    differences = []
    for _ in range(2000):
        indices = [rng.choice(range(k % 16, deals, 16)) for k in range(deals)]
        sample = {}
        for name, results in ledgers.items():
            sampled = [r for idx in indices for r in results[4 * idx : 4 * idx + 4]]
            sample[name] = rms(matchup_scores(sampled, seed))
        differences.append(sample[profile] - sample["baseline"])
    differences.sort()
    report["paired_rms_delta_95"] = [differences[49], differences[1949]]
    (models / "balance-confirmation.json").write_text(
        json.dumps(report, separators=(",", ":")) + "\n"
    )
