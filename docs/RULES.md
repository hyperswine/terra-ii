# Terra II — current rules, settled points and open questions

Kind: living reference (kept current, not dated). Written 2026-11-29 from the
game code at `4f64970`.

## Default rules from 13 December 2026

New sessions start with [Doctrine](2026-12-13-FACTION-DOCTRINE-TRIAL.md).
Press **D** at faction select for Classic. The linked rules take precedence
over the older card costs, deck lists, abilities and aura descriptions below
when Doctrine is selected. Both modes keep Air Rework II and the match length
presets. A saved match restores its own rules.

## Optional round-six reserves

Press **R** at faction select for [Doctrine with reserves](2026-12-20-RESERVES.md).
Each faction receives a late-game heavy before its normal round-six draw.
Pay its supply cost to deploy it face up on the front. Press **R** again to
return to Doctrine without reserves.

## Optional ENV trial

Press **W** once at faction select for [Moderate+ weather](2026-12-20-ENV-WEATHER-TRIAL.md).
**Y** toggles the experimental shelter policy while weather is enabled.
Original ENV and the existing AI remain the defaults. In weather games the
forecast, reduced support generation, reduced attack and consecutive exposure
rules in the linked trial replace the old HQ income cut and end-turn ENV damage.

## How to read this

- **The game code is the authority for how anything works today.** Where the
  design documents disagree with the code, this document describes the code
  and lists the disagreement.
