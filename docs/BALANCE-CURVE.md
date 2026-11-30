# Terra II balance playtest

The default game uses 30-card decks, alternating rear deliveries, a 22 HP HQ, the later ENV thresholds and +2 printed HP for combat units. Artillery and support retain their original HP. Veterancy still grants +1/+1 every third owner turn. Existing saves keep accumulated damage, veteran ranks and remaining deck order.

## Matched results

The native simulator used the game's rules, action resolution and greedy AI for both seats. Each variant played 36 deck-seed pairs across all 12 ordered cross-faction matchups. That gives 432 matches and 864 player observations per variant. All 720 matches from a separate 12-seed pilot reproduced exactly on the original metrics. All 2,160 matches ended by round 18, before the simulation limit or deck exhaustion. The same seed selects a different deal when the deck composition changes in the first pass. All subsequent passes share the exact card order.

“Heavy” here means a 5-cost combat card, including commanders. Affordability requires the card in hand and a free forward slot at the beginning of the owner's main phase. Five supply pays for a face-up call, six leaves one for an ability. The AI deploys combat forward. A recorded first action means a deployed heavy actually spent readiness on an attack, ability or overwatch. Rates include sides that never drew a heavy. The first-turn medians include only sides reaching that milestone. [Per-seat results](../evidence/balance-curves.csv)

| Cumulative rules | Median rounds | Can call by turn 6 | Can call with 1 left by turn 6 | Heavy acts by turn 6 | Games with ENV damage by round 6 |
|---|---:|---:|---:|---:|---:|
| Original curve | 6.5 | 183/864 | 33/864 | 137/864 | 263/432 |
| 1. Decks and deliveries | 6 | 235/864 | 147/864 | 181/864 | 251/432 |
| 2. Add HQ and ENV | 8 | 254/864 | 159/864 | 190/864 | 70/432 |
| 3A. Add 2 combat HP | 8 | 261/864 | 157/864 | 195/864 | 20/432 |
| 3B. Double all original HP | 8 | 258/864 | 165/864 | 198/864 | 2/432 |

| Across the whole match | Original | Economy | HQ and ENV | +2 combat HP | Double all HP |
|---|---:|---:|---:|---:|---:|
| Median owner turn of first affordable heavy | 4 | 3 | 4 | 4 | 5 |
| Median owner turn of first heavy deployment | 4 | 4 | 4 | 5 | 5 |
| Median owner turn of first heavy action | 5 | 4 | 5 | 5 | 5 |
| Sides deploying any heavy | 200 | 254 | 334 | 355 | 385 |
| Sides taking any heavy action | 156 | 211 | 258 | 290 | 327 |
| Activated abilities used | 169 | 165 | 311 | 586 | 863 |
| Frontline combat units reaching first VET / called | 1210/4029 | 1140/3781 | 1675/4746 | 1994/4735 | 2149/5041 |

The economy pass produced the largest improvement in access by turn six. For the narrower design target, count sides that held a heavy, had an open lane, and had kept a face-up rear generator through at least two owner turn starts. Among those sides, 157/413 (38.0%) could afford a heavy with a supply left by turn six under +2 HP. Doubling HP yielded 165/413 (40.0%). Both leave room to improve logistics. The greedy AI spends available supply on affordable calls, so a human who deliberately saves may see a different curve.

Doubling HP produced 47% more ability uses than +2 and gave 48 additional sides a heavy action, while 11 lost that opportunity. It also made early ENV damage rare. On the same seeds, double HP extended 133 matches, shortened 46 and left 253 at the same length. The default +2 profile keeps more early attrition while putting the median first heavy action at the same turn as double HP. The alternative is worth playing if repeated abilities matter more than early battlefield attrition.

## Play the same deal

From the Terra II checkout, prepare two independent desktop projects. Use the same factions and start a fresh game in both. The seed-0 default matchup is Republic VI against Southern Empire. In self-play the Empire could afford a five-cost combat card on turn 3 in both builds. Its first heavy acted on turn 6 in both. The +2 match ended on round 10 with a Republic win. The doubled-HP match ended on round 7 with an Empire win.

```sh
python3 -B tests/balance/curve.py build/balance-seed-0 --prepare-games 0
(cd build/balance-seed-0/plus2 && qos run .)
(cd build/balance-seed-0/double && qos run .)
```

The preparation command requires a new output directory. Each project has its own default save disk. The regular Terra II build continues to shuffle new matches normally.

## Reproduce the sweep

With the sibling QOS and FP-RISC checkouts and the native compiler built, run the following from Terra II.

```sh
python3 -B tests/balance/curve.py build/balance-curves.csv --seeds 36
```

Seed index i uses shuffle seeds 8675309 + 1973i and 4242 + 997i for the two seats. Zero in a milestone column means the player never reached it. Winner 1 is the first seat and winner 2 the second. The harness records a truncated game as winner 0. It uses the same empty-deck damage fix in every pass.

### Human Continuity Project supply revision

With the revised Overwatch rules held fixed, the AI played both versions of the 30-card deck on the same 36 seeds against each of the other three factions, from both seats. Adding one The Anointing and one The Sustaining in place of one Strike Acolytes and one Sword Wardens raised heavy deployments by the end of the sixth owner turn from 75/216 (34.7%) to 96/216 (44.4%). This comparison measures the deck change separately from the Overwatch change.

The [faction specialisation and card power curves proposal](2026-12-01-FACTION-SPECIALISATION-AND-CARD-POWER-CURVES.md) builds on these measurements and starts with a read-only audit of the current card catalogue.

The [faction design experiment](FACTION-DESIGN.md) applies the proposed credit audit and tests experimental card changes with learned opponents.
