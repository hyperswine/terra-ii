# Logistics decisions and the second reserves pass

30 December 2026 · FP-RISC 0.24.0 · Doctrine rules, Levels 2 and 3

This page settles the five open logistics decisions of the
[18 December proposal](2026-12-18-LOGISTICS-AND-ENVIRONMENT-REWORK.md) with
paired trials, records the AI weight search that followed, and reports a
second pass on [round-six reserves](2026-12-20-RESERVES.md). The proposal's
other five open decisions concern weather and neutral creatures and were
tested in the [weather trial](2026-12-20-ENV-WEATHER-TRIAL.md).

## Summary

| Decision | Result | Rule after this page |
|---|---|---|
| Requisition price | No tested price eliminates the Republic gain while preserving the drop in starved starts. | 2 + hand size, unchanged |
| Requisition cap | Removing it changed almost nothing for this AI. | Once a turn, unchanged |
| Capture timing | Mean length differs by 0.09 rounds at Standard. | Immediate, unchanged |
| Capture cap | A cap of 2 a turn removed 9% to 14% of captured supply with small changes in aggregate wins. | No cap, unchanged |
| Heavy reward or scrap | The reward raises captured supply by 16% to 27%. Winners take about nine tenths of all captured supply. | Scrap, unchanged |
| Enemy-side salvage | More than doubles recoveries with small changes in aggregate wins. | Not adopted yet: the player has no way to aim at the enemy row |
| Scrap decay | Roughly halves recoveries and reduces leftover scrap. | No decay, unchanged |
| Logistics AI | Candidate 12 won more games on unseen deals. Only this candidate was tested there. | Adopted for logistics matches |
| Reserve costs | Network could rarely pay for its reserve and Republic almost always could. | Republic 8, Network 4, HCP 4, Hiveform 3 |

Three findings guide the next balance pass.

- **Republic VI uses requisition most.** With requisition alone at the
  chosen price it makes 67% of requisitions at Standard and 48% at Extended II.
  NER also runs short (920 and 1,714 starved starts without logistics).
  Republic gains 6.7 and 6.2 wins per 100 respectively. The owner accepted this shift
  on 30 December 2026. New matches now start with logistics on, and
  **L** on the faction screen turns it off.
- **The published reserves numbers no longer reproduce.** The faction
  rework and the balance pass changed the rules after
  `evidence/reserves-v1` was recorded. Of its 1,920 games, 427 now play out
  differently, control games included. With the pre-adjustment prices on the tuning deals,
  Automaton Network had the lowest access.
- **Reserves remain optional.** On fresh Level 2 deals with logistics on,
  three factions missed the 65% deployment target. The top-to-bottom
  win spread also widened when reserves were added. See section 6.

## Method

Every arm plays the same shuffled decks from both seats: all 30 ordered
pairs of different factions on each deal, with deck seed
`8675309 + 1973 × deal + 997 × faction`. Logistics arms use 100 new deals
(1000 to 1099), so 3,000 games an arm, at Standard and Extended II
length. Sections 1–3 use frozen Level 2 weights without the logistics tail.

The variants are selected by a new field, `m.lgTrial`, described at the
top of [`src/logistics.fpr`](../src/logistics.fpr). It is 0 in play, is not
saved, and no key sets it. `tests/balance/logistics-check.fpr` exercises
the price, cap, timing, salvage and decay rules.

Changed-winner counts compare each arm to its control. Subtracting
two such counts does not measure how often those arms disagree with
each other. Small differences here are descriptive. Deals share factions,
decks, seats and lengths, so individual games are not independent.

- **Starved starts** are turn starts with one card or none in hand, after
  the draw.
- **Wasted** is supply above the carryover limit when a turn ends.
- **Changed winners** counts games whose winner differs from the control
  game on the same deal.

## 1. Requisition price and cap

Standard length, 3,000 games an arm
([data](../evidence/logistics-v2/requisition-0.csv),
[Extended II](../evidence/logistics-v2/requisition-2.csv)):

