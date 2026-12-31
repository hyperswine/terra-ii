# Proposal: The Recreators as Terra II's seventh faction

**Date:** 2026-12-31

**Status:** Experimental R0–R3 build. R4 is deferred. The [balance report](../evidence/recreators/README.md) records the original design, alternatives and remaining acceptance misses.

**Scope:** Faction identity, the rules its verbs follow, the Improvisation
doctrine, a 30-card deck in the current card model, engine changes, AI and
balance work, phasing, acceptance criteria and decisions.

This follows the [intent document](2026-12-05-RECREATORS-FACTION-INTENT.md) of
5 December. That document was written before Doctrine, movement points for
every unit, logistics and scrap, round-six reserves, and the Northeastern
Reconnaissance deck. §2 lists what this proposal changes from it and why.

## 1. Identity

The Recreators win by **spending actions cleverly, not by having bigger
numbers**. Their bodies are modest and their strength is in a small set of
verbs: rearranging the board, squeezing a second action out of a unit, and
turning wreckage into machines.

Constraints carried over from the design documents:

- **Component-based recreation** (gameplay design doc). Equipment is salvaged
  and reconfigured, so salvage acts on material already on the table.
- **A utility faction, early to balanced** (design aggregation, decisions
  table). Stats stay modest. Refit provides the "slow start, high ceiling".
- **Scrappy and polished at the same time** (physical design doc). A Refit
  turns a scrap-side unit into its polished side, visibly.
- **Not unreliable.** No randomness on any Recreator card.
- **Not denial.** Jam, EMP, Cripple, Sabotage and reveal belong to Northeastern
  Reconnaissance. The Recreators rearrange and recompute.

Leader: Master Lucas. Naming register: workshop and engineering terms.
Doctrine name: **Improvisation** (design aggregation §4.3).

## 2. What changes from the intent document

| Intent (5 December) | This proposal | Why |
|---|---|---|
| Never said when a verb fires | Every verb is an **activated ability**: a ready, face-up unit spends its action, as existing abilities do (§3.1) | On-call verbs could be replayed with Recall. Activated verbs already have an action type, a targeting overlay and a place in the AI's action list |
| Stat changes are permanent, with no limit | Permanent, but **one tuning per unit** (§3.2) | A repeatable +1 ATK is the unbounded growth that Contraption Tier was dropped for |
| Wrecks as targets ("RULES.md leaves destroyed units tilted in their slots") | Verbs act on **scrap piles**, which the logistics rules already track per tile (§4) | Wrecks are not game state: a destroyed unit's slot empties and the wreck is drawn for a few seconds. RULES.md has no such rule |
| Salvage Line copies an enemy wreck at half stats | Assembly Line builds a generic **Salvage Frame** from scrap | "Faction-locked cards only" is a settled rule. A copy of an NER card would also hand the Recreators denial |
| Scrap Press pays the unit's full cost | Pays **max(0, printed cost minus 1)** | A face-down call costs 1 less, so full cost made supply from nothing |
| Calibration Rig: enemy −1 DEF, lethal or not undecided | Enemy **−1 ATK**, floor 0 | Not lethal, symmetric with the ally branch, and health keeps one meaning |
| Winch Rig, Tow Crawler and Breaker Ram as three position cards | Winch Rig and Breaker Ram, each with a job ordinary movement cannot do (§5) | Every unit now moves and swaps with MP, and HCP pushes and throws |
| 22 candidate verb cards, no deck | 16 cards, 30 copies, with generators, anti-air artillery, an aircraft, a heavy and a reserve (§6) | Every deck needs these to work under today's rules |
| Jury-Rig Crew repairs a wreck to 1 HP | Dropped | For 1 supply it returned a 5-cost Heavy at full ATK |
| Exact-value and meta cards (Precision Cutter, Leveller, Polarity Inverter, Lead Crew, Reverse Engineer and others) | Held for a later fork expansion, each with the fix it needs (§10) | Each has a defect as written. The first deck should measure the core before these are added |
| "Level 3 whole-turn search makes the faction playable" | Each verb gets a Level 2 policy term (§9) | Level 3 branches on three opening actions and completes each turn with the Level 2 policy. It does not search a whole turn |

