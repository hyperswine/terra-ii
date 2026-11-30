"""Select a separate action scorer for each faction and confirm against frozen policies."""

import json
import random
import subprocess
import tempfile
from pathlib import Path
from statistics import mean
from experiment import build_native, CHAMP, stage_sources
from neural.duel import score_interval
from profiles import overlay


def packs(g):
    return [(g + [0] * 12)[:12] for _ in range(4)]


def tournament(binary, left, right, seed, deals):
    args = [seed, deals, *sum(left, []), *sum(right, [])]
    xs = json.loads(subprocess.check_output([binary, *map(str, args)], text=True))
    assert len(xs) == 4 * deals and set(xs) <= {-1, 0, 1}
    return xs


def scores(xs, seed):
    groups = [[] for _ in range(4)]
    for j, v in enumerate(xs):
        d = seed + j // 4
        fac = d % 4 if j % 2 == j // 2 % 2 else d // 4 % 4
        groups[fac].append((v + 1) / 2)
    return [mean(g) for g in groups]


def specialists(out):
    profile = json.loads((out / "selection.json").read_text())["training_profile"]
    models = out / "models" / profile
    start = json.loads((models / "evolution/champion.json").read_text())["weights"]
    parent = packs(start)
    frozen = packs(CHAMP)
    rng = random.Random(410000)
    history = []
    with tempfile.TemporaryDirectory() as temp:
        w = Path(temp)
        stage_sources(w)
        overlay(w, profile)
        binary = w / "factionarena"
        build_native(w, "factionarena", parallel=True)
        # A uniform faction pack must match the independent two-genome arena.
        build_native(w, "fullrun", parallel=True)
        control = json.loads(
            subprocess.check_output(
                [
                    w / "fullrun",
                    "compare",
                    "400000",
                    "16",
                    "12",
                    *map(str, start + CHAMP),
                ],
                text=True,
            )
        )
        if tournament(binary, parent, frozen, 400000, 16) != control:
            raise RuntimeError("faction arena differs from the two-genome arena")
        best = packs(start)
        for epoch in range(16):
            seed = 410000 + 64 * epoch
            opponents = parent if epoch % 2 else frozen
            candidates = [parent] + [
                [
                    [max(-128, min(128, k + rng.randint(-r, r))) for k in g]
                    for g in parent
                ]
                for r in (2, 5, 10)
            ]
            metric = [
                scores(tournament(binary, c, opponents, seed, 64), seed)
                for c in candidates
            ]
            parent = [
                candidates[max(range(4), key=lambda i: metric[i][f])][f]
                for f in range(4)
            ]
            val = [
                scores(tournament(binary, c, frozen, 420000, 128), 420000)
                for c in (best, parent)
            ]
            best = [parent[f] if val[1][f] > val[0][f] else best[f] for f in range(4)]
            history.append(dict(epoch=epoch + 1, training_seed=seed, validation=val))
        results = {}
        for name, own, rival in [
            ("new_vs_old", packs(start), frozen),
            ("specialists_vs_old", best, frozen),
            ("specialists_vs_new", best, packs(start)),
        ]:
            xs = tournament(binary, own, rival, 430000, 256)
            results[name] = dict(
                wins=xs.count(1),
                draws=xs.count(0),
                losses=xs.count(-1),
                by_faction=scores(xs, 430000),
                interval=score_interval(xs),
                outcomes=xs,
            )
    (models / "specialists.json").write_text(
        json.dumps(
            dict(
                schema="terra-faction-scorers-v1",
                profile=profile,
                genomes=best,
                seed=430000,
                results=results,
                history=history,
            ),
            separators=(",", ":"),
        )
        + "\n"
    )
