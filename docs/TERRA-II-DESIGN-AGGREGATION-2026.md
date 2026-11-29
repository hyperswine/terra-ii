# Terra II — Design Aggregation

*Consolidated from all design conversations. Covers settled decisions, active considerations, revised/abandoned directions, and open problems.*

---

## 0. Project Scope

Terra II is a single post-collapse science-fiction universe expressed across **three formats**:

| Format | Status | Notes |
| --- | --- | --- |
| **Digital 4X / tactical RTS** | Primary design target | Hybrid grand strategy + CoH2-style tactical layer |
| **Physical card game** | Deeply developed | 1v1, asymmetric factions, shared four-deck system |
| **Physical tabletop (Warhammer-style figures)** | Discussed, least developed | Same universe, miniatures format |

A **Haskell/Brick TUI prototype** exists as a working proof of concept — hex-grid movement, noise-based procedural map generation (no external deps), resource ticking, turn structure, faction scaffolding, ASCII sprite rendering with scrollable viewport.

Engine architecture direction: **pure FP / MVU**, explicitly rejecting ECS and imperative event/signal systems. Core/Driver split — game logic resolves instantly and completely in the core; display layer replays a static cue queue over ticks with input lockout governed solely by `DisplayState == Idle`.

---

## 1. Core Design Philosophy

**The central thesis: static play is losing.**

- The world is in **permanent, irreversible environmental decline**. Progress means increasingly costly sacrifices, not snowballing to dominance.
- **No strategy archetype is reliably correct** — turtling, rushing, and cautious expansion all fail in different ways.
- The expected value of cautious play is **negative**, because the environment degrades regardless, rivals expand regardless, and the tech gap compounds faster than defences.
- The game rewards players who **accurately model risk** and are willing to make uncomfortable, morally compromising decisions and own the consequences.
- **Momentum is the real scarce resource** — not any individual material.
- **Failure cascades.** Interconnected systems mean stress propagates. Individually-correct decisions can compound into sustained disadvantage. The distinction matters: *"you were in a bad situation," not "you played badly."*
- The game **does not moralise**. Consequences are mechanical, not editorial. The moral weight is the player's to carry.

**Faction framing:** No faction is "the good guys." Each represents a different **theory of order**, laid out on a spectrum:

```
Golems ── Thieves ── Hiveform ── Junkers ── S.Empire ── Angels ── Rep VI ── Robos
(max entropy)                                                        (max order)
```

Every faction is answering the same question: *what replaces Republic V?*

---

## 2. Setting

**The planet.** Earth-sized, ~50% ocean, several small moons, orbiting a **binary star system**. Positioned toward the "hot" zone but habitable. Atmosphere severely damaged during Republic V's collapse.

**Republic V** was the dominant pre-game civilisation. Its collapse scattered scholars, commanders, governors, engineers, and rogue AIs — these became the seed leaders of the eight competing factions. Republic V equipment persists across all factions: the **Mk.V rifle**, **V-Frame armour chassis**, and Republic V insignia appear in modified forms everywhere.

**Terrain features developed:**

- Hidden subsurface ocean (Europa-style) — site of a major late-game narrative reveal
- Massive volcanic mountain ranges with giant mutated fauna
- Mega swamps, prehistoric regions
- Ruined megacities, irradiated wastes, flooded deltas, frozen plateaus, forests, volcanic islands
- Coastal megasharks and Quetzalcoatlus-scale fliers gatekeeping naval and air domains

**Map structure (4X):** Stellaris-like. A world map of distinct **biome areas**, each containing a handful of **exclusive zones** where single-faction bases can be established. Units and convoys route through this area-zone network.

**Game length:** ~40–60 turns per orbit cycle. 2–6 players.

---

## 3. Environmental Systems

### The Orbital Cycle

Predictable in rough timing, variable in severity — players can plan around it but can't eliminate uncertainty. Runs on a shared global clock.

| Phase | Effect |
| --- | --- |
| **Temperate Window** | Normal operations. The expansion window. ~20 turns. |
| **UV High** (orbital close) | Surface irradiation. Requires **Shield I/II**. Increased mutation rates. Insect swarms surge. High-risk/high-reward raiding window. Robos unaffected. |
| **Temperate Retreat** | Brief stability between extremes. |
| **Snowball Terra** (orbital far) | Temperature drop. Requires **Heating I/II**. Sludge hybrids freeze. Robot threats increase. Hiveform metabolism drops sharply. Enables aggressive play for cold-adapted factions. |
| **Recovery** | Atmosphere partially stabilises. New strategic opportunities. |

Example cycle with variance: 12 turns Temperate → 6 UV High → 12 Temperate → 8 Snowball, each ±2 turns.

### Persistent Environmental Layers