| Price | Requisitions | Starved starts | Wasted supply | Decks emptied | Changed winners | Republic wins of 1,000 |
|---|---:|---:|---:|---:|---:|---:|
| No requisition | 0 | 4,132 | 20,042 | 13 | 0 | 578 |
| 1 + hand | 4,420 | 1,099 | 10,302 | 48 | 109 | 652 |
| **2 + hand** | 3,634 | 1,535 | 8,650 | 34 | 94 | 645 |
| 3 + hand | 3,069 | 1,948 | 7,616 | 32 | 82 | 638 |
| 4 + hand | 2,514 | 2,313 | 7,446 | 22 | 66 | 626 |
| 6 + hand | 1,650 | 2,934 | 8,639 | 15 | 48 | 615 |
| 8 + hand | 941 | 3,426 | 11,742 | 18 | 31 | 597 |
| 2 + hand, hand of 2 or fewer | 3,316 | 1,536 | 10,480 | 29 | 91 | 642 |
| 2 + hand, no cap, +2 per repeat | 3,739 | 1,375 | 8,030 | 43 | 98 | 649 |

Requisition does what it was meant to: at the proposed price it removes
63% of starved starts and 57% of wasted supply. First-seat wins move by
10 games in 3,000, which is noise.

More expensive draws generally reduce demand and increase starvation.
Deck exhaustion is not monotonic (32 at 3 + hand versus 22 at 4 + hand
and 34 at 2 + hand). At Extended II, Republic wins 572 at 3 + hand
versus 564 at 2 + hand. Nothing in the range gives the recovery without the
Republic gain, so the trial gives no reason to move from 2 + hand.

The low-hand rule and the uncapped rule cannot be judged from these
games. The Level 2 scorer almost never requisitions with three or more
cards, and rarely wants a second draw, so both variants play nearly the
same games as the proposed rule. They would matter against a player who
cycles cheap cards. The cap stays because it is the simpler rule and it
closes that door.

### Who requisitions

Standard length, 1,000 sides a faction
([data](../evidence/logistics-v2/factions-0.csv)):

| Faction | Starved starts without | Requisitions | Starved starts with | Wasted without | Wasted with | Wins without | Wins with |
|---|---:|---:|---:|---:|---:|---:|---:|
| Republic VI | 2,345 | 2,420 | 878 | 14,173 | 6,514 | 578 | 645 |
| Southern Empire | 64 | 99 | 17 | 505 | 209 | 587 | 568 |
| Automaton Network | 311 | 233 | 106 | 1,148 | 374 | 560 | 549 |
| Human Continuity Project | 334 | 278 | 18 | 1,452 | 535 | 386 | 371 |
| Hiveform | 158 | 86 | 80 | 468 | 271 | 416 | 403 |
| NER | 920 | 518 | 436 | 2,296 | 747 | 473 | 464 |

Republic starts 23% of its turns with one card or none and loses 1.4
supply a turn to the carryover limit. Every other faction is below 10%
and 0.25. So Republic makes 67% of all requisitions, and requisition
turns its unused supply into cards. At Standard length this lifts the
faction that already shares the lead. At Extended II Republic rises from
502 to 564 while Empire leads on 655, so there the same change narrows
the field.

## 2. Captured logistics

Standard length ([data](../evidence/logistics-v2/capture-0.csv),
[Extended II](../evidence/logistics-v2/capture-2.csv)):

| Capture rule | Supply captured | Share to the winner | Mean rounds | Changed winners | First-seat wins |
|---|---:|---:|---:|---:|---:|
| No capture | 0 | | 9.98 | 0 | 1,396 |
| **Immediate** | 14,266 | 90% | 9.65 | 153 | 1,389 |
| Delayed to next income | 14,289 | 89% | 9.74 | 132 | 1,378 |
| Immediate, at most 2 a turn | 13,008 | 89% | 9.66 | 152 | 1,388 |
| Delayed, at most 2 a turn | 13,058 | 89% | 9.75 | 132 | 1,382 |