Kept from the intent: one verb per card, verbs touch only what the game
already has, effects resolve immediately, no randomness, visible information
only, at most one targeted verb per card, and about half the deck plain.

## 3. Rules every Recreator verb follows

### 3.1 Timing

A verb is an activated ability. The unit must be ready and face up, and using
the verb spends its action for the turn. A unit called this turn cannot use
its verb, as with any other action. Some verbs also cost supply.

Recall needs no special rule. A recalled unit comes back as a fresh unit that
cannot act on the turn it is called, so a verb is never used twice in a turn
by recalling.

### 3.2 One tuning per unit

A unit can receive **one** permanent stat change from a Recreator verb in its
life on the board. The unit shows a TUNED tag and cannot be chosen by another
tuning verb, from either side. Recall discards the tuning, as it discards
Hiveform evolutions.

In the first deck only Calibrate tunes. The rule is written generally because
the held cards in §10 need it.

### 3.3 Which number a card means

- **ATK** on a Recreator card means the unit's stored attack: printed ATK plus
  veterancy and earlier changes. Auras, doctrine bonuses, cripple and weather
  are not counted.
- **HP** means current health. Barrier and FP are not health.
- **Cost** means printed supply cost. A Salvage Frame's cost is 0. A refitted
  unit's cost is its scrap side's cost.

### 3.4 Targets

Only Press may target a face-down friendly unit. Other unit targets must be face up. Neutral mobs and the Dummy Emplacement
cannot be targeted. A verb with a reach uses "within one column", the reach
attacks and recovery already use.

## 4. Improvisation doctrine: scrap

Today a destroyed Heavy leaves 2 scrap on its tile, capped at 4 a tile, when
logistics is on. Scrap is public, stays when the tile is reoccupied, and can
be recovered from the acting side's own two rows within one column.

Improvisation makes three changes, all for the Recreator side only:

1. **Scrap is tracked in every match that has a Recreator side**, whatever the
   logistics setting. The opponent's scrap abilities still follow the
   logistics setting.
2. **Only Spring Drone, Patchwork Walker and Breaker Ram yield 1 scrap. Supports, aircraft, artillery and infantry yield zero.** A Recreator Heavy
   leaves 2, as any Heavy does. The Salvage Frame leaves none.
3. **Recreator verbs reach scrap on the enemy front row** within one column,
   as well as their own two rows. This is the enemy-side salvage rule that
   the [30 December trials](2026-12-30-LOGISTICS-AND-RESERVES-TRIALS.md)
   tested and did not adopt because the player could not aim at the enemy
   row. Ability targeting can aim there.

Scrap is spent by Refit and Reassemble (§5). It is not a currency: it stays on
tiles, and the opponent can stand on it or, as the Southern Empire, take it
from their own side.

## 5. The verbs

Six active verbs and Refit. "S" is the supply cost on top of the unit's action.

| Verb | Card | S | Target | Effect |
|---|---|---:|---|---|
| **Hoist** | Winch Rig | 0 | another own unit, then an empty own tile that unit may occupy | Moves it there. Costs the moved unit no MP, works on a unit with 0 MP, and keeps an artillery charge. Overwatch and counter-fire are cleared, as for any move. Does not trigger enemy overwatch |
| **Overclock** | Overclock Bench | 1 | the own unit in front of the Bench or beside it, which has already acted this turn | It becomes ready again and takes 1 damage, which armour and Heavy resistance do not reduce. A target must have spent an action this turn, be unjammed and operational and have received no grant this turn. Calls and moves never qualify. Lethal damage kills the target before another action. Aircraft cannot be overclocked |
| **Press** | Scrap Press | 0 | another own unit, face up or face down | Destroys it. Gain max(0, printed cost − 1) supply. It leaves scrap as its death normally would. It raises no ENV and pays no capture |
| **Reassemble** | Assembly Line | 0 | a scrap pile of 2 or more in reach, then an empty own forward tile within one column | Spends 2 scrap and places a Salvage Frame there. Enemy overwatch reacts as to a call |
| **Calibrate** | Calibration Crew | 1 | an untuned unit within one column, either side, either row | Own unit: +1 ATK. Enemy unit: −1 ATK, floor 0. The unit is tuned (§3.2) |
| **Ram** | Breaker Ram | 1 | an enemy forward unit within one column, then left or right | If the next tile that way is empty, the unit moves there and its overwatch is cleared. If the tile is occupied or off the board, it takes 2 damage instead. A mark follows a pushed unit |
| **Refit** | Patchwork Walker, Mining Crab | 2 | itself | Becomes its polished side (§6.2). Scrap on its own tile or within one column on its own side pays first, 1 scrap for 1 supply |

