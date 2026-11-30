"""Fit an audit-only price/curve candidate and validate its fit on held-out card IDs."""

import csv
import json
from statistics import mean
from prices import DEFAULT
from experiment import FACTIONS, audit


def fit_scale(rows, config):
    # Fit a single unit conversion to retain the relative faction/tier shapes.
    budgets = [
        config["tiers"][FACTIONS.index(r["faction"])][int(r["supply"]) - 1]
        for r in rows
    ]
    costs = [float(r["used"]) for r in rows]
    return sum(b * c for b, c in zip(budgets, costs)) / sum(b * b for b in budgets)


def calibrate_prices(out):
    base = json.loads(DEFAULT.read_text())
    sensitivity = {
        r["profile"]: r for r in csv.DictReader((out / "card-sensitivity.csv").open())
    }
    hp = float(sensitivity["levy-health"]["score_delta"])
    atk = float(sensitivity["levy-attack"]["score_delta"])
    # One same-card comparison. Shrink the observed ratio halfway toward the prior.
    attack = base["attack"]
    if hp > 0 and atk > 0 and float(sensitivity["levy-attack"]["low95"]) > 0:
        attack = max(1, min(6, round((attack + atk / hp) / 2)))
    alt = dict(base, attack=attack)
    rows = [
        dict(r)
        for r in csv.DictReader((out / "card-credit-audit.csv").open())
        if r["profile"] == "common"
    ]
    for r in rows:
        r["used"] = float(r["used"]) + (attack - base["attack"]) * int(r["atk"])
    scale = fit_scale(rows, alt)
    errors = []
    for i, r in enumerate(rows):
        factor = fit_scale(rows[:i] + rows[i + 1 :], alt)
        old = int(base["tiers"][FACTIONS.index(r["faction"])][int(r["supply"]) - 1])
        errors.append([abs(old - r["used"]), abs(round(old * factor) - r["used"])])
    alt["tiers"] = [[max(1, round(v * scale)) for v in row] for row in base["tiers"]]
    path = out / "calibrated-pricing.json"
    path.write_text(json.dumps(alt, indent=2) + "\n")
    metrics = dict(
        attack_price=attack,
        raw_levy_attack_to_hp_ratio=atk / hp if hp else None,
        common_scale=scale,
        leave_one_card_out_mae=[mean(x[k] for x in errors) for k in (0, 1)],
    )
    (out / "credit-fit.json").write_text(json.dumps(metrics, indent=2) + "\n")
    audit(out / "calibrated-audit", path)
