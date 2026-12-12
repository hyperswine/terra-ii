"""Generate an immutable fixed-point configuration module in the private build tree."""

import json
from pathlib import Path

DEFAULT = Path(__file__).with_name("pricing-v1.json")
PRICES = "hp attack generation drain hard artillery attackAura armourAura repairAura heal damage activation".split()


def configure(directory, path=DEFAULT):
    config = json.loads(path.read_text())
    if config["schema"] != "terra-credit-prices/1":
        raise ValueError("unrecognised price schema")
    lines = []
    for key, cols in [("tiers", 5), ("multipliers", 6)]:
        rows = config[key]
        if len(rows) not in (4, 5) or len(rows) != len(config["tiers"]) or any(
            len(row) != cols or any(type(x) != int or x <= 0 for x in row)
            for row in rows
        ):
            raise ValueError(f"invalid {key}")
        lines.append(f"{key} = {rows}.")
    # Historical audits predate the sortie rules and paid no separate air premium.
    for key in PRICES + ["airWing", "antiAir", "denial"]:
        val = config[key] if key in PRICES else config.get(key, 0)
        if type(val) != int or val < 0:
            raise ValueError(f"invalid price for {key}")
        lines.append(f"{key} = {val}.")
    (directory / "parameters.fpr").write_text("\n".join(lines) + "\n")
