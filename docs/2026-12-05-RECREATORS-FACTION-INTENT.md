# Intent: The Recreators as a utility faction

**Date:** 2026-12-05

**Status:** Intent document. This records the direction we mean to take with
the Recreators and the constraints a later proposal must respect. It is not a
proposal: it has no final deck, no ids, no budget column and no phasing. A
full proposal, in the format of
[the Hiveform proposal](2026-12-04-HIVEFORM-FACTION-PROPOSAL.md), followed on
31 December: [Recreators proposal](2026-12-31-RECREATORS-FACTION-PROPOSAL.md).
Where the two differ, the proposal is current.

**Scope:** Faction identity, design rules, verb families, deterministic
branching effects, a candidate card pool, likely engine and AI implications,
and the questions the proposal has to settle.

## 1. Identity

The Recreators win by **spending actions cleverly, not by having bigger
numbers**. Other factions are mostly about stats and positioning:
- the Southern Empire on tempo and veterancy;
- the Human Continuity Project on healing and buffs;
- the Automaton Network on infrastructure;
- the Hiveform on attrition that feeds it.

A Recreator player works out which order of actions gets the most out of the
board. Their units have low stats and a different verb on each card.

This follows the existing design documents:
- **Component-based recreation** (gameplay doc, Recreators core mechanic):
  equipment is salvaged, substituted and reconfigured rather than built
  upward.
- **"Drifted organically to early-to-balanced utility faction"** (design
  aggregation, decisions table). Utility kits lose value as raw stats inflate,
  so the faction's stats should stay modest and its strength should come from
  verbs.
- **"Scrappy and polished at the same time"** (physical design doc). The
  rags-to-riches arc, from salvaged parts to refined machines, should be
  visible on the table.
- **Not inherently unreliable.** Composite designs are not worse merely
  because they look composite. That is also why the faction has no RNG (§3).

Leader: Master Lucas. Naming register: workshop and engineering terms (Winch
Rig, Scrap Press, Polarity Inverter, Gear Train).

## 2. What changes from the prototype deck

[`prototype/recreators-junkers-deck.html`](prototype/recreators-junkers-deck.html)
predates several decisions and is superseded in these respects:

| Prototype | Intent |
|---|---|
| A separate **Scrap** token currency | Dropped. Faction currencies were collapsed into supply (design aggregation, decisions table). Salvage acts on **wrecks** and **supply** instead. |
| **Contraption Tier**: unbounded stat growth paid in Scrap | Replaced by **Refit**: a fixed, one-time upgrade to a named polished side of the card. |
| Mostly stat-and-keyword cards | Each card's text is one **verb** (§3), and about half the deck stays plain. |

Kept from the prototype: the salvage theme, disposable cheap constructs, and
the Clockwork Scout's role as cheap recon air.

## 3. Design rules

1. **One verb per card.** No card has more than one trick.
2. **Verbs only touch what the game already has:** actions, MP, supply,
   artillery charge, face state, wrecks, HP, ATK, position and ENV. No new
   zones, card types, attachments or currencies.
3. **Effects resolve immediately**, or at a point the turn already has, such
   as turn start or end. Nothing stays attached to another card, so there are
   no equip cards by construction.
4. **Stat changes are permanent**, like veterancy, rather than "until end of
   turn". There is nothing to track or expire.
5. **Deterministic.** No coin flips, dice or damage ranges. Complexity comes
   from choices, not chance.
6. **Branch on visible information only.** NER owns hidden information. The
   Recreators own puzzles where everything is on the table.
7. **One question and at most two outcomes per card.** Complexity comes from
   combining cards, not from long card text.
8. **At most one targeted verb per card**, so search branching stays bounded
   (§8).
9. **About half the deck stays plain**, with ordinary stats, so turns don't
   become a puzzle on every card.

## 4. Verb families

- **Tempo:** let another unit act again (at a cost), charge artillery
  instantly, refill MP.
- **Position:** move or swap units anywhere on your side, tow or push an enemy
  forward unit sideways. Lanes and cover matter a lot, so this is a strong
  lever.