Two of these are forks in the intent's sense: Calibrate asks whose unit, and
Ram asks whether the next tile is free.

Intended lines of play:

- Charge the Gauge Battery, Overclock it from the Bench behind it, and fire
  in the same turn. This is the intent's "charge artillery instantly".
- Hoist a unit called last turn straight to the lane that just opened.
- Ram a defender sideways out of its column, then attack the rear unit it
  was covering.
- Press a unit that ENV or the enemy will kill anyway, and Refit a Walker
  with the supply and scrap.

## 6. The deck

Ids 120–135 for the deck, 136–139 for the polished sides, the Salvage Frame
and the reserve. Faction number 6. Stats are in card order: cost / ATK / DEF /
GEN / drain / kind / soft. DEF is printed health before the frontline bonus
of the match length. Copies sum to 30.

### 6.1 Cards

These are the five-card trial values adopted after the first pass. Relative to the initial proposal, Parts Caravan gains 1 DEF and 1 GEN, Overclock Bench costs 1 less and gains 1 DEF and 1 GEN, Tinker Militia gains 1 ATK and 1 DEF, Calibration Crew gains 1 ATK and Gauge Battery costs 1 less and gains 1 ATK and 1 DEF. All 30 copy positions are unchanged.

| Id | Card | Stats | Copies | Role and text |
|---:|---|---|---:|---|
| 120 | Parts Caravan | 2 / 0 / 4 / 2 / 0 / 1 / 0 | 3 | delivery generator (the starter convoy rule) |
| 121 | Workshop | 3 / 0 / 4 / 2 / 0 / 1 / 0 | 2 | generator |
| 122 | Scrap Press | 2 / 0 / 4 / 0 / 0 / 1 / 0 | 2 | **Press** |
| 123 | Winch Rig | 2 / 0 / 3 / 0 / 0 / 1 / 0 | 2 | **Hoist** |
| 124 | Overclock Bench | 2 / 0 / 4 / 1 / 0 / 1 / 0 | 1 | Generator. **Overclock** |
| 125 | Assembly Line | 3 / 0 / 3 / 1 / 0 / 1 / 0 | 1 | generator. **Reassemble** |
| 126 | Spring Drone | 1 / 1 / 1 / 0 / 0 / 0 / 0 | 2 | Hard, 2 MP. Disposable construct that leaves 1 scrap |
| 127 | Tinker Militia | 1 / 2 / 3 / 0 / 0 / 0 / 1 | 3 | plain infantry |
| 128 | Rivet Gang | 2 / 2 / 3 / 0 / 0 / 0 / 1 | 2 | plain infantry |
| 129 | Calibration Crew | 2 / 2 / 3 / 0 / 0 / 0 / 1 | 2 | infantry. **Calibrate** |
| 130 | Patchwork Walker | 3 / 2 / 4 / 0 / 0 / 0 / 0 | 3 | Hard vehicle, 2 MP. **Refit** to Polished Walker |
| 131 | Breaker Ram | 3 / 2 / 4 / 0 / 0 / 0 / 0 | 2 | Hard vehicle, 2 MP. **Ram** |
| 132 | Mining Crab | 4 / 3 / 6 / 0 / 1 / 0 / 0 | 1 | Heavy. **Refit** to Deep-Core Crab |
| 133 | Gauge Battery | 3 / 4 / 3 / 0 / 1 / 2 / 0 | 2 | anti-air artillery |
| 134 | Geared Survey Wing | 3 / 2 / 2 / 0 / 1 / 0 / 0 | 1 | air wing. The prototype's cheap Clockwork Scout, without recon |
| 135 | Master Lucas | 5 / 2 / 5 / 0 / 0 / 0 / 1 | 1 | commander. While he is face up, Refit costs 1 less |