Capture rewards the side that is already winning. Nine tenths of the
supply goes to the eventual winner, at Extended II 94%. It shortens games
by a third of a round and changes about 5% of winners, without moving
seat balance.

Delaying the credit keeps games a tenth of a round longer and changes 21
fewer winners in 3,000. That is at the edge of the noise, and a delayed
credit arrives after the carryover limit has been applied, which the
proposal asked not to do silently. Immediate credit stays.

The cap of 2 removes 9% of captured supply at Standard and 14% at
Extended II. First-seat wins shift by −1 and 0 respectively. Snowballing at this level does
not justify a second rule.

## 3. Heavy reward or scrap, salvage and decay

Standard length ([data](../evidence/logistics-v2/scrap-0.csv),
[Extended II](../evidence/logistics-v2/scrap-2.csv)):

| Rules | Recoveries | Scrap left at the end | Supply captured | Wasted supply | Changed winners |
|---|---:|---:|---:|---:|---:|
| Storage and scrap | 105 | 4,751 | 0 | 16,462 | 31 |
| With enemy-side salvage | 242 | 4,622 | 0 | 16,544 | 32 |
| With decay | 59 | 1,270 | 0 | 16,509 | 30 |
| Capture and scrap | 93 | 4,425 | 14,161 | 17,981 | 164 |
| Capture and a Heavy reward, no scrap | 0 | 0 | 16,503 | 22,429 | 167 |

- **Heavy reward against scrap.** Paying 1 supply for a Heavy kill raises
  captured supply by 16% at Standard and 27% at Extended II, with 89% to
  91% of it going to the winner, and wastes more supply than playing
  with no logistics at all. That comparison also disables depot storage.
  Holding storage enabled (6:32 vs 6:0), Standard waste rises from 17,981
  to 18,472. The 31 flips above measure storage and scrap together.
- **Scrap is rarely used.** Only Republic and Empire have a recovery
  crew. They recover once in 29 games at Standard length and once in 6 at
  Extended II, and most scrap is still on the board at the end. Depot
  storage and scrap together cut Standard waste by 18%. Scrap needs the other factions' recovery hooks from the
  proposal before it is a mechanic most games see.
- **Enemy-side salvage** more than doubles recoveries (105 to 242, and 507
  to 1,046 at Extended II) with little change in aggregate wins. The evidence
  supports it. It is not switched on because the J targeting in
  `src/input.fpr` only walks the player's own rows. The rule is in
  `src/logistics.fpr` behind `lgTrial` 64 and needs that input work first.
- **Decay** removes three quarters of the scrap left on the board and
  halves recoveries. Piles are capped at 4 a tile and do not block
  anything, so there is no clutter to clear. No decay.

## 4. Combined rules and the AI

Twelve signed candidates for five new scorer weights (requisition,
capture value, salvage, repair, crew placement) each played one seat
against the frozen policy under the combined rules, on deals 2000 to 2049
([Standard](../evidence/logistics-v2/train-0.csv),
[Extended II](../evidence/logistics-v2/train-2.csv)). Candidate 12, which
values a capture at three times its printed supply instead of one, was
ahead at both lengths with 1,521 of 3,000 each. Candidate 2 also
finished above half (1,502 and 1,504). Only candidate 12 went to the
held-out comparison.

On unseen deals 3000 to 3199
([Standard](../evidence/logistics-v2/test-0.csv),
[Extended II](../evidence/logistics-v2/test-2.csv)):

| Length | Games | Frozen wins | Candidate wins | Gained | Lost | Difference | Naive 95% interval |
|---|---:|---:|---:|---:|---:|---:|---|
| Standard | 12,000 | 6,000 | 6,063 | 304 | 241 | +0.53 points | +0.14 to +0.91 |
| Extended II | 12,000 | 6,000 | 6,088 | 489 | 401 | +0.73 points | +0.25 to +1.22 |