- **Economy:** scrap your own unit for supply, or turn a wreck into supply.
- **Salvage:** recover a wreck, from either side, as a weaker Recreator copy,
  or repair a wreck in place.
- **Refit:** a scrap unit pays supply once to turn permanently into its
  polished side. A physical card would be two-sided.
- **Forks:** effects that branch on one board fact (§5).

**Not ours: denial.** Jamming, revealing face-down cards and cancelling
overwatch belong to Northeastern Reconnaissance. The split is that NER
*denies and hides*, while the Recreators *rearrange and recompute*. The
earlier Signal Jammer sketch moves to NER.

## 5. Deterministic branching

A fork asks one cheap question about the board and does something different
depending on the answer. The engine checks it in a single lookup, but the
player has to look for the setup where it pays off. This adds an independent
variable to the decision without adding randomness.

Board facts a card may branch on or scale with:

| Fact | Values |
|---|---|
| Side | ally / enemy |
| Row | forward / rear |
| Column number | 1–5 |
| Kind | combat / support / artillery / air |
| Face | up / down (visible fact only, not the hidden card) |
| Mode | overwatch / attack; charged / uncharged |
| Damage | full HP / damaged |
| Exact numbers | a unit's ATK, HP or cost |
| Own supply | current amount |
| ENV band | 0–3 / 4–7 / 8–11 / 12+ |
| Turn parity | odd / even owner turn |
| Counts | wrecks on the field, empty slots, adjacent allies |
| Order | first Recreator verb this turn or not |

## 6. Candidate card pool

These are candidates to choose from, not a deck. Stats are written as
cost / ATK / DEF and are placeholders until the credit model prices them.

**Baseline verbs**

| Card | Stats | Verb |
|---|---|---|
| Winch Rig | 2 / 0 / 3, support | move any ally to any empty slot on your side |
| Overclock Bench | 3 / 0 / 3, support | an adjacent ally acts again this turn and takes 1 damage |
| Scrap Press | 2 / 0 / 4, support | destroy an own unit, gain supply equal to its cost |
| Salvage Line | 3 / 0 / 3, support | recover a wreck (either side) as a Recreator copy with half stats |
| Tow Crawler | 2 / 1 / 3, vehicle | shift an enemy forward unit one column into an empty slot |
| Jury-Rig Crew | 1 / 1 / 2 | repair a wreck in place to 1 HP |
| Patchwork Walker → Polished Walker | 3 / 2 / 3 → 5 / 4 | refit for 2 supply |
| Standard Gauge Battery | 4 / 3 / 2, artillery | an adjacent Recreator can charge it |

**Forks and computed effects**

| Card | Stats | Verb |
|---|---|---|
| Calibration Rig | 2 / 0 / 3 | target a unit: ally +1 ATK, enemy −1 DEF |
| Polarity Inverter | 3 / 0 / 3 | swap a unit's ATK and current HP (capped at printed DEF) |
| Gear Train | 2 / 1 / 2 | move 1 ATK from one unit to an adjacent unit, either side |
| Leveller | 3 / 0 / 3 | set a unit's ATK to its column number |
| Precision Cutter | 3 / 2 / 2 | destroy a unit whose HP exactly equals your current supply |
| Tuning Fork | 3 / 0 / 2 | each unit sharing the target's cost, both sides, takes 1 |
| Breaker Ram | 3 / 2 / 3 | push an enemy forward unit one column; if the slot is occupied both take 2, at the edge it takes 1 |
| Arc Relay | 3 / 1 / 2 | deal 1 to a target, then 1 to the next unit in that row with lower HP, until none remains |
| Spare Parts Gun | 4 / 1 / 3 | deal damage equal to the wrecks on the field |
| Pressure Valve | 2 / 0 / 3 | ENV below 8: gain 1 supply; ENV 8 or more: lower ENV by 1 |
| Shift Clock | 2 / 0 / 2 | odd turn: an ally regains its action; even turn: an ally gains +1 MP |
| Lead Crew | 2 / 1 / 2 | first Recreator verb this turn: doubled; otherwise draw a card |
| Reverse Engineer | 4 / 1 / 3 | use the verb of a face-up enemy unit in the same column once |
| Field Kit | 2 / 1 / 3 | choose Repair or Demolish mode when called; an action flips it |