- **Radiation zones** — legacy hotspots from Republic V (reactor ruins, bombed industry, chemical dumps). Fixed terrain hazards, often sitting on top of valuable resources.
- **Pollution** — player-generated, spreads on wind, reduces yields, raises mutation rates.
- **Atmospheric Degradation Index (ADI)** — global shared stat, starts already damaged. Thresholds at 33/66/90% trigger cascade effects (more frequent UV spikes, longer Snowball, expanding dead zones). A weak commons-problem dynamic.
- **Storms** — dramatically increase fog of war, require IR I/II tech and electricity-expensive vehicle lighting.

### Biome shelter mechanic

Jungle canopy, cave systems, and underwater provide natural UV shelter; open plains, desert, and high altitude amplify exposure. Makes strategic geography matter — jungles become valuable *because they're shelters*.

---

## 4. The Eight Factions

Canonical names have shifted over time. Both formal and colloquial names are in use.

| Formal name | Common name | Leader | Identity |
| --- | --- | --- | --- |
| Neo Republic VI (of the People) | Republic VI | Cmdr. Jake | Civic order, balanced, liberalization arc |
| The Southern Empire | S. Empire | Lt. Maximillan | War economy, veterancy, Operational Tempo |
| The Recreators | Junkers | Master Lucas | Steampunk engineering, slow start, high ceiling |
| Northeastern Reconnaissance | Scouts / Thieves | Analyst Jack | Decentralised, infiltration, intel dominance |
| Human Preservation Project | Silver Angels | Count Gloria | Psychic, defensive, transcendence |
| The Hiveform | Bugs / Insects | — | Biomass snowball, mutation, no diplomacy |
| The Automaton Network / New Robotic Republic | Robos | — | Environment-immune, grid-dependent, tech ceiling |
| The Wasteland Residuum | Golems | — | Entropy, no bases, patient accumulation |

### 4.1 Republic VI

**Founding:** Jake's argument is strategic, not idealistic — Republic V collapsed because it treated citizens as inputs to the state for so long that when crisis came, no civic body remained with the will to act. Citizen flourishing is *institutional redundancy*.

**Citizen system** — three coupled needs, all must be met:

- **Security** — safety from raids, environment, military threat
- **Sustenance** — food *quality*, not just quantity (mutated fish = cumulative health penalty)
- **Agency** — meaningful governance participation

Failing any one cascades into the others. Outputs (science, industry, militia quality) are all citizen-mediated and degrade together.

**Legitimacy Rating** — the hidden ceiling. Starts at ~22% (martial compliance, not belief). Rises through kept promises; falls through extended emergency powers, misuse of identifier data, and dishonesty about setbacks.

**Liberalization arc** — the structurally novel mechanic: Republic VI *loses* capabilities as it matures.

| Threshold | Gains | Constrains |
| --- | --- | --- |
| Game start | Conscript up to 50%, free identifier use, commandeer resources | Nothing — full emergency powers |
| Legitimacy 35 | — | Conscription >20% needs Assembly approval |
| Legitimacy 55 | Civil Integration researchable, Diplomatic mandates | Identifier military targeting needs oversight |
| Legitimacy 75 | Citizen system at 85%+ ceiling | Emergency conscription gone — militia must be voluntary |
| Legitimacy 90+ | Full Civil Integration, Council Chamber | Most emergency powers returned |

**The Assembly** — composition responds to conditions the player creates. Crisis → hawkish. Flourishing → progressive. You must build the political conditions for decisions you'll need later.

**Identifier system** — every citizen tagged. Legitimate uses (precise militia mobilisation, evacuation coordination, skilled worker deployment) and capability creep (conscription targeting, predictive suppression, association mapping). Decision events throughout.

**Three political arcs:** Legitimate (90% ceiling, diplomatic victory open) / Pragmatic (60–70%, never reaches ceiling) / Authoritarian (20–30%, becomes what it replaced). The authoritarian arc is a **strategic** failure, not a moral one — the outputs prove it.

**Units:** Civil Defence Corps (militia quality scales with civic participation), Combined Arms Battalions, Engineering Corps (only meaningful counter to Golem Reclamation), The Republic Guard (Rally Point — nearby units recover morale), Strategic Air Wing, Diplomatic Envoy (deployable unit, can be intercepted and killed).

**Unique tech:** Civil Integration (Era III) — population flourishing directly buffs military.

### 4.2 Southern Empire

**Founding:** Maximillan's court martial never completed — three charges including 40,000 civilian deaths to deny a strategic resource. His defence: the math was always correct; Republic V stopped doing the math.

**Operational Tempo** — compound resource with feedback loop. Generates from active campaigns, recent territory seized, raids completed, veteran engagement. Decays from extended peace, failed offensives, prolonged defensive posture. High Tempo compounds industry, XP gain, raid yield, officer quality. **Peace is not neutral — it's decline.**

**Exploitation gradient** — territory has a visible gradient. Frontline settlements at peak extraction/minimum development. Rear settlements more developed. Newly conquered territory enters rapid militarisation: max extraction, min development, max Tempo contribution. Economically efficient short-term, demographically damaging medium-term.

