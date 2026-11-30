"""Materialise catalogue overlays inside disposable simulator source trees."""

import json
import re
from pathlib import Path

SPEC = json.loads(Path(__file__).with_name("variants.json").read_text())
PROFILES = {"baseline": {}, **SPEC["probes"]}
for name, probes in SPEC["packages"].items():
    edits = {}
    for probe in probes:
        for id, fields in PROFILES[probe].items():
            card = edits.setdefault(id, {})
            for field, delta in fields.items():
                card[field] = card.get(field, 0) + delta
    PROFILES[name] = edits


def overlay(directory, name=None, profiles=PROFILES):
    """A fixed profile for training, or an argv-selected profile for telemetry."""
    path = directory / "cards.fpr"
    source = path.read_text()
    source, count = re.subn(
        r"^cardOf (?=\d+|k = Card)", "baseCard ", source, flags=re.M
    )
    ids = {int(id) for id in re.findall(r"^baseCard (\d+) =", source, flags=re.M)}
    if count != len(ids) + 1 or any(
        int(card) not in ids for edits in profiles.values() for card in edits
    ):
        raise ValueError("overlay refers to an unknown card or an ambiguous catalogue")
    if name is None:
        select = 'case Sys.args Unit of tag :: rest -> tag | other -> "baseline"'
    else:
        if name not in profiles:
            raise ValueError(name)
        select = json.dumps(name)
    lines = ["", f"profile = {select}.", "cardOf id = change profile (baseCard id)."]
    for profile, variants in profiles.items():
        for card, fields in variants.items():
            cost, hp, atk, gen = [
                fields.get(key, 0) for key in ("supply", "hp", "attack", "generation")
            ]

            def add(var, n):
                return var if not n else f"({var} {'+' if n > 0 else '-'} {abs(n)})"

            lines.append(
                f'change "{profile}" (Card {card} n c a h g d k s) = '
                f"Card {card} n {add('c', cost)} {add('a', atk)} {add('h', hp)} {add('g', gen)} d k s."
            )
    path.write_text(source + "\n".join(lines) + "\nchange profile card = card.\n")
