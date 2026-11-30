"""Paired faction experiments. Four jobs per deal exchange both decks and policy seats."""

from collections import defaultdict
import csv
import json
from pathlib import Path
import random
from statistics import mean, median
import subprocess
import tempfile

from experiment import (
    build_native,
    CHAMP,
    FACTIONS,
    GAME,
    stage_sources,
    write_csv,
)
from profiles import PROFILES, SPEC, overlay

RIVAL = json.loads((GAME / "training/full-v1/movement/champion.json").read_text())[
    "weights"
]
FIELDS = (
    "round seat nominal effective stock generated net_income living vet deployments abilities "
    "damage ability_hp own_combat_lost enemy_combat_lost env_lost env focus_calls focus_living aura_bonus hq"
).split()
CREDIT_FIELDS = {
    "nominal",
    "effective",
    "own_combat_lost",
    "enemy_combat_lost",
    "env_lost",
}
DEALS = 64


def simulate(binary, profile, seed, focus):
    rounds, ends, picks = defaultdict(list), {}, []
    command = [
        binary,
        profile,
        str(seed),
        str(DEALS),
        str(focus),
        *map(str, CHAMP + RIVAL),
    ]
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as process:
        for line in process.stdout:
            kind, job, data = line.split(" ", 2)
            job = int(job)
            if kind == "end":
                ends[job] = int(data)
            elif kind == "pick":
                turn, side, action = data.split(" ", 2)
                picks.append([job, int(turn), int(side), json.loads(action)])
            else:
                values = json.loads(data)
                row = dict(zip(FIELDS, values, strict=True))
                for k in CREDIT_FIELDS:
                    row[k] /= 10
                rounds[job].append(row)
        if process.wait() or set(ends) != set(range(4 * DEALS)):
            raise RuntimeError("incomplete match schedule")
    return rounds, ends, picks


