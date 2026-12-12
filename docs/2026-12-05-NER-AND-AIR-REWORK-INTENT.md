# Intent: Northeastern Reconnaissance and an air rework

**Date:** 2026-12-05

**Implementation update, 2026-12-12.** [The current rules](RULES.md#artillery-and-air-roster) implement Part A across the roster. The answers to B10.1–4 are half ATK, two per side, yes to concealment in hangars, and normal exposure while landed. The [denial effects](RULES.md#denial-effects) in B5 are available to the engine. Jam and Cripple coexist. Raiders retain their existing generation shutdown. The [NER starter deck](RULES.md#northeastern-reconnaissance) adds 16 designs in slots 103–118, following neutral cards 100–102.

The turn planner uses the shared turn boundary and checks visible Overwatch coverage. `publicfeatures.tacticalState` adds flight, coverage and denial observations for future training while existing value checkpoints keep their original input width. Public marks, recon, optional ambush, decoys and the starter deck are playable. Retraining, credit calibration and additional candidates such as relay movement remain open. The original intent below is preserved for comparison.

**Status:** Intent document. It records the direction for Northeastern
Reconnaissance (NER, "the Scouts") and for a rework of air units across all
factions, plus the constraints a later proposal must respect. It is not a
proposal: there is no final deck, no ids, no budget column and no phasing.

**Scope:**
- Part A: an air rework that changes RULES.md for every faction.
- Part B: NER identity, mechanics, a candidate card pool, and the likely
  engine, AI and balance implications.
- Questions the proposals must settle.

The two parts are written together because NER is meant to be the air
faction. Part A should still be proposed and landed on its own, first.

---

# Part A — Air rework

## A1. Today

From [RULES.md](RULES.md), *Artillery and air roster* and the damage
modifiers:
- Each of the four main factions has **one** air wing.
- An air wing attacks from the forward row and can reach any occupied enemy
  forward tile. Aircraft get 2 MP.
- Aircraft take **half damage from every source** except ANTI AIR artillery.
  Only Republic VI's Coilgun Battery and the Automaton Network's Distributed
  Fire Platform have ANTI AIR, and they deal **double damage** to aircraft.

Problems with this:
- Half damage is just a stat multiplier. It makes aircraft tougher but not
  different, and it doesn't create decisions.
- Two of the four factions have no real answer beyond grinding through the
  half damage.
- A future faction built around air (NER) would need even more of the same
  multiplier, which scales badly.

## A2. Intent: targetability instead of damage reduction

Replace the half-damage rule with a rule about **who can target aircraft at
all**. Everything stays deterministic: no evasion rolls, no hit chances.

1. **Airborne aircraft can't be targeted by normal ground attacks.** They
   can only be hit by:
   - **ANTI AIR artillery.** The double damage is dropped, because these guns
     become essential rather than a bonus.
   - **Overwatch reactions.** An aircraft that attacks from a watcher's zone
     takes the reaction like any other attacker. This is the universal
     counter, so every faction has an answer to air even without AA guns.
   - **Other aircraft.**
2. **Hangars.** An aircraft in a rear slot is based, not airborne. It follows
   the normal rear rules: artillery and lane attacks can reach it.
3. **Sorties.** To strike, an aircraft moves forward, attacks, and can move
   back, using its 2 MP.
4. **Landed exposure.** An aircraft that ends its owner's turn in the forward
   row is *landed*. Ground units can target it normally until its owner's
   next turn starts. A full sortie therefore costs all its MP, and anything
   less leaves it exposed.
5. **Airborne cap.** At most two airborne aircraft per side, so an all-air
   board can't become untouchable.
6. **HQ attacks still need an open lane.** Air does not bypass the board to
   hit the HQ.

The opponent can always see whether an aircraft can be hit this turn. Their
counterplay:
- cover likely approaches with overwatch;
- hunt hangars with artillery;
- catch aircraft while they are landed;
- bring their own aircraft.

## A3. Effects on the existing factions

- The single air wing each faction has becomes stronger. That is acceptable
  because they are rare. Keep their drain at 1 or more, so the cost of
  keeping one in play stays real.
- Factions without AA guns (Southern Empire, Human Continuity Project, and
  later the Hiveform) rely on overwatch. This raises the value of overwatch
  mode, which the AI currently underuses.
- Coilgun Battery and Distributed Fire Platform lose double damage but gain
  exclusive access. Their credit value should be re-priced.
- The heavy-unit modifier is untouched. Heavies still take half from
  non-heavy attackers.

## A4. AI implications

- The turn search must model the end-of-turn position of aircraft, or it will
  leave them landed in the forward row.
- New value-net features: airborne or landed for each aircraft, and which
  enemy watchers cover each aircraft's approach columns.
- Opponents must learn to put watchers in front of aircraft. This is a useful
  training signal for overwatch in general.

---

# Part B — Northeastern Reconnaissance

## B1. Identity

NER wins on **information and timing**. Its units hit hard and die easily,
and the opponent is never sure what a slot holds.

This follows the design documents:
- **Gameplay doc:** "win through opportunities, early warning, selective
  intervention and resilience rather than large conventional armies"; "high
  skill ceiling"; success may mean "completing an objective and
  withdrawing".
- **Gameplay doc, special mechanics:** deep reconnaissance, sabotage, drones,
  cloak, EMP and temporary disabling effects.
- **Design aggregation:** best-in-class drone recon and EMP specialists, and
  network teleportation between bases.
- **Physical design:** compact, low-profile, instrumentation-rich equipment
  that emphasises precision and portable utility.
- **Limits the docs set:** "Concealment is not invulnerability", "vulnerability
  once found", and "avoid making permanent invisibility or uncounterable
  intelligence a win condition". Every NER advantage in this document has a
  visible cost or a counter.

Leader: Analyst Jack.

## B2. What changes from the prototype deck

[`prototype/northeastern-recon-deck.html`](prototype/northeastern-recon-deck.html)
predates several decisions:

| Prototype | Intent |
|---|---|
| **Intel** token currency | Dropped. Faction currencies were collapsed into supply. Information is board state instead: reveals and marks (§B4). |
| **Ghost Bases:** support face-down in any zone | Kept in a narrower form: NER support units may go face-down in the rear (§B3). |
| **Decoy Field:** up to 3 blank face-down cards per game | Kept as a card, Dummy Emplacement (§B6). |
| Peeking at a random face-down card in secret | Replaced by public reveals. A reveal is something both players see. |

## B3. Hidden information

- **Face-down support.** NER support units may be called face-down in the
  rear. Today only combat and artillery units can. A face-down generator
  produces supply at a reduced rate, so the opponent can't read NER's
  economy.
- **Optional ambush, for NER only.** RULES.md leaves automatic vs. optional
  ambush open. NER chooses whether to flip, so it can let a weak attacker
  through and save the ambush for the unit that matters.
- **Re-hiding.** Once per game per card, an ambusher that survives turns
  face-down again at the end of NER's turn.
- **Decoys.** A cost-0 face-down card that deals no damage when it flips but
  absorbs the attack.
- **Forward infiltration.** A few NER units may deploy face-down in the
  forward row.

## B4. Mark, then strike

This is the faction's core loop. NER spends one turn marking a target and
cashes the mark in with a precision unit on the next.

- **A mark** is a public token on one enemy unit or the HQ. It lasts until the
  end of NER's next turn.
- **Spotters** place marks instead of attacking. When a spotter dies, its
  marks drop, so the counter is to kill the eyes first.
- **Reveals mark automatically.** A face-down card revealed by NER recon is
  marked.
- **Payoffs:** double damage from precision units against marked targets, and
  a Decapitation Strike (§B6) against marked units.
- **One payoff per turn:** either one double-damage precision attack or one
  Decapitation, never both.

Marks are always public. NER's hidden information lives in face-down cards;
the marks are its telegraph, and they give the opponent a turn to move,
recall or cover the target.

## B5. Denial: crippled

NER owns denial. The Recreators intent ([#7](https://github.com/hyperswine/terra-ii/pull/7))
gives up jamming, reveals and overwatch cancelling, and NER takes them.

**Crippled** is a status with these effects:
- ATK halved, rounded down;
- MP 0, and the unit can't enter overwatch;
- drain +1 while crippled;
- **recall is allowed at 0 MP.**

The owner faces a dilemma: recall the unit and pay full cost to call it again
later, or keep paying extra upkeep for a weakened unit. Either way NER takes
tempo or supply without grinding through the unit's HP.

Crippled clears at the end of the owner's next turn, or when the unit is
recalled.

Other denial verbs:
- **EMP:** clear artillery charge and overwatch mode.
- **Sabotage:** a support unit produces no supply next turn.
- **Jam:** the target can't act on its owner's next turn.

## B6. Candidate card pool

These are candidates, not a deck. Stats are written as cost / ATK / DEF and
are placeholders until the credit model prices them. "Air" means an aircraft
under Part A.

**Recon and information**

| Card | Stats | Effect |
|---|---|---|
| Spotter Team | 1 / 1 / 2 | marks one enemy unit or the HQ in its column ±1, instead of attacking |
| Recon Drone | 1 / 0 / 2, air | while airborne, reveals one face-down enemy card per turn (revealed cards are marked) |
| Signals Intercept | 3 / 0 / 2, support | look at the top two cards of the opponent's deck, or reveal every face-down card in one column |
| Dead Drop | 2 / 0 / 2, support | whenever NER reveals a card, draw a card |

**Precision and disabling**

| Card | Stats | Effect |
|---|---|---|
| Ghost Sniper | 4 / 3 / 1 | double damage to marked targets; against the HQ it needs an open lane in its own column |
| Decapitation Strike | ability, 4 supply | a marked unit with HP 5 or less is destroyed; otherwise it is crippled |
| EMP Lancers | 3 / 2 / 2 | cripple the target instead of dealing damage |
| Saboteur | 2 / 1 / 2 | a support unit it hits produces no supply next turn |
| Signal Jammer | 2 / 1 / 2 | the target can't act on its owner's next turn (moved from the Recreators sketch) |
| Infiltrator Cell | 3 / 3 / 1 | deploys face-down in the forward row; when it flips, it attacks a rear unit in its column, ignoring cover |

**Concealment and economy**

| Card | Stats | Effect |
|---|---|---|
| Covert Relay | 2 / 0 / 2, support | works face-down, gen 1 |
| Dummy Emplacement | 0 / 0 / 2 | face-down decoy |
| Shade Operatives | 2 / 3 / 1 | can be called face-down in the forward row |

**Air and mobility**

| Card | Stats | Effect |
|---|---|---|
| Phantom Wing | 5 / 3 / 3, air | can't be targeted by anything, AA included, until it attacks; afterwards targetable by everything until its owner's next turn starts |
| Extraction Bird | 3 / 1 / 3, air | recall any ally, even at 0 MP, and refund 1 supply |
| ECM Mast | 3 / 0 / 3, support | airborne allies in its column ±1 ignore overwatch |
| Relay Node (×2) | 2 / 0 / 2, support | a unit next to one relay can move to an empty tile next to the other |

**Overwatch**

| Card | Stats | Effect |
|---|---|---|
| Ghost Marksmen | 4 / 4 / 2 | the first overwatch reaction each turn uses full ATK |

NER's air cards should have **low ATK and utility roles**. Being hard to hit
is their defence, so they should not also be strong attackers. NER is the
only faction expected to run three or four aircraft, still subject to the
airborne cap of two.

## B7. Likely engine implications

- **Status tokens:** mark (with its source and expiry) and crippled (with its
  expiry).
- **Face-down support units**, with a reduced gen while face-down.
- **Optional ambush** as a decision point, for NER only.
- **Re-hiding:** a once-per-game flag per card.
- **Forward face-down calls** for specific cards.
- **New `Abil` shapes and payloads** in [`src/effects.fpr`](../src/effects.fpr):
  - shapes: a marked target, a face-down card, a column;
  - payloads: mark, reveal, cripple, jam, EMP, sabotage, relay move, recall
    with refund.
- **Part A's air states:** airborne, based, landed, plus the airborne cap.

As with the Recreators, keep these as a small closed ADT so cards stay data
and the AI can enumerate them.

## B8. Likely AI implications

- **Hidden information becomes real.** If the Level 3 search treats
  face-down cards as known, it cheats. If it treats them as empty, decoys do
  nothing. It needs determinization: sample plausible contents for each
  face-down slot from the opponent's unseen cards, and search across those
  samples.
- **Optional ambush** means the AI has to learn when *not* to flip.
- **Marks pay off a turn later**, so NER depends on the two-turn planning
  Level 3 already shows. Marks are visible state, so they are easy features
  to add.
- **Opponents must learn to answer marks:** move or recall the target, kill
  the spotter, close the lane. This is a good training signal.

## B9. Balance notes

- **Glass cannons:** precision units have DEF 1–2. A sniper that gets caught
  dies.
- **Natural counters to NER:**
  - artillery, which already bypasses ambush;
  - closed lanes;
  - killing spotters;
  - spreading value across units, so nothing is worth a Decapitation;
  - Hiveform's area damage and the Recreators' reveal-free board puzzles.
- **Price uncertainty.** In the credit model, concealment and denial effects
  must cost credit just as stats do. Otherwise NER gets free value from what
  the opponent doesn't know.
- **Watch for stacking.** Optional ambush, overwatch and re-hiding all in one
  column could make attacking NER a minefield. Tune that first.
- **Phantom Wing** is the riskiest card. It needs low HP and high cost so
  that its one exposed turn is a real risk.

## B10. Questions the proposals must settle

**Air rework**
1. Does overwatch against an aircraft use half ATK like other reactions, or
   full ATK?
2. Is the airborne cap 2, or should it scale with the faction?
3. Can aircraft go face-down in a hangar?
4. Can a landed aircraft be the target of an ambush?

**NER**
5. What is the reduced gen for face-down support units: half, or a flat 1?
6. Does a mark on the HQ count for every precision unit, or only the first
   payoff?
7. Should Decapitation's threshold be HP 5, or scale with the target's cost?
8. Does crippled stack with jam, or does one replace the other?
9. Can Relay Nodes move enemy units?
10. Card id range and deck slot.

## B11. Order of work

1. Propose and land the **air rework** (Part A) as a RULES.md amendment with
   code changes. It affects every faction and can be balanced on its own.
2. Land the **Hiveform** and the **Recreators** ability ADT work, which add
   the action and payload machinery NER also needs.
3. Add **determinization** to the Level 3 search before NER enters training.
   Without it, the AI can't play or face hidden information honestly.
4. Then write the **NER proposal**: a 30-card deck with 16 distinct cards,
   ids, a budget column, phases and acceptance criteria.
