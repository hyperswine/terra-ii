# Proposal: The Hiveform as Terra II's fifth faction

**Date:** 2026-12-04

**Status:** Design proposal, open questions decided 4 December 2026 (§10). The first headless pilot is documented in [the H0/N0 playtest](2026-12-05-HIVEFORM-SHORTFALL-PILOT.md).

**Scope:** Faction identity, the GENE mechanic and evolutions, a 30-card deck in
the current card model, engine changes, AI and balance work, and phasing.

The playable implementation covers all three difficulties. The [5 December implementation and balance report](2026-12-05-HIVEFORM-ECOLOGY-RESULTS.md) records the production acceptance results and explicitly deferred balance targets. See the [game rules](RULES.md#hiveform-and-neutral-mobs-5-december-2026) for controls and timing.

## 1. Identity

The Hiveform plays aggressively, like the Southern Empire, but its bodies are
cheap and meant to die. Where the Empire wins on tempo and veterancy, the
Hiveform wins on **attrition that feeds it**: its own deaths and the rising ENV
track become a resource, GENE, that its apex organisms spend to evolve
specific counters to whatever the opponent is fielding.

Constraints carried over from the design documents:

- **Losses are not free infinite resources** (gameplay design doc, Hiveform
  core mechanic). GENE income is capped per turn, and evolutions are capped
  per unit.
- **Adaptation is visible and limited.** "Limit stacking and make adaptation
  visible through recognizable physical changes." An evolution is a named,
  permanent change shown on the unit.
- **A contained Hiveform must have interesting choices**, not simply lose by
  waiting. Its support cards are the containment target; when they fall, it
  still has cheap pressure and a choice between rebuilding and an all-in push.
- **ENV interplay** (design aggregation, card game ENV): the Hiveform consumes
  ENV through a Mutator Structure and is damaged without it.

Order theme: the Hiveform, like the Golems and the Scouts, thrives on disorder.
Naming register: biological processes plus glorious apex titles (Synaptic
Cluster, Brood Genetic Splicer, The Mother, Roach Master, Apex Dragonflier).

## 2. How it fits the current game

The proposal is written against the rules as the code plays them
([RULES.md](RULES.md) §2): a card is
`Card id name cost atk def gen drain kind soft`; HQ 22; 30-card decks with 16
distinct cards; supply carry cap 3; ENV 0–16, where a qualifying loss adds 1 for a Soft
unit or ⅓ for a Hard one under the adopted 5 December rule, Soft units take 1 at their owner's turn end from 8,
and everything takes 1 at 16.

What already exists and the Hiveform reuses unchanged:

- **Auras** (`src/effects.fpr`): `AuraAtk scope bonus`, `AuraArmor scope bonus`,
  `AuraRepair bonus`.
- **Activated abilities:** `Abil name shape kind cost desc` with shapes
  `ShAlly`, `ShEnemy`, `ShEnemySplash`, `ShEnemyRow`, `ShAllAllies`.
- **Roles:** `kind` 0 combat, 1 support, 2 artillery; air wings, 2-MP
  vehicles, Soft/Hard.
- **Delivery generators:** the starter convoy rule (1, then 2 every second
  owner turn).

What is new is listed in §6. Phase H0 (§8) ships the deck using only existing
mechanics, so the baseline can be measured before anything new is added.

## 3. GENE and evolutions

### 3.1 The GENE track

Each player has a GENE counter from 0 to **6**, shown beside supply. Only
Hiveform cards produce or spend it, so it stays at 0 for the other factions.

GENE is gained from three sources, with a total cap of **+2 per owner turn**:

| Source | Gain |
| --- | --- |
| Brood Genetic Splicer (face-up, rear) | +1 the first time each turn an own unit is destroyed |
| Mutator Structure (face-up, rear) | +1 each time the ENV track crosses 4, 8, 12 or 16 |
| Spore artillery hit (Acid Rain Cluster) | +1 when its shot destroys a unit |

GENE carries over between turns up to the cap. It is not supply: it cannot
call cards.

### 3.2 Evolving

**Evolve** is a new action. A ready, face-up apex unit (Roach Master, Apex
Dragonflier, The Mother) spends its action and the GENE cost to gain one
permanent evolution. Each apex unit holds at most **two** evolutions, and a
player may evolve at most once per turn.

| Evolution | GENE | Effect | Counters |
| --- | ---: | --- | --- |
| Chitin Plating | 2 | takes 1 less damage from each hit (as `AuraArmor ScSelf 1`) | massed light infantry |
| Acid Glands | 2 | +2 damage against Hard units and structures | armour, Hard supports |
| Spore Sacs | 3 | its attacks also deal 1 to the enemy forward units beside the target | wide forward lines, face-down screens |
| Adapted Metabolism | 1 | takes no ENV damage, even at 16 | late ENV |

Evolutions stay with the unit while it lives. A recalled apex loses its
evolutions (it is a fresh unit when called again), which keeps recall from
being a free reset with no cost.

### 3.3 ENV: fuel and threat

Most Hiveform units are Soft, so every death adds 1 ENV, and the faction
pushes ENV up faster than anyone. At 8 the swarm itself starts taking damage.
The **Mutator Structure** gives Hiveform units on its side immunity to the
ENV-8 Soft damage (not to the ENV-16 damage) and turns ENV threshold
crossings into GENE.

The result is a loop with a built-in brake. With Mutators up, high ENV favours
the Hiveform. Without them, the faction's own casualties melt its board from 8
onward, so the Mutators are the opponent's priority target.

## 4. The deck

Ids 80–95, following the per-faction ranges in `src/cards.fpr`. Stats are in
card order: cost / ATK / DEF / GEN / drain / kind / soft. Copies sum to 30.

| Id | Card | Stats | Copies | Role and text |
| ---: | --- | --- | ---: | --- |
| 80 | Brood Pool | 2 / 0 / 3 / 1 / 0 / 1 / 1 | 3 | delivery generator (the starter convoy rule) |
| 81 | Biomass Vat | 3 / 0 / 3 / 1 / 0 / 1 / 1 | 2 | GEN +1 more while ENV is 8 or higher |
| 82 | Mutator Structure | 3 / 0 / 4 / 1 / 0 / 1 / 1 | 2 | Hiveform allies ignore ENV-8 damage; GENE from ENV thresholds (§3.3) |
| 83 | Brood Genetic Splicer | 2 / 0 / 2 / 0 / 0 / 1 / 1 | 2 | GENE from own deaths (§3.1) |
| 84 | Swarmlings | 1 / 2 / 1 / 0 / 0 / 0 / 1 | 3 | **Respawn:** when destroyed, the card goes to the bottom of the deck |
| 85 | Roach Brood | 1 / 1 / 2 / 0 / 0 / 0 / 1 | 2 | cheap forward soak |
| 86 | Acid Spitters | 2 / 3 / 1 / 0 / 0 / 0 / 1 | 2 | glass cannon |
| 87 | Burrower Cluster | 2 / 2 / 2 / 0 / 0 / 0 / 1 | 2 | 2 MP: dip in, strike, fall back and recall |
| 88 | Synaptic Cluster | 2 / 1 / 3 / 0 / 0 / 0 / 1 | 2 | `AuraAtk ScAdj 1` (existing aura) |
| 89 | Ravager Pack | 3 / 3 / 2 / 0 / 0 / 0 / 1 | 2 | +1 ATK for each own unit destroyed this turn, up to +2 |
| 90 | Chitin Crusher | 3 / 3 / 4 / 0 / 1 / 0 / 0 | 2 | heavy, Hard: the swarm's only armour below cost 5 |
| 91 | Acid Rain Cluster | 4 / 3 / 2 / 0 / 1 / 2 / 1 | 2 | artillery; GENE on a kill (§3.1) |
| 92 | Locust Wing | 3 / 2 / 2 / 0 / 1 / 0 / 1 | 1 | air wing, 2 MP: raids rear supports |
| 93 | The Mother | 4 / 2 / 5 / 0 / 0 / 0 / 1 | 1 | commander. **Spawn:** at owner turn start, if a forward slot is empty, place a Swarmlings from the deck there for free (one per turn). Can evolve |
| 94 | Roach Master | 5 / 4 / 6 / 0 / 2 / 0 / 0 | 1 | apex ground heavy; can evolve |
| 95 | Apex Dragonflier | 5 / 4 / 4 / 0 / 2 / 0 / 1 | 1 | apex air wing; can evolve |

Deck shape compared with the others ([RULES.md](RULES.md) §3):

| | Cards | Distinct | GEN ≥ 1 | Artillery | Air |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hiveform (proposed) | 30 | 16 | 7 | 2 | 2 |
| Southern Empire | 30 | 17 | 6 | 2 | 1 |
| Human Continuity Project | 30 | 16 | 8 | 2 | 1 |

Five of the 30 Hiveform cards cost 1 (three Swarmlings, two Roach Brood).

Notes on the numbers:

- **Low DEF everywhere below the apexes.** Seven of the twelve combat cards
  have DEF 2 or less. Overwatch reactions (half ATK, minimum 1) kill
  Swarmlings and Acid Spitters outright, which gives overwatch the target it
  currently lacks.
- **Two air cards.** This is one more than the other decks, which also gets
  more air into play, as wanted for testing air interactions.
- **World Eater** is held back for a later expansion (§10): a finisher whose ATK
  grows with GENE spent. It is not needed to test the core loop.
- The prototype deck's ideas that survive are Respawn (Drone Swarm), Spawn
  (Brood Matriarch), the Mutation Conduit (now the Mutator Structure), the
  mutagen artillery and Locust Wing. Corrode, Pack Rush, Burrow-into-enemy-zone
  and the tactics cards are dropped for now, because the current game has no
  tactics cards and no mid zone.

## 5. Design credits and budget curve

For the [specialisation proposal](2026-12-01-FACTION-SPECIALISATION-AND-CARD-POWER-CURVES.md),
a proposed Hiveform column:

| Supply cost | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hiveform budget | 13 | 23 | 30 | 40 | 52 |

| Attribute efficiency | Hiveform |
| --- | ---: |
| Attack | 0.9 |
| HP | 1.3 |
| Armour | 1.4 |
| Supply generation | 0.9 |
| Healing | 1.3 |
| ENV resistance | 0.6 |

That is cheap attack and ENV resistance, expensive bodies and armour, an
Empire-like early budget, and a late budget that rises only modestly. The
apexes' real late strength comes through GENE, not base stats. The credit
audit (§10.1 of that proposal) should price GENE income and evolutions as
abilities, and treat Respawn and Spawn as explicit exceptions until simulated.

## 6. Engine changes

Phase H0 needs only data:

- `cardOf 80..95`, `deckHiv`, and `facName`/`facShort`/`facDeck`/`facIds` for
  faction 4, with `numFactions = 5`;
- roster membership in `infantry`, `heavy`, `airWing` and `moveAllowance`;
- Synaptic Cluster's aura and the Acid Rain Cluster's splash ability as
  ordinary `auraOf`/`abilOf` entries;
- flavour lines and models (initially reused meshes).

Phases H1 and H2 add mechanics, each small and local:

| Mechanic | Where | Shape |
| --- | --- | --- |
| GENE counter | player record in the model | `gene : Int`, cap 6, per-turn income cap 2 |
| Splicer trigger | the destroyed-units collection at end of turn and after attacks | +1 on first own death per turn |
| Mutator trigger | where ENV is raised | +1 per threshold crossed |
| Mutator ENV immunity | `envSoft` | skip Hiveform units while a Mutator is face-up in the owner's rear |
| Evolve action | new action beside overwatch and charge | spend action and GENE; store evolutions on the unit |
| Evolution effects | damage resolution | three damage modifiers and one ENV exemption |
| Respawn | the death collection | return the card id to the bottom of the deck |
| Spawn | turn start for The Mother | place a deck Swarmlings in an empty forward slot |
| Ravager / Biomass Vat | attack value and supply rate | two conditional stat terms |

Every new rule fires at an existing transition (turn start, attack resolution,
death collection, end-of-turn ENV), in line with the preference for reactive
effects at simple transition points.

## 7. AI

- **Inputs:** the scorer and the search need GENE, evolutions per unit, the
  Mutator state and the Respawn queue in their observation. Without them the
  Level 3 search cannot value evolving or protecting Mutators.
- **Opponent behaviour to check:** against the Hiveform, a good opponent
  should raid Splicers and Mutators and use overwatch against the swarm. If
  the trained AI does neither, that is an input gap, as with the earlier
  supply-unit targeting problem.
- **Retraining:** the trained and search levels need Hiveform decks in their
  training mix before Hiveform appears in those difficulty levels.

## 8. Phasing

| Phase | Content | Done when |
| --- | --- | --- |
| H0 | the deck with existing mechanics only; Respawn, Spawn, GENE and evolutions off | builds, plays, appears in faction select; baseline matched results recorded |
| H1 | GENE, Splicer, Mutator (GENE and ENV immunity), Evolve with the four evolutions | headless tests cover the income cap, evolution cap and recall reset; AI sees GENE |
| H2 | Respawn, Spawn, Ravager Pack, Biomass Vat | tests cover each trigger; deck-out interaction with Respawn checked |
| H3 | AI retraining and balance pass; credit audit row | acceptance criteria below |

## 9. Acceptance criteria

- **Win rate** within 45–55% against each existing faction in matched,
  seat-swapped blocks at Level 2 and Level 3.
- **GENE income** never exceeds the per-turn cap. The original second-apex win-rate target was below 75%. On 5 December the owner accepted leaving the measured rate after testing. See the [paired replay results](2026-12-05-HIVEFORM-MATCHUP-TRAINING.md#containment-and-second-apex-outcomes).
- **Identity shows up in play:** more unit deaths per game than any other
  faction, ENV reaching 8 more often in Hiveform games, and evolutions chosen
  in response to the opposing faction (Acid Glands against the Automaton
  Network, Chitin Plating against the Republic) rather than one evolution
  dominating.
- **Containment matters:** the Hiveform's win rate falls clearly in games
  where both Mutators are destroyed before ENV 8.
- **Median game length** stays within the current band.

## 10. Decisions (4 December 2026)

The owner settled the open questions as follows. The rest of this proposal
already assumes these answers.

1. **GENE is per player.** It matters only to the Hiveform; opponents
   interact with it by destroying its sources. Storing GENE as counters on the
   Splicer card stays noted as an option for a physical edition.
2. **Evolve uses the apex unit's action.** Evolving competes with attacking
   that turn.
3. **Respawn returns the card to the bottom of the deck.** Gating Respawn on a
   face-up Brood Pool may be added later as a further containment lever.
4. **Swarmlings add +1 ENV when destroyed**, like any Soft unit. If the
   simulations in H3 show ENV racing to 16, Swarmlings adding 0 is the
   prepared fix.
5. **Only the Hiveform gets a second air card for now.** The other decks stay
   at one, so the effect of more air can be measured in one faction first.
6. **World Eater is a later expansion**, added once the GENE balance is known.
