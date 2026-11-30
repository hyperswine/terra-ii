"""Run the normal evolutionary and neural trainers against an isolated, versioned catalogue."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from experiment import GAME, HERE
from profiles import overlay


def stage(root, profile):
    project = root / "terra-ii"
    for name in ("fprisc", "qos"):
        (root / name).symlink_to(GAME.parent / name, target_is_directory=True)
    for folder in ("src", "training", "tests/balance"):
        shutil.copytree(
            GAME / folder,
            project / folder,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    overlay(project / "src", profile)
    return project


def train(out):
    out = out.resolve()
    profile = json.loads((out / "selection.json").read_text())["training_profile"]
    models = out / "models" / profile
    models.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        project = stage(Path(temp), profile)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")

        def run(*args):
            subprocess.run(
                [sys.executable, "-B", "training/train.py", *map(str, args)],
                cwd=project,
                env=env,
                check=True,
            )

        evolved = models / "evolution/champion.json"
        value = models / "value/value.json"
        student = models / "student/policy.json"
        reference = project / "training/full-v1/champion.json"
        fingerprint = hashlib.sha256(
            (project / "src/cards.fpr").read_bytes()
        ).hexdigest()
        manifest = {
            "profile": profile,
            "catalogue_sha256": fingerprint,
            "rules_base": subprocess.check_output(
                ["git", "rev-parse", "HEAD:src"], cwd=GAME, text=True
            ).strip(),
            "overlay_spec_sha256": hashlib.sha256(
                (HERE / "variants.json").read_bytes()
            ).hexdigest(),
        }
        stamp = models / "rules.json"
        if stamp.exists() and json.loads(stamp.read_text()) != manifest:
            raise ValueError("checkpoint rules differ; choose a fresh output directory")
        stamp.write_text(json.dumps(manifest, indent=2) + "\n")

        def train_directory(target, *command):
            if (target / "evaluation.json").is_file():
                return
            # Publish a complete model and evaluation together. Failed training
            # leaves its output in the disposable directory and can be retried.
            with tempfile.TemporaryDirectory(dir=models) as staging:
                fresh = Path(staging) / target.name
                run(*command, "--out", fresh)
                fresh.rename(target)

        train_directory(
            evolved.parent,
            "full",
            "--start",
            reference,
            "--rounds",
            24,
            "--seed",
            860000,
        )
        train_directory(value.parent, "value", "--policy", evolved)
        train_directory(
            student.parent, "distill-search", "--policy", evolved, "--value", value
        )
        for name, model in [
            ("original", project / "training/full-v1/distillation/policy.json"),
            ("retrained", student),
        ]:
            target = models / f"{name}-student-duel.json"
            if not target.exists():
                run(
                    "play-full-model",
                    model,
                    "--opponent",
                    evolved,
                    "--seed",
                    895000,
                    "--deals",
                    64,
                    "--out",
                    target,
                )
        run("replay", student.parent / "replay.json")