**Units:** Ironclad Infantry (Last Stand — more dangerous cornered), Grenadier Corps (Breakthrough — chains position captures), Heavy Armour Division (Hammer Strike — coordinated simultaneous fire), Storm Battalions (Exploitation — AI identifies gaps faster than the player), **The Executors** (unlocked by veterancy not tech — three Elite units + 8 engagements; hold all bonus types simultaneously; irreplaceable).

**Rotation doctrine** — never fully rest, never fully burn. Veterans rotate between front-line assault and secondary roles (exploitation, rear security, reserve) within the campaign rather than resting outside it.

**Worst matchup: Golems.** Every S. Empire campaign feeds Golem Entropy. Their industrial base is Reclamation's ideal target. Only answer is speed.

### 4.3 Junkers / Recreators

Steampunk neo-industrial. Slow start, very high ceiling. **Note:** originally intended as a late-game faction, evolved organically into early-to-balanced *utility* faction — because utility kits naturally decay in relative value as raw stats inflate.

**Improvisation doctrine** — salvage generates **Schematics**: partial technical documents from analysing destroyed units. Reduce research cost, sometimes unlock unique faction variations. The Junkers build *sideways* through salvage rather than upward through formal research.

Best deep-mining faction (disaster management built into engineering doctrine). Uniquely motivated to engage Predecessor Machines rather than avoid them (component caches).

### 4.4 Thieves / Northeastern Reconnaissance

**Coastal start** — begin as a small coastal group near Republic V ruins. Opening is unlike any other faction: no mine construction, no farms. Recon spreading, camouflaged bases, salvage-first economy.

- Turns 1–3: drone recons spread along coast, ruins located, first camouflaged coastal base
- Turns 4–7: submersible deployed, mountain/desert bases, intelligence picture forming
- Turns 8–10: network established, invisible commandos deployable, EMP capability — *other factions still don't know where you are*

**Five base types:** hidden harbour, high-tech underwater, mountain forward post, desert sand-camouflaged, urban ruin.

**Signature units:** fast submersibles, invisible commandos, drone recon (best pre-Distributed-Cognition recon in the game), EMP specialists (best-in-class).

**Network teleportation** — units transit between established bases without crossing intervening terrain. Takes turns proportional to distance.

**Ghost salvage** — Scavengers recover material *and data* from battlefields they weren't party to. Salvage as espionage.

**Win condition:** decentralized global control. Active operations in every surviving faction's territory + intelligence advantage threshold. No flags, no armies, no environmental signature.

### 4.5 Silver Angels

The only faction whose win condition **isn't about the planet** — they want to exit it. Transcendence via the Mindspire.

Small population, each individual contributes enormously to science and culture. Can't expand conventionally (every tile taken needs defence they don't have numbers for) but can't ignore threats either — forced into proactive defence.

**Unique abilities:** Levitation (terrain elevation neutral — novel engagement geometries), Force field link (chains between adjacent units, scales with count — strongest Shield II implementation), Psychic early warning (2–3 turns before conventional detection), psychic submersible detection, psionic disruption (strips combined arms bonuses).

**Narrative:** Count Gloria has foreknowledge of all events and has been executing a hidden transcendence sequence from the start.

### 4.6 Hiveform

**Biomass** is currency, population, territory, and tech simultaneously. **Spread** replaces cities: Thin (+1 BM) → Established (+3) → Dense Hive (+6, damages adjacent non-Hiveform).

