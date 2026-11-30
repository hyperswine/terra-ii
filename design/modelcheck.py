"""Cross-check value checkpoints and run the historical league under the candidate rules."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
from experiment import build_native, GAME, compiler_env, stage_sources
from profiles import overlay
from retrain import stage
from fullvalue import collect, metric
from neural import fit


def modelcheck(out):
    out = out.resolve()
    profile = json.loads((out / "selection.json").read_text())["training_profile"]
    models = out / "models" / profile
    g = json.loads((models / "evolution/champion.json").read_text())["weights"]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        project = stage(root, profile)
        work = root / "value-check"
        work.mkdir()
        stage_sources(work)
        overlay(work, profile)
        build_native(work, "fulltrace", parallel=True)
        fit.build_worker(work)
        data = collect(work, compiler_env(work), 890000, 64, g)
        result = dict(seed=890000, games=256, observations=len(data[0]))
        for label, path in [
            ("original", GAME / "training/full-v1/value/value.json"),
            ("retrained", models / "value/value.json"),
        ]:
            model = json.loads(path.read_text())
            with fit.worker(
                work, "coreml-cpu", model["hidden"], model["inputs"]
            ) as client:
                client.reset(model["weights"])
                result[label] = metric(client, data)
        (models / "matched-value.json").write_text(json.dumps(result, indent=2) + "\n")
        if not (models / "league/evolution.json").exists():
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "training/train.py",
                    "league",
                    "--policy",
                    models / "evolution/champion.json",
                    "--seed",
                    "893000",
                    "--deals",
                    "16",
                    "--out",
                    models / "league",
                ],
                cwd=project,
                check=True,
            )