Eight of the 16 cards have a verb and eight are plain, counting Lucas's
passive as plain. Fourteen of the 30 copies carry a verb.

### 6.2 Cards outside the deck

| Id | Card | Stats | How it appears |
|---:|---|---|---|
| 136 | Polished Walker | 3 / 4 / 6 / 0 / 1 / 0 / 0 | Refit of 130. Heavy, 2 MP |
| 137 | Deep-Core Crab | 4 / 5 / 8 / 0 / 2 / 0 / 0 | Refit of 132. Heavy |
| 138 | Salvage Frame | 0 / 2 / 2 / 0 / 0 / 0 / 0 | Reassemble. Hard, 1 MP. Cannot be recalled or refitted. Leaves no scrap |
| 139 | Grand Walking Engine | 5 / 7 / 12 / 0 / 2 / 0 / 0 | round-six reserve. Heavy, 1 MP, no verb |

A Refit keeps the unit's damage taken, veterancy, age, tuning and statuses.
Its ATK, maximum health and current health each rise by the printed
difference. Recalling a refitted unit returns the scrap-side card.

### 6.3 Deck shape

| | Cards | Distinct | GEN ≥ 1 | Artillery | Air | Heavy in deck |
|---|---:|---:|---:|---:|---:|---:|
| Recreators (experimental) | 30 | 16 | 7 | 2 | 1 | 1, or up to 4 after Refits |
| Southern Empire | 30 | 17 | 6 | 2 | 1 | several |
| Hiveform | 30 | 16 | 7 | 2 | 2 | 3 |

Notes on the numbers:

- **Eleven support copies** is more than any other deck, and the rear has
  five slots. This is deliberate pressure: a Recreator player chooses which
  machines to run, and the Press turns the ones no longer needed into supply.
  It is also the first thing to check in the R0 baseline (§9).
- **No aura.** The other commanders carry an attack aura. Lucas's discount
  keeps the faction's strength in verbs.
- **Hard bodies at low ATK.** 22 copies across 12 designs have soft=0, including structures, so the ENV-8 band hurts
  the faction less than it hurts infantry decks, and its Hard casualties raise ENV
  by thirds. Low attack pays for that.

### 6.4 Logistics values

| Rule | Recreator cards |
|---|---|
| Delivery generator | 120 |
| Capture value 2 | 120, 121 |
| Capture value 1 | 125 |
| Storage depot | 120, 121 |

## 7. Design credits and budget curve

A proposed Recreator column for the
[specialisation proposal](2026-12-01-FACTION-SPECIALISATION-AND-CARD-POWER-CURVES.md):

| Supply cost | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Recreator budget | 8 | 17 | 28 | 42 | 52 |

| Attribute efficiency | Recreators |
|---|---:|
| Attack | 1.3 |
| HP | 1.2 |
| Armour | 1.0 |
| Supply generation | 1.0 |
| Healing | 1.0 |
| ENV resistance | 0.8 |
| Verbs (new row) | 0.7 |

A multiplier below one makes the attribute cheaper. So stats are dear and
verbs are cheap, with a low early budget and a late budget near the others.
Polished sides are priced at their scrap side's supply cost plus the Refit
price.

The credit model has no price for any Recreator verb. It prices healing,
damage and denial only. These starting prices are guesses for the audit to
replace with measured values:

| Verb | Starting credits per use | Basis |
|---|---:|---|
| Hoist | 2 | one move, with no MP cost |
| Overclock | 6 | about one attack by a 2-ATK unit |
| Press | 0 | converts value already on the board |
| Reassemble | 8 | the Salvage Frame's stats |
| Calibrate | 3 | one point of attack |
| Ram | 4 | 2 damage at the damage price, less a discount for the miss when the tile is free |

## 8. Engine changes

R0 includes explicit Difficulty.trainedDeck 6 and hidden-deal checks at all three levels. The fallback gives HCP. Register the following data:

- `cardOf 120..139`, `deckRec`, and `facName`, `facShort`, `facDeck` and
  `facIds` for faction 6, with `numFactions = 7`;
