"""Test targeted Empire designs against its existing credit curve and live generalist."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
from statistics import mean
import tempfile

from experiment import GAME, build_native, catalogue, stage_sources, write_csv
from opening import ledger, paired, run, usage
from profiles import overlay

# Stat deltas on the original study control. Common prices, tier budgets and decks are fixed.
PROFILES = {
    "current": {},
    "depot-tier3": {"21": {"supply": -1}},
    "depot-generation": {"21": {"generation": 1}},
    "depot-industry": {"21": {"supply": -1, "generation": 1}},
    "commander-tier4": {"34": {"supply": -1, "attack": 1, "hp": 2}},
    "commander-veteran": {"34": {"attack": 1, "hp": 2}},
    "commander-heavy": {"34": {"attack": 2, "hp": 4}},
}
PROFILES["combined-modest"] = (
    PROFILES["depot-generation"] | PROFILES["commander-veteran"]
)
PROFILES["combined-heavy"] = PROFILES["depot-industry"] | PROFILES["commander-heavy"]
PROFILES["combined-tier4"] = PROFILES["depot-industry"] | PROFILES["commander-tier4"]


# The shipping catalogue includes combined-modest. Express each old trial as
# a delta from that catalogue so the control and combined trials stay replayable.
def study_overlays():
    adopted = PROFILES["combined-modest"]
    overlays = {}
    for name, edits in PROFILES.items():
        cards = {}
        for card, base in adopted.items():
            target = edits.get(card, {})
            delta = {
                key: target.get(key, 0) - base.get(key, 0)
                for key in base.keys() | target.keys()
            }
            if any(delta.values()):
                cards[card] = delta
        overlays[name] = cards
    return overlays


def study(out, seed, variants):
    out.mkdir(parents=True, exist_ok=True)
    results, cards, matchups = [], [], []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage_sources(work)
        ids = [
            int(i)
            for i in re.findall(
                r"^cardOf (\d+) =", (work / "cards.fpr").read_text(), re.M
            )
        ]
        (work / "catalogueids.fpr").write_text(f"ids = {ids}.\n")
        overlay(work, profiles=study_overlays())
        build_native(work, "catalogue")
        build_native(work, "openingprobe")
        for name in dict.fromkeys(["current", *variants]):
            audited = {
                r["id"]: r
                for r in catalogue(work / "catalogue", name)
                if r["profile"] == "common"
            }
            games = run(work / "openingprobe", name, seed, 256, "empire")
            if name == "current":
                control = games
            delta, low, high = paired(control, games, 1)
            sides = [r for r in ledger(games) if r["faction"] == 1]
            results.append(
                dict(
                    variant=name,
                    games=len(games),
                    empire_win=mean(r["score"] for r in sides),
                    delta=delta,
                    low95=low,
                    high95=high,
                    first_seat_win=mean(
                        r["score"] for r in ledger(games) if r["seat"] == 0
                    ),
                )
            )
            for opponent in (0, 2, 3):
                rows = [r for r in sides if r["opponent"] == opponent]
                matchups.append(
                    dict(
                        variant=name,
                        opponent=opponent,
                        games=len(rows),
                        empire_win=mean(r["score"] for r in rows),
                    )
                )
            for r in usage(games):
                if r["id"] not in (21, 34):
                    continue
                a = audited[r["id"]]
                cards.append(
                    dict(
                        variant=name,
                        **{
                            k: a[k]
                            for k in (
                                "id",
                                "name",
                                "supply",
                                "hp",
                                "atk",
                                "gen",
                                "used",
                                "budget",
                                "deviation",
                            )
                        },
                        **{
                            k: r[k]
                            for k in (
                                "eligible_games",
                                "drawn",
                                "legal",
                                "deployed",
                                "present",
                                "acted",
                                "calls",
                            )
                        },
                    )
                )
    write_csv(out / "variants.csv", results)
    write_csv(out / "cards.csv", cards)
    write_csv(out / "matchups.csv", matchups)


def build_playtest(out, profile):
    # A separate project also gets its own game disk when launched with qos run.
    out.mkdir(parents=True, exist_ok=False)
    shutil.copy(GAME / "qos.toml", out)
    shutil.copytree(GAME / "src", out / "src")
    shutil.copytree(GAME / "models", out / "models")
    overlay(out / "src", profile, profiles=study_overlays())
    subprocess.run(["qos", "build"], cwd=out, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=995000)
    parser.add_argument(
        "--variants", nargs="+", choices=tuple(PROFILES), default=tuple(PROFILES)
    )
    parser.add_argument(
        "--playtest",
        choices=tuple(PROFILES),
        help="build a standalone trial game in a new output directory",
    )
    args = parser.parse_args()
    if args.playtest:
        build_playtest(args.out, args.playtest)
    else:
        study(args.out, args.seed, args.variants)