These are approximate paired normal intervals. With N games, G gains and
L losses, use d = (G − L)/N and d ± 1.96 × sqrt(((G + L)/N − d²)/N).
They ignore dependence within deals. The archived totals cannot support
a deal-level bootstrap, so the small gains are descriptive.
`G.weights` now adds these weights in a logistics match. Matches without
logistics score exactly as before. Candidates 5 and 6 changed no winners
in training. Candidate 5 changed
Extended II recoveries from 349 to 354 and requisitions from 3,860 to
3,861. Aggregate counts cannot establish identical decisions.

Combined rules against no logistics, same 3,000 deals
([frozen](../evidence/logistics-v2/combined-frozen-0.csv),
[shipped weights](../evidence/logistics-v2/combined-shipped-0.csv)):

| Length | Controller | Changed winners | Mean rounds | Starved starts | Wasted supply | Captured by the loser | First-seat wins | Republic wins of 1,000 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Standard | No logistics | 0 | 9.98 | 4,132 | 20,042 | | 1,396 | 578 |
| Standard | Frozen | 220 | 9.69 | 1,720 | 6,903 | 10% | 1,366 | 647 |
| Standard | Shipped | 292 | 9.50 | 1,607 | 4,484 | 17% | 1,346 | 649 |
| Extended II | No logistics | 0 | 15.22 | 8,284 | 87,789 | | 1,530 | 502 |
| Extended II | Frozen | 232 | 15.40 | 2,916 | 65,310 | 6% | 1,502 | 555 |
| Extended II | Shipped | 424 | 14.52 | 2,122 | 42,962 | 16% | 1,504 | 608 |

With the shipped weights both sides hunt logistics targets. The losing
side's share of captured supply rises to about a sixth at both lengths,
and at Extended II half the wasted supply is put to use. Two costs remain. First-seat wins
fall from 46.5% to 44.9% at Standard length, further from even. Republic
gains 7 wins per 100 at Standard and 11 at Extended II.

## 5. Reserves, second pass

With logistics **off**, frozen Level 2 scoring and the previous costs (Republic 6, Empire 4,
Network 6, HCP 5, Hiveform 4, NER 5), 40 new deals at each of the four
lengths gave 4,800 pairs of games
([data](../evidence/reserves-v2/tuning-before.csv)):

| Faction | Could ever pay | Called | Wins without reserves | Wins with | Change |
|---|---:|---:|---:|---:|---:|
| Republic VI | 93% | 86% | 906 | 1,080 | +174 |
| Southern Empire | 71% | 68% | 1,053 | 1,007 | −46 |
| Automaton Network | 50% | 46% | 923 | 771 | −152 |
| Human Continuity Project | 58% | 56% | 566 | 551 | −15 |
| Hiveform | 59% | 55% | 662 | 632 | −30 |
| NER | 68% | 65% | 690 | 759 | +69 |

Percentages are of 1,600 sides. A side that never calls its reserve has
nearly always failed to hold enough supply while the card was in hand.
A full front row accounts for 30 to 94 sides a faction. Reserves as
costed handed Republic 11 wins per 100 and took 9.5 from Network.

Twelve cost sets were compared on those deals. Eight are kept as files
`tuning-*.csv`. Each
step moved access and wins the same way, so the choice was the mildest
set that met three tests: every faction calls its reserve in 65% to 85%
of sides, no faction moves by more than 100 wins in 1,600, and the gap
between the strongest and weakest faction is no wider than without
reserves.

| Reserve | Cost before | Cost now |
|---|---:|---:|
| Citadel Battalion (Republic VI) | 6 | 8 |
| Imperial Breaker (Southern Empire) | 4 | 4 |
| Siege Mainframe (Automaton Network) | 6 | 4 |
| Throne of Dawn (Human Continuity Project) | 5 | 4 |
| Rift Behemoth (Hiveform) | 4 | 3 |
| Horizon Bastion (NER) | 5 | 5 |

