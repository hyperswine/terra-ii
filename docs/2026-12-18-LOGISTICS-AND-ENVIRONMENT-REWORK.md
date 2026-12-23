# Logistics, Requisition and Environmental Escalation

Date: 2026-12-18  
Status: Proposed — numerical values are experimental, not balance results.

The [20 December weather trial](2026-12-20-ENV-WEATHER-TRIAL.md) implements
the ENV portion as an option. Requisition, capture and scrap remain proposals.

## Intent

Preserve supply and cards as distinct resources while allowing a depleted hand to recover through an intact economy. Make logistics a strategic discipline involving production, storage, capture and recovery. Replace direct ENV damage with progressively stronger planetary conditions and ecological pressure. The battlefield should accumulate a history of destruction, material and exposure without requiring a larger board or a second economy.

## 1. Emergency requisition

Add a universal player action that spends supply to draw one card from the existing deck. Initial cost is 2 + current hand size, calculated immediately before the draw.

| Hand size | Cost |
|---:|---:|
| 0 | 2 |
| 1 | 3 |
| 2 | 4 |
| 3 | 5 |
| 4 | 6 |
| 5 | 7 |

Initially allow one requisition per owner turn, independent of unit actions. Require sufficient supply, a nonempty deck and room under any existing hand limit. Illegal actions have no side effects. The draw is private, but the expenditure and change in hand size are public. No reshuffling, generated cards or bypass of normal deck exhaustion. Requisition does not count as an attack or Imperial momentum.

Example: a player with one card and eight supply spends three to draw, leaving five supply and two cards. A player with five cards pays seven instead. This is an economic conversion, not a special losing-player bonus.

Test alternative base costs, a low-hand-only rule and unrestricted use with escalating per-turn costs separately. A once-per-turn cap prevents cycling cheap deployments and repeated discounted draws. Evaluate whether the carryover cap makes requisition too difficult to afford.

## 2. Captured logistics

Give selected logistics cards a printed capture value independent of effective GEN or DEF.

| Candidate | Capture supply |
|---|---:|
| Mobile convoy | 1 |
| Field depot | 2 |
| Major industrial structure | 2–3 |
| Ordinary infantry | 0 |
| Heavy vehicle or aircraft | 0 initially; leaves scrap |

Award supply once when an enemy logistics unit is destroyed by a player-attributed damaging action, including eligible reactions. Environmental deaths, neutral kills, recalls and friendly destruction do not award supply. AoE casualties each resolve once. Credit the owner of the damaging source, not necessarily the active player. Use existing supply accounting and carryover rules; do not silently bypass storage limits. Capture value is not a deduction from the victim's current supply.

Test immediate credit against delayed credit at the next income phase, and a per-turn capture cap if offensive snowballing is excessive. Do not assume capture balances requisition: one rewards the attacker, the other improves recovery.

## 3. Persistent battlefield scrap

A destroyed Heavy unit leaves a scrap deposit on its last occupied tile. Start with 2 scrap per Heavy casualty, 1 for aircraft as an optional extension, capped at 4 per tile. Scrap is public, persists independently of occupants, does not block deployment or movement, and is not a new player-wide currency. Excess beyond the cap is lost. Destruction from any cause can leave scrap, unlike captured supply; recalls do not. A unit that is moved and then destroyed leaves scrap at its final legal position.

Initially permit recovery abilities to target scrap on the acting side, within the source's column or adjacent columns, even if occupied. Enemy-side recovery is a later variant, not an implicit permission to loot protected positions. Recovery consumes the specified amount atomically, spends the ability action and any supply cost, and cannot recover from an empty deposit. No recursive salvage or duplicate rewards. No passive decay initially; test decay if deposits accumulate excessively.

| Faction | Candidate interaction |
|---|---|
| Republic VI | Engineering Corps consumes 1 scrap to repair a friendly vehicle by 2 HP. |
| Southern Empire | Salvage Crew consumes 1 scrap for 1 supply. |
| Automaton Network | Maintenance relay consumes scrap for targeted mechanical repair. |
| Recreators | Assemble components or upgrade equipment from recovered material. |
| Human Continuity Project | Relocate or clear deposits with correspondence abilities. |
| Hiveform | Metallic scrap is not biomass; biological remains are a separate optional extension. |
| NER | Recover intelligence or useful components. |
| Wasteland Residuum | Absorb scrap to increase mass or reconstitute entities, with explicit caps. |

For the first implementation, use only the Republic and Empire recovery abilities. Other entries are design hooks, not required new cards. Test the user's alternative of a one-time Heavy kill supply reward independently rather than automatically granting both rewards.

## 4. Broader logistics