- **Almost everything is still up for debate, including names.** "Current"
  means "what the code does now", not "decided". The few things that look
  settled are collected in [Settled](#4-what-looks-settled) with the evidence.
- The other documents are history and source material:

| Document | What it is | Status |
| --- | --- | --- |
| [TERRA-II-DESIGN-AGGREGATION-2026.md](TERRA-II-DESIGN-AGGREGATION-2026.md) | The whole game across formats (4X, card game, campaign, art), compiled from the design conversations | Source material; card-game rules superseded by the code |
| [2026-09-04-TERRA2-V1.md](2026-09-04-TERRA2-V1.md) | The card game's first cut: what to build first and why it deviates from the aggregation | History; the code follows most of it, differences in §5 |
| [2026-09-04-TERRA2.md](2026-09-04-TERRA2.md), [-POLISH](2026-09-06-TERRA2-POLISH.md), [-LIFECYCLE](2026-09-07-TERRA2-LIFECYCLE.md), [2026-11-12-GAME-MVU.md](2026-11-12-GAME-MVU.md) | Implementation records | History |
| [prototype/](prototype/) | One HTML deck page per faction (all eight), 48 cards in four decks each | Card ideas; uses a different rules model (§3) |
| [TERRA-II-UNIT-GEN.html](TERRA-II-UNIT-GEN.html) | Unit generator; the Automaton Network and Silver Angels cards came from it | Tool |

## 1. Factions and names

Human Continuity Project is the official faction title. Silver Angels is its common name.

| # | In-game title | Other names in the documents | Card ids | In the game |
| --- | --- | --- | --- | --- |
| 0 | Republic VI | Neo Republic of the People; "Neo Republican Empire" (prototype deck title); founded by Commander Jake | 0–15 | Selectable on either side. Own 3D models; steel blue |
| 1 | Southern Empire | — | 20–35 | Selectable on either side. Own 3D models; brick red |
| 2 | Automaton Network | Robos | 40–55 | Selectable on either side |
| 3 | Human Continuity Project | Silver Angels; leader Count Gloria | 60–75 | Selectable on either side |
| — | — | The Recreators / Junkers | — | Prototype deck only |
| 4 | Hiveform | — | 80–95 | Playable on all three difficulties |
| 5 | Northeastern Reconnaissance | NER, Scouts, Thieves | 103–118 | Both sides at all three levels. See [NER](#northeastern-reconnaissance) |
| — | — | Wasteland Residuum / Golems | — | Prototype deck only |

The default matchup is Republic VI against the Southern Empire. On the title screen, left/right selects your faction and up/down selects the enemy faction.

## 2. The rules as the code plays them

### 2.1 Cards

A card is `Card id name cost atk def gen drain kind soft` (`src/cards.fpr`):

| Field | Meaning |
| --- | --- |
| `cost` | CALL cost in supply |
| `atk` | Damage dealt by an attack (flat; no modifiers exist) |
| `def` | Health. Damage reduces it; 0 destroys the unit |
| `gen` | Supply generated per turn while face-up in the rear (support units) |
| `drain` | Supply upkeep per turn while on the board (face-up or face-down) |
| `kind` | 0 combat, 1 support, 2 artillery |
| `soft` | 1 Soft (the ENV track damages it at 4+), 0 Hard/Structure |

Names are at most 8 glyphs. There is no card text: no keywords, abilities or
tactics cards. There are no AP or MP stats; each unit acts at most once a turn.

### 2.2 Board and setup

- Each side has a **forward** row and a **rear** row of 5 columns, and an HQ
  with **22** health.
- Each deck is shuffled from a seed. Each player draws **5**. Supply starts at 0.
- The player (side 0) always goes first and may act on turn 1.

### 2.3 A turn

1. **Ready.** Every unit becomes able to act. Each
   unit's age goes up by 1; every 3rd turn a non-support unit gains a
   veterancy token (+1 ATK, +1 current and maximum health). A face-down card
   placed earlier becomes able to ambush.
2. **Repair.** Combat and artillery units in the rear recover 1 health, or 2
   if an Engineering Corps, Distributed Repair Convoy or Radiant Almoners is in
   the rear. Repair stops at maximum health.
3. **Supply.** Rate = HQ (2, or 1 at ENV 12+) + GEN of face-up support units in
   the rear, plus one delivery every second owner turn from each face-up starter convoy/relay in the rear, minus DRAIN of every unit on the board. New supply = max(0,
   min(supply, 3) + rate): at most 3 carries over, and a negative rate eats
   into what carried over. If upkeep exceeds that amount, the highest-drain units go unpaid and supply floors at zero. On their first turn only, the second player then receives two extra supply (raised from one in the 6 December balance pass). With ordinary opening income the first player has 2 and the second has 4. The grant is separate from the recap’s generated supply.
4. **Draw** one card. From an empty deck the HQ takes 2 damage instead. Resolve The Mother’s spawn, then check for a neutral spawn.
5. **Main phase**, in any order: call cards and act with units.
6. **End.** Resolve neutral raids, then ENV damage (§2.6), discard down to 7 (the newest cards go), units
   at 0 are destroyed.

### 2.4 Calling cards

- Pay the cost and place the card in an empty slot. A called unit cannot act
  until your next turn.
- **Support** units go in the rear, face-up except for NER support.
- **Aircraft** deploy face-up in the rear at full cost.
- **Ground combat and artillery** units go forward face-up, or in the rear **face-down
  for 1 less** (no minimum: a cost-1 card is free face-down).

### 2.5 Actions (each spends the unit's action for the turn)

Combat actions require a ready, face-up unit. Movement uses a separate pool of movement points (MP).

- **Attack** (forward combat unit in attack mode). Target, within ±1 column of
  the attacker:
  - an enemy forward unit,
  - an enemy rear unit whose column has no forward unit (**cover**);
  - the enemy HQ if the attacker's own column or either adjacent column has an open lane. A lane needs an empty rear and no opposing fighter in front. Aircraft use the same lane rule.

  Before the blow lands:
  1. **Overwatch:** each opposing watcher within one column of the **attacker** fires at it, except a directly targeted watcher facing a ground attacker. Resolve from column 1 to 5 until the attacker falls.
  2. **Ambush:** if the target isn't the HQ and the enemy rear slot in the
     target column holds a face-down card that is ready, it flips face-up
     automatically (NER may hold fire) and deals its full ATK to the attacker.

  If the attacker survives, it delivers the blow before eligible rear artillery responds.
- **Overwatch / attack mode** (forward combat unit): switch modes. A unit in
  overwatch watches the opposing forward tile in its column and each adjacent column (two tiles at either edge). It reacts to each enemy called onto those tiles and each attack from them aimed at another unit or the HQ. Each reaction uses half effective ATK, rounded down, with minimum 1 for positive ATK. Armour applies normally. Rear calls, moves, abilities and reaction shots do not trigger it.
- **Move or swap.** Select a friendly unit, press **G**, aim at a highlighted tile with the arrow keys, then press **Enter**. Each step goes one tile left, right, forward or back on your own side. An empty destination costs the mover 1 MP. An occupied destination swaps both friendly units and costs each 1 MP. Both must be eligible to enter their new tiles. Support units and aircraft move along the rear row. Face-down ambushes stay in place until revealed.
- Units begin with 0 MP when called. At each owner turn start, vehicles (including aircraft and mobile drones) refill to 2 MP and other units refill to 1. Moving preserves combat readiness, so a unit can move and attack in either order. Movement clears overwatch and artillery charge for each moved unit. **V** advances a rear unit to the front in the same column.
- **Recall (R).** A face-up rear unit with at least 1 MP can spend 1 MP to return its card to the end of its owner’s hand. From the front, use **G** to move back first. Moving back and recalling costs 2 MP total. Recall costs no supply. Calling the card again costs its normal deployment cost and starts a fresh unit with its printed stats and zero MP. The usual end-of-turn hand limit applies.
- **Charge, then fire** (forward artillery): charge on one turn; on a later
  turn fire at any enemy rear unit (any column, ignoring cover) or the HQ.
  Firing can trigger overwatch from watchers covering the gun’s column. Artillery bypasses ambush. Damage doesn't remove the
  charge. Rear artillery uses **O** to cover nearby lanes instead.
- **Sortie** from a ready rear aircraft with **A**. See the [flight and reaction rules](#artillery-and-air-roster).

### 2.6 ENV track

- ENV rises from 0 to 16. A qualifying Soft casualty adds 1 ENV and a Hard casualty adds ⅓. Both sides share the same remainder, including across turns and saves. Thresholds trigger on whole points. Neutral deaths and deaths from ENV add zero.
- At 4 the battlefield shows a warning. From 8 each Soft unit takes 1 damage when its owner ends their turn.
- At 12 each HQ generates 1 supply. At 16 all units take 1 damage at their owner's turn end.

### 2.7 Winning

Reduce the enemy HQ to 0. Deck-out damage counts.

### 2.8 The AI

All three levels enumerate legal actions using the same public view. Level 1
and Level 2 rank actions with their own weights. Level 3 searches two turns
with sampled hidden cards. Candidate scores include visible AA exposure,
the availability of nearby targets and local threats to defended columns.

## 3. Decks today

| Deck | Cards | Distinct | GEN ≥ 1 | Artillery |
| --- | --- | --- | --- | --- |
| Republic VI | 30 | 16 | 6 | 2 |
| Southern Empire | 30 | 16 | 6 | 2 |
| Automaton Network | 30 | 16 | 6 | 2 |
| Human Continuity Project | 30 | 16 | 8 | 2 |

Southern Empire’s War Industry Depot costs 4 supply and generates 2 per turn while face-up in the rear. Lt. Maximillan costs 5 supply and deploys with 4 ATK and 8 HP. His army-wide attack aura gives other allies +1 ATK. [Credit-curve results](2026-12-01-EMPIRE-CARD-CURVE.md)

The Human Continuity Project has four copies of The Anointing and two of The Sustaining. It trades one Strike Acolytes and one Sword Wardens for those extra generators. The other factions have three copies of their 2-cost delivery unit and six generators total. Forward Depot, Terminal Supply Relay and The Anointing each generate 1 on the first owner turn start after deployment, 2 on the next, then repeat while face-up in the rear. Mobile Convoy MkII prints GEN 2 since the 6 December balance pass, so it generates 2 then 3. The carry cap is 3. Southern Empire trades one Veteran Assault Squad copy for its Imperial Gunship. It has seventeen distinct cards. The other three factions have sixteen.

The prototype pages use a different model: 48 cards split across four decks
(Infantry/Light, Heavy/Specialist, Support/Rear, Effects/Tactics); Forward/Mid
zones; Attack/Health/Call/Drain stats; and card text for every card
(Respawn, Corrode, Burrow, Civic Morale, Pack Rush, …).

## 4. What looks settled

The code implements these, and V1 and the aggregation agree with it (or the
aggregation's §16 lists it as settled):

- **HQ destruction is the only win condition.**
- **Supply comes from the board and can be attacked.** Support units in the
  rear generate it; heavy units cost upkeep every turn; a 3-supply carry cap
  keeps it a rate, not a bank.
- **The rear is protected geometrically:** cover by the forward unit in the
  same column; lanes to reach the HQ; artillery as the expensive exception.
- **Hidden information is face-down ambush cards.** Trap cards are cut.
- **Overwatch:** a mode that gives up normal attacks to cover nearby enemy front-row calls and attacks at half ATK.
- **Universal veterancy:** +1/+1 every 3 turns survived.
- **The ENV track** as a shared clock that punishes attrition, with tier 1
  effects only.
- **Faction-locked cards only:** no neutral or cross-faction player cards.
- **The pure MVU architecture:** `init`/`update`/`subs`/`view`, with effects
  returned as requests (`src/game.fpr`).
- **The eight-faction roster**, as concepts. Names, leaders and how each plays
  in the card game are not settled.

## 5. Designed but not built

From V1 (the README and the note at the end of `src/terra2.fpr` list the
same cut):

- card texts and tactics cards (Rally, Last Stand, Breakthrough, Hammer Strike…);
- the **Unsupplied** rule (a negative rate halves ATK on units you choose);
- **redraw** (1 supply), **requisition** (3 supply, once a game) and the
  **mulligan**;
- turn 1's skipped action phase for the first player;
- choosing whether to reveal an ambush (bluffing);
- losing an artillery charge when damaged;
- the cost-1 minimum for face-down calls.

From the aggregation (V1 deferred these to V2):

- a **Mid** zone;
- the **four draw decks**;
- **ENV tier 2:** neutral creatures spawning in free zones;
- the **orbital phase** (a shared event deck or phase card);
- **2× damage in home zones**;
- activated and triggered effects (effect tiers 2–3), multiplicative
  modifiers, unit type tags beyond Soft/Hard;
- per-faction mechanics: calibration in place of veterancy (Automaton
  Network), Biomass/Spread (Hiveform), Entropy/Reclamation (Wasteland
  Residuum), Schematics (Recreators), network teleport (Northeastern Recon),
  force-field links (Silver Angels).

## 6. Open questions

Each lists what the code does now, so the question is whether to keep it.

### Deck and draw

1. **Deck size.** Code: 30. V1: 40. Prototypes: 48. Also
   whether every faction uses the same size.
2. **One deck or four?** Code and V1: one. Aggregation and prototypes: four,
   with a free draw from one deck a turn and supply to draw more. V1 argues
   four decks guarantee convoy draws and remove a deckbuilding decision.
3. **Copy limits and construction floors.** Code ignores V1's limits (3/2/1
   copies by cost), its logistics floor (8 GEN cards) and its artillery
   ceiling (3). Keep the rules and fix the decks, or drop the rules?
4. **Opening hand, mulligan, hand limit.** Code: 5 cards, no mulligan, hand
   limit 7. Aggregation: opening hand of 7 drawn from Light and Support.
5. **Redraw, requisition, deck-building by players.** Are decks fixed per
   faction or built by players?

### Board and actions

1. **Two zones or three?** Code: forward and rear. Aggregation: Forward, Mid,
   Rear. V1 says Mid only earns its place with MP movement.
2. **AP/MP.** Units have combat readiness and a separate movement allowance. The current rules give mobile vehicles two steps and other units one.
3. **Face-down rules.** Any combat unit at −1 cost with no minimum (code), or
   V1's minimum of 1? Only NER support can go face-down; V1 allowed any
   unit.
4. **Ambush:** automatic (code) or optional, which allows bluffing (V1)?
5. **HQ lane reach:** the rules check can accept a lane up to 2 columns
    away (§2.5); V1 says within ±1 of the attacker.
6. **Artillery charge** survives damage (code); V1 says damage removes it.
7. **First-turn advantage:** the first player may attack on turn 1 (code); V1
    skips it.

### Economy

 1. **Supply: board-derived only, or a ramp?** The aggregation's biggest open
    question. Code: board-derived, HQ 2 plus support GEN.
 2. **Carry cap of 3, and what a negative rate does.** Code: it eats carried
    supply, floor 0. V1: the Unsupplied rule. The aggregation frames supply as
    percentages with upkeep commitments.
 3. **Supply display:** integers 0–10 (code and V1) or 0–100%?

### ENV and pacing

 1. **ENV tuning.** The current playtest uses
    thresholds (4/8/12/16), combat death increments (+1 Soft, +⅓ Hard) and HQ health (22).
    V1's target game length: 8–12 turns.
 2. **ENV tier 2 and the orbital phase:** in, out, or later?

### Cards and effects

 1. **Stat model.** Code: ATK/DEF(health)/GEN/DRAIN/kind/soft. Prototypes:
    Attack/Health/Call/Drain. Aggregation: ATK/DEF/AP/MP/CALL/DRAIN plus seven
    type tags. Is health "DEF" or "Health"? Do tags beyond Soft/Hard matter?
 2. **Card text.** Which effect tiers come first, and the exact rule for each
    keyword the prototypes use.
 3. **Damage modifiers:** flat (code) or multiplicative buffs (aggregation)?
 4. **Veterancy per faction:** universal (code) or faction-modified
    (calibration for the Automaton Network)?

### Factions

 1. **How each faction's 4X identity becomes card-game rules.** The six newer
    factions have 4X mechanics but no card-game version yet. The two in code
    (Automaton Network, Silver Angels) follow the same 16-card template as
    Republic VI with different stats; the clearest identity so far is that
    Automaton infantry is Hard, so ENV first damages it at 16.
 2. **Cost curves per faction.** The aggregation wants different curves per
    faction and "legible imbalance". All four decks in code share one shape.
 3. **Matchup balance:** tracked per pair (28 pairs for 8 factions) or left
    to curve design?
 4. **Faction choice:** a selection screen, both sides chosen, AI per faction?
 5. **Names:** faction names (Republic VI vs Neo Republican Empire, Silver
    Angels vs Human Continuity Project, the Junkers/Thieves/Robos/Golems
    nicknames), card names (8-glyph limit today), leaders.

### Scope

 1. **Early vs late eras:** a different ruleset, or a different card pool?
 2. **How much the card game shares with the 4X format**, and whether the
    tabletop format is a real target.

## 7. Inconsistencies found while writing this

- `README.md` and comments in `src/cards.fpr`, `src/ui.fpr` and
  `src/terra2.fpr` still say "the two factions"; the code defines four.
- The prototype deck titles use names the rest of the documents don't.


### Artillery and air roster

| Faction | Artillery with AA | Aircraft |
|---|---|---|
| Republic VI | Coilgun Battery | Strategic Air Wing |
| Southern Empire | Railgun Battery | Imperial Gunship |
| Automaton Network | Distributed Fire Platform | Continuous Surveillance Wing |
| Human Continuity Project | Holy Reckoning | Celestial Interdiction Wing |
| Hiveform | Acid Rain Cluster | Locust Wing, Apex Dragonflier |
| Northeastern Reconnaissance | Pulse Battery | Recon Drone, Courier Wing |

A ready strike aircraft uses **A** to target an occupied tile in either row,
ignoring distance and cover. An HQ attack still needs an open lane in the
base column or next door. The aircraft leaves and returns automatically.
The attack costs one action, no MP and no charge. **G** repositions a wing
along the rear row. **R** recalls it. Aircraft cannot flip or move forward.
The Recon Drone uses **E** to scan instead of attacking.

**Heavy ground units** take full combat damage from other heavies and artillery. All other attackers deal half damage. The heavy roster is Combined Arms Battalion, Assault Gun, Iron Column, Heavy Armour Division, Secondary Sequence Mechatron, Calibrated Response Automaton, The Remainder, Assault Seraph, Assault Dominion and Eternal Archangel. Infantry hits on these units produce a short metallic ping.

#### Reactions

- **AA** arms automatically at owner turn end on operational, revealed batteries in either row. A battery intercepts once before a strike in its column or next door, even if directly targeted. For HQ sorties use the base column. Resolve left to right, front before rear within a column. Stop if the wing dies. AA uses full effective ATK and preserves charge. The targeting overlay shows predicted damage after armour for each covered column. KO means the aircraft will be destroyed before striking. A visible, unjammed ECM Mast protects bases within one column. Ground watch and hidden ambushes ignore sorties.
- **Counter-fire** is a separate allowance. Press **O** on revealed rear artillery to toggle it. After a ground attack or bombardment, surviving watchers within one column of the attacker fire left to right until it dies. Positive ATK deals at least one before armour, normally half rounded down. Railgun Battery uses full ATK. Each battery fires once per opposing turn, then re-arms on its owner's next turn. Movement clears the stance. Deployments, abilities, neutral raids, damage over time and reactions never trigger counter-fire.
- **Specialists** use existing cards. Civil Defence Corps uses full conventional Overwatch ATK. Idle Republic Guard needs a friendly revealed operational Heavy, Iron Column must remain stationary, and Sequential Retention Corps needs an adjacent operational combat unit. Sanctuary Guard needs only its unused action. Central Consensus Node watches even after acting. Automatic watch ends at the next owner start. Manual watch persists until cancelled or moved.
- A jammed, crippled, hidden or destroyed unit cannot react. EMP immediately clears armed AA, charge and watch. Reactions deal direct damage and never call a new attack. Normal death and ENV effects still apply.

Heavy reduction still applies to attacks, ambush, overwatch and damaging abilities. Round down before armour, with a minimum of 1 for positive incoming damage. ENV attrition remains 1 HP when its threshold is reached.


## Hiveform and neutral mobs (5 December 2026)

<a id="level-1-hiveform-and-scavengers-5-december-2026"></a>

Choose Hiveform for either side with the title-screen faction arrows on all three difficulties.
A face-up rear Splicer grants one GENE on the first friendly death while it is active.
A face-up rear Mutator grants GENE at ENV 4, 8, 12 and 16 and protects its side from
the soft-unit ENV damage band. An Acid Rain artillery kill or clearing a Scavenger
also grants one. GENE is capped at six, with at most two earned between owner turn starts.

Select a ready, face-up Mother, Roach Master or Apex Dragonflier. Keys **6** (Chitin
Plating, 2 GENE), **7** (Acid Glands, 2), **8** (Spore Sacs, 3), and **9** (Adapted
Metabolism, 1) buy an evolution and spend the unit's action. Each apex can hold two
different evolutions, and only one can evolve per owner turn. Recall removes its upgrades.

Once ENV reaches the soft-damage threshold, a player starting their turn with the higher
raid score can receive a 1 ATK / 2 HP Scavenger in an empty front slot. Raid score is
one quarter of banked supply plus face-up rear generators minus living friendly front units. The HUD shows exact scores, including negative quarters. Ties do
not spawn. At most two neutral mobs can occupy one side. Open columns with more rear
visible generation, then higher visible cost, then lower column number take priority. A concealed rear card counts as occupied with zero visible generation and cost. The Scavenger
occupies space but provides no cover. At turn end it raids face-up rear support or artillery,
hits the HQ behind an empty rear, or attacks the weakest adjacent front unit. A Mutator
forces the adjacent-unit option. Scavengers are immune to ENV and add no ENV on death.

To clear one, select a forward fighter, point at the mob's column with the arrow or
column keys, and press **X**. Fighters reach one column either side. Charged artillery
can clear any column. A kill pays one supply, or one GENE for Hiveform.

When a Swarmlings dies it returns to the bottom of its owner's deck. A face-up Mother in either row calls one Swarmlings directly from the deck into the first empty forward slot after the owner's draw, before neutral spawning. The call can trigger overwatch. Ravager Pack gains one attack per friendly loss during the current player turn, up to two. Biomass Vat produces one additional supply at the soft ENV threshold.

Raiders replace new Scavenger spawns at the income threshold (normally ENV 12). Brutes replace new Raiders at maximum ENV (normally 16). Existing mobs keep their tier. Raiders have 2 ATK and 3 HP. Brutes have 3 ATK and 4 HP. A Raider cripples an exposed generator in its column instead of damaging it. Crippled units have half attack rounded down, zero MP, no overwatch, no generation and one extra drain. A crippled rear unit can recall for zero MP. Cripple clears at its owner's next turn end, before fresh raids resolve.

If carried stock plus income cannot cover upkeep, the highest-drain units go unpaid until their drain covers the shortage. Ties go to the lowest column, forward before rear. Each unpaid unit permanently loses one ATK, one current HP and one maximum HP. A unit that reaches zero HP dies normally.


### Denial effects

Raider attacks use the shared Cripple effect. EMP, Jam and Sabotage are available to scenario authors and future cards. No existing faction gains a new ability.

| Effect | Result |
|---|---|
| Cripple | Halve effective ATK, rounded down. Cancel and prevent Overwatch. Set MP and generation to zero. Add one drain. A face-up rear unit may recall at zero MP. |
| EMP | Immediately clear charge and Overwatch. The unit can rebuild either normally. |
| Jam | Disable actions, reactions, movement and recall through the affected turn. Clear Overwatch and suppress the ambush trigger. |
| Sabotage | Stop a support unit's generation, including scheduled deliveries, through its next upkeep. |

Repeated applications refresh the same flag. Different flags coexist. Jam blocks Cripple’s recall exception while both apply. Owner turn end clears these flags before new raids, so a fresh Raider hit survives the next upkeep. A recall discards the unit’s status. Saves preserve pending effects.

For a scenario, open **T** and enter `status en 1 3 cripple` to cripple the enemy forward unit in column 3. Substitute `emp`, `jam` or `sabotage`. Use `me` for your own side and row 2 for the rear.

## Northeastern Reconnaissance

On the title screen, **Left** from Republic VI picks NER. **Up/Down** changes
the opponent. Analyst Jack leads a 30-card deck. It uses the regular supply,
shuffle, draw and ENV rules. All difficulties use the same provisional roster.

### Recon and precision

Select a ready face-up Spotter Team, press **E**, aim and press **Enter**.
Choose either row within one column of the spotter, or press **Up** twice
from the forward row to mark the HQ. The Spotter spends its action.
Recon reveals hidden targets to both sides. The public **MARK** follows
the unit through moves and swaps. Killing or recalling its source drops
all of that source's marks. Recalling the target also removes its mark.

At the end of the marking turn, **MARK** becomes **LOCK**. The opponent
gets a turn to respond. On your next turn take one payoff across all locks.

- Ghost Sniper or Ghost Marksmen automatically doubles ordinary attack
  power before resistance and armour. A sniper needs its own lane open to hit HQ.
- Alternatively use Analyst Jack's **E** for four supply. Decapitation
  destroys a locked unit at 5 HP or less and cripples a healthier unit.
  It cannot target HQ.

Locks expire at the end of that turn. Fresh marks have their own timer.

### Concealment

A ready hidden NER ambusher in the attacked column offers **Enter** to
fire or **Esc** to hold. Holding leaves the original attack intact. Firing
reveals the unit. If it survives in the rear through your next turn, it
automatically hides and arms again once per card. The optional decision
is journalled after the attack declaration. Automated defenders fire
against direct attacks, attackers with at least 2 ATK or apparent kills.
Other factions retain automatic ambush. Artillery fire and HQ attacks bypass it.

Dummy Emplacement costs zero, deploys hidden in the rear and works
immediately. The first ordinary attack at either unit in that column
consumes the dummy and the attack. Recon can expose the dummy first to
disable it. It cannot fight, flip manually, move or recall.

NER supports enter the rear hidden at full cost. Press **B** on a ready
support to flip it. Hidden supply is halved, rounded down. Other support
effects require a visible unit. Shade Operatives may deploy forward
hidden at full cost and reveal at the start of their next turn.

| ID | Card | Copies | Supply | Role |
|---|---|---:|---:|---|
|103|Spotter Team|3|1|Local mark or HQ|
|104|Recon Drone|2|1|Reveal and mark from base|
|105|Ghost Sniper|2|4|Precision|
|106|Analyst Jack|1|4|Decapitation|
|107|EMP Lancers|2|3|Cripple for 1|
|108|Saboteur|2|2|Stop visible support production|
|109|Signal Jammer|2|2|Jam for 1|
|110|Covert Relay|4|2|1 hidden supply or 2 visible|
|111|Dummy Emplacement|3|0|Intercept an attack|
|112|Shade Operatives|2|2|Forward infiltration|
|113|Pulse Battery|2|3|Anti-air artillery|
|114|Ghost Marksmen|1|4|Precision|
|115|Courier Wing|1|3|EMP cancels charge and overwatch|
|116|Signals Intercept|1|3|Choose a hidden card and expose its column for 1|
|117|Dead Drop|1|2|Draw per recon reveal while cards remain|
|118|ECM Mast|1|3|Protect nearby bases from interception|

The deck has [16 original card illustrations](../evidence/ner-card-art.jpg)
and a dedicated reticle insignia. All 16 cards have custom battlefield models.
See the artwork, front and rear views and in-game comparisons for
[103–106](../evidence/ner-models-01.jpg), [107–110](../evidence/ner-models-02.jpg),
[111–114](../evidence/ner-models-03.jpg) and [115–118](../evidence/ner-models-04.jpg).
The owner sees the Dummy Emplacement hologram while the opponent sees a face-down card.

Existing trained weights have no NER-specific training.
`publicfeatures.reconState` adds mark timers and payoff use without changing
the older networks' input widths. The seeded smoke driver is
`tests/balance/ner.fpr`. Build it with
`FPR_PATH="$PWD/src:$PWD/native" fpr build tests/balance/ner.fpr -o /tmp/ner-smoke`
and run `/tmp/ner-smoke` to produce CSV.

### First AI smoke run, 12 December 2026

[80 matched games](../evidence/ner-smoke-2026-12-12.csv) used four seed pairs
per opponent, both seats and the same seeds at each difficulty. Seat 1
opens. The recon column counts Spot, Scan and Intercept uses, including
HQ marks. The decoys column counts deployments, regardless of interception.

| Opponent | NER wins across both levels |
|---|---:|
| Republic VI | 4/16 |
| Southern Empire | 5/16 |
| Automaton Network | 5/16 |
| Human Continuity Project | 11/16 |
| Hiveform | 7/16 |

NER won 20/40 at Level 1 and 12/40 at Level 2. It won 21/40 going
first and 11/40 going second. Recon appeared in 51 games and decoys
in all 80. These small, repeated deals check playability. They leave
considerable uncertainty about faction balance and the value of each mechanic.