- roster membership in `infantry`, `heavy`, `airWing`, `antiAir`,
  `moveAllowance` and `reserveIds`;
- `Bal.delivery`, `Lg.captureValue` and `Lg.isStorageDepot` entries (§6.4);
- flavour lines, card plates and models, with reused meshes at first.

Later phases add mechanics:

| Mechanic | Where | Shape |
|---|---|---|
| Scrap for a Recreator side | `logistics.fpr`, the death path in `rules.fpr` | scrap tracked when either side is faction 6; 1 scrap for 126, 130 and 131 only; enemy front row in reach for Recreator verbs, which the `enemySalvage` trial already implements for all sides |
| Tuning | unit record | `tuned : Int`, cleared by recall with the rest of the unit |
| Refit | self-target spatial action | `ASpatial s z c z c z c`: spend the action and the price, replace the id, adjust `atk` and `hp` |
| Two-target verbs (Hoist, Reassemble, Ram) | the `ASpatial` action HCP already uses | first target, then a destination |
| One-target verbs (Overclock, Press, Calibrate) | ASpatial | repeat the target for one-click resolution. Rows 3 and 4 encode enemy front and rear for Calibrate, row 3 enemy scrap for Reassemble |
| Readiness grant | `acted` and `granted` flags | Only a spent, surviving, unjammed unit that took an action this turn qualifies. Calls and movement never qualify. One grant per unit, independent of Empire participation |
| Salvage Frame | the call path | placed like the Mother's Swarmlings, from no card |
| Lucas's discount | Refit price | one conditional term |

Spatial validators and resolution in rules, kept as a small closed set so cards stay data
and the AI can enumerate them:

- **Shapes:** a unit of either side within one column; an own unit in front
  or beside; any other own unit; a scrap pile in reach.
- **Payloads:** ready with self-damage; tune by side; press; push; hoist;
  assemble.

Saves, replays and features:

- the save codec gains `tuned` and the new ids, with a new snapshot version;
- replays get a new rules tag, and Refit reuses spatial tag 14;
- the base state vector and the value network keep their widths. The v12 snapshot and `terra-ii-recreators-v1` decision journal include scrap, acted and tuned flags with logistics on or off. The journal extends the observation, leaving the trained vector unchanged.

## 9. AI

- **Each verb needs a Level 2 policy term.** Level 3 picks among up to three
  opening actions and lets the Level 2 policy finish the turn, so low-ranked verbs rarely reach search. The terms carry the
  ordering: Overclock scores only for a unit that has acted and still has a
  target; Hoist scores by the lane, cover or reach it changes; Press scores
  for a unit expected to die or a support the rear no longer has room for.
- **Branching.** With n other units, Hoist offers at most n × (9 − n) ≤ 20 moves. Preserve every legal move. Rank or prune only in AI search. Measure Level 3 decision time against
  today's 2.15 ms mean and 6.6 ms peak (`tests/perf/searchshare.fpr`).
- **Opponent behaviour to check.** A good opponent should kill the Overclock
  Bench and Winch Rig, deny scrap by standing its own Salvage Crew near it,
  and keep a neighbour beside a unit the Ram could push.
- **Training.** The trained weights have no Recreator games. As with NER,
  the first release uses hand-set terms, and retraining follows the balance
  pass.

## 10. Held for a fork expansion

These candidates from the intent are not in the first deck. Each needs the
fix listed before it can return.

| Card | Fix it needs |
|---|---|
| Polarity Inverter | Only on a unit with ATK 1 or more, and never to 0 HP: as written it kills every generator and support. Counts as a tuning. The cap in the intent limits HP, so it does not stop a wall becoming a striker |
| Leveller | A cap on the result, or column 5 gives any unit 5 ATK for good. Counts as a tuning |
| Precision Cutter | Health changes with the match length (the Extended presets add 2, 4 or 6 to every unit), so "HP equals supply" plays differently in each preset. Needs a version in terms of damage taken or printed DEF |
| Pressure Valve | Lowering ENV lets it cross 4, 8, 12 or 16 a second time, and the death path pays Hiveform GENE on every crossing. Needs "a threshold pays once" first |
| Lead Crew | "Doubled" needs a meaning for each verb, or a different second outcome |
| Reverse Engineer | A whitelist of verbs, with no denial. It also bends "faction-locked cards" |
| Spare Parts Gun | Counts scrap on the field, with a cap and a stated target |
| Arc Relay | A stated direction for "next", and a rule for equal HP |
| Field Kit | A stored mode breaks "nothing persists". Could use the existing mode field |
| Shift Clock, Tuning Fork, Gear Train | No defect found. Held only to keep the first deck small |

