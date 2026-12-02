# Learning from move disagreements · 2026-12-03

The experimental player asks the 50,000-match memory checkpoint and Level 2 for their preferred moves. If they agree, it plays the move. If they disagree, a fitted decision tree chooses whether to accept the memory proposal. The tree uses information available before either move is played. The underlying value-network weights stay fixed.

## Result against Level 2

| Challenger | Wins | Losses | Win rate |
|---|---:|---:|---:|
| Learned selector | 1,571 | 1,501 | 51.14% |
| Original memory player | 1,566 | 1,506 | 50.98% |

The selector accepted 615 of 8,708 memory proposals at disagreements (7.1%). Its win rate against Level 2 had a 95% deal-block interval of 50.72% to 51.60%. It gained five wins on its parent, a paired +0.16 percentage points (95% interval −0.49 to +0.81). The tournament supports a small advantage over Level 2. It leaves the improvement over the parent unresolved. [Full results](summary.json)

## Paired training

The collector played 1,152 games with all cross-faction pairings and both challenger seats. At disagreements, it randomly followed one of the two proposals to visit positions arising from both choices. For each disagreement it sampled eight plausible worlds from the acting player's public view and remembered identities. Each world fixes the hidden cards and deck orders for both branches. It then applied each proposed first move separately and played both branches to completion with Level 2 making all subsequent decisions. This measures the consequence of a single move under a common continuation policy.

The training target is the memory move's average terminal match score minus the Level 2 move's average score (win 1, draw ½, loss 0). Tied positions are retained. The 2,917 disagreement positions yielded 23,336 matched pairs, or 46,672 continuations. Memory had the higher average score at 150 positions and the lower score at 115. The remaining 2,652 tied on average. Replaying the first deal block reproduced all 1,024 continuation outcomes exactly.

The training, validation and test deal-schedule seeds are 187421, 187422 and 187423. Validation played 576 matches at each of three override thresholds (0, 20 and 50 thousandths of match score). The highest-scoring thresholds tied at 0 and 20, and the predetermined tie-break selected the more selective threshold of 20. The test uses 128 fresh independent deal blocks of 24 games each, with both challengers playing Level 2 on identical deals. The 95% intervals resample whole blocks.

## Files and reproduction

[Model](model.json) contains the feature order, fitted tree, override threshold and SHA-256 of the parent checkpoint. The compressed labels retain the block, match, disagreement index, rollout seed, features and eight ordered pairs of terminal outcomes (Level 2 move first). Per-game tournament rows contain the two factions, challenger seat, match score, multi-option decisions, disagreements and overrides.

From the repository root with the sibling FP-RISC toolchain, NumPy and Matplotlib, run in a fresh directory.

```sh
VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 design/memory_preferences.py --work /tmp/terra-memory-preferences
```