def summarise(run, seed):
    rounds, ends, _ = run
    games, curves = [], defaultdict(list)
    for job, frames in rounds.items():
        deal = seed + job // 4
        factions = [deal % 4, (deal // 4) % 4]
        if job // 2 % 2:
            factions.reverse()
        final = max(r["round"] for r in frames)
        for side, fac in enumerate(factions):
            score = (1 + ends[job] * (1 if side == 0 else -1)) / 2
            own = [r for r in frames if r["seat"] == side]
            game = dict(
                job=job,
                deal=deal,
                seat=side,
                faction=fac,
                opponent=factions[1 - side],
                policy="eight" if side == job % 2 else "twelve",
                score=score,
                duration=final,
            )
            for field in (
                "generated",
                "damage",
                "deployments",
                "abilities",
                "focus_calls",
                "focus_living",
            ):
                game[field] = sum(r[field] for r in own)
            game["mean_effective"] = mean(r["effective"] for r in own) if own else 0
            games.append(game)
            for r in own:
                curves[fac, r["round"]].append(dict(r, score=score, job=job))
    return games, curves


def imbalance(games):
    # RMS deviation across the six unordered cross-faction pairings.
    scores = defaultdict(list)
    for g in games:
        if g["faction"] < g["opponent"]:
            scores[g["faction"], g["opponent"]].append(g["score"])
    return (mean((mean(xs) - 0.5) ** 2 for xs in scores.values())) ** 0.5


def paired(base, other, fac):
    pairs = defaultdict(list)
    for a, b in zip(base, other, strict=True):
        assert (a["job"], a["seat"]) == (b["job"], b["seat"])
        if a["faction"] == fac and a["opponent"] != fac:
            pairs[a["deal"]].append(b["score"] - a["score"])
    values = [mean(v) for v in pairs.values()]
    rng = random.Random(105)
    samples = sorted(mean(rng.choices(values, k=len(values))) for _ in range(2000))
    return mean(values), samples[49], samples[1949]


def build_probe(work):
    stage_sources(work)
    overlay(work)
    build_native(work, "powertrace")
    return work / "powertrace"


def measure(binary, out):
    curves_out, matchups, ledgers, sensitivity, replays = [], [], [], [], {}
    report = {
        "schema": SPEC["schema"],
        "deals_per_profile": DEALS,
        "selection_seed": 460000,
        "confirmation_seed": 470000,
        "reference": CHAMP,
        "rival": RIVAL,
    }
    for split, seed in [("selection", 460000), ("confirmation", 470000)]:
        ratings = {}
        baseline_cache = {}
        names = (
            list(PROFILES)
            if split == "selection"
            else ["baseline", report["training_profile"]]
        )
        for name in names:
            edits = PROFILES[name]
            focus = int(next(iter(edits))) if name in SPEC["probes"] else -1
            raw = simulate(binary, name, seed, focus)
            games, groups = summarise(raw, seed)
            replay_key = f"{split}/{name}"
            replays[replay_key] = dict(
                seed=seed,
                actions=raw[2],
                seat_zero_results={
                    j: raw[1][j] for j in sorted({p[0] for p in raw[2]})
                },
            )
            ratings[name] = imbalance(games)
            for g in games:
                ledgers.append(dict(split=split, profile=name, **g))
            for (fac, turn), rows in sorted(groups.items()):
                curves_out.append(
                    dict(
                        split=split,
                        profile=name,
                        faction=FACTIONS[fac],
                        round=turn,
                        active_matches=len({r["job"] for r in rows}),
                        active_side_observations=len(rows),
                        wins=sum(r["score"] == 1 for r in rows),
                        draws=sum(r["score"] == 0.5 for r in rows),
                        losses=sum(r["score"] == 0 for r in rows),
                        **{
                            k: round(mean(r[k] for r in rows), 4)
                            for k in FIELDS[2:] + ["score"]
                        },
                    )
                )
            for fac in range(4):
                for opp in range(4):
                    for seat in range(2):
                        subset = [
                            g
                            for g in games
                            if (g["faction"], g["opponent"], g["seat"])
                            == (fac, opp, seat)
                        ]
                        matchups.append(
                            dict(
                                split=split,
                                profile=name,
                                faction=FACTIONS[fac],
                                opponent=FACTIONS[opp],
                                seat=seat,
                                games=len(subset),
                                score=mean(g["score"] for g in subset),
                                median_rounds=median(g["duration"] for g in subset),
                            )
                        )
            if focus >= 0:
                if focus not in baseline_cache:
                    baseline_cache[focus] = summarise(
                        simulate(binary, "baseline", seed, focus), seed
                    )[0]
                base = baseline_cache[focus]
                fac = focus // 20
                gain, low, high = paired(base, games, fac)
                b = [g for g in base if g["faction"] == fac and g["opponent"] != fac]
                v = [g for g in games if g["faction"] == fac and g["opponent"] != fac]
                differences = {
                    k: round(mean(y[k] - x[k] for x, y in zip(b, v)), 4)
                    for k in (
                        "damage",
                        "generated",
                        "focus_calls",
                        "focus_living",
                        "duration",
                        "abilities",
                        "mean_effective",
                    )
                }
                sensitivity.append(
                    dict(
                        profile=name,
                        id=focus,
                        score_delta=gain,
                        low95=low,
                        high95=high,
                        **differences,
                    )
                )
            print(split, name, round(ratings[name], 4), flush=True)
        report[split + "_matchup_rms"] = ratings
        if split == "selection":
            report["training_profile"] = min(SPEC["packages"], key=ratings.get)
    # Re-run the selected confirmation schedule and verify every stored actor choice and outcome.
    key = "confirmation/" + report["training_profile"]
    repeat = simulate(binary, report["training_profile"], 470000, -1)
    assert replays[key]["actions"] == repeat[2]
    assert [
        g["score"]
        for g in ledgers
        if g["split"] == "confirmation"
        and g["profile"] == report["training_profile"]
        and g["seat"] == 0
    ] == [(1 + repeat[1][i]) / 2 for i in range(4 * DEALS)]
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "faction-power-curves.csv", curves_out)
    write_csv(out / "matchup-matrix.csv", matchups)
    write_csv(out / "card-sensitivity.csv", sensitivity)
    import gzip
    import io

    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(ledgers[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(ledgers)
    (out / "matched-games.csv.gz").write_bytes(
        gzip.compress(stream.getvalue().encode(), mtime=0)
    )
    (out / "logical-replays.json.gz").write_bytes(
        gzip.compress(json.dumps(replays, separators=(",", ":")).encode(), mtime=0)
    )
    (out / "selection.json").write_text(json.dumps(report, indent=2) + "\n")


def calibrate(out):
    with tempfile.TemporaryDirectory() as temp:
        measure(build_probe(Path(temp)), out)