## 11. Phasing and acceptance

| Phase | Content | Done when |
|---|---|---|
| R0 | the deck as data, verbs and Refit off | builds, plays, appears in faction select at all three levels; baseline matched results recorded, including how often the rear is full |
| R1 | Improvisation scrap, Refit, Press, Reassemble, the reserve | headless tests cover each rule in §3 to §6 and the loop tests below; saves and replays round-trip |
| R2 | Hoist, Overclock, Calibrate, Ram | headless tests cover each verb's legal targets and both outcomes of each fork; Level 3 decision time measured |
| R3 | policy terms, balance pass, credit audit column | acceptance criteria below |
| R4 | fork expansion (§10), a card at a time | each card passes its own paired trial |

Acceptance criteria:

- **No supply loop.** A headless test plays every sequence of Press,
  Reassemble, Refit and Recall up to a fixed length from a set of boards and
  finds none that ends with more supply and the same or better board.
- **Tuning is bounded.** No unit ever holds two tunings, and total ATK added
  by Calibrate in a game never exceeds the number of units that side fielded.
- **Win rate** inside the range the six existing factions occupy against each
  other in matched, seat-swapped blocks at Level 2 and Level 3. A flat 45–55%
  band is not used, because the existing factions do not meet it (NER won
  61 of 320 in the Doctrine trial).
- **Identity shows up in play.** Recreators use more abilities per game than
  any other faction, and at least four of the six active verbs are each used
  in a quarter of games or more.
- **Refit matters.** Compare enabled and disabled Refit on identical deals and seats. Report paired outcomes and uncertainty.
- **Median game length** stays within the current band.
- **Level 3 decision time** stays within twice today's mean and peak.

### 11.1 First pass results

The experimental deck won 55/96 at Level 2 and 51/96 at Level 3 on the fresh seed block. Level 3 averaged 2.600 ms with a 5.306 ms peak. With ordinary Doctrine and logistics enabled instead of the reserve trial, it won 54/96 and 49/96 respectively. Level 3 averaged 2.650 ms with a 6.102 ms peak. Four-action economy checks found no gain in supply plus remaining refund value on the tested boards. Refit had no net win lift and only Overclock and Calibrate met the quarter-game use threshold. Level 2 games ended one round earlier at the median than controls. Keep these balance questions open. See the [trial matrices, limits and reproduction steps](../evidence/recreators/README.md).

## 12. Decisions after review

Initial rules for the experimental deck follow.

1. **Verb timing: activated, not on call** (§3.1).
2. **Scrap, not wrecks** (§4).
3. **Refit uses the unit's action** and costs 2, as Evolve uses an apex's
   action.
4. **The first deck holds the exact-value and meta cards back** (§10). This
   leaves only two forks in it. If the puzzle identity matters more than a
   clean baseline, Shift Clock and Tuning Fork can join R2 with no fix.
5. **A salvaged machine is a generic Salvage Frame**, never an enemy card.
6. **Calibrate lowers ATK, not health.**

7. Press raises no ENV and awards no capture. A Frame cannot refund supply.
8. Hoist and Ram preserve charge and clear overwatch. Heavy resistance applies to Ram.
9. Always track scrap in Recreators games, including Classic and logistics off. Keep normal recovery and carryover gated. Persist both piles and all unit flags in snapshots and replay starts.
10. Compare 11, 9 and 7 supports with identical seeds, opponents and seats. Record rear saturation, stranded supports, Press, supply, game length and win rate.
11. Keep one aircraft and exclude aircraft from Overclock.
12. Use The Recreators (Junkers), faction 6, with reused meshes and plates initially.
13. Refit spends its own pile first, then nearby friendly piles in row and column order, then supply. Reassemble measures both distances from the Assembly Line. Frames enter spent.