Intended combos:
- Tow a unit to column 1, then Leveller sets its ATK to 1.
- Polarity Inverter on your wall, then Gear Train onto your striker.
- Spend down to 3 supply, then Precision Cutter kills the 3-HP artillery.

Breaker Ram, Leveller and Precision Cutter form a likely combat core, because
moving units, setting numbers and exact kills feed each other.

## 7. Likely engine implications

Today [`src/effects.fpr`](../src/effects.fpr) models an active ability as
`Abil name shape kind cost desc`, with:
- shapes `ShAlly | ShEnemy | ShEnemySplash | ShEnemyRow | ShAllAllies`;
- payloads `EfHeal amt | EfDmg amt`.

The Recreators would need roughly:
- **Shapes:** any unit (either side), a wreck, an empty own tile, and a pair
  of units (for transfers and swaps).
- **Payloads:**
  - forks: a board predicate and two payloads;
  - set ATK, swap ATK/HP, transfer ATK;
  - move, push with collision;
  - ready a unit, add MP, charge artillery;
  - gain supply, adjust ENV;
  - salvage a wreck, refit.
- **Wrecks as targets.** RULES.md already leaves destroyed units tilted in
  their slots, but abilities can't yet target them.
- **A second card face** for Refit.
- **Per-turn facts:** turn parity and a "first verb this turn" flag.

The proposal should keep the predicate and payload sets small and closed (an
ADT, not a scripting language), so cards stay data and the AI can enumerate
them.

## 8. Likely AI implications

- **Every verb must be a choosable action** in the action policy. The old
  scorer would ignore them completely.
- **Forks cost almost nothing to compute. Targets are what cost.** Each
  targeted verb multiplies turn-search branching by roughly 5–10. That is why
  rule 8 caps it at one, and why the turn search should prune targets whose
  effect changes nothing.
- **The value net needs the §5 facts as features:** column numbers, supply,
  wreck count, ENV band and turn parity. Otherwise it can see a fork's effect
  but can't plan the setup that makes it pay off.
- Level 3 whole-turn search is what makes this faction playable for the AI at
  all. The Recreators are a good stress test for it.

## 9. Balance notes

- In the credit model, Recreators buy abilities cheaply and stats
  expensively. Starting efficiencies are about 1.3 for attack and HP and 0.7
  for abilities.
- Their budget curve should rise when Refit makes polished sides available.
- **Polarity Inverter** is the most dangerous card in the pool. Without the
  printed-DEF cap it turns any wall into a striker for free.
- **Exact-value effects** (Precision Cutter, Leveller) are strong against
  factions with predictable stat lines. Check them per matchup.
- "Slow start, high ceiling" from the lore should come from verbs compounding
  over the game, not from raw stat growth.

## 10. Questions the proposal must settle

1. Can −DEF kill? Lethal makes the Calibration Rig fork a real choice;
   non-lethal (floor 1) is safer.
2. Is a salvaged enemy wreck a copy of the enemy card or a generic Recreator
   frame with half stats?
3. Does Refit take the unit's action, or is it a free supply spend?
4. How many verb cards versus plain cards: 8 and 8, or fewer verbs?
5. Can ENV go down (Pressure Valve), and does that interact badly with the
   Hiveform's ENV economy?
6. Does Reverse Engineer copy any verb, or only verbs from a whitelist of
   simple ones?
7. Card id range and deck slot, after the Hiveform lands.

## 11. Before the proposal

- Land the Hiveform first. It exercises new resources and the evolve action,
  which the Recreators' verb actions would build on.
- Generalise the ability ADT enough to express a handful of the §6 forks in a
  branch, and check that the turn search's branching stays acceptable.
- Settle the NER and Recreators boundary in the NER intent or proposal, so
  denial effects are not designed twice.
