# Reassemble and Ram: why they are rare, and six rules trials

2 January 2027 · FP-RISC 0.24.0 · native, two harts, this Mac

Reassemble and Ram are the two least-used Recreator verbs. This note measures
why, then tries six rule changes. **None of the six makes either verb common.**
Both are limited by how often their card is on the board with something to do,
which a change to the verb's numbers cannot fix.

## What limits them

192 Level 2 games (seeds 0 to 15, six opponents, both seats), current rules.

**Reassemble** (Assembly Line, one copy in 30 cards):

| Games in which | of 192 |
|---|---:|
| the Assembly Line was ever in hand | 66 |
| it was on the board | 36 |
| it was ready to act | 21 |
| it was ready with a free front tile beside it | 15 |
| a pile of 2 scrap was also in reach (the verb was legal) | 8 |
| it was used | 6 |

Scrap is not the shortage. At the end of the game the Recreators' own side
held 2 or more scrap in 99 games, and the loosest scrap rule tried on paper
(1 scrap, any column) would make the verb legal in 12 games, up from 8. The
card is: it is drawn in a third of games, arrives at turn 5 of 10 on the
median, and is called in just over half of the games where it is drawn.

**Ram** (Breaker Ram, two copies):

| | |
|---|---:|
| Games with a Breaker Ram in hand | 109 |
| Games with a ready Ram and an enemy front unit in reach | 64 |
| Games in which it rammed | 12 |
| Targets the Ram could also simply attack | 524 of 755 |
| of those, where Ram damage beats its attack | 0 |

A blocked Ram deals 2 and the Breaker Ram's attack is 2 or more, so the
blocked branch pays 1 supply for the same or less damage. The Ram is useful
where an attack is not possible (231 targets, 176 of them from the rear row)
and where a push uncovers a rear unit (311 targets).

## Trials

Seeds 8 to 15, 96 games a cell, paired with the current rules on the same
deals. Wins show results flipped to a win and to a loss.

| Arm | L2 wins | L2 Ram games | L2 Reassemble games | L3 wins | L3 Ram games | L3 Reassemble games |
|---|---|---:|---:|---|---:|---:|
| Current rules | 57 | 5 | 2 | 52 | 2 | 2 |
| Ram costs 0 | 56 (+0/−1) | 8 | 3 | 52 | 2 | 2 |
| A blocked Ram deals 3 | 57 | 7 | 2 | 52 | 3 | 2 |
| A push also deals 1 | 57 | 6 | 2 | 51 (+0/−1) | 4 | 2 |
| Ram leaves the unit ready, once a turn | 56 (+0/−1) | 5 | – | 53 (+1/−0) | 7 | – |
| Reassemble needs 1 scrap | 57 | 5 | 2 | 52 | 2 | 4 |
| Second Assembly Line for a Scrap Press | 54 (+0/−3) | 7 | 7 | 49 (+2/−5) | 4 | 5 |

- No arm brings either verb near the 24-game target.
- No arm changes the win rate, apart from the deck swap.
- **The deck swap is confounded.** Press use fell from 14 games to 1 because
  the removed copy was the one these eight deals draw. The study has only
  eight distinct Recreator deals per seed block, so any deck change needs more
  seeds before it is read.
- The policy was adjusted for each arm only where the arm changes what a
  verb does. It was not retuned.

[Trial results](../evidence/recreators/rules/trials.csv) ·
[Situations probe](../evidence/recreators/rules/situations.csv)

## Decision

**Both stay as they are, as situational verbs** (owner, 2 January 2027).
Options 2 and 3 below are recorded and not planned.

## Options

1. **Leave both as they are** and count them as situational verbs. Hoist and
   Press are now the closer route to "four verbs in a quarter of games".
2. **Put Reassemble where it will be seen.** A second Assembly Line raised
   use from 2 games to 7 and 5. Giving the verb to a card with more copies
   would do more. Either needs a wider study first.
3. **Change what Ram is for.** Its attack dominates it. A Ram that reaches
   the rear row, or a Ram usable from the rear only, would give it a job the
   attack cannot do. Not tried here.

The six trials stay in `rules.fpr` behind `m.recTrial` (5 to 9 and 16) and are
off in every ordinary match: the 192-game study prints the same lines with
them compiled in.

## Reproduction

```sh
export FPR_PATH="$PWD/native:$PWD/src"
fpr build tests/balance/recreators.fpr --harts 2 -o build/rec
build/rec rules > trials.csv          # arms 5 to 9
build/rec rules ready >> trials.csv   # arm 16
```