Distinguish production, transportation, storage, recovery and expenditure while retaining a single supply balance.

- Field Depot: retain GEN and provisionally increase the existing carryover cap by 2; duplicate storage bonuses capped at +4 per side. Removing a depot changes the next carryover calculation, not already-spent resources.
- Mobile Convoy: scheduled deliveries or reliable immediate income, distinct from storage.
- Emergency reserves: optional printed release on destruction; distinguish owner release from enemy capture and avoid double credit.
- Field repairs: spend supply or scrap to preserve veterans.
- Decommissioning: optional partial recovery on voluntary retirement, mutually exclusive with recall and destruction rewards.
- Environmental preparation: temporary protection purchased with supply.
- Requisition: conversion from supply into cards.

Avoid introducing separate fuel, ammunition and transport inventories in the baseline. One-shot logistics cards can be evaluated later using the same bounded effect system.

## 5. Environmental model

ENV represents accumulated battlefield deterioration. It no longer directly damages units. Keep the existing casualty-driven ENV accumulation and neutral spawn hooks as the starting point, but audit old threshold damage and production rules so they are not applied twice.

Separate three dimensions:

- ENV: persistent severity, increased by existing qualifying casualties.
- Phase: Temperate, UV High or Snowball Terra, determined by a deterministic scenario schedule.
- Ecological pressure: neutral creature frequency and strength derived from ENV and optionally phase.

Use the existing match-length threshold scaling rather than applying standard-game thresholds unchanged to extended games. Example standard thresholds: 4, 8, 12, 16. Temperate has no UV/cold penalties but still experiences ecological pressure. A scenario may begin in any phase. Initial test schedule: rounds 1–4 Temperate, 5–8 UV High, 9–10 Temperate, 11–14 Snowball, repeat or end according to scenario. This is a gameplay abstraction, not a claim about canonical planetary orbital periods. Forecast the next phase and transition round. Both players see the same phase for an entire round.

| ENV tier | UV High | Snowball Terra |
|---|---|---|
| 0: normal | No penalties | No penalties |
| 1: noticeable | Lighting, atmosphere, terrain appearance | Snow and ice accumulate visually |
| 2: moderate | Total GEN reduced by 1 | Total GEN reduced by 1 |
| 3: severe | Exposed biological units lose 1 ATK | Exposed ground units lose 1 ATK |
| 4: critical | Prolonged exposed biological units take 1 damage | Prolonged exposed ground units take 1 damage |

Effects are cumulative within a phase, not across phases. Production reduction applies once per side to support GEN, floored at zero; preserve basic HQ income and scheduled deliveries initially. Positive ATK remains at least 1; zero ATK remains zero. Apply the penalty once to effective ATK, including reactions, not once per damage modifier. At first, map changes are visual only; terrain movement modifiers are a separate experiment.

## 6. Exposure, rotation and protection

Keep service age and environmental exposure separate. Service age continues to drive existing veterancy rules. Exposure is a bounded counter (0–3 initially) per unit, tracking consecutive owner-turn exposure to the same hazardous phase. At owner turn start, after phase transition and before income/readiness, increment exposure for eligible forward units, or reset to zero for units in a sheltered rear position, protected units, or Temperate conditions. Reset on hazardous phase change. Newly deployed units begin at zero. At critical severity, units reaching three exposure ticks take 1 environmental damage at that turn start, and each subsequent exposed owner turn. Exposure damage is not a combat attack, does not trigger Overwatch or grant capture rewards, and should not recursively increase ENV. Resolve deaths deterministically before income and readiness. If existing casualty semantics differ, explicitly migrate and test them.

For the initial rules, face-up forward biological units are UV-exposed; face-up forward ground units are cold-exposed. Rear positions provide shelter. Aircraft are not forward ground units under the automatic-sortie proposal. Hidden units must not reveal their identity through public previews; audit their exposure semantics before enabling any hidden-unit exception. Do not make entire factions immune to both phases.

Candidate protection cards:

| Card | Effect |
|---|---|
| Republican Environmental Shelter | Protects the unit directly in front from exposure. |
| Imperial Thermal Station | Cancels the side's Snowball GEN penalty, once. |
| Network Environmental Relay | Protects adjacent mechanical units from cold exposure. |
| Silver Angel Forcefield Pylon | Units with active Field Protection are protected from exposure. |
| Hiveform Adaptation Structure | Reduces a specified phase penalty. |
| Recreator Climate Apparatus | Configurable UV or cold protection, deferred. |

