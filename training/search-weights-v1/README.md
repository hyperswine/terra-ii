# Five strategic weights inside Level 3 search

The challenger uses the shipping Level 3 decks, legal actions, card memory, hidden-world sampler and fixed-point 50,000-match value network. Both players search through their own turn and the opposing reply on every decision. The five additional signed terms change how the challenger proposes its three root actions and how it completes its own simulated turn. Its model of the opponent retains the existing Level 2 rollout scorer and two reply candidates used in production Level 3. The actual opposing player makes each real decision with the shipping Level 3 two-turn search.

The five coefficients multiply projected support income at risk, coverage of an undefended threatened lane, ending the turn to bank supply for a heavy, protecting a damaged veteran, and proximity to a lethal HQ push. All other weights are frozen. The four checkpoints are independent.

## Experiment

Run `python3 design/train_searchweights.py` from the repository root with FP-RISC and Python 3 on PATH. The seed is 731245. The output records every candidate, training and validation scores, checkpoint hashes, and held-out winners and round counts in schedule order.

- Each preset starts at zero. Each of four evolutionary rounds screens two pairs of opposite mutations on a fresh 24-game deal block. Mutation radii decrease through 8, 5, 3 and 2. Per-coordinate step sizes are 1, 3, 12, 1 and 2, giving the end-turn term enough range to compete with deployment scores.
- The top training candidate from each round plays 72 validation games. The highest validation score among the four candidates selects the checkpoint; ties retain the earlier candidate. The zero-weight control is separate, so a poor trained challenger is still tested.
- Before training each preset, a zero-weight mirror plays 12 ordered faction matchups twice. Swapping controllers must yield the same physical winner and match length and complementary scores in every pair.
- All four checkpoints are written before the held-out tournament begins. Each then plays the shipping search on 16 fresh deal blocks shared across all presets. Every block covers all 12 ordered distinct-faction pairs, and controllers swap on exactly the same faction decks, physical seats and seeds. The score is one per win and one half per draw (100-round limit).
- The 95% intervals resample whole four-faction deal blocks. They describe each preset separately. The experiment tests the complete five-weight change against a single opponent.

## Overwatch measurement

After training, run `python3 design/search_overwatch.py`. For each preset, the audit repeats every held-out game and checks its winner and match length against the recorded tournament. On each real decision, it checks whether entering Overwatch is legal, whether an entry reaches the three candidate openings, and whether the controller chooses it. Each opportunity is a decision, regardless of how many units could enter. Switching back to attack mode is counted separately. Reaction counts come from the rules engine’s resolved hit events and are attributed to the watching side. Hypothetical actions and hits inside search are excluded. A constructed two-seat check exercises entry, deployment interception and reaction to an attack.

## Frozen checkpoint results

| Preset | W–D–L | Score (95% interval) | Support | Lane | Save | Veteran | HQ push |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard | 178–0–206 | 46.35% (43.75%–48.96%) | -2 | -24 | -36 | -8 | 12 |
| Extended I | 194–0–190 | 50.52% (46.61%–53.65%) | 2 | -9 | 72 | 7 | -8 |
| Extended II | 182–0–202 | 47.40% (42.71%–51.82%) | 5 | 12 | 72 | 5 | 0 |
| Extended III | 171–0–213 | 44.53% (41.67%–47.40%) | 0 | 9 | 12 | -7 | -12 |

No preset demonstrated a held-out improvement. Standard and Extended III scored below parity with intervals excluding 50%. The other two intervals include parity. The trials used 16 candidate vectors per preset, so they establish the performance of these checkpoints rather than an upper bound on the five inputs.

## Observed Overwatch use

| Preset | Controller | Decisions with legal entry | Decisions with shortlisted entry | Entries | Games with entry | Deployment hits | Attack hits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard | level3 | 8010 | 16 | 5 | 5 | 5 | 1 |
| Standard | challenger | 7439 | 25 | 2 | 2 | 0 | 0 |
| Extended I | level3 | 12766 | 14 | 1 | 1 | 0 | 2 |
| Extended I | challenger | 17539 | 13 | 2 | 2 | 2 | 3 |
| Extended II | level3 | 18874 | 23 | 6 | 6 | 1 | 8 |
| Extended II | challenger | 18319 | 14 | 2 | 2 | 0 | 2 |
| Extended III | level3 | 26353 | 30 | 3 | 3 | 1 | 7 |
| Extended III | challenger | 30926 | 21 | 2 | 2 | 0 | 9 |

Level 3 assigns entry a base score of −16 and ending the turn a score of zero. With three root candidates this gives Overwatch few chances to receive a full search evaluation. The five added weights give no direct bonus to entering Overwatch.
