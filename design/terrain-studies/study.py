"""Build scratch trees with fixed maps, using the live terrain and assets."""
from pathlib import Path
import shutil
import sys

game = Path(__file__).resolve().parents[2]
dest = Path(sys.argv[1]).resolve()
if dest.is_relative_to(game):
    sys.exit("Use a scratch directory outside Terra II")
for index, name in enumerate(("fir", "rust", "gorge")):
    folder = dest / name
    for part in ("src", "models", "native"):
        shutil.copytree(game / part, folder / part)
    shutil.copy(game / "project.sol", folder)
    source = folder / "src/rotation.fpr"
    lines = source.read_text().splitlines()
    matches = [i for i, line in enumerate(lines) if line.startswith("visible state =")]
    if len(matches) != 1:
        sys.exit("Expected one terrain selection function")
    lines[matches[0]] = f"visible state = {index}."
    source.write_text("\n".join(lines) + "\n")
