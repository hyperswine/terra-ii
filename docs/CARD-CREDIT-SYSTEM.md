# Terra II card credit audit

The audit prices each card at its effective printed HP under the current balance profile, including the combat HP bonus. It reads attack, generation, drain, unit class, ENV classification, alternating deliveries, auras, activated effects and deck counts from the same FP-RISC modules as the game. Supply is the printed deployment price. Rear-deployment discounts and reaction fire resolve during simulation. [Pricing configuration](../design/pricing-v1.json) · [FP-RISC calculation](../design/credits.fpr)

Each row lists the faction, card ID, name, deck copies, stats, component prices, total credits, tier budget, signed deviation and efficiency. There are two rows per card. The common-price row supports comparisons across factions. The optional efficiency row prices that same card using the proposed faction multipliers. The audit flags deviations of at least 25% in either direction. A blank exception field means no exception has been approved. The current decks contain 16 distinct cards and 30 copies per faction. [Audit CSV](../evidence/faction-design-v1/card-credit-audit.csv)

## Pricing assumptions

* A point of HP costs one credit and a point of attack costs three. One point of generation costs five. An alternating delivery receives half that price. One drain discounts three credits, subject to a one-credit floor.
* Hard classification costs two credits for its ENV resistance. The artillery capability costs five. The game grants armour through auras. Adjacent armour, attack and repair bonuses start at four credits per point. Row and all-allies attack auras receive scope factors of two and three respectively.
* Active healing costs two credits per HP and damage costs three. Area effects assume two viable targets. Each activation consumes readiness, so the estimate buys one use before accounting for later turns. Subtract two credits per supply required to activate, with a floor of zero. Realised healing, damage and aura coverage are measured separately.
* Interaction credits start at zero. Actual armour thresholds, healing opportunities, ability frequency, ENV exposure and duration vary by matchup. Credits are calculated in integer tenths. Percentage efficiency and plots are reporting quantities.
* Both the budgets and the attribute efficiencies are configurable. Changing either alone changes the audit. The simulator applies card changes only when an experimental catalogue explicitly specifies them.

## Run an audit

From the Terra II root, use Python 3.11 or newer with matplotlib and the built sibling FP-RISC and QOS checkouts. Sol uses the Python interpreter on the active PATH. The Python driver stages the catalogue and the FPR credit module in a temporary directory and renders the figures.

```sh
sol design/audit.sol --out build/card-audit
sol design/audit.sol --profile tempered --out build/tempered-card-audit
sol design/audit.sol --pricing evidence/faction-design-v1/calibrated-pricing.json --out build/calibrated-audit
```

The original scatter plots label every point by card ID. Within-tier horizontal offsets separate overlapping observations. The dashed line connects current tier means, with each distinct card weighted equally. The solid line is the intended budget. [Republic VI](../evidence/faction-design-v1/republic-vi.png) · [Southern Empire](../evidence/faction-design-v1/southern-empire.png) · [Automaton Network](../evidence/faction-design-v1/automaton-network.png) · [Human Continuity Project](../evidence/faction-design-v1/human-continuity-project.png)

## Sortie audit, 2026-12-12

The [optional five-faction profile](../design/pricing-air-v1.json) adds three design credits for aircraft reach and the ability to return to a hangar, and two for ANTI AIR access to forward wings. The smaller AA premium reflects its narrower target pool and charge requirement. A future denial payload starts at three credits per expected target before activation costs. The catalogue has no activated denial cards yet.

These are provisional estimates. They have no effect on gameplay, supply costs or older pricing profiles. [Five-faction audit CSV](../evidence/air-v1/card-credit-audit.csv)

```sh
python3 design/experiment.py audit --pricing design/pricing-air-v1.json --out build/air-v1
```
