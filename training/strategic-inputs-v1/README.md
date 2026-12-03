# Strategic inputs for Extended Mode

Five signed weights extend each preset’s 20-weight action scorer. The first 20 stay at that preset’s previous checkpoint, so the paired comparison isolates the contribution of the new terms. The challenger and opponent use identical Level 2 deck lists and the same public observation and card-memory rules.

| Input | What the scorer measures |
| --- | --- |
| Support production | For an attack or artillery shot at a rear support unit, count its projected supply over its next three income phases, including alternate-turn deliveries. Current HP and the preset’s ENV threshold limit how many phases it is expected to survive. This estimates gross production at risk assuming the board otherwise stays fixed. |
| Undefended lane | Reward or penalise a deployment or lateral move for plugging an empty HQ lane within reach of an ordinary enemy attacker. Moving the last defender out of another threatened lane subtracts from the score. Artillery ignores these blockers. |
| Heavy affordability | Score ending the turn when a heavy in hand has no affordable placement now, but banking supply makes a placement affordable on the next income phase. The forecast includes the three-supply carry cap, upkeep, alternate-turn deliveries, open tiles and rear-deployment discount. |
| Veteran protection | Scale protection by veterancy and the fraction of maximum HP missing. Moving a wounded veteran into the rear or putting a unit in front of one counts positively in the input. Bringing a wounded veteran out of the rear counts negatively, including swaps. |
| HQ push | For a legal HQ attack or artillery shot, estimate the earliest lethal volley within four own turns. The input is 4 for a kill this turn, 3 next turn, down to 0 outside the horizon. It holds the formation fixed and accounts for current readiness, open lanes and artillery charge cycles. Enemy replies and future draws are outside this estimate. |

To reproduce from the repository root with Python 3 and FP-RISC on PATH, run `python3 design/strategic_train.py`. The runner first checks constructed positions. Each preset starts with the five new weights at zero. Ten evolutionary rounds each sample four signed mutations, using 120 games per candidate and a separate 384-game validation schedule. The end-turn term gets a wider mutation range so it can compete with deployment scores. Selection uses terminal match score alone. A checkpoint advances only when its validation score improves.

The final test uses 128 previously unseen deal blocks per preset. Each covers all 12 ordered distinct-faction pairs, swapping which seat plays the challenger on identical deals, for 3,072 games. The 95% intervals resample whole deal blocks. A zero-weight mirror check verifies complementary outcomes and identical match lengths on seat swaps.

## Held-out results

| Preset | Win–draw–loss | Match score (95% interval) | Support | Lane | Save | Veteran | HQ push |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1534–0–1538 | 49.93% (49.22%–50.68%) | 2 | 0 | -24 | 1 | 2 |
| 2 | 1498–0–1574 | 48.76% (47.98%–49.58%) | 2 | 0 | -12 | -2 | 2 |
| 3 | 1562–0–1510 | 50.85% (50.42%–51.30%) | 0 | 0 | 0 | 2 | 0 |

Only Extended III showed a positive held-out gain. Its selected weights changed veteran protection alone. Extended I was close to parity and Extended II regressed. A zero weight is the result of this search and does not establish that the underlying information is worthless.