Checked on 40 deals that played no part in the choice (2000 to 2039;
[before](../evidence/reserves-v2/unseen-before.csv),
[now](../evidence/reserves-v2/unseen-chosen.csv)):

| Faction | Called before | Called now | Wins without reserves | With, before | With, now |
|---|---:|---:|---:|---:|---:|
| Republic VI | 83% | 76% | 895 | 1,002 | 890 |
| Southern Empire | 66% | 67% | 1,006 | 973 | 938 |
| Automaton Network | 41% | 78% | 884 | 761 | 822 |
| Human Continuity Project | 63% | 83% | 596 | 610 | 653 |
| Hiveform | 57% | 81% | 684 | 698 | 773 |
| NER | 64% | 65% | 735 | 756 | 724 |

Access now runs from 65% to 83% instead of 41% to 83%. The gap between
the strongest and weakest faction is 285 wins with reserves, against 410
without them and 392 with the old costs. The largest remaining shifts are
Hiveform +89 and Empire −68 in 1,600. First-seat wins are 2,493 of 4,800
with reserves and 2,456 without. Reserves changed the winner of 593 of
the 4,800 pairs.

Empire loses ground with reserves in the archived tuning runs,
although the Breaker stayed at 4. Its opponents now field their
reserves more often. A cost of 3 for the Breaker was not tried.

## 6. Logistics and reserves together

The original reserve validation used frozen Level 2 scoring with logistics
off. The follow-up uses **40 fresh deals (4000–4039)** across all four
lengths, all 30 ordered matchups and four rule combinations. Each
combination has 4,800 games and 1,600 sides per faction. Decks are paired
within each deal. The current costs are fixed. Weather is off. Both seats
use the shipped controller for their setting, so turning logistics on
changes both the rules and the capture prior.

[Game records and reproduction](../evidence/logistics-reserves/README.md)
· [Per-length results](../evidence/logistics-reserves/by-length.csv)

| Level 2 rules | First-seat wins | Mean rounds | Winner flips from adding reserves | Faction win spread |
|---|---:|---:|---:|---:|
| Neither | 2,448 | 13.91 | — | 434 |
| Reserves only | 2,518 | 13.85 | 640 | 363 |
| Logistics only | 2,348 | 13.35 | — | 319 |
| Both | 2,461 | 12.95 | 511 | 343 |

The next table holds logistics on. The pay and deployment columns are
percentages of **all** sides in the reserves arm. Wins and their changes
are counts per 1,600 sides. Each interval resamples entire deals.

| Faction | Could pay | Deployed | Wins without reserves | Wins with reserves | Change | 95% bootstrap interval |
|---|---:|---:|---:|---:|---:|---:|
| Republic VI | 76.3% | 66.3% | 960 | 988 | +28 | −25 to +81 |
| Southern Empire | 63.7% | 59.2% | 979 | 943 | −36 | −63 to −8 |
| Automaton Network | 67.1% | 64.8% | 727 | 645 | −82 | −120 to −48 |
| HCP | 79.4% | 78.4% | 660 | 682 | +22 | −16 to +62 |
| Hiveform | 83.8% | 78.9% | 752 | 819 | +67 | +30 to +104 |
| NER | 57.2% | 53.1% | 722 | 723 | +1 | −36 to +39 |

**The proposed costs miss two of the three original checks with logistics
on.** Every point estimate moves by fewer than 100 wins, but Empire,
Network and NER fall below 65% deployment and the spread widens by 24.
Even with logistics off on the fresh deals, deployment ranges from 58.6%
(NER) to 88.2% (HCP). The earlier 65–83% range is specific to its deals.
With logistics on, deployment across all sides rises from 48.0% at
Standard to 79.5% at Extended III. A single pooled percentage hides that
difference.

