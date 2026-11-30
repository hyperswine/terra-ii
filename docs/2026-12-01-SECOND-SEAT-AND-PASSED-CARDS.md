# Second-seat supply and the cards the AI passes over

The second player now receives one extra supply after normal income on their first turn. Ordinary openings give the first player two supply and the second player three. The grant follows the seat when a rematch swaps controllers. Gross generated supply in the recap still measures HQ and board production. On the previous matched evaluation this opening brought first-seat wins from 82.0% to 66.1%. Republic VI’s score against the Human Continuity Project fell from 35.9% to 27.0%. [Original matched experiment](2026-12-01-OPENINGS-AND-CARD-USAGE.md)

## When a legal deployment loses the decision

On 256 fresh seeds starting at 985000, the live generalist played each of the six faction pairs with the same decks in both seat orders. That gave 3,072 normal games and 1,536 eligible games per faction. All 64 cards reached the board, and 62 deployed in at least 5% of their faction’s games. We replayed decisions for the six lowest legal-to-deployed conversion rates in the previous supply experiment, plus Commander Jake as the lowest-converting Republic card.

When the AI first passed over a selected card, we forked that exact state, made the highest-scoring legal deployment of that card, then returned both players to their normal policy through match end. The ordinary game continued separately. Each fork changes one decision. If several cards were available together, each received its own independent fork. The control winners matched the separate opening simulator in every game. Rates below count owning-side games, not copies of cards.

| Card | Games with a legal call | Games deployed | First skips followed by a same-round call | Win-rate change when called at first skip |
|---|---:|---:|---:|---:|
| Lt. Maximillan | 393 | 11 | 3 / 393 | −1.5 points (−4.4 to +1.5) |
| War Industry Depot | 609 | 39 | 5 / 609 | −4.9 points (−7.4 to −2.6) |
| Continuous Surveillance Wing | 626 | 107 | 23 / 623 | −12.5 points (−15.4 to −9.6) |
| Central Consensus Node | 710 | 122 | 21 / 702 | −9.1 points (−13.1 to −5.4) |
| Radiant Almoners | 1,039 | 194 | 21 / 1,036 | −17.5 points (−20.9 to −14.2) |
| The Executors | 476 | 107 | 22 / 464 | +0.6 points (−2.4 to +3.8) |
| Commander Jake | 634 | 223 | 52 / 616 | −4.1 points (−7.3 to −1.2) |

Intervals are paired 95% bootstrap estimates resampling whole deal seeds, conditional on seeing a skip for that card. They are exploratory per-card intervals. First skips can occur after an earlier deployment when there are duplicates. The ledger records calls before the skip, later in the same round and later in the match.

Attacking was the most frequent competing action for every card. For Maximillan, attacks accounted for 251 of 393 first skips. Calling Railgun Battery accounted for 80 and Iron Column for 22. The highest-scoring available Maximillan placement was in the rear in 291 of those 393 positions. A rear combat call costs one less supply but goes face down. The live deployment scorer assigns that placement a 65-point penalty. It scores printed attack, generation, deployment cost, drain and position. It gives no direct deployment credit for Maximillan’s army-wide attack aura, the Node’s row aura and Sync, or the Almoners’ repair and Mend. Once a unit is on the board, the policy can score activating its ability.

War Industry Depot competes with immediate military spending. Its median first skip was round six. Giving it priority at the first opportunity turned 10 losses into wins and 40 wins into losses. With Almoners the equivalent counts were 14 and 195. Both findings concern this particular timing and opponent. They do not establish that a support card is intrinsically weak.

## Would an extra deployment before passing help?

A second experiment waited until the AI actually chose to end its turn while the card was legal. This occurred in only 54 card-game pairs across the seven cards. Commander Jake had 17 such games, Continuous Surveillance Wing 13, and Central Consensus Node 24. Every best placement was in the rear. Making the call changed one result, a loss becoming a win for the Node’s side. Maximillan, War Industry Depot, Radiant Almoners and The Executors had zero such games. Their competing actions generally removed the deployment opportunity before the turn ended. [End-turn decisions](../evidence/second-seat-v1/end-turn-first-skips.csv) · [End-turn results](../evidence/second-seat-v1/end-turn-forced-call-results.csv)

The best next test is to value Maximillan’s aura by the number of face-up allies that can still attack and compare deploying him before those attacks with deploying him afterward. The first-skip test identifies him as genuinely overlooked, but gives no clear win-rate benefit to playing him unconditionally. For War Industry Depot, the equivalent targeted question is whether there are enough rounds left and enough future purchases to recover the four-supply investment. Only the second-seat opening rule was adopted in this study.

The subsequent Empire playtest changes the Depot’s generation and Maximillan’s combat stats and measures their deployment on fresh deals. [Credit curve playtest and results](2026-12-01-EMPIRE-CARD-CURVE.md)

## Reproduce

Use revision `93f2b57` for the recorded results, which predate the adoption of the Empire card changes.

From the Terra II root with the sibling FP-RISC and QOS repositories available:

```sh
python3 -B design/passedcards.py --out /tmp/terra-passed-cards
```

[All 64 card usage counts](../evidence/second-seat-v1/usage.csv) · [First-skip decisions and paired outcomes](../evidence/second-seat-v1/first-skips.csv) · [First-skip summary](../evidence/second-seat-v1/forced-call-results.csv)
