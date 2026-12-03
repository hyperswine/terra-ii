# Extended Mode AI tournaments

Three evolutionary action scorers were trained independently on the 30, 40 and 50 HP presets. Each started at the shipped Level 2 weights, with eight additional weights initially set to zero. Fitness was terminal match score (win 1, draw ½, loss 0). Matches still active after 100 rounds counted as draws.

The acting policy receives the actor-relative observation from the game. It can inspect its own hand and battlefield, including its face-down units, visible enemy units, supply, HQs, ENV, hand and deck sizes, faction identities and legal actions. The game catalogue supplies public stats and effects. The challenger also keeps the existing card-memory ledger after resolved actions. It can recognise a previously revealed opponent card that goes face down again. Both draw orders, enemy hand identities and never-revealed enemy cards are hidden. The public-memory regression test passed for both seats.

The new terms score deployment using card abilities or auras, heavy/artillery/air classification, imminent soft-unit ENV damage, favourable damage matchups, defending an occupied lane while behind on HQ HP, and hand pressure. Two targeting terms value enemy effects and supply generation. These terms can use a remembered identity. This is a lightweight action scorer, with no neural-network training or tree search in this experiment.

## Protocol

From the Terra II root, run `python3 design/extended_train.py` followed by `python3 design/extended_confirm.py`. Both use the native FP-RISC compiler on PATH and Python's standard library. Source fingerprints are in `sources.json`.

Each preset used eight rounds of evolutionary selection. Per round, five weight vectors played 96 training games each against Level 2 and the winning vector played 192 validation games. Each retained checkpoint then played 1,536 held-out games. The confirmation used 256 fresh four-faction deals, testing every distinct faction pair in both orientations, with controllers swapped on identical decks. Each policy comparison therefore has 6,144 games per preset. All presets share the same schedules. Both sides use the tested opponent level's deck lists. A Level 2 mirror control checked complementary outcomes for each swapped pair.

The 95% intervals resample whole deals to retain correlations between factions and seats. They describe each preset individually. The checkpoints and the confirmation results are stored in the corresponding tier JSON files. The ablation keeps the first twelve trained weights and zeros all eight new terms, playing Level 2 on the same deals. It measures their combined contribution for a frozen checkpoint, including interactions with the original weights.

## Results

| Preset | Initial held-out vs Level 2 | Confirmation vs Level 2 (95% interval) | Confirmation vs Level 1 | Extra terms vs ablation (points) |
| --- | ---: | ---: | ---: | ---: |
| Extended 1 | 51.04% | 50.54% (49.85%–51.24%) | 69.53% | +0.11 |
| Extended 2 | 52.86% | 53.94% (52.96%–54.95%) | 73.47% | -0.29 |
| Extended 3 | 54.49% | 52.67% (51.71%–53.65%) | 74.06% | +2.25 |

Extended II and III beat Level 2 on both independent test schedules. Extended I remained close to parity. Only Extended III showed a clear gain from the eight extra terms in the paired ablation (95% interval +1.33 to +3.16 percentage points). The ablation cannot isolate card memory from the other terms. Each challenger won more often from the first seat.
