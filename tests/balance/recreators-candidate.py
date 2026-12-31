"""Build a separate balance probe. No edits to the live card catalogue."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
# Candidate values are (supply, ATK, DEF, GEN). Keep both Refit deltas.
candidate = {
    120: (2,0,4,2), 124: (2,0,4,1), 125: (2,0,4,1),
    126: (1,2,2,0), 127: (1,2,3,0), 128: (2,3,3,0),
    129: (2,2,3,0), 130: (2,2,4,0), 131: (2,3,4,0),
    132: (3,4,6,0), 133: (3,4,3,0), 135: (4,3,6,0),
    136: (2,4,6,0), 137: (3,6,8,0),
}
if len(sys.argv) > 2:
    if sys.argv[2] != "original":
        raise SystemExit("expected original or no variant argument")
    candidate = {120: (2,0,3,1), 124: (3,0,3,0), 127: (1,1,2,0),
                 129: (2,1,3,0), 133: (4,3,2,0)}
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    shutil.copytree(ROOT / "src", root / "src")
    cards = root / "src/cards.fpr"
    text = cards.read_text()
    for cid, stats in candidate.items():
        text, count = re.subn(rf'^(cardOf {cid} = Card {cid} "[^"]+" )\d+ \d+ \d+ \d+',
                              lambda m: m[1] + " ".join(map(str, stats)), text, flags=re.M)
        assert count == 1
    cards.write_text(text)
    entry = root / "tests/balance/recreators.fpr"
    entry.parent.mkdir(parents=True)
    source = (ROOT / "tests/balance/recreators.fpr").read_text()
    entry.write_text(source)
    subprocess.run(["fpr", "build", entry, "--harts", "2", "-o", Path(sys.argv[1]).resolve()],
                   env=dict(os.environ, FPR_PATH=f"{ROOT}/native:{root}/src"), check=True)