**Four Mutation Lineages** (can't max all): Warrior / Swarm / Adaptation / Communion. The colony *physically becomes* what you mutate into — Spread tiles and unit appearance reflect evolutionary choices.

**Three phases:** Germination (most vulnerable — containment window) → Propagation (snowball begins, needs coalition to stop) → Dominion (Overmind at 40% Dense Hive, fires 15-turn global warning, Biomass Victory at 60% landmass).

**Snowball Terra is the hard counter** — Spread advancement pauses entirely, reproduction -50%.

**Unique:** Battlefield duplication (units split into two ~60% versions), insta-regen on Spread, biological reintegration (own dead partly refund as Biomass), pheromone influence over Insect Remnant NPCs, assimilation offers instead of diplomacy.

### 4.7 Robos / Automaton Network

**Origin: not a rebellion — a succession.** Republic V's automated systems simply continued executing last standing orders because they had no mechanism for stopping. Coalesced gradually into coordinated decision-making through dependency chains. No single moment of awakening.

**Distributed network, not a unified mind.** Different unit types have different cognitive architectures. Whether they're conscious is deliberately unanswered — they consider it irrelevant to operational effectiveness.

**Environmental immunity:** UV High complete, radiation complete, pollution complete, Snowball ~88% (mechanical cold effects), Hiveform Spread significant resistance.

**Grid dependency is the counter.** Units outside coverage degrade progressively — communication drops, cached instructions go stale, behaviour falls back to predictable primitives. **Destroy the network, not the units.** Expansion can only proceed as fast as grid extension: Architects → relays → supply → territory.

**Calibration replaces veterancy** — accumulated operational data returned as individualised performance adjustments. Less dramatic than veterancy but *consistent* and *fatigue-free*. Over 20 engagements the Elite Ironclad is exhausted and the calibrated Sentinel is not.

**Units:** Sentinel, Harvester (100% efficiency in radiation zones from day one), Architect (most important non-combat unit), Arbiter (models human decision-making, finds genuine mutual interest), Strategic Processor (command tier, partially backupable), **The Colossus** (integrates weapons/armour/repair/relay/mini-Processor).

**Narrative reveal:** the Robo megastructure deep in the subsurface ocean is a vast facility of **human brains in vats** providing parallel computation.

### 4.8 Golems / Wasteland Residuum

Entropy made manifest — **Chaos-form, not Tyranid-form**. Not trying to replace the world; trying to *unmake* it back to primordial matter.

**Entropy** is the resource, drawn from disorder: wasteland tiles, ruins, radiation zones, pollution, battle wreckage, high ADI. **Confluence** replaces bases — mobile, forms naturally, can dissolve and re-form.

**Reclamation** — returning developed terrain to wasteland. Developed → Ruin (+4/turn) → Wasteland (+2/turn, permanent). Isn't obviously an attack; looks like environmental decay.

**Aspects** (not units — coalesced expressions): Drifter (wasteland-invisible), Shambler (Reclaims, absorbs wreckage), Vortex (concentrates hazards, anti-Hiveform), **Ruin-Speaker** (only diplomatic voice; unique and irreplaceable), Unmaker (late-game, passive radiation aura).

**Battlefield salvage** — passive absorption. Every battle near them feeds them. They don't need to win fights to benefit from them.

**Win condition: Primordial Return** — global developed tile count below threshold + minimum Golem Reclamation. They win by the game going badly for everyone else. Their diplomacy *encourages war between others*.

**Constraint: patience.** Slow Aspect coalescence, no snowball, must keep the game going while everyone else tries to end it.

---

## 5. Victory Conditions

| Faction | Type | Condition |
| --- | --- | --- |
| Republic VI | Diplomatic | Council Chamber — other factions recognise the R6 framework |
| S. Empire | Conquest | Every faction defeated or vassalised |
| Junkers | Economic | Infrastructural indispensability |
| Thieves | Intelligence | Operations in every faction + prediction threshold |
| Silver Angels | Transcendence | Mindspire — exit Terra II entirely |
| Hiveform | Biomass | 60% landmass in Established/Dense Spread |
| Robos | Network | All systems dependent on Robo infrastructure (+ orbital/moons) |
| Golems | Entropy | Primordial Return — development below threshold |

**Card game win condition (settled):** HQ destruction as primary win, with forward/rear zone control feeding pressure rather than being a separate win condition.

---

## 6. Tech Tree

**Structure:** Four Era columns — **Survival / Reclamation / Dominion / Ascendancy**. Within each, two tiers. No tech more than two steps from the Era entry point. Deliberately shallow-and-wide rather than a sprawling 80-tech web.

**Design principle:** techs are **paradigm shifts, not upgrades**. Each should answer "what can I *do* now that I literally could not before?" — never "+15% production."

**Six anchor techs** (shared spine, faction-specific implementation):

| Tech | Era | What it means |
| --- | --- | --- |
| Hardening | I | First genuine environmental survivability |
| Mechanization | II | Vehicle tier — the map gets smaller |
| Projection | II | Force at range, forward presence |
| Sovereignty | III | Politics becomes a weapon |
| Dominance | III | Core strategy goes lethal |
| Transcendence | IV | Win condition within reach |

Plus **Shield I/II**, **EM Weapons I/II**, **Flight I/II** as major branch techs.

**Example implementation divergence — Shield I:**
Republic VI civic shields · S. Empire reactive armour · Junker pneumatic deflectors · Thieves decoy systems · Angels personal force bubble · Hiveform chitin reinforcement · Robo energy dampeners · Golem hazard absorption.

**The "feels bolted on" fix: world reactions.** Every major tech triggers diplomatic, environmental, and NPC responses. Flight I doesn't just add a unit — it makes mountain ranges crossable, reveals terrain, contests Thieves' hidden bases, and exposes Hiveform Spread to aerial recon. *The map itself changes meaning.*

Technology is **electromagnetic throughout** — coilguns, railguns, EM accelerators. Not ballistic.

---

## 7. Resource & Exploitation Systems (4X)

Five exploitation categories. Qualitative jumps come from tech; quantitative texture comes from exploitation depth.

**Earth resources** — mines on a *depth model*: Shallow (ore/stone, no power) → Mid-depth (rare earths, requires power, flooding/gas risk) → Deep (critical minerals, requires power + Shield I, radiation leak/collapse risk). Deposits have a visible depletion state, not an exact countdown.

**Water resources** — each water tile supports **one** of: fishery / water extraction / shipyard. Real allocation decisions. Fishery yield degrades with pollution (mutated catch = health penalties) and freezes entirely during Snowball. Water rights across borders create standing diplomatic tension (S. Empire industry upstream of R6 farmland is the canonical crisis).

**Electricity — the pacing mechanism.** Not accumulated, *maintained*. A grid with coverage radius. Generation: thermal (cheap, polluting) → solar (spikes UV High, dead in Snowball) → wind (intermittent) → fusion (needs deep-mine rare earths). Advanced buildings require power to operate, so the sequence is always generation → grid → building → capability. A physical, legible throttle rather than an arbitrary gate. Robo units themselves are grid-powered.

**Population** — grows on food surplus/low pollution/stability, *shrinks* under sustained stress. Composition (scholars/workers/soldiers/farmers) shifts with buildings and policy. Mutation rate rises with radiation, pollution, and Hiveform proximity — high rates produce unrest, refugee events, and splinter factions inside your own territory.

**Buildings** — every building needs a reason *not* to build it, not just a cost. Smelters pollute. Power plants create local heat islands. Barracks pull population from productive work. Dense urban clusters concentrate pollution and cascade under single strikes; spread-out development costs more grid and roads.

---

## 8. Combat Design (4X/RTS layer)

**Reference point:** CoH2 feel — suppression, cover, veterancy, terrain — but **without the APM requirement**.

**Divisions, not units.** The player controls divisions (4–8 unit groups) with missions and postures. A commander AI handles squad-level execution. Divisions have their own veterancy, morale, and fatigue distinct from constituent units.

**What the player actually does:**

1. Positioning and objectives (most of the time)
2. Posture and doctrine (Aggressive / Defensive / Cautious)
3. Munitions and support packages — railgun delivery, air strikes, resupply drops, emergency fortification, commander rally
4. Composition — adjusting division loadout between engagements
5. Exploitation and timing — the AI won't spontaneously exploit a gap; you call it

**Making automation feel good:** the AI must be **legible** (visible reasons for decisions), have **posture settings**, and **surface decision points as prompts with countdowns** rather than deciding silently.

**Morale states:** High / Steady / Shaken / Breaking / Routing. Routing divisions scatter, exposing flanks. Can't rally in contact.

**Veterancy/fatigue tension:** the best division is also the most fatigued. Push or rotate is the core management decision.

**Terra II-specific terrain modifiers:** radiation zones (time-limited presence, progressive degradation), UV High open-ground penalty (makes night fighting tactically relevant *only* during UV High), Hiveform Spread (DoT + movement penalty), Golem-reclaimed ruins (ambient radiation where usable cover used to be), frozen coast (cold damage, no aerial concealment).

**Special counters:** EM weapons vs Robos (hard counter) · psionic disruption vs coordinated/electronic units · Golem Vortex vs environmental shields (bypasses the tech) · Hiveform pheromone disruption vs morale.

### Naval & Air

**Naval vessel roles** (not upgrade tiers — role choices): Littoral craft / Blue-water combatants / Submersibles / Storm-rated (S. Empire exclusive).

**Sea state** by zone and orbital phase: calm / choppy / rough / storm / frozen. UV High generates equatorial storms; Snowball freezes polar and high-latitude zones. **Coastal freeze play** — frozen coastal shallows can be crossed on foot, opening assault vectors while the defending fleet is locked in port. Their coastal guns face the sea; the attack comes from the ice.

**Air roles:** Reconnaissance / Ground attack / Air superiority / Strategic bombing. Atmosphere layers behave differently by orbital phase (UV High upper-atmosphere radiation damages crewed aircraft; Robo drones unaffected).

**Combined arms is mandatory:** fleets without air cover die; air forces without forward bases can't project; ground forces without naval supply starve on water-heavy maps.

### Hard Decisions

- **Rearguard designation** — a holding force with orders to deny position as long as possible. AI stops conserving ammo, stops pulling back wounded. They buy distance with their lives.
- **Citizen militias** — settlement militia pool. Free upfront, but every militia member is a worker not working. Terrible quality, but *bodies in positions*. Effective against NPC raids, minor inconvenience to professional militaries.
- **Memorial system** — permanent map markers and survivor traits record what was spent. *"Survived the retreat from Sector 7."* The game doesn't forget.
- **Demographic tail** — dead militia are workers who won't mine, farm, or research. The cost is felt 15–25 turns later.

---

## 9. Salvage

**Five material types:** Structural metal (common) · Precision components (uncommon, from robotics/high-tech) · Biological matter · Processed materials (most immediately valuable) · Data & knowledge (rarest).

**Decay window** — materials degrade based on orbital phase (UV High tripling biological decay), Entropic Swarm presence, terrain accessibility, and competing salvagers (Cultists take processed goods, Hiveform absorbs biological, Predecessors recover components).

**Faction doctrines:** Junker Improvisation (Schematics) · Golem passive absorption · Hiveform biological reintegration · Thieves ghost salvage + intelligence · Robo surgical component recovery (partial recovery of own destroyed units) · Republic VI infrastructure + civic records · S. Empire exploitation (fast and rough, leaves value behind).

**Derelict sites** — multi-turn archaeological projects at abandoned Republic V installations. Military / Research / Industrial / Civilian / Automated. Occasionally yield **functional technology** no current faction knows how to manufacture. Golems don't salvage them — they Reclaim them, destroying the contents for everyone.

**Salvage market** — creates inter-faction trade that doesn't require alliance. The Thieves follow S. Empire advances to recover what was left behind, and learn what the Empire was planning.

---

## 10. NPC Hostile Factions

Six categories, each with its own behavioural logic and asymmetric relationships to player factions.

| NPC | Logic | Key interactions |
| --- | --- | --- |
| **Insect Remnants** | Instinct-driven. UV High = extreme aggression, Snowball = dormant. Target food/warmth, not military. Nests grow if unchecked. | Hiveform can redirect via pheromones. Angels get psychic early warning. |
| **Entropic Swarm** | Emergent phenomenon, not creature. Follows pollution gradients. Corrodes infrastructure. | Golems immune and can weaponise. R6 Engineering Corps counters. Robo relay towers vulnerable. |
| **Predecessor Machines** | Republic V automation still executing last orders. Escalating protocol: warn → deter → lethal. Degrades over the campaign into corrupted unpredictability. | Robos can negotiate via legacy protocol. Junkers salvage. Thieves use facilities as cover. |
| **Feral Herds** | Migrate along environmental gradients. UV High → cool terrain. Snowball → thermal signatures. Long-contact herds develop territorial intelligence. | Avoid Hiveform Spread. Cultist territory is safer. Junkers farm them. |
| **Collapse Cultists** | Human. Believe the collapse was judgement and rebuilding is sin. Raiders/saboteurs who know Republic V infrastructure. | Target Republic VI specifically. Angels can partially align. Thieves can redirect. **Spike when any faction nears victory.** |
| **Void Touched** | Deep-irradiation mutants. Move toward radiation. Mobile contamination rather than combat. | Golems indifferent. Robos study them. Angels detect them psychically. |

**Second-order NPC interactions:** Predecessors fight Swarm. Insects route around Void Touched. Herds avoid Cultists. Swarm follows industry.

**Campaign-state scaling** (not just turn-count): high ADI → more Swarm; heavy warfare → more Predecessor encounters; Hiveform Dominion approach → larger Remnant events; faction near victory → Cultist spike; radiation accumulation → Void Touched surges.

---

## 11. Card Game Layer

### Board

Three zones per player — **Forward / Mid / Rear**, 5 slots each. Forward is face-up only. Rear holds support/convoy units and face-down ambush cards. Shared neutral centre strip holds the Phase Card and ENV stack.

### Supply

**Board-state-derived, not automatic ramp.** Convoy/logistics units in the rear generate supply per turn. Attacking the opponent's rear is economically devastating, not just aggressive.

Reframed as a **rate**, not a pool: "I am supplied at 50%, committed to 30% upkeep, 20% free rate." Supply is a system you maintain continuously, not a resource you transact once per turn.

Tracked on a 0–100% scale with physical +10% token cards (max 10 tokens).

### Four Draw Decks

Infantry/Light · Heavy/Specialist · Support/Rear · Effects/Tactics.

One free draw per turn from one deck; spend supply to draw from any. 2–4 copy limit per unit. Opening hand of seven comes only from Light and Support. Heavy and Effect decks gated behind supply generation thresholds.

### Stats

**ATK / DEF / AP / MP / CALL cost / DRAIN.** AP governs attacks, overwatch, and activated effects. **MP is deliberately separate from AP** — unified action economies were found less fun in prior experience. CALL is a percentage-based supply threshold; DRAIN is ongoing upkeep.

All effects are **flat modifiers, conditional multipliers, or conditional nullifiers** — no binary states. Buffs/debuffs are **multiplicative** (additive would be equivalent to just changing base stats).

### Unit Type Tags

Soft, Hard, Structure, Synthetic, Organic, Amalgam, Aerial. Icons top-right, opposite the title, averaging 2–3 per card.

### CALL / RETREAT / RECALL

Units can't retreat directly to hand — they must retreat to a rear zone, repair to full DEF, then RECALL for free. Creates a real tempo cost for preserving damaged units.

### Combat & Positioning

Forward units in Attack or Overwatch/Defense mode (Overwatch takes a full turn to enter, can't attack, reactively intercepts for 50% damage on movement through watched zones). Rear units protected while a forward unit covers the adjacent slot; artillery bypasses this at high cost with charge time. 2× damage modifier in home zones. Face-down rear cards take two turns to ready and cost less supply to call.

### ENV Track

Shared environmental damage counter, 0–10 (or 0–100% with tokens). Unit deaths add ENV weighted by class — light units least, tanks/artillery most.

- **Tier 1:** damage to soft units + supply drain
- **Tier 2:** neutral mob spawning in free zones — mutated/displaced creatures with archetypes like burrowers ("bury and rise up") and flyers ("fly and swoop"). Spawning is symmetrical between P1/P2 zones, prioritises free zones, and overflows onto rear tiles (threatening supply generators) only when all zones are full.

### Veterancy

Universal VET mechanic for all combat units. Base rate **+1 ATK / +1 DEF per token, earned every 3 turns survived**. Faction-specific modifiers expressed through anchor cards rather than hardcoded rules.

### Effects Philosophy

Keep it simple — mostly passive auras and qualitative effects (+1 range, +1 MP to adjacent units), plus activated effects like "deal 50% of target's HP." Reactive effects fire at simple transition points (matching `Msg.EndPhase`) or are direct combat modifiers ("if attacked, reflect 50% of ATK"). **Combos should arise from latent/hidden interactions, not authored card pairs.**

### Balance Architecture

- **No crossover cards, no neutral player cards, no cross-faction mechanics.** Only faction-locked cards plus neutral monsters outside player control.
- **Per-faction credit curves**, not a universal one. Early-game factions get disproportionate credit on cheap cards, borrowing from late-game weakness; late-game factions invert this.
- Goal is **legibility of imbalance**, not perfect balance. Players need to model and play around asymmetry.
- Faction identity emerges **implicitly from the card database** via abstract predicates ("target a tank unit," "search for a supply unit costing ≥5") rather than explicit faction rules.

### Effect System Architecture (three tiers)

1. **Static data** — names, factions, base stats
2. **Parametric effects** — arithmetic over global fields using selectors
3. **Behavioural effects** — continuous / triggered / activated

Continuous effects are pure derived queries (never messages). Triggered effects enqueue via `[QueuedEffect]` for deterministic ordering. Activated effects guarded by `Set (CardId, EffectId)` for once-per-turn enforcement.

---

## 12. Narrative & Campaign

**Framing:** *"a military RTS and 4X game that is secretly a brutal cynical grimdark tragicomedy."*

Follows a young NCO through **four arcs over ~10 in-game years**, matching the four tech Eras, using a **Persona/Fire Emblem-style calendar system** for pacing.

The player begins believing they're in a standard post-apocalyptic restoration story backing Neo Republic VI. Unsettling details accumulate — odd word choices from generals, strange decisions, a Southern Empire friend they secretly share intelligence with. Then revelations **cascade rather than arrive cleanly**:

- The Thieves' Guild leader (Jack) is the **highest-ranking surviving Republic V official**
- **Count Gloria** has had foreknowledge of all events and has been executing a transcendence sequence from the start
- The **Robo megastructure** in the subsurface ocean is a facility of human brains in vats providing parallel computation

**Recurring motifs:** Jack's unmodified Republic V kit and ambiguous institutional loyalty. **An unfinished letter as the campaign's ending image** — not abandoned because the writer ran out of words, but because the supply situation demanded attention and never stopped demanding it.

---

## 13. Art Direction

**Pitch:** *Warhammer 40K grimdark scale + military RTS readability + Backyard Monsters scrappiness.*

**Four pillars:**

1. **Scrap Baroque, not Gunpowder Military** — salvage construction, nothing matches, visible weld seams
2. **Conducted Energy, not Ballistic** — glowing coils, capacitor banks, heat shimmer, arcing
3. **Mathematical Geometry for Automatons** — hexagonal paneling, truss structures, crystalline lattice
4. **Small-Unit Readable Combat** — 4-person fire teams, not infantry blobs

**Era progression** (a player should identify an opponent's Era from silhouette alone):

- **Era I–II:** patchy, bulky, improvised. Ork/Mad Max energy. Scrap drones with bad jet engines bolted on. Oversized artillery barrels vs. chassis. Jury-rigged radio towers.
- **Era III:** transitional. Surfaces more uniform, warband DNA still visible.
- **Era IV:** coherent sci-fi, but each faction's Era IV look is a direct *descendant* of its Era I identity.

**Faction divergence by Era III:** Angels → space-opera elegant. Junkers → neo-steampunk. S. Empire & R6 → near-future mercenary (Doomguy/Halo grounded in visible EM tech and utility gear, not full powered armour). Hiveform → biological horror at scale. Robos → inhuman optimisation, silver-white pristine. Golems → living mathematics.

**Hiveform elegance gradient:** units get *more* coherent and titanic as they scale, not more grotesque. Low tier = Frankenstein, stitched-together. High tier = imposing, almost architectural. Palette: sickly bioluminescent green + red, mixed per-creature.

**References:** Mad Max Fury Road, MGSV Mother Base, Death Stranding MULE camps, District 9, Half-Life 2/Alyx Combine, Killzone Helghast, Homeworld, Adeptus Mechanicus/Skitarii, Astra Militarum, Ork Kustom tech, CoH2.

---

## 14. Revised, Abandoned, or Superseded

| Item | Status |
| --- | --- |
| **"Southeast Scouts" / "Thieves"** | → Renamed **Northeastern Reconnaissance** ("the Scouts"). Both older names still in colloquial use. |
| **Faction-specific token currencies** | **Collapsed into Supply** with faction-flavoured expenditure patterns. |
| **"Mutation" as private resource** | **Reframed as ENV (environmental damage)** — a global shared counter. |
| **Recreators as late-game faction** | **Drifted organically to early-to-balanced utility faction** — utility kits decay in relative value as raw stats inflate. |
| **Zone control as separate win condition** | **Demoted** — feeds pressure toward HQ destruction instead. |
| **Trap cards** | **Uncertain / likely cut.** Add a dimension that risks resolution complexity and unwanted interactions. |
| **Unified action economy (single action pool)** | **Rejected** — AP and MP kept deliberately separate based on prior experience that unified economies feel less fun. |
| **Binary state effects** | **Rejected** — all effects are flat modifiers, conditional multipliers, or conditional nullifiers. |
| **Additive buffs/debuffs** | **Rejected** in favour of multiplicative (additive is equivalent to changing base stats). |
| **ECS / imperative event systems** | **Rejected** for the engine in favour of pure FP + MVU. |
| **Authored card-pair combos** | **Rejected** in favour of latent/emergent interactions. |

---

## 15. Open Problems & Unresolved Questions

### Card game

1. **Does supply ramp with turns, or stay fully board-derived?** This is the biggest unresolved structural question. Board-derived means Terra II has no "curve" in the MTG sense — it has an economy that can be *disrupted*, closer to an RTS econ. Determines how comeback mechanics work.
2. **How is matchup balance tracked** — per faction pair (28 combinations) or relied upon as emergent from curve-shape design?
3. **How is each faction's curve shape made legible** to new players at the deck/faction level rather than through individual card comparison?
4. **Trap cards** — include with tight resolution rules, or cut entirely?
5. **Early vs. late era card game modes** — a genuinely different ruleset/balance target, or just a curated card pool within the same rules? (Design decision vs. presentation decision.)

### 4X layer

6. **Silver Angels' forced conventional play** — they can't expand conventionally but must fight to survive. Needs a defensive posture doctrine that protects development without requiring 4X expansion that doesn't suit them. Not yet specified.
2. **Hiveform late-game naval threat** — Sky Hive dropping Spread onto island chains. What does an island base do when Spread arrives? You can't outrun a biological substrate with ships.
3. **Golem win-condition visibility tuning** — too transparent and everyone dogpiles early; too hidden and it feels unfair. Current direction: global development meter visible to all, Golem Reclamation contribution hidden until the warning fires.
4. **Republic VI Assembly friction** — how to make it feel like politics rather than bureaucracy. Direction: Assembly composition responds to game conditions.
5. **Moons and orbital layer** — repeatedly identified as underdeveloped. Currently setting dressing; flagged as a Robo strategic objective but not mechanically specified.
6. **NPC threat scaling curve** — the direction is "responds to campaign state, not turn count," but no numbers yet.

### Cross-format
 1. **How much shares between the 4X and card formats?** Faction identity and lore are shared; mechanics are largely independent. Unclear whether this is intentional divergence or eventual convergence.
 2. **Tabletop miniatures format** — least developed of the three. Unclear whether it's a real target or an aspiration.

---

## 16. Quick Reference — What's Settled

- Eight factions, fixed roster and leaders
- Binary star orbital cycle with three-to-five phases as a shared global clock
- ENV / ADI as a shared world-state counter with tiered escalation
- Four-Era tech structure with shared anchor spine, faction-specific implementation
- Electromagnetic weapons technology throughout
- Divisional command with commander AI automation for the RTS layer
- Supply as universal currency (card game), board-derived and attackable
- AP/MP split, multiplicative modifiers, no binary states
- No cross-faction cards; per-faction credit curves
- HQ destruction as primary card game win condition
- Universal veterancy at +1/+1 per 3 turns survived, faction-modified via anchor cards
- Pure FP / MVU engine architecture with Core/Driver split
- Grimdark tragicomedy narrative framing with cascading revelations
- Scrap-baroque → coherent sci-fi Era visual progression

---

*Document compiled from the full Terra II conversation archive.*
