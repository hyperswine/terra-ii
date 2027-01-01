"""Audit the 16 deck cards with the live fixed-point component model."""
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from prices import configure

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "evidence/recreators"


def audit():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        configure(work, HERE / "pricing-air-v1.json")
        for name in ("catalogue", "credits", "curves"):
            shutil.copy(HERE / f"{name}.fpr", work)
        (work / "catalogueids.fpr").write_text(f"ids = {list(range(120, 136))}.\n")
        env = dict(os.environ, FPR_PATH=f"{ROOT}/native:{ROOT}/src")
        binary = work / "audit"
        subprocess.run(["fpr", "build", work / "catalogue.fpr", "-o", binary],
                       env=env, check=True)
        data = subprocess.check_output([binary], text=True).splitlines()
    rows = []
    for line in data:
        if line.startswith("deck "):
            continue
        stats, common, adjusted, name = line.split("~")
        card, _, cost, copies, budget, *_ = json.loads(stats)
        parts = json.loads(adjusted)
        used = sum(parts[:-1]) - parts[-1]
        rows.append([card, name, copies, cost, budget/10, used/10, parts[3]/10])
    assert len(rows) == 16 and sum(row[2] for row in rows) == 30
    with (OUT / "credits.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["id", "name", "copies", "cost", "budget", "used", "abilities"])
        writer.writerows(rows)


if __name__ == "__main__":
    audit()