Keep reserves optional. For the next search, examine NER and Empire
affordability and Network's lost wins separately. NER's low deployment
coexists with almost no change in its wins. Test any new cost set on
another held-out block before changing the defaults. This experiment did
not compare old and new prices with logistics enabled.

### Level 3 compatibility

Deal 4100 exercised the two-turn search with two sampled worlds, both
seats and the existing value network. All 480 games finished. Each row
below contains 120 games. No reserve appeared in either control.

| Rules | First-seat wins | Mean rounds | Deployments across 240 sides | Flips from adding reserves |
|---|---:|---:|---:|---:|
| Neither | 57 | 12.87 | 0 | — |
| Reserves only | 53 | 13.13 | 159 | 22 |
| Logistics only | 56 | 11.78 | 0 | — |
| Both | 58 | 11.78 | 146 | 14 |

HCP went 0 for 40 with both rules and 1 for 40 with logistics alone.
Each faction reused one shuffled deck across opponents and lengths.
More deals are needed to estimate HCP's Level 3 win rate.

## Limits

- In sections 1–5 both seats use the Level 2 scorer. It requisitions by fixed hand-size
  rules and does not cycle cards, so the low-hand rule, the cap and any
  human exploit of cheap draws need human testing.
- Level 3 uses its existing value network and the updated Level 2 prior.
  The network was not retrained.
- All results are from the macOS native build. No human matches were
  played.
- Faction win counts differ between deal sets by up to about 50 in 1,600
  with nothing changed, so a shift smaller than that on one set is not a
  finding.

## Reproduction

```sh
export FPR_PATH="$PWD/native:$PWD/src"
mkdir -p build
fpr build tests/balance/logistics-check.fpr -o build/logistics-check && build/logistics-check
fpr build tests/balance/logistics-trials.fpr -o build/logistics-trials
fpr build tests/balance/reserves.fpr -o build/reserves

# Sections 1 to 3. Replace 0 with 2 for Extended II.
build/logistics-trials summary 1000 1099 0 0:0 1:0 1:1 1:2 1:3 1:4 1:512 1:1024 1:1536 | cmp - evidence/logistics-v2/requisition-0.csv
build/logistics-trials factions 1000 1099 0 0:0 1:0 7:0 | cmp - evidence/logistics-v2/factions-0.csv
build/logistics-trials summary 1000 1099 0 0:0 2:0 2:8 2:16 2:24 | cmp - evidence/logistics-v2/capture-0.csv
build/logistics-trials summary 1000 1099 0 0:0 4:0 4:64 4:128 4:192 6:0 2:32 6:32 | cmp - evidence/logistics-v2/scrap-0.csv

# Section 4.
build/logistics-trials train 2000 2049 0 | cmp - evidence/logistics-v2/train-0.csv
build/logistics-trials test 3000 3199 0 12 | cmp - evidence/logistics-v2/test-0.csv
build/logistics-trials summary 1000 1099 0 0:0 7:0 | cmp - evidence/logistics-v2/combined-frozen-0.csv
build/logistics-trials shipped 1000 1099 0 0:0 7:0 | cmp - evidence/logistics-v2/combined-shipped-0.csv

# Section 5, with the costs now in src/cards.fpr.
build/reserves
build/reserves summary 1000 1039 | cmp - evidence/reserves-v2/tuning-chosen.csv
build/reserves summary 2000 2039 | cmp - evidence/reserves-v2/unseen-chosen.csv

# Section 6. One row per match, including the complete paired key.
build/reserves matrix 2 4000 4039 | cmp - evidence/logistics-reserves/level2.csv
build/reserves matrix 3 4100 4100 | cmp - evidence/logistics-reserves/level3.csv
```

An arm is `BITS:TRIAL`. `BITS` is the logistics setting (1 requisition, 2
capture, 4 storage and scrap) and `TRIAL` is the variant. The other
reserves-v2 files come from the same program built against a private copy of
`src` with the costs of cards 16, 56, 77 and 96 set as the file name says.
`before` is 6, 6, 5 and 4.
