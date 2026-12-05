"""Read-only catalogue audit and matched faction-design experiments."""

import argparse
import csv
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
GAME = HERE.parent
sys.path.insert(0, str(GAME / "training"))
from neural import bench
from prices import configure, DEFAULT
from profiles import PROFILES, overlay

EVIDENCE = GAME / "evidence/faction-design-v1"
FACTIONS = [
    "Republic VI",
    "Southern Empire",
    "Automaton Network",
    "Human Continuity Project",
]
COMPONENTS = ["combat", "logistics", "traits", "abilities", "interactions", "drawback"]
CHAMP = json.loads((GAME / "training/full-v1/champion.json").read_text())["weights"]


def write_csv(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def compiler_env(work):
    return dict(os.environ, FPR_HOME=str(bench.FPR), XDG_CACHE_HOME=str(work / "cache"))


def stage_sources(work, pricing=DEFAULT):
    configure(work, pricing)
    for path in HERE.glob("*.fpr"):
        shutil.copy(path, work)
    bench.build_simulator(work, compiler_env(work), [])


def build_native(work, program, parallel=False):
    args = ["--harts", "4"] if parallel else []
    subprocess.run(
        [
            bench.FPR / "fpr",
            "build",
            work / (program + ".fpr"),
            *args,
            "-o",
            work / program,
        ],
        env=compiler_env(work),
        check=True,
    )


def catalogue(binary, *args, factions=FACTIONS):
    rows = []
    deck_sizes = {}
    for line in subprocess.check_output([binary, *args], text=True).splitlines():
        if line.startswith("deck "):
            _, fid, size = line.split()
            if int(fid) < len(factions):
                deck_sizes[factions[int(fid)]] = int(size)
            continue
        raw, common, adjusted, name = line.split("~", 3)
        card, fac, cost, copies, limit, hp, atk, gen, drain, kind, soft = json.loads(
            raw
        )
        for profile, parts in [("common", common), ("efficiencies", adjusted)]:
            values = [v / 10 for v in json.loads(parts)]
            used = sum(values[:-1]) - values[-1]
            budget = limit / 10
            rows.append(
                dict(
                    profile=profile,
                    faction=factions[fac],
                    id=card,
                    name=name,
                    supply=cost,
                    copies=copies,
                    hp=hp,
                    atk=atk,
                    gen=gen,
                    drain=drain,
                    kind=kind,
                    soft=soft,
                    **dict(zip(COMPONENTS, values)),
                    used=round(used, 2),
                    budget=budget,
                    deviation=round(used - budget, 2),
                    efficiency=round(used / budget, 3),
                    flag=abs(used - budget) >= 0.25 * budget,
                    exception={84: "Respawn depends on deck cycling", 93: "Spawn depends on surviving and finding Swarmlings in deck"}.get(card, ""),
                )
            )
    for faction in factions:
        selected = [
            r for r in rows if r["profile"] == "common" and r["faction"] == faction
        ]
        if (
            len({r["id"] for r in selected}) != len(selected)
            or sum(r["copies"] for r in selected) != deck_sizes[faction]
        ):
            raise ValueError(f"incomplete catalogue or deck for {faction}")
    return rows


def audit(out, pricing=DEFAULT, profile="baseline"):
    from plots import plot_cards

    factions = (FACTIONS + ["Hiveform"])[:len(json.loads(pricing.read_text())["tiers"])]
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        stage_sources(work, pricing)
        card_ids = [
            int(x)
            for x in re.findall(
                r"^cardOf (\d+)\s*=\s*Card ", (work / "cards.fpr").read_text(), re.M
            )
        ]
        card_ids = [i for i in card_ids if i // 20 < len(factions)]
        if not card_ids or len(card_ids) != len(set(card_ids)):
            raise ValueError("expected unique card definitions")
        (work / "catalogueids.fpr").write_text(f"ids = {card_ids}.\n")
        if profile != "baseline":
            overlay(work, profile)
        build_native(work, "catalogue")
        rows = catalogue(work / "catalogue", factions=factions)
    out.mkdir(exist_ok=True, parents=True)
    write_csv(out / "card-credit-audit.csv", rows)
    plot_cards(out, rows, factions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["audit", "calibrate", "train"])
    parser.add_argument("--out", type=Path, default=GAME / "build/faction-design-v1")
    parser.add_argument(
        "--pricing",
        type=Path,
        default=DEFAULT,
        help="audit price and budget configuration",
    )
    parser.add_argument(
        "--profile",
        choices=tuple(PROFILES),
        default="baseline",
        help="catalogue for the audit",
    )
    args = parser.parse_args()
    if args.task != "audit" and (args.pricing != DEFAULT or args.profile != "baseline"):
        parser.error("--profile and --pricing apply to the audit")
    if args.task == "audit":
        audit(args.out, args.pricing, args.profile)
    elif args.task == "calibrate":
        from telemetry import calibrate
        from calibration import calibrate_prices
        from plots import plot_realised

        audit(args.out)
        calibrate(args.out)
        calibrate_prices(args.out)
        plot_realised(args.out, FACTIONS)
        profile = json.loads((args.out / "selection.json").read_text())[
            "training_profile"
        ]
        audit(args.out / "candidate-audit", profile=profile)
        from review import review

        review(args.out)
    else:
        from retrain import train

        train(args.out)
        from specialists import specialists

        specialists(args.out)
        from modelcheck import modelcheck

        modelcheck(args.out)
        from validation import validate

        validate(args.out)