Protection is binary and non-stacking. Evaluate it from operational visible cards. A protected unit resets exposure, not veterancy. Define the relationship to barriers and Field Protection explicitly: environmental damage is not an attack; baseline bypasses attack-negating barriers but uses ordinary HP damage handling, including any explicitly applicable protection pool. Avoid recursive effects.

## 7. Ecological pressure

ENV continues to scale neutral spawns even during Temperate periods. Reuse existing deterministic seeded spawn machinery. First preserve current spawn schedule and thresholds, then test stronger creatures and increased frequency independently. Phase-specific species are optional presentation/content extensions. Cap spawn attempts and simultaneous neutral occupancy using existing board limits. Environmental or neutral deaths must not create self-amplifying ENV loops. No new random source outside the existing match RNG.

## 8. Engine, UI and AI

Use bounded typed actions and effects; no general-purpose event scripting. Conceptual additions (not verified FP-RISC syntax):

```text
Action += Requisition
Effect += RecoverScrap(amount, reward)
TileState += scrap : 0..4
UnitState += exposure : 0..3
SideState += requisitionUsed : Bool
WorldState += phase, phaseSchedule
CardDefinition += captureValue, scrapYield
```

Compute severity and production modifiers once per state/phase where practical. Scrap lookup is constant-time per tile; exposure and protection can be evaluated in bounded board scans. No additional movement or per-unit weather commands. Preserve deterministic replay and save state, including RNG, exposure, scrap and requisition allowance. Version any changed serialization and model feature layout.

Show requisition price and remaining allowance, next-turn supply and storage forecast, printed capture values, visible scrap deposits and recovery targets, current phase, ENV tier, upcoming phase, and exposure/protection indicators. Explain why ATK or GEN changed. Do not expose hidden card identities or future random draws.

AI features: hand size, draw cost, remaining deck, available supply, carryover capacity, capture value, scrap and recoverability, projected income, current/next phase, severity, exposed veteran value and shelter options. Evaluate requisition using expected value over legal draws, not hidden deck order. Ensure candidate shortlists include recovery, shelter rotation and requisition even when immediate damage is low. Use the same legal action engine for humans and AI.

## 9. Experiments and acceptance

Freeze a current ruleset and model checkpoint before implementation. Run paired deals with both seats across factions and match-length presets. Test frozen controllers before retraining; compare candidate admission and decision latency as well as wins.

| Arm | Change |
|---|---|
| Control | Existing rules |
| A | Requisition only; price and cap variants |
| B | Capture only; immediate vs delayed |
| C | Storage and scrap recovery |
| D | Phase presentation and GEN penalties |
| E | ATK penalties and exposure; remove direct ENV damage |
| F | Neutral spawn scaling variants |
| G | Combined rules, frozen AI |
| H | Combined rules, updated/retrained AI |

Measure recovery after losing multiple units, hand starvation, supply utilization, requisition frequency, deck exhaustion, capture income by winning/losing side, scrap creation and recovery, veteran survival, exposure damage, GEN/ATK penalties, neutral damage, match length, faction and seat balance, AI latency and stalemates. Record actual phase duration and tier occupancy; a phase that rarely occurs cannot be assessed from aggregate win rates alone.

Construct deterministic regression positions for empty/full hand, empty deck, insufficient supply, second requisition, capture attribution on reaction and AoE, environmental death without capture, repeated destruction on capped scrap tile, recovery from occupied tile, invalid recovery, depot destruction and carryover, phase boundary shared by both seats, threshold transitions, zero/positive ATK floors, GEN floor, three exposure ticks, shelter reset, phase reset, protected veteran, environmental casualty without recursive ENV increase, neutral spawn cap, save/replay equivalence and identical human/AI resolution.

Success means depleted hands can recover without making cards irrelevant; logistics creates meaningful decisions without runaway rewards; wreckage is useful without cluttering movement; environmental conditions become noticeable before severe, encourage preparation and rotation rather than unavoidable losses, and do not dominate ordinary combat. All values and timing choices remain provisional.

## 10. Implementation order and open decisions

1. Requisition and capture as independent small changes.
2. Storage, scrap state and two recovery abilities.
3. Phase schedule, forecast and visual changes.
4. Replace direct ENV damage with phase penalties and exposure.
5. Tune ecological pressure, protection cards and faction interactions.
6. AI features, regression positions, paired trials and retraining.

Open decisions: requisition price/cap, capture timing and reward cap, Heavy direct reward versus scrap, enemy-side salvage, scrap decay, phase duration and extended thresholds, exposure eligibility for concealed units, environmental damage interaction with protection pools, and neutral spawn scaling. Do not settle these by intuition alone.

This proposal is documentation only. It does not assert that the current implementation matches every historical rule assumption; audit the current engine and existing proposals before implementation.
