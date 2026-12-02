# Public battlefield value network

The v2 network takes 955 integers from an actor-relative public observation. The first 740 are 20 battlefield slots, ordered own front, own rear, opposing front and opposing rear, left to right in board coordinates. Each 37-field slot starts with empty (0), identified (1), or unidentified face-down opponent (2). An unidentified slot carries zero for every remaining field.

Identified units and the eight hand positions share a 22-field card description. It includes identity, cost, printed combat and logistics stats, mobility and combat classes, scheduled supply deliveries, aura type/scope/strength, ability target shape, activation cost and heal/damage payload. Board slots also encode HP and maximum HP, base and effective attack, effective armour, veterancy, readiness, mode, concealment, reveal readiness, artillery charge, age, remaining movement and flip eligibility.

The final inputs include both sides' HQ and economy, hand and deck sizes, faction IDs, turn number and seat, ENV and its thresholds, HQ income, active repair bonuses and counts of legal actions by type. Economy and legality are computed on the masked board. The encoder represents the current position. It does not retain an observation history or infer the identity of a card from a prior reveal. Flavour text and visual effects are omitted.

## Matched 5,000-game pilot

The 64/32 hidden layers and training schedule match the previous study. The larger input layer increases the number of learned weights. Both runs use the same 104,674 training positions, 1,200 validation matches, 2,400 test matches and 768 balanced games against Level 2.

| Inputs | Test MSE | Winner accuracy | Wins vs Level 2 |
|---|---:|---:|---:|
| Original 422 | 0.38476 | 86.00% | 393 / 768 |
| Public 955 | 0.37866 | 86.06% | 391 / 768 |

This is an experimental checkpoint for the value-guided action selector. The standard game difficulties use their existing policies. From the Terra II checkout, with NumPy, Matplotlib and the sibling compiler installed, reproduce the pilot with a fresh work directory.

```sh
VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python3 design/value_scale.py --public-v2 --sizes 5000 --work /tmp/terra-public-reproduction
```

The native regression fixture in training/publicfeaturescheck.fpr exercises both seats, hidden-state equivalence, reveal, motion, applied armour, Smite and anti-air.
