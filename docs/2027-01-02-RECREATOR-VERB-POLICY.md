# Recreator verbs as data, and a policy pass

2 January 2027 · FP-RISC 0.24.0 · native, two harts, this Mac

Two changes to the experimental Recreators. The rules read each card's verb
from a table, and the Level 2 policy scores three verbs in more situations.
The first change plays identically. The second raises how often Hoist, Press
and Ram are used and leaves the win rate where it was.

## Verbs as data

`src/effects.fpr` now declares the verbs beside auras and abilities:

- `Verb`: `Press`, `Hoist`, `Overclock`, `Reassemble`, `Calibrate`, `Ram` and
  `Refit polished`, where Refit carries the id of the polished side.
- `verbOf id`, with `verbName`, `verbCost`, `verbReach` (own tiles, own tiles
  and the enemy front, or both sides), `verbHostile` and `verbSecond` (no
  second choice, a destination, or a direction).
- `salvageFrame` and `refitDiscount` for the two cards the verbs refer to.

The rules (`recOk`, `recApply`), the targeting interface, the review text, the
printed card role and the policy switch on the verb with `case`. None of them
compares a Recreator card id any more. `cards.lightMachine` names the machines
that leave 1 scrap. Ids that pick a model, a sound or a gun profile are
unchanged.

A new verb card is now one `verbOf` line, and the compiler lists every `case`
that needs a clause for a new verb.

**Equivalence.** The 192-game study (`recreators opportunities`, seeds 8 to
15) printed the same line for every game before and after, ignoring the two
timing columns. `recreators-check` printed the same output.

## Why the verbs were underused

A probe of the 96 Level 2 games on seeds 8 to 15, before the policy change:

| Verb | Decisions where legal | Scored below zero | Chosen |
|---|---:|---:|---:|
| Press | 733 | 693 | 9 |
| Hoist | 317 | 212 | 13 |
| Ram | 128 | 0 | 6 |
| Overclock | 133 | 24 | 71 |
| Calibrate | 662 | 22 | 72 |

Press and Hoist were almost always scored as worthless. Ram was always worth
something but lost to the Breaker Ram's own attack.

The cards themselves also arrive late. With the new policy, the Winch Rig
was drawn in 48 of 96 games, reached the board in 37 and had a legal Hoist in
21. Scrap Press went 61, 48 and 34. A support called in the last rounds never
acts. Reassemble was legal in 3 games of 96: two scrap rarely collect within
reach. That is a rules question and is not changed here.

## The new terms

All in `actionpolicy.recValue`, for the Level 2 policy that Level 3 also uses
to rank openings and finish turns.

| Verb | New term |
|---|---|
| Hoist | A ready fighter that has nothing to hit is carried to a front tile where it has a target: 40 + 6 per ATK |
| Hoist | A rear fighter steps in front of an exposed generator: 24 + 4 per GEN |
| Press | A unit that has acted and that a visible enemy can kill is pressed for its refund, if the supply can be kept or spent now: 18 + 6 per supply |
| Ram | When another ready fighter can then hit the uncovered rear unit, the push is scored 5 above that attack, so it goes first |
| Ram | A blocked Ram counts as a kill only if the damage that lands is enough. It used to assume 2, which Heavy resistance halves |
| Calling a Winch Rig | +26 with a fighter face up in the rear, +18 with two fighters on the board, nothing if a Rig is already out |

## Results

Recreators against the six other factions, both seats, 96 games a cell,
selected deck (mode 0). "Games" is the number of games in which the verb was
used at least once.

| Seeds | Level | Wins before → after | Press | Hoist | Ram | Overclock | Calibrate | Refit |
|---|---|---|---|---|---|---|---|---|
| 8–15 (tuned on) | 2 | 55 → 57 | 7 → 14 | 9 → 14 | 2 → 5 | 29 → 28 | 35 → 34 | 45 → 44 |
| 8–15 (tuned on) | 3 | 51 → 52 | 8 → 9 | 5 → 10 | 3 → 2 | 31 → 30 | 30 → 32 | 38 → 39 |
| 0–7 (held out) | 2 | 45 → 42 | 30 → 34 | 34 → 47 | 4 → 7 | 5 → 3 | 13 → 11 | 38 → 31 |
| 0–7 (held out) | 3 | 35 → 35 | 17 → 19 | 13 → 23 | 1 → 2 | 3 → 5 | 17 → 15 | 34 → 33 |

- **Win rate is unchanged.** Over all four cells the Recreators won 186 of
  384 before and 186 after. Paired by game, 6 results flipped to a win and 6
  to a loss.
- **Hoist use rose in every cell** and Press in every cell. Ram stays rare:
  it was used in 16 of 384 games.
- **The target of four verbs in a quarter of games is still missed** at
  Level 3, where only Refit reaches 24 games in both seed blocks.
- **Refit fell from 38 to 31 games** at Level 2 on the held-out seeds. Supply
  spent on an earlier Winch Rig is the likely cause; it was not isolated.
- **Level 3 decision time** on the held-out seeds was 3.95 ms mean before and
  after, and the peak fell from 15.9 to 15.3 ms.
- The two seed blocks differ a great deal with the policy unchanged (Press in
  7 games against 30, Overclock in 29 against 5). Eight seeds is a small
  sample, so read the four cells together.

The four other arms of the held-out run (384 games a level) moved the same
way: 193 wins before and 193 after at Level 2, 171 and 174 at Level 3.

[Before and after, per game](../evidence/recreators/policy/)

## What this leaves

- Verb use is now limited by when the cards are called and by Reassemble's
  scrap supply more than by how the verbs are scored.
- Ram competes with a free attack and costs 1 supply. If it should be used
  more, that is a card change (a cheaper Ram or more damage), not a policy one.

Both questions were then measured and tried:
[Reassemble and Ram](2027-01-02-REASSEMBLE-AND-RAM.md). They stay as
situational verbs.

## Reproduction

```sh
export FPR_PATH="$PWD/native:$PWD/src"
fpr build tests/balance/recreators.fpr --harts 2 -o build/rec
build/rec opportunities > seeds-8-15.csv
build/rec > seeds-0-7.csv
fpr build tests/balance/recreators-check.fpr --harts 2 -o build/rec-check && build/rec-check
```
