"""Validate catalogue accounting, balanced pairing and checkpoint identity in a design run."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "design"))
from profiles import PROFILES, overlay
import tempfile
import shutil


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def check(out):
    original = rows(out / "card-credit-audit.csv")
    candidate = rows(out / "candidate-audit/card-credit-audit.csv")
    key = lambda r: (r["profile"], int(r["id"]))
    assert [key(r) for r in original] == [key(r) for r in candidate]
    selection = json.loads((out / "selection.json").read_text())
    profile = selection["training_profile"]
    for left, right in zip(original, candidate):
        edits = PROFILES[profile].get(left["id"], {})
        for col, attr in [("atk", "attack"), ("hp", "hp"), ("gen", "generation")]:
            assert int(right[col]) - int(left[col]) == edits.get(attr, 0)
        assert left["copies"] == right["copies"] and left["budget"] == right["budget"]
        for r in (left, right):
            total = sum(
                float(r[c])
                for c in ("combat", "logistics", "traits", "abilities", "interactions")
            )
            assert abs(total - float(r["drawback"]) - float(r["used"])) < 1e-8
            assert float(r["used"]) >= 1
    with gzip.open(out / "matched-games.csv.gz", "rt") as f:
        games = list(csv.DictReader(f))
    seen = set()
    for r in games:
        identity = tuple(r[k] for k in ("split", "profile", "job", "seat"))
        assert identity not in seen
        seen.add(identity)
    for split in ("selection", "confirmation"):
        for variant in selection[split + "_matchup_rms"]:
            batch = [
                r for r in games if r["split"] == split and r["profile"] == variant
            ]
            assert len(batch) == 8 * selection["deals_per_profile"]
            assert sum(float(r["score"]) for r in batch) == len(batch) / 2
    for r in rows(out / "faction-power-curves.csv"):
        assert int(r["active_matches"]) <= int(r["active_side_observations"])
        assert sum(int(r[k]) for k in ("wins", "draws", "losses")) == int(
            r["active_side_observations"]
        )
    models = out / "models" / profile
    rules = json.loads((models / "rules.json").read_text())
    with tempfile.TemporaryDirectory() as temp:
        src = Path(temp)
        shutil.copy(ROOT / "src/cards.fpr", src)
        overlay(src, profile)
        assert (
            hashlib.sha256((src / "cards.fpr").read_bytes()).hexdigest()
            == rules["catalogue_sha256"]
        )
    for name, path in [
        ("original", ROOT / "training/full-v1/distillation/policy.json"),
        ("retrained", models / "student/policy.json"),
    ]:
        duel = json.loads((models / f"{name}-student-duel.json").read_text())
        assert duel["model_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        assert len(duel["outcomes"]) == 4 * duel["deals"] == 256
    print(
        f"Verified {len(original) // 2} cards, {len(games) // 2} games, telemetry and frozen checkpoints."
    )


if __name__ == "__main__":
    check(
        Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "evidence/faction-design-v1"
    )
