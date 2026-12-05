# Proposal: Neutral mobs and supply shortfall

**Date:** 2026-12-05

**Status:** Design proposal. The first headless pilot is documented in [the H0/N0 playtest](2026-12-05-HIVEFORM-SHORTFALL-PILOT.md). It is meant to be
deployed together with
[the Hiveform proposal](2026-12-04-HIVEFORM-FACTION-PROPOSAL.md) (PR #6). §8
says how the phases line up.

**Scope:**
- Neutral mobs that spawn at high ENV: spawning, behaviour and tiers.
- The crippled status.
- A supply-shortfall rule for all factions.
- Interactions with the Hiveform.
- Engine changes, AI, phasing, acceptance criteria and open questions.

The playable implementation covers all three difficulties. The [5 December implementation and balance report](2026-12-05-HIVEFORM-ECOLOGY-RESULTS.md) records the production acceptance results and explicitly deferred balance targets. See the [game rules](RULES.md#hiveform-and-neutral-mobs-5-december-2026) for controls and timing.

## 1. Purpose

ENV currently pressures the board through attrition alone: Soft units take 1
at 8, every unit takes 1 at 16, and HQ income drops from 2 to 1 at 12. Mobs add a second
kind of pressure that **punishes greed and neglect** instead of hitting
everyone equally:

- A player who banks supply and stacks generators behind an empty front gets
  raided.
- A player who ignores a mob loses supply, generators or HQ health.
- A player who keeps a front line and clears mobs promptly loses little, and
  gets a small refund for each kill.

The idea is old: RULES.md lists "ENV tier 2: neutral creatures spawning in
free zones" among the cut or deferred features. The design aggregation
describes Feral Herds that migrate along environmental gradients and avoid
Hiveform Spread. This proposal brings them back in a form that fits the
current rules.

**Constraint: deterministic.** There are no random spawns, random targets or
damage rolls. A player can always work out where the next mob will appear and
what it will attack, so greed is a choice with visible risk, not bad luck.

## 2. How it fits the current game

The rules as the code plays them ([RULES.md](RULES.md), `src/rules.fpr`):

- **ENV thresholds:**
  - Soft units take 1 at their owner's turn end from `Bal.softEnv` (8);
  - HQ income drops from 2 to 1 at `Bal.incomeEnv` (12);
  - all units take 1 from `Bal.maxEnv` (16);
  - extended matches shift damage and mob tier thresholds by `Bal.envDelay` (4 per tier). HQ income drops at ENV 12 in all match lengths.
- **Turn-start supply** in `startTurnWithOpening`:
  `stock2 = max 0 (min stock 3 + rate) + bonus`. Before N0, an upkeep deficit simply floored stock at 0. Under N0, units also go unpaid as described in §5.
- **End of turn** in `endTurn`: ENV damage to each row, then death
  collection.

Mob thresholds below are written as offsets from these constants, so the
extended presets shift them automatically.

## 3. Mobs

### 3.1 Tiers

| ENV band | Mob | ATK / HP | Behaviour |
|---|---|---|---|
| `softEnv`–`incomeEnv − 1` (8–11) | Scavengers | 1 / 2 | raid (§3.3) |
| `incomeEnv`–`maxEnv − 1` (12–15) | Raiders | 2 / 3 | cripple a generator instead of dealing damage |
| `maxEnv`+ (16) | Brutes | 3 / 4 | raid |

Mobs have no cost, gen or drain, and never count toward either player's
supply rate. They are **immune to ENV damage**, being adapted to it, and their
deaths **add no ENV**. Otherwise mobs would accelerate the very track that
spawns them.

### 3.2 Spawning

At the **start of each owner turn**, after supply, draw and any faction spawn
effects (the Hiveform's Mother), at most one mob spawns.

1. **Gate:** ENV is at least `softEnv` (after the extended delay).
2. **Whose side:** compare the two players' **raid scores**:

   `raid = face-up generators in the rear + banked supply / 4 − living forward units`

   The mob spawns on the side of the active player only if that player's raid
   score is strictly higher than the opponent's. Spawning on the active
   player's turn gives them a full turn to answer before the mob acts.
3. **Where:** the active player's empty forward slot with the most valuable
   rear unit behind it. Use visible generation, then visible cost. Concealed cards tie on both and rank above an empty rear. Ties go to the lowest column.
   If no forward slot is empty, no mob spawns.
4. **Cap:** at most two living mobs per side.

Everything a player needs to predict a spawn is on the table: ENV, generator
counts, banked supply and forward units. The raid score is shown in the UI
once ENV reaches `softEnv − 2`.

### 3.3 Behaviour

A mob acts at the **end of the turn of the player whose side it is on**,
before ENV damage. It has one fixed target priority:

1. **The face-up support or artillery unit directly behind it** (the raid).
2. If that rear slot is empty, **the HQ**, dealing the mob's ATK.
3. Otherwise, **the adjacent forward unit with the lowest HP**, with the
   lowest column breaking ties.

Raiders apply **crippled** (§4) to a target generator instead of dealing
damage. If the target is not a generator, they deal their ATK.

Mob attacks do not trigger overwatch or ambush, and mobs never react.

### 3.4 Occupying slots

- A mob occupies its forward slot: its side can't call or move into it.
- A mob **does not count as cover or as a lane blocker** for either player.
  It never protects the side it stands on.
- Mobs don't move.

### 3.5 Clearing mobs

- A player's combat units may attack a mob on their own side in their column
  ±1, as their attack for the turn. This is the only new kind of target.
- Artillery may fire at a mob on its own side, using its charge as normal.
- **A kill gives the killer 1 supply.** Clearing a mob partly pays back the
  action it took.

## 4. Crippled

Crippled is defined here because mobs need it first. The NER intent (PR #8)
reuses it.

A crippled unit:
- has its ATK halved, rounded down;
- has MP 0 and can't enter overwatch;
- if it is a support unit, produces **no gen**;
- costs **+1 drain** while crippled;
- **can be recalled at 0 MP.**

Crippled clears at the end of its owner's next turn, or when the unit is
recalled.

This gives the owner a dilemma: recall the unit and pay full cost to call it
again later, or keep paying extra upkeep for a unit that does nothing.

## 5. Supply shortfall

This changes the base rules for every faction.

At turn start, the **shortfall** is `max 0 (−(min stock 3 + rate))`, the part
of upkeep that the carried stock and income can't cover. Supply still floors
at 0. In addition, if the shortfall is positive, units go **unpaid** until
their combined drain covers it:

- **Which units go unpaid:** in phase N0, the highest-drain units first, with
  ties going to the lowest column, then forward before rear. Later, the owner
  may choose (§11, question 3).
- **Each unpaid unit** loses 1 ATK (floor 0) and 1 HP. The HP loss is also
  applied to its maximum, through a negative `bonus`.
- **A unit reduced to 0 HP dies** and adds ENV as usual. A starving board
  speeds up its own collapse.

The rule makes overextension cost something beyond lost income. It hits the
heavy-upkeep decks (Human Continuity Project, Southern Empire) hardest, so it
gets its own balance pass in phase N0, before any mob lands.

## 6. Hiveform interactions

These are deployed with Hiveform phase H1 (§8).

- **Hiveform kills on mobs give 1 GENE instead of 1 supply.** This counts
  toward the GENE income cap of +2 per turn. It fits the lore of biological
  reintegration.
- **Mobs on the Hiveform side skip the raid step** while a Mutator Structure
  is face-up in that player's rear. They fight only adjacent forward units.
  This adds a third reason to protect the Mutators.
- **The Mother's Spawn resolves before the mob spawn**, so Swarmlings can
  fill empty forward slots first.
- **Expected effect:** a Hiveform board full of cheap forward bodies has a low
  raid score, so mobs mostly land on the opponent. That is strong and fits the
  theme, and it is the first number to watch in H3 (§9).

## 7. Engine changes

| Mechanic | Where | Shape |
|---|---|---|
| Mob cards | `src/cards.fpr` | ids 100–102 in a neutral range: `Card id name 0 atk def 0 0 0 soft` |
| Mob flag | `src/board.fpr` | `wild u = u.id >= 100 and u.id < 110`; excluded from `genRow`, `drainRow`, cover and lane checks |
| Raid score | `src/board.fpr` | `raidScore m p`, a pure function of the side |
| Spawn | `startTurnWithOpening` | after draw and faction spawns: gate, compare raid scores, pick the slot, place the mob |
| Mob turn | `endTurn` | before `envRow`: resolve each mob on the side in column order |
| Clearing | `src/rules.fpr` target checks | own-side mob in column ±1 is a valid attack target; artillery may target own-side mobs |
| Kill reward | death collection | +1 supply to the killer, or +1 GENE for the Hiveform |
| ENV exemption | `envRow`, `envHits`, ENV gain on death | skip `wild` units |
| Crippled | unit record | `crip : Int`, turns remaining; read by attack value, MP refill, overwatch, `genRow`, `drainRow` and the recall check |
| Shortfall | `startTurnWithOpening` | compute the shortfall, pick unpaid units, apply −1 ATK and −1 HP via `atk` and `bonus` |
| UI | board and HUD | mob art and labels; the raid score for both sides from `softEnv − 2`; an unpaid marker |

Every new rule fires at an existing transition: turn start, end of turn
before ENV damage, attack resolution, and death collection.

## 8. Phasing, aligned with the Hiveform

| Phase | Content | Lands with | Done when |
|---|---|---|---|
| N0 | Supply shortfall only | before or with H0 | headless tests cover the shortfall arithmetic, unpaid selection and death by starvation; a matched balance run for the four current factions is recorded |
| N1 | Scavengers: spawn, behaviour, slot rules, clearing, kill reward, ENV exemption, raid-score UI | H1 | tests cover the spawn gate, side choice, slot choice, the two-mob cap and target priority; the AI sees mobs |
| N2 | Crippled status, Raiders and Brutes | H1–H2 | tests cover crippled on gen, drain, overwatch and recall, and that it clears |
| N3 | Hiveform hooks (§6), AI retraining, balance pass | H3 | acceptance criteria below |

N0 is independent and can land first. N1–N3 are meant to ship in the same
release as the Hiveform, because the Hiveform is the main ENV driver and its
proposal already expects ENV to reach the mob bands more often.

## 9. AI

- **Simulation is exact.** Mob spawning and behaviour are a fixed policy, so
  the Level 3 turn search can simulate them with no sampling.
- **New inputs** for the scorer and value net:
  - mob position, tier and HP;
  - each side's raid score;
  - distance from ENV to the next mob band;
  - crippled timers;
  - the shortfall.
- **Behaviour to check:**
  - the AI clears mobs within a turn of their spawning;
  - it keeps its raid score below the opponent's once ENV approaches 8;
  - it recalls crippled generators when re-calling is cheaper than the extra
    upkeep.

  If it does none of these, that is an input gap, as with the earlier
  supply-unit targeting problem.
- **Retraining:** mobs change late-game values for every faction, so the
  trained and search levels need retraining with mobs on before mobs are
  enabled at those difficulty levels.

## 10. Acceptance criteria

- **Mobs pressure without deciding games:**
  - mob damage is under 10% of total HQ damage across a matched block;
  - games with at least one mob spawn have a win rate within 5 points of the
    rate predicted from the board state at the first spawn.
- **Greed is punished:** in games where ENV reaches 8, the player with the
  higher raid score at that point receives at least 70% of the mob spawns.
- **Shortfall bites but is rare:** at Level 2 and Level 3, units go unpaid in
  fewer than 15% of turns. No current faction's win rate moves by more than 3
  points after N0.
- **Hiveform stays in band:** with N3 on, Hiveform win rates still meet its
  own proposal's 45–55% criterion.
- **Median game length** stays within the current band.

## 11. Open questions

1. **Raid score weights:** resolved 5 December. Each banked supply counts for one quarter of a generator.
2. **Spawn tie:** when the raid scores are equal, should nobody get a mob, or
   both players?
3. **Unpaid units:** a fixed rule (highest drain first), or the owner's
   choice at turn start? The choice adds decisions but needs a UI prompt and
   an AI decision.
4. **Mobs on the HQ:** should raids on the HQ be capped (for example 1 damage
   regardless of tier), so a Brute can't finish a game alone?
5. **Clearing reach:** column ±1 like normal attacks, or any column on the
   owner's side?
6. **Physical edition:** mob cards could come from a small shared neutral
   deck, revealed in a fixed order rather than shuffled, to stay
   deterministic.
