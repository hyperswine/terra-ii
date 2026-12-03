# Whole-turn search with the 50,000-match value network

The experimental opponent compares complete turn plans. A three-turn search covers the remainder of the acting side’s turn, a full reply, and a full follow-up. The search proposes up to three distinct opening actions at the root and two at each later turn, ranked by Level 2 with a preference for distinct card, row, or action choices. After each proposed opening it plays the remainder of that turn with Level 2, applying the real rules through End. The live search player executes the first action of its preferred plan and replans at its next decision. The opposing tournament player uses the regular Level 2 policy.

Within a sampled world the search maximises the root player’s score on its own turns and minimises it on the opponent’s. At the horizon it advances through the next turn’s income and draw, which is the phase the network learned to evaluate. The unchanged 985-input memory checkpoint scores the position from the player-to-act perspective, converted to the root player’s perspective. An actual terminal win or loss takes precedence over any individual neural estimate. The native forward pass is checked against an independent decoder of the archived weights. Constructed empty-deck games check the evaluated phase and sign at depths one, two and three, including wins and losses caused by drawing from an empty deck.

The root receives the player’s observation and ledger of previously seen cards. Each candidate is tested on the same sampled hidden worlds; the root choice averages the per-world scores. Later search choices are made separately in each sampled world. This is an approximation to play under uncertainty. Unknown cards come from the existing faction-deck sampler, which approximates unobserved discards. Extended presets use their actual HP and ENV thresholds. The value network itself was trained on standard match length.

## Reproduction

From the repository root, with Python 3, FP-RISC and a C compiler on PATH:

```sh
python3 design/turnsearch.py --blocks 16 --samples 2 --depths 1 2 3 --out training/whole-turn-v1/confirmation.json
```

Each block covers all 12 ordered distinct-faction pairings on one deal per faction, swapping which seat uses search. Every preset and depth uses the same blocks. All matches use difficulty-2 decks and end at HQ defeat or the 100-round simulation limit. Scores count draws as half a win. Intervals resample complete deal blocks. The search supports one through four player turns and one through eight hidden-world samples. Timings measure batches with four workers, including simulator process overhead.

## Matched tournament results

| Preset | One turn | Two turns | Three turns | Two minus one (95% interval, percentage points) | Wall seconds at depths 1 / 2 / 3 |
| --- | ---: | ---: | ---: | ---: | --- |
| Standard | 61.7% | 75.0% | 74.2% | +13.3 (+9.6 to +16.7) | 6.3 / 30.4 / 78.5 |
| Extended I | 58.6% | 73.2% | 71.9% | +14.6 (+9.6 to +20.3) | 15.5 / 32.8 / 80.2 |
| Extended II | 53.1% | 70.3% | 68.5% | +17.2 (+11.5 to +23.2) | 14.3 / 45.5 / 98.9 |
| Extended III | 46.6% | 60.9% | 59.9% | +14.3 (+7.8 to +20.8) | 16.0 / 52.7 / 115.9 |

Each cell covers 384 games against Level 2. Two turns had the highest observed score on every preset. A third turn cost more than twice as much wall time and gave no observed improvement. These experiments compare each search with Level 2 on common deals; they do not pit depths against one another directly.

## Level 3 in the main game

Select **3 · Search** on the title screen. Level 3 uses the two-turn horizon, two common hidden-world samples and Level 2 decks on all match lengths. It chooses again between actions, after the previous animation resolves. The game tracks publicly revealed card identities during play and stores the ledgers in Level 3 saves.

Native and QOS Portable both use the shared turn planner and a fixed-point copy of the 50,000-match checkpoint. The export uses Q19 weights and Q16 hidden activations. Regenerate it with `python3 design/pack_turn_weights.py`. The reference check compared the live and floating-point search on eight openings per match length. All 32 selected the same action.

The timing runner calls the same Level 3 decision function as the game. It plays Level 2 in the player seat and Level 3 in the enemy seat, using two deals across all twelve ordered distinct-faction pairings. Each target runs one match at a time. The per-action timer covers observation, sampling, search and neural scoring, including the decision to end a turn. Turn totals sum those decision times. Rendering, animation playback and waiting for the next 40 ms game tick are outside the timer.

```sh
python3 design/level3timing.py --out training/whole-turn-v1/live-timing.json
python3 design/level3timing.py --portable --out training/whole-turn-v1/qos-timing.json
```

### Measured decision time on Apple silicon

| Preset | Native move median / p95 (ms) | QOS Portable move median / p95 (ms) | Median turn thinking time, native / QOS (ms) |
| --- | ---: | ---: | ---: |
| Standard | 3.4 / 4.7 | 4.6 / 6.1 | 13.0 / 17.8 |
| Extended I | 3.9 / 5.2 | 5.4 / 7.1 | 19.6 / 27.7 |
| Extended II | 4.2 / 5.6 | 5.8 / 7.6 | 24.1 / 33.4 |
| Extended III | 4.5 / 5.8 | 6.4 / 8.1 | 26.0 / 36.4 |

Each backend ran 96 matches and recorded 6,929 enemy decisions. Both targets reproduced the same number of decisions and match lengths on every deal. Times are measured on this arm64 Mac, with FP-RISC 0.17.0 and QOS SDK 0.6.5.
