# Level 1 Hiveform evolution study, 5 December 2026

These are the 16 deal IDs from the Hiveform shortfall pilot. Each of the four opponents plays Hiveform in both seats. Each deal is played twice with the same deck seeds and live Level 1 scorer. Both arms allow GENE income and use current Scavenger rules. The control removes the evolution actions before scoring. This measures the return from spending GENE on evolutions under the existing policy.

| Opponent | Wins with evolution | Wins without | Games earning GENE | Total GENE gained | Evolutions |
|---|---:|---:|---:|---:|---:|
| Republic VI | 15/32 | 15/32 | 14 | 28 | 1 |
| Southern Empire | 9/32 | 9/32 | 15 | 20 | 0 |
| Automaton Network | 14/32 | 14/32 | 18 | 30 | 3 |
| Human Continuity Project | 8/32 | 8/32 | 14 | 25 | 1 |
| All | 46/128 | 46/128 | 61 | 103 | 5 |

The winner stayed the same in every pair. Five different games contained an evolution. GENE and evolution counts above refer to the enabled arm. This experiment has little exposure to actual evolutions. It cannot distinguish weak upgrades from a policy that rarely gets a useful opportunity to buy one.

From the repository root, run `python3 tests/balance/hive-evolution.py` for the CSV or `python3 tests/balance/hive-evolution.py 0 2 0` for the recorded game's complete action-by-action save states. Opponent IDs follow table order starting at zero. The Hiveform seat is zero-based and the winner is one-based. Scavenger end-turn slots count occupied Scavenger tiles at the start of end-turn resolution, including raids targeting rear units.

The accompanying 36-second silent highlight uses the game renderer and saved positions from deal 0. Hiveform plays first with shuffle seed 4242 against Automaton Network with seed 8675309. At 0:12 a Scavenger raids Automaton HQ. At 0:18 Hiveform gains GENE for clearing another Scavenger, and at 0:27 The Mother buys Adapted Metabolism. Hiveform also wins the control for this deal.
