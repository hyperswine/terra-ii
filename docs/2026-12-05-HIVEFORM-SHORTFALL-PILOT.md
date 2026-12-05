# Hiveform and supply-shortfall pilot

5 December 2026 · First headless playtest

The pilot exercises the Hiveform catalogue and the proposed upkeep penalty through the native Terra II rules. This measurement predates the Level 1 Hiveform selector and the Scavenger rules. The ordinary turn-start entry uses the existing supply rule.

## Rules under test

The Hiveform has the proposal's 16 cards and 30 copies, the Brood Pool delivery schedule, Burrower movement, two air units, the Synaptic Cluster aura and Acid Rain splash. Acid Rain uses the existing 2-damage splash ability at 1 supply. The small ground swarm units (84–89) use infantry attack classification. Printed DEF goes through the existing health profile, so a standard Swarmlings begins with 3 HP. An overwatch hit needs to deal 3 damage to kill it at full health.

The N0 variant pays upkeep after the carry cap and before the second-seat opening grant. If stock and income fall short, the highest-drain living units lose 1 attack, 1 current HP and 1 maximum HP until their drain covers the deficit. Column order, then forward before rear, break ties. An unpaid unit can die and raise ENV. No neutral creature spawns in N0.

## Reproduction

Run `python3 tests/balance/hive-neutral.py > pilot.csv` from the repository root with the native FP-RISC compiler on PATH. A constructed board checks starvation, death, max HP, tie order and covered upkeep before the matches run. The recorded run used the pre-evolution, pre-Scavenger rules. Every pair plays sixteen deals, swaps seats with each faction keeping its shuffle seed, and repeats with the penalty off and on. Original-faction pairs use Level 2 weights and decks. Hiveform pairs use Level 1 on both sides because no trained Hiveform deck exists. Winner 1 means the first seat, 2 the second. One observation is one match, and the paired variants share a deal.

## First results

[Match-level evidence](../evidence/hive-neutral-v1/matched.csv) records 640 standard-length matches on the same deals. The constructed shortfall fixture passed. Across the four established factions at Level 2, the penalty applied on 26 of 4,064 player turns (0.64%). All 192 pairs kept the same winner when the penalty was enabled. Total turns changed from 4,058 to 4,064.

| Level 1 opponent | Hiveform wins without shortfall |
|---|---:|
| Republic VI | 16 / 32 |
| Southern Empire | 6 / 32 |
| Automaton Network | 13 / 32 |
| Human Continuity Project | 7 / 32 |

Hiveform won 42/128 without shortfall and 39/128 with it. Median length was ten rounds in both Hiveform blocks. These small matched blocks establish a pre-GENE reference. They do not estimate final Hiveform balance or test the trained Level 3 shortfall target.

## Next playable milestones

The [implementation and balance report](2026-12-05-HIVEFORM-ECOLOGY-RESULTS.md) records the subsequent three-tier neutral rules, Hiveform evolutions and Level 2 and Level 3 matched experiments. The results above remain the pre-GENE baseline.
