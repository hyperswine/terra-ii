# Card memory against Level 2 · 2026-12-03

The memory checkpoint beat Level 2 in 1,582 of 3,072 fresh games (51.50%). The independently trained public-board control won 1,580 (51.43%) on the same deals. The paired difference was +0.07 percentage points, with a 95% deal-block bootstrap interval of −0.72 to +0.81. The earlier 768-game schedule also gave memory a two-win lead, 397 to 395. These experiments establish a small edge over Level 2 for the challenger, with little evidence that memory contributed to that edge.

## What the player remembers

After each resolved action and phase, each ledger observes the publicly masked battlefield. It records the opposing card types that have appeared face up and retains an identified unit's identity when the unit turns face down in its slot. Concealed units cannot move or swap under the current rules. Movement of visible units updates the ledger, and recall or destruction clears the slot. A fresh concealed deployment starts unidentified. The per-type history survives removal. The ledger tracks identity rather than private live stats, card copy counts or a recalled card's location in the hand. It observes board transitions and does not parse combat-log text.

The value network takes the existing 955 public inputs plus ten remembered slot identities and twenty faction-local seen-type flags. The lookahead sampler reserves remembered cards before assigning unknown cards from the deck. Each hypothetical continuation updates its own copy of the ledger. The experiment uses the existing 64/32 hidden layers, top-action shortlist and Level 2 opponent.

## Training and evaluation

Both models learned from exactly the same 50,000 Level 2 self-play matches. The 955-input control uses the public columns of the memory dataset. Both used the same seed for initialization, optimizer settings, split schedules and validation rule. The first 5,000 training matches reproduced the preceding experiment's public inputs and outcome labels exactly.

| Held-out outcome prediction | Memory | Control |
|---|---:|---:|
| Mean squared error across 50,100 positions | 0.33529 | 0.33536 |
| Winner accuracy | 87.86% | 87.88% |
| Mean squared error in 2,261 positions with an identified concealed opponent | 0.20926 | 0.21625 |

Identified concealed enemies appeared in 49,052 of the 1,041,019 training positions (4.71%). The conditional prediction result is descriptive. Playing-strength estimates cover this pair of trained checkpoints. The deal-block intervals measure uncertainty across deals and exclude variation across training initializations.

The validation and prediction-test sets contain 1,200 and 2,400 matches respectively. Tournament seeds are 941109 (32 blocks) and 1041109 (128 fresh blocks). Each block rotates all cross-faction matchups, faction order and challenger seats. All tournament games finished with a winner. The second schedule was selected before the first tournament finished.

## Reproduce

Run from Terra II with the sibling FP-RISC toolchain, NumPy and Matplotlib. Use a fresh work directory for simulations and datasets.

```sh
VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python3 design/memory_study.py --work /tmp/terra-memory-reproduction
```

The runner builds and runs the two-seat memory regression, trains both checkpoints, runs both tournament schedules and writes [the numerical comparison](comparison.json). The selected [memory checkpoint](value-50000.json) is for the experimental value-guided player. The [public-board control](../public-value-v2/value-50000.json) uses the preceding schema.
