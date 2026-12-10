# Proposal: faction doctrine refactor

**Date:** 2026-12-10  
**Status:** Design proposal for review; no gameplay implementation or new balance results.  
**Inspected baseline:** `main` at `dda222d857e9d38e4a4f015b54f6c8e2edc1cc81`.  
**Scope:** Republic VI, Southern Empire, Automaton Network and Human Continuity Project (HCP, the Silver Angels). All new numbers are initial trial values, not adopted balance or lore canon.

## 1. Intended outcome and boundaries

Give the four established factions different reasons to deploy, preserve and target units:

| Faction | Source of strength | Opponent's response |
| --- | --- | --- |
| Republic VI / Neo Republic of the People | Complementary roles present anywhere on its board | Remove the last provider of an enabling role |
| Southern Empire / Southern Imperial Administration | Sustained voluntary offensive participation | Interrupt the offensive and exploit reduced production next turn |
| Automaton Network / New Robotic Republic | Local integration, synchronization and repair | Separate nodes and destroy exposed support |
| HCP / Silver Angels | Defensive infrastructure, renewable protection and late spatial control | Attack the infrastructure, sequence hits and disrupt setup |

Preserve deterministic resolution, two rows of five slots **per side**, supply, CALL/GEN/DRAIN, existing HQ victory, movement and environmental pressure. No dice, extra board, free resource currency, unbounded damage scaling or arbitrary effect scripting. A card should normally add one short rule; shared rules carry the timing detail. The Republic remains approachable through simple individual cards and a small number of visible dependencies.

This reconciles the available *Terra II Concept Refinement* conversation, including its older lore and card discussions, with inspected source. The later Republic global-presence suggestion supersedes the earlier adjacency and “+1 per nearby class” brainstorm. HCP's humanitarian origins and increasing dependence on transcendent technology motivate its mechanics; this proposal does not establish new history, scientific claims or eras. Repository faction names and IDs remain the reference names.

Hiveform, Recreators, Northeastern Reconnaissance (NER), Wasteland Residuum and neutral ecology are **not reworked here**. Keep Hiveform as an unchanged matchup opponent. Existing Hiveform auras are not silently removed by reserving new network-style design space for Automaton. The [NER and air intent](2026-12-05-NER-AND-AIR-REWORK-INTENT.md) remains a separate proposal: current aircraft rules apply below, not that document's airborne/landed system.

## 2. What current main actually does

### Inspected sources

| Source | Findings relevant to this proposal |
| --- | --- |
| [`src/cards.fpr`](../src/cards.fpr) | Catalogue, faction decks, overlapping infantry/heavy/air predicates, movement allowances and printed base DEF |
| [`src/effects.fpr`](../src/effects.fpr) | Closed aura/ability ADTs; active payloads currently heal or damage; no role conditions, FP, barrier, relocation or ready-grant payload |
| [`src/board.fpr`](../src/board.fpr) | Ten slots per side; HP/readiness/charge/VET/MP; face-up rear support GEN and scheduled delivery; HQ income minus DRAIN |
| [`src/rules.fpr`](../src/rules.fpr) | Target validation, effective stats, reactions, damage, repair, promotion and turn phases |
| [`src/actions.fpr`](../src/actions.fpr), [`src/model.fpr`](../src/model.fpr) | Shared action records and resolution; movement/swap resets charge and mode; ability animation spends an action |
| [`src/fullactions.fpr`](../src/fullactions.fpr), [`src/policy.fpr`](../src/policy.fpr) | Legal action enumeration and actor-relative redacted observation |
| [`src/actionpolicy.fpr`](../src/actionpolicy.fpr), [`src/turnplans.fpr`](../src/turnplans.fpr), [`src/publicfeatures.fpr`](../src/publicfeatures.fpr) | Linear action priorities, short turn-search candidate lists and public derived features |
| [`src/balance.fpr`](../src/balance.fpr), [`src/difficulty.fpr`](../src/difficulty.fpr) | Standard/extended HP, opening grant, deliveries and separate trained deck lists |

No repository `AGENTS.md` or PR template appeared in the inspected recursive tree. These findings are pinned to the baseline above; relative source links will follow the PR's branch and may later evolve.

### Existing effects and gaps

Republic Engineering Corps (2), Network Distributed Repair Convoy (41) and HCP Radiant Almoners (62) each grant +1 rear repair. Republic Guard (8), Sequential Retention Corps (48) and Sanctuary Guard (69) each grant adjacent armour. Commander Jake (14), Central Consensus Node (54) and The Revelator (74) each grant row ATK. Empire Field Commissar (29) grants adjacent ATK and Lt. Maximillan (34) grants army-wide ATK. These effects are implemented, not merely catalogue flavour.

`ScAdj` currently means immediate **horizontal** neighbours in the same row. `ScRow` and `ScAll` exclude the source. Face-down sources do not emit the current auras. Preserve this geometry when referring to adjacency; a future orthogonal scope must be separately named.

Civil Registry (3) and Salvage Crew (22) are the clearest inert support cases: zero ATK, zero GEN and no aura or ability. By contrast, Field Depot needs no extra ability to justify GEN 2; Recon Section has cheap mobility; artillery and aircraft have inherent rules. “No named effect” is not automatically a defect. Field Medic (6) is **kind 0 combat**, despite its support function, and already has Triage. Engineering Corps, Radiant Almoners and Salvage Crew are kind 1 supports.

Current Frag (27) and Smite (75) use `ShEnemySplash` with `EfDmg 2`: the target and occupied horizontal neighbours each receive the same raw 2 before matchup/armour. This is not an existing “2 centre / 1 splash” rule. Purge (35) deals raw 3 to one enemy; Pulse (51) deals raw 1 to an enemy row; Sync (54) heals allies by 1; Triage (6) and Mend (62) heal one ally by 2. Active enemy shapes currently bypass normal attack cover; preserving that power should be an explicit choice.

The catalogue has **no Forcefield Pylon**, FP pool or barrier. Eternal Archangel already exists at ID 75, with ordinary splash Smite. The new Pylon and the proposed Archangel replacement below must not be presented as current cards/effects.

### Rules and balance constraints

- `baseDef` is not deployed HP. With `balance.pass = 3`, kind 0 combat gets +2 HP; artillery/support do not. Extended presets add another `2 * tier`, and VET adds max HP. All card tables below use **CALL / ATK / base DEF**, then GEN/DRAIN separately. For example, current Conscript 1/2/3 deploys at 5 HP in Standard.
- Ordinary attacks come from the forward row, generally within one column; forward cover protects rear units. Aircraft can hit any enemy forward column. Charged artillery can hit any rear unit or HQ; anti-air artillery can additionally hit visible forward aircraft.
- Air takes half damage except double from anti-air; Heavy takes half from sources that are neither Heavy nor artillery. Integer truncation precedes armour, and current direct unit damage then has a minimum of 1. These are target matchup rules, not new doctrine multipliers.
- Attacks/fire invoke overwatch before impact. Ordinary attacks also invoke ready rear ambush. Overwatch uses `max(1, ATK / 2)` and can react to multiple separate events; there is no general once-per-turn reaction token. Do not accidentally add one in this refactor.
- Non-support units currently gain VET from age every third owner start. Rear repair clamps to `uMax`; current healing cannot exceed it. Supply retains at most 3 stock before adding net rate, with the existing second-seat first-turn grant of 2. Preserve these economy rules.
- The [6 December balance pass](2026-12-06-FACTION-BALANCE-PASS.md) adopted Convoy GEN 2, Conscript ATK 2, Drone ATK 2 and other changes. It reported Empire at 64.6% under Level 3 in that study, versus Republic 47.9% and HCP 48.1%. These are historical results with frozen controllers, **not measurements of this proposal or a claim about every current matchup**. The [Empire curve study](2026-12-01-EMPIRE-CARD-CURVE.md) also cautions that cheaper/larger commanders and generators affect deployment and faction strength differently.

## 3. Shared rules contract

### 3.1 Printed roles, visibility and self-exclusion

Use a small printed role set: `Infantry`, `Armour`, `Recon`, `Air`, `Artillery`, `AntiTank`, `Engineering`, `Logistics`, `Medical`. Roles are catalogue metadata, not bonuses granted by other effects. `Armour` maps to selected ground Heavy units, not every Hard card. Keep the existing combat matchup predicates separate from doctrine roles.

For the Republic trial: Infantry providers are IDs 4, 5, 7, 8, 10 and 14; Recon is 9; Armour is 11; Air is 13; Artillery is 12; Engineering is 2; Logistics is 0 and 15; Medical is 6. Field Medic and Recon Section keep their current engine infantry classification for existing rules but do not also become generic doctrine Infantry providers. The proposed AT Section supplies AntiTank, not Infantry. Roles for any newly adopted cards must be listed explicitly.

An eligible provider is alive, friendly, face-up and not crippled. Roles work in either row except where a card explicitly requires an operational rear support. Neutral occupants never provide a role. Face-down cards provide **no public or private doctrine benefit**, even to their owner. An eligible recipient must also be face-up and not crippled. Revealing enables roles immediately; hiding, death, recall and crippling remove them immediately. An ambush uses post-reveal public composition for its hit, while remaining a reaction.

Every condition excludes the beneficiary's own instance. Derive per-role counts and subtract the recipient's own eligible role membership; a Boolean mask alone cannot implement this correctly. Two copies can support one another, but never multiply a bonus. A multi-role card may satisfy two requirements for another unit, never its own. No support counts itself as the unit it repairs. In alternative card-ID conditions, use the same instance exclusion.

Rebuild counts from the at-most-ten-slot side after a state change; reuse within a stable state. This is O(10), simple and deterministic. Do not infer roles from modified ATK/DEF or feed effective bonuses back into conditions. Display active requirements and the last provider of a role in inspection text.

### 3.2 Timing and action economy

Conditions are derived at validation and recomputed after reactions, before an ordinary hit. If a reaction removes a spotter and the surviving attack's target is no longer legal, spend the attack but resolve no hit; it earns no offensive credit. Reactions and packet resolution must use the shared rules path, not a second UI or AI approximation.

A new activated ability spends its actor's existing action and its printed supply cost. One grant can restore readiness to an eligible spent unit; it never restores MP, artillery charge, stance, ability-use tokens or supply. Initially allow **one additional action per side per owner turn in total**, shared by all ready grants and follow-up-action effects, including optional Republic command. A unit can receive at most one, and may take at most two voluntary action-consuming actions that turn. It must have spent a natural action first; freshly deployed units cannot be readied.

Commanders and action-granting units cannot receive grants. A granted action cannot grant another action. Use explicit spent/granted markers, not inference from `ready == 0`, which also describes newly called units. The grant remains spent if its recipient later dies or cannot act. Reset at owner start only. The Executors' Purge-follow-up consumes the same shared allowance and permits only its own ordinary attack; it cannot become a second Purge. Charging again consumes an action and a grant never creates a free artillery shot.

### 3.3 Damage packets and order

Classify damage as attack, reaction, damaging ability, collision, environment or upkeep. One attack/action may emit several packets; those are not additional actions. For each positive combat packet:

1. Validate the source and target; establish base ATK/payload, then add applicable fixed doctrine bonuses. Use full effective ATK for enabled Republican overwatch **instead of** the half-ATK step; never multiply ATK by two.
2. A live Barrier intercepts the first eligible positive raw hit and is consumed. No FP or HP is lost. An attack and its attached repulsion are separate consequences: the Barrier blocks damage, and also prevents on-hit repulsion for that blocked hit.
3. Apply existing Air/Heavy matchup scaling once, using integer truncation. Fixed collision damage explicitly skips these matchups.
4. Subtract additive armour, including an enabled doctrine reduction. For ordinary combat retain the current minimum 1 **before FP**. Doctrine does not add a new armour multiplier.
5. FP absorbs the resulting amount; subtract any remainder from HP. FP may make HP loss zero. Collect deaths once, then normalize dependent protection/roles.

Barrier applies to ordinary attacks, artillery, reactions, offensive abilities and collision packets. It protects only that recipient's packet, not an entire AoE. Do not consume it on a zero raw payload, a heal, a move or an already dead target. ENV, upkeep/shortfall and deck-out bypass Barrier and FP and keep their existing damage rules; this preserves the planetary clock. HQ gains neither FP nor Barrier.

For new multi-target effects, freeze the target list and relevant pre-event defences, compute packets, then commit HP/FP/Barrier changes and deaths as a batch in stable row/column order. Only after that batch recompute auras and clamp FP. Destroying a Pylon with one packet therefore removes protection for the **next action**, not halfway through the same collision/AoE. No repeated targeting of dead slots, death-driven retargeting or recursively generated splash. Refactoring existing sequential AoE into batch semantics would be a separately tested engine step, not an unnoticed side effect.

## 4. Republic VI: global binary combined arms

Start with four interactions: Infantry enables AT specialization and tank protection; Armour enables selected Infantry's full-ATK overwatch; Recon boosts artillery against rear units; Air unlocks artillery forward targeting. Every benefit has fixed magnitude, applies once and works across the board. Three Infantry providers are no stronger than one until redundancy matters. Position still governs cover, firing lanes, movement and vulnerability to AoE; the doctrine itself does not require a formation blob.

### Recommended existing-card trial

Unless stated otherwise retain catalogue cost, stats, type, supply and mobility. “Keep” means keep the current rule, not introduce an extra effect.

| ID / card | Current CALL/ATK/DEF; GEN/DRAIN | Exact proposed card rule / change |
| --- | --- | --- |
| 0 Mobile Convoy MkII | 2/0/4; 2/0 | Keep GEN and delivery; printed Logistics enables Mechanised Infantry |
| 1 Field Depot | 3/0/5; 2/0 | Keep reliable GEN; no extra ability |
| 2 Engineering Corps | 3/0/3; 0/0 | Replace global rear repair aura: “Field Engineering: at owner start, heal the friendly Armour unit directly ahead by 2 HP.” Normal cap; cannot repair itself |
| 3 Civil Registry | 1/0/2; 0/0 | “Civic Mobilization: GEN 1 while another friendly Infantry is face-up.” Must be operational rear support; binary, global |
| 4 Republic Conscript | 1/2/3; 0/0 | Keep basic Infantry; its role has strategic value without another keyword |
| 5 Civil Defence Corps | 2/2/3; 0/0 | “Civil Protection: while protecting a face-up rear Support in this column, take 1 less combat damage.” A geometric guard rule, not an emitted aura |
| 6 Field Medic | 2/0/2; 0/0 | Keep Triage (heal 2, cost 0, action); Medical provider; no extra GEN |
| 7 Light Infantry | 2/2/2; 0/0 | “Armoured Support: while another friendly Armour is face-up, Overwatch uses full ATK.” Gives a reason to pay more than Conscript |
| 8 Republic Guard | 3/2/4; 0/0 | Remove adjacent armour aura: “Preservation Detail: with a Medical unit face-up, heal this unit by 1 at owner start.” Works forward or rear, once, normal HP cap |
| 9 Recon Section | 1/1/1; 0/0 | Keep 2 MP; Recon provider; no new active ability |
| 10 Mechanised Infantry | 3/3/4; 0/1 | “Mobile Operations: start with +1 MP while Logistics is face-up.” 3 MP total; sample once at start, no MP gain on toggles |
| 11 Combined Arms Battalion | 4/4/5; 0/1 | “Infantry Support: while another Infantry is face-up, take 1 less damage from non-Heavy combat sources.” Armour provider; fixed reduction after matchup |
| 12 Coilgun Battery | 4/4/2; 0/1 | Keep artillery and AA. “Target Acquisition: with Recon, +1 ATK against rear units; with Air, may fire at any visible forward unit.” Each branch binary; no HQ bonus |
| 13 Strategic Air Wing | 5/3/3; 0/1 | Keep current Air; enables battery targeting. Do not add another ATK bonus initially |
| 14 Commander Jake | 5/2/5; 0/0 | Remove row ATK aura: “Joint Planning: with Recon and Armour, Triage heals +1 HP.” Non-stacking modifier to friendly ID 6; no extra action in the first arm |
| 15 Fuel Dump | 3/0/4; 2/0 | Keep GEN and Logistics; supply and enabling mobility justify the card |

The Battery is the exception with two short role clauses; UI should show both independently. The +1 Recon bonus is deliberately smaller than the conversation's +2 candidate because it retains AA and gains new targets. Infantry support does not remove existing Heavy resistance; the additive reduction still observes the combat floor.

At owner start, snapshot eligible Medic/Engineering/Guard healing effects and apply them once per recipient. Ordinary rear repair remains, so an Armour unit in front of Engineers has a reason to stay forward. Jake increases Triage's amount once, regardless of duplicate Jakes; it does not increase every healing effect.

### New card and alternate options

**Neo Republican AT Section — proposed new card, no allocated ID.** CALL 2 / ATK 2 / base DEF 2 / GEN 0 / DRAIN 0; kind 0 Soft; MP 1; AntiTank only. “Infantry Support: +2 ATK against Heavy while another friendly Infantry is face-up.” Its AntiTank weapon bypasses the ordinary light-to-Heavy halving, but not Air restrictions or armour. This targeting-specific bypass is a new rule and should be priced/tested explicitly. No bonus versus HQ, aircraft or non-Heavy targets. Trial it by replacing one Light Infantry deck copy, not expanding deck size; keep a no-new-card Republic arm for comparison.

Alternatives are mutually exclusive experimental choices, not extra layers:

- Simplify Battery to Recon +1 rear ATK only, or Air forward targeting only. Compare dependency use, text clarity and deployment.
- Extend full-ATK overwatch to Civil Defence Corps instead of giving it protection; do not apply it to all engine `infantry` IDs by accident.
- Replace Jake's heal coordination with “with Recon and Armour, spend action to ready a spent Infantry.” Apply the shared grant cap; omit if it blurs the Empire's action-economy identity.
- Civil Registry GEN 1 only with Infantry directly ahead is the earlier positional alternative. Global Infantry is recommended for doctrine consistency; compare the safer global economy against the positional protection puzzle.
- Later add an observation UAV or standalone tank only if the existing Air/Recon/Armour providers prove too scarce. Do not implement the earlier “ATK per distinct adjacent class” or role-count GEN scaling in the same trial.

## 5. Southern Empire: mobilization must be earned

Reduce unconditional strength and return some of it through previous-turn offensive activity. This is a lateral redesign, not an additional bonus package on top of current stats and auras.

### 5.1 Momentum and qualifying action contract

Keep `M` in 0–3 and a current-owner-turn set of participating **unit instances**. Start a match at M=0. During a turn, use the M established at the end of that side's previous completed turn; current attacks never unlock more GEN/targeting/commands immediately. At owner End, before ENV/neutral aftermath, set `M_next = min(3, distinct qualifying participants this turn)`. That value is public, remains through the opposing turn and is used at the next owner income/start. Clear participation at the next owner start, not when flipping, moving or being granted readiness. A destroyed participant's identity remains credited for that completed action.

An action qualifies when a voluntary ordinary attack, artillery shot or damaging activated ability reaches its first valid hit against an **opposing faction unit or HQ** during the actor's owner turn. It must have positive raw damage before mitigation. A fully shielded/armoured hit still qualifies; demanding HP loss would make HCP determine whether the Empire's economy functions. Death before impact, an invalidated target or a cancelled action does not qualify. One unit contributes at most once per turn, regardless of extra attacks, splash targets, kills or collision packets. The count display should say “offensive participants”, not claim to count every damage event.

No credit for overwatch, ambush, neutral attacks/clearing, friendly damage, environmental damage, upkeep, death triggers, movement, charge, heal or command grants. Check actual neutral/faction identity, not merely the occupied side: mobs can occupy player slots. No credit for attacking a dead/empty slot. Purge, Frag and Archangel-style collision would be one offensive ability, not one attack per victim. Only Empire participation affects Empire momentum; no opponent reaction can increase it.

Example: turn A has M=0 and three distinct offensive participants. End A establishes M=3. On B, income and commands use M=3. If B has no qualifying participants, End B sets M=0; C receives baseline production. Attacking three times with one granted attacker earns only M=1. This bounds action-grant snowballing while retaining the user's two/three-offensive-action idea through distinct participants.

**Required decay comparison:** the recommended immediate replacement above versus `M_next = max(min(3, participants), max(0, M - 1))`. In the decay arm an inactive M=3 sequence is 3→2→1→0, never permanent retention. Do not award preparation credit initially. If artillery charging makes recovery too punitive, compare one explicit preparation-credit variant later; charging must never sustain M=3 by itself. Also compare counting all voluntary offensive actions (still capped at 3) as a separate, more explosive option.

### 5.2 Exact first-trial card changes

| ID / card | Current CALL/ATK/DEF; GEN/DRAIN | Proposed stats and short rule |
| --- | --- | --- |
| 20 Forward Depot | 2/0/3; 1/0 | Keep baseline GEN 1 and delivery; “M2: +1 GEN.” Never switch off opening income |
| 21 War Industry Depot | 4/0/5; 2/0 | GEN 0; “M2: GEN 3.” Fully gated advanced production is a deliberate risk |
| 22 Salvage Crew | 2/0/2; 0/0 | “Salvage: gain 1 supply after the first opposing faction unit your voluntary offense destroys this owner turn.” Once **per side**, not per Crew; source must be online rear at that death; no retroactive reward |
| 23 Exploitation Post | 3/0/2; 2/0 | GEN 1; “M3: +2 GEN.” Baseline permits recovery |
| 24 Conscript Levy | 1/2/2; 0/0 | Keep simple cheap combat and a route to restarting participation |
| 25 Ironclad Infantry | 2/2/4; 0/0 | Base DEF 3; no extra effect initially: remove one unconditional HP |
| 26 Veteran Assault Squad | 2/3/2; 0/0 | ATK 2; “M2: +1 ATK on voluntary attacks.” Doubled VET is only an alternative below |
| 27 Grenadier Corps | 3/3/3; 0/0 | ATK 2; Frag centre raw 2, horizontal neighbours raw 1, cost 1/action; “M2: Frag costs 0.” Target any visible opposing faction unit; no neutral/HQ ability target |
| 28 Storm Battalion | 3/3/2; 0/0 | ATK 2; “M2: +1 ATK and forward-unit attack range 2 columns.” Rear cover and HQ lane rules unchanged |
| 29 Field Commissar | 2/1/3; 0/0 | Remove adjacent ATK aura; “M2: spend action to ready a spent adjacent Infantry that made qualifying offense this turn.” Shared grant cap; no commanders |
| 30 Assault Gun | 3/4/3; 0/1 | ATK 3; “M2: +2 ATK on voluntary attacks against units.” No HQ/reaction bonus |
| 31 Railgun Battery | 4/5/2; 0/1 | ATK 4; keep charge/artillery; “M3: may fire at visible enemy forward units.” No AA conversion |
| 32 Iron Column | 4/4/6; 0/1 | ATK 3; “M2: after destroying the primary forward target, hit its rear unit for raw 2.” No HQ spill, chain or reaction trigger |
| 33 Heavy Armour Division | 5/5/7; 0/2 | ATK 4; “M3: voluntary unit attacks also hit horizontal neighbours for raw 2.” One frozen target set, no recursive splash or HQ splash |
| 34 Lt. Maximillan | 5/4/6; 0/0 | ATK 3; remove global ATK aura; “M3: spend action to ready one spent non-Commander combat unit that made qualifying offense this turn.” Board-wide; shares Commissar cap |
| 35 The Executors | 5/4/4; 0/0 | ATK 3; keep Purge raw 3, cost 1/action; “M3: after Purge, may take one ordinary attack.” Shared grant cap, no second ability |
| 36 Imperial Gunship | 3/3/4; 0/1 | Base DEF 3; keep current Air and ATK; test this tempo cut independently |

M conditions never boost reactions unless a later explicit card says so. Offline supports produce neither gated nor baseline card GEN/delivery, as today; HQ income always remains the existing baseline. Total supply still uses carry cap and DRAIN. Multiple industrial depots each contribute their printed conditional GEN, but never create instant supply on crossing M or deployment. No refund grants an action. Salvage's immediate +1 respects its side-wide once-per-turn cap even for multi-kills; no trigger from neutral, friendly or environmental casualties, and no multiplication from duplicate Crews.

### 5.3 Combat XP is a separate optional arm

Do not bundle a universal VET replacement into the first momentum test. Optional **Empire-only** combat XP replaces age promotion for Empire combat units; supports and other factions keep their current rules. A unit earns 1 XP for its first qualifying offensive participation and at most 1 extra XP for an opposing faction-unit kill credited to its voluntary action, maximum 2 XP per owner turn. Multiple AoE kills do not add XP. A blocked hit can earn participation XP but no kill XP; reaction/neutral/friendly kills earn none. Commander readiness grants do not earn XP for their source.

Bank XP during the turn and promote at the next owner start: each 3 XP grants one VET, maximum one promotion per start and **3 VET total in this arm**. Consume 3 XP, retain at most 2 remainder; do not gain age VET as well. A dead/recalled instance cannot transfer XP to another copy. Promotion applies the existing +1 ATK/max-HP/current-HP delta once; no full heal. A Veteran Assault Squad alternative doubles the per-VET stat delta with the same cap and lower base ATK, but should be tested only after plain combat XP. Delaying promotion prevents action-grant/kill/promotion/heal feedback during an attack chain.

Do not introduce Kaisersturm's brainstormed destroy-and-max-DEF-splash effect in this scope. Existing Railgun, Heavy Armour and commanders already test offensive targeting, AoE and tempo without an unbounded victim-stat damage calculation.

## 6. Automaton Network: keep integration spatial

Preserve local aura language here while reducing generic aura overlap elsewhere. The first Network arm should be small and must not infer that every Network unit is connected to every other one.

| ID / card | Current CALL/ATK/DEF; GEN/DRAIN | Recommended rule or retained purpose |
| --- | --- | --- |
| 40 Terminal Supply Relay | 2/0/4; 1/0 | Keep GEN and delivery |
| 41 Distributed Repair Convoy | 3/0/3; 0/0 | Keep +1 rear repair aura; it earns its support slot |
| 42 Standing Allocation Corps | 3/0/5; 2/0 | Keep reliable GEN |
| 43 Deterministic Maintenance Relay | 2/0/3; 1/0 | Keep GEN; optional “adjacent Mechanical receives +1 HP when repaired”, not global free healing |
| 44 Persistent Drone Fleet | 1/2/2; 0/0 | Keep December ATK buff; optional “+1 ATK beside another Drone Fleet”, binary |
| 45 Cascading Probe Lattice | 1/1/1; 0/0 | Keep inexpensive 2 MP scout; optional same-row aura reach extension of **one** slot, not recursive propagation |
| 46 Primary Sequence Infantry | 2/2/3; 0/0 | Keep baseline combat |
| 47 Terminal Compliance Squad | 2/2/2; 0/0 | Candidate “+1 ATK beside a face-up Network Support”; compare against baseline, do not stack with Drone's rule on the same card |
| 48 Sequential Retention Corps | 3/2/4; 0/0 | Keep horizontal adjacent armour aura |
| 49 Deterministic Advance Unit | 3/3/3; 0/1 | Keep mobility/combat role |
| 50 Secondary Sequence Mechatron | 4/4/5; 0/1 | Candidate “DRAIN -1 beside Maintenance Relay”, floor 0, sampled for income |
| 51 Calibrated Response Automaton | 4/3/6; 0/1 | Keep Heavy and Pulse |
| 52 Distributed Fire Platform | 4/4/2; 0/1 | Keep artillery and AA |
| 53 Continuous Surveillance Wing | 5/3/3; 0/1 | Keep current Air |
| 54 Central Consensus Node | 4/2/5; 0/0 | Keep row ATK aura and action-costed Sync |
| 55 The Remainder | 5/5/6; 0/2 | Optional “+1 ATK per adjacent operational Network support, maximum +2”; later-arm cap, no global support count |

The recommended first arm retains existing auras without new Network buffs, so changes to its opponents are measurable. Each optional row is a separate follow-up lever. If testing additions, use explicit Mechanical metadata rather than treating every Hard structure as a repairable combat machine. Proposed new Network emitted ATK and armour totals should initially cap at +2 each per recipient; compare this cap against unchanged current aura summation separately. Repair-aura bonus caps at +2, excluding normal rear repair. No aura may increase another aura's magnitude.

Do not implement graph-wide transitive connectivity initially. An optional Lattice extension affects original source reach once, cannot extend itself through another Lattice and cannot turn row/global auras into recursive broadcasts. Keep `ScAdj` horizontal; define any cross-row link explicitly in a later trial. Separation can disable these effects; merely moving a Republic spotter elsewhere cannot disable Republic doctrine.

## 7. HCP: renewable defence and spatial control

HCP should assemble an expensive, slot-constrained engine and then benefit from one or two major cards. Its early units need survivable roles, not uniformly superior stats. Five rear slots mean Pylon, Sanctuary and The Sustaining compete with generators and healing support. The engine should become formidable while retaining exposed components.

### 7.1 Field Protection, overheal and Barriers

Store **FP separately from HP**. It represents overheal without changing printed DEF or `uMax`, VET or collision weight. Eligible recipients are face-up, uncrippled HCP combat units, including artillery, in either row; no supports, neutral units, hidden cards or HQ. A Pylon is online only while alive, face-up, uncrippled in its owner's rear. Sanctuary and The Sustaining use the same operational rear-support rule. The optional Vessel is a combat unit and provides its renewal bonus while alive, face-up and uncrippled in either row.

| Quantity | Exact proposed limit |
| --- | --- |
| FP capacity without Pylon | 0 |
| With one or more online Pylons | 3 per eligible unit |
| With Pylon and one or more online Ministries of Sanctuary | 6 per eligible unit |
| Pylon renewal | +1 FP at owner start |
| With The Sustaining | +1 additional renewal, binary |
| With optional Grand Continuity Vessel | +1 additional renewal, binary |
| Total FP gained | At most 3 per recipient per owner turn across renewal, explicit overflow healing and other FP grants combined |
| Barrier | One Boolean per eligible card that explicitly has Barrier; never one from every Pylon |
| Barrier renewal | Once at owner start while Pylon online; no on-deploy or mid-turn refresh |

Duplicates never multiply capacity or renewal. Apply the start renewal once per recipient after normal ready/repair/economy/shortfall/death processing, using surviving infrastructure; a unit killed by upkeep is not rescued retroactively. Normal rear repair remains HP-only. Radiant Mend heals missing HP first; only its excess becomes FP, only with a Pylon, within capacity and that unit's shared +3 FP gain budget. A heal of 2 on a unit missing 1 gives 1 HP and at most 1 FP. Healing a full-HP unit can be useful. No negative overheal or free repeated activations.

FP and Barrier are public. On loss of the last Pylon, immediately remove all dependent FP and Barriers. On Sanctuary loss clamp FP to 3, never convert excess to HP. If one of two Pylons falls, the surviving Pylon sustains the same caps. Going face-down, recall or death clears protection; reveal/redeployment does not restore it. Crippled recipients lose FP/Barrier eligibility, and a crippled Pylon cannot sustain them. Returning online raises capacity immediately but grants no FP or Barrier until a permitted later grant/start; toggling cannot reset gain budgets or renewal markers. Refresh the FP gain budget and Barrier renewal marker only at owner start. A spent Barrier stays spent until the next owner start, even if more healing arrives.

This reaches 6 FP in several quiet turns, never 40 HP after waiting. Directly attacking unshielded supports remains counterplay, and ENV still threatens actual HP. An alternative with residual FP decaying by 1 after Pylon loss is worth a later comparison, but is **not** the recommended immediate-collapse rule.

### 7.2 Existing catalogue and exact proposed effects

| ID / card | Current CALL/ATK/DEF; GEN/DRAIN | Exact proposed change |
| --- | --- | --- |
| 60 The Anointing | 2/0/4; 1/0 | Keep GEN and delivery; stable opening economy |
| 61 Ministry of Sanctuary | 3/0/5; 2/0 | Keep GEN 2; “Sanctuary: while a Pylon is online, friendly FP capacity is 6.” Binary |
| 62 Radiant Almoners | 3/0/3; 0/0 | Remove generic repair aura; keep action-costed Mend 2, supply cost 0; “Excess Mend becomes FP while Pylon online.” |
| 63 The Sustaining | 2/0/3; 1/0 | Keep GEN 1; “With Pylon, owner-start FP renewal +1.” Binary, global cap 3 |
| 64 Strike Acolytes | 1/1/2; 0/0 | Keep basic cheap combat; no extra effect |
| 65 Sword Wardens | 1/2/1; 0/0 | “With Pylon, gain 1 FP when entering Overwatch.” Once per owner turn, consumes FP gain budget; toggling out gives nothing |
| 66 Glorious Vanguard | 2/2/3; 0/0 | “+1 ATK while this unit has FP.” Fixed bonus, recomputed after reactions |
| 67 Preservation Order | 2/2/4; 0/0 | “Heal this unit by 1 HP at owner start.” Forward or rear; no overflow conversion |
| 68 Seraphic Cohort | 3/3/3; 0/0 | “May move diagonally to an empty friendly slot for 1 MP.” No diagonal swap, readiness gain or free movement |
| 69 Sanctuary Guard | 3/2/5; 0/0 | Remove adjacent armour aura; “Barrier renews at owner start while Pylon online.” Protects itself only |
| 70 Assault Seraph | 4/4/5; 0/1 | “Translation: spend action to relocate this unit to any legal empty friendly slot.” No supply cost, no readiness refresh |
| 71 Assault Dominion | 4/4/4; 0/1 | “Repulsion: after its voluntary ordinary attack damages a surviving forward enemy, push it into its empty rear slot.” Automatic if legal; Barrier-blocked hit does not trigger |
| 72 Holy Reckoning | 4/5/2; 0/1 | Keep artillery only in first arm; no extra displacement layered onto its shot |
| 73 Celestial Interdiction Wing | 5/4/3; 0/1 | Keep inherent aircraft capabilities |
| 74 The Revelator | 4/3/4; 0/0 | Remove row ATK aura; “Displacement: move a visible enemy combat unit to a legal empty slot on its own side. Cost 1 supply and action.” Destination within one column of original |
| 75 Eternal Archangel | 5/5/6; 0/2 | CALL **6**, ATK **4**, base DEF 6, DRAIN 2; replace splash Smite with bounded two-target Throw below; renewable self Barrier with Pylon |

The Archangel's CALL increase and ATK cut price its signature effects. Standard deployed HP would still be 8 before VET. Test whether six supply is reachable under the existing carry/income rules, rather than assuming every drawn copy can be called. Do not add a new resource or ignore upkeep to make it playable.

**Forcefield Pylon — proposed new card, no allocated ID.** CALL 3 / ATK 0 / base DEF 3 / GEN 0 / DRAIN 1, kind 1 Hard/Structure, MP 1 under existing support mobility. “Field Projection: renew friendly combat FP +1 at owner start, capacity 3.” It does not protect itself. Add two copies by replacing one The Anointing and one Seraphic Cohort copy in each trial deck; keep the deck's existing total size. Apply this explicit substitution separately to standard and trained deck lists, whose copy counts differ. Confirm the remaining cheap GEN still supports deployment and upkeep.

**Spatial Correspondence Specialist — optional new card.** CALL 3 / ATK 1 / base DEF 3 / GEN 0 / DRAIN 1, kind 0 Soft, MP 1. “Translation: swap two other visible friendly combat units. Costs an action.” No supply cost; source cannot be either target. Replace one Assault Seraph copy in the spatial-control arm only. No new ID is allocated by this document.

### 7.3 Forced movement and swaps

These are new typed actions, not calls to normal movement that silently spend targets' actions. Check the complete transaction before spending the actor's cost/action; if either target/destination becomes illegal before resolution, cancel the effect and preserve state/costs. Use instance identity at validation and revalidate after any preceding reaction event. New spatial abilities themselves do not trigger overwatch or ambush; normal ordinary attacks still do before any attached repulsion.

- Enemy Displacement/Repulsion targets must be alive, visible, uncrippled **combat** units, including artillery; structures/supports, neutral occupants and face-down cards are excluded. No HQ, hand, off-board or enemy-to-friendly-side move. Destinations must be rows 1–2, columns 0–4, on the target owner's side, with an empty slot and legal unit placement.
- Displacement changes column by at most one, and may change row. Repulsion is strictly forward-to-rear in the same column; an occupied rear slot makes it do nothing. There is no fallback sideways push, collision or HQ damage.
- Friendly Translation relocates a combat unit only. Specialist swaps require two distinct other combat units and both destinations legal; no support-to-front swap. The swap is atomic. No temporary vacancy becomes a summon slot or triggers GEN.
- Moved units keep HP, VET, XP, instance identity and protection within recalculated caps. Preserve their readiness exactly; set MP to 0, clear charge and set attack mode. A forced relocation cannot reload artillery, restore a spent action or preserve overwatch at a newly chosen location.
- Forced moves/swaps do not trigger move-entry reactions, on-call effects, income, renewal, offensive credit, ambush reveals or another forced move. Resolve one displacement layer only. Subsequent voluntary movement/attack uses normal rules.

Barrier blocks a damaging hit, not a pure Displacement ability. An opponent can move a Barrier-bearing combat unit without consuming its Barrier. Infrastructure cannot be teleported away cheaply in the first trial; HCP must attack it or throw something into it.

### 7.4 Eternal Archangel: bounded gravitational Throw

**Short text:** “Smite: throw a visible enemy ground Heavy into another visible enemy Infantry or Support within one column. Each takes collision damage. Costs 2 supply and action.” It chooses exactly two distinct opposing faction instances on their own board. The primary must have printed ground Heavy eligibility (not an aircraft/structure/neutral). The second must be a visible infantry-class combat unit or kind 1 support; it may be in either row. Compare columns of the two targets, not distance to the Archangel. This permits throwing a tank onto its own supply depot behind it while preventing arbitrary cross-board relocation.

Compute collision from printed classes, never current/max HP, FP, VET or ATK: **2 raw to the thrown Heavy and 4 raw to the second target**, maximum 4 per target. Collision skips Air/Heavy matchup multipliers but uses Barrier, armour and FP in the shared order. Resolve the two packets as one batch with frozen defences. No splash, HQ damage, secondary attack, kill refund beyond separately capped existing rules or chained collisions.

If the second target survives, the thrown unit remains in its original slot. If the second dies and the Heavy survives, move the Heavy to the vacated slot if legal, applying forced-move resets; otherwise it remains in its origin. If the Heavy dies there is no relocation. No stacking two units into a slot, pushing a survivor into a third slot or hitting a newly spawned unit. Presentation may show a lift/impact/return, but game state has no airborne intermediate position.

General ordered pairs among ten occupied enemy slots have an upper bound of **10 × 9 = 90 per actor**, before visibility/class/column filtering. Empty-destination displacement has at most `occupied × empty` pairs, at most 25 on ten slots, before filtering. Friendly swaps need unordered pairs, at most 45 before excluding the source. Enumerate legal pairs directly, canonically order symmetric swaps, and present a two-stage UI selection with both targets/destination previewed before committing. These are candidate bounds, not permission to discard tactically different pairs.

### 7.5 One additional major card, as an alternative

**Grand Continuity Vessel — optional new capstone.** CALL 6 / ATK 2 / base DEF 5 / GEN 0 / DRAIN 2; kind 0 Hard/Air; existing aircraft rules and 2 MP. “Correspondence: while a Pylon is online, FP renewal +1.” Binary; total renewal/gains still capped at 3. “Spatial Transit: spend action to move one other friendly combat unit to a legal empty friendly slot.” Cost 1 supply; obey forced-move rules. Trial one copy replacing the single Celestial Interdiction Wing (73), keeping one Archangel; the deck then has two distinct capstones and gives up its cheaper aircraft.

The first H3 deck has one Archangel; HV has one Archangel and one Vessel. This tests the intended one-or-two-big-cards late game without expanding deck size. Neither capstone is a mandatory opening engine. Grand Crescent Array, Gravitational Control Array, blanket ENV immunity and MP/Overwatch suppression remain deferred concepts. They would add denial and environmental exemptions before the simpler defence/spatial package is understood.

## 8. Engine and AI implications for a later implementation

### Bounded typed mechanics

Extend the existing closed ADTs with a deliberately small vocabulary rather than arbitrary card callbacks. Conceptual types, **not checked FP-RISC syntax**:

```text
Condition = OtherRolePresent Role | MomentumAtLeast Int | OnlineSupport CardId
Modifier  = AttackAgainst TargetClass Int | DamageReduction SourceClass Int
          | FullOverwatch | ForwardArtilleryTargets | StartMovementBonus Int
Payload   = Heal Int | DamageProfile CentreSplash
          | Relocate | Swap | Repel | Throw | GrantReady
```

Separate target shape from movement destination legality and damage profile. `AAbil` currently carries one target slot; two-target actions need an explicit additional target/destination representation, side remapping, replay/save encoding, UI selection and canonical equality. Do not pack a second target into unrelated integers. New damage profiles must express centre 2/splash 1 rather than reuse today's uniform splash and describe it inaccurately.

Persist only non-derived state: FP, Barrier availability, per-owner-turn gain/renewal markers, previous-turn momentum, current participant instance IDs, grant/spent-action markers and optional XP. Derive role counts, online support, caps, effective stats, target sets and projected GEN. Give instances stable IDs so two identical cards, movement, recall and redeployment cannot reset or transfer participation/grant limits. Preserve a card's per-turn participation/grant lineage through recall and redeployment; it cannot become a second participant or receive a second grant that turn. Clear HP/FP/XP as defined for recall, but retain these turn-limit markers until the next owner start. Version saves/replays and public-feature schemas; reject or migrate incompatible checkpoints explicitly. Do not silently feed extra inputs to the current fixed network.

### Teach candidate selection as well as state evaluation

The current [whole-turn search](../training/whole-turn-v1/README.md) uses a short Level 2-ranked list: up to three root openings and two at later turns, then Level 2 completes each turn. In `turnplans.key`, attacks largely share source-column/target-row keys and abilities share actor-column/row keys, so distinct targets can collapse. `AEnd` can also be lost after taking the width. A better evaluator cannot recover a critical action that was never offered.

For a later AI arm, keep deterministic ties and a fixed search budget, but reserve a diverse shortlist of up to **six root / three reply** candidates, deduplicated by meaningful outcome. Preserve End explicitly. Where available include an immediate win/forced defence, support-dependency disruption, economy/setup, momentum-threshold action, and spatial/barrier-sequencing action. Slots are category opportunities, not a requirement to add an inferior duplicate. Rank leftover candidates normally. Keep first/second target and destination in spatial keys; don't collapse all throws or displacements by actor. Compare budget-matched category selection against simply increasing width, measuring decision p95 and nodes, before choosing live defaults.

Use shared derived features and counterfactual evaluation for:

| System | Features and tactical distinctions |
| --- | --- |
| Republic | Eligible role counts, enabled clauses, last-provider dependency loss; an extra scout's redundancy versus an entirely missing Armour role |
| Empire | M, current distinct participants, projected M under each decay rule, GEN/delivery/DRAIN next start, stock after carry cap, available grants and XP/promotion state |
| HCP | HP and FP separately, FP cap, gain budget, Barriers and renewal time; online infrastructure; protection lost on Pylon/Sanctuary removal; sustainable upkeep |
| Spatial | Legal ordered pairs, collision outcome, opened/closed HQ lanes, cleared charge/mode, broken Network links, preserved allies and enemy counterplay |
| Support targeting | Actual conditional GEN, repair/renewal and dependent capabilities lost when a support dies, not just its printed GEN or ATK |

The action scorer currently values printed GEN and immediate damage/kills; it can miss Registry's enabled economy, a Pylon kill's army-wide loss of FP, a harmless-looking third offensive participant or a full-HP Mend. Compute prospective income after conditions and upkeep. Reuse exact damage previews for Barrier/FP sequencing, rather than valuing Barrier as a constant number of HP. Evaluate a cheap first hit followed by a heavy hit, not just the largest current attack.

Keep hidden information honest. `policy.view`/`fullactions.observe` redact enemy hidden cards and deck order; `publicfeatures` already masks hidden slots, and Level 3 samples hypothetical hidden worlds. New role counts, FP previews, pair legality and dependency values must derive from the **redacted public state**, never actual hidden IDs. Since hidden units provide no doctrine/protection, public summaries must not reveal a role through a changed bonus. Test actor-relative remapping for both targets and all new per-side state. Train on terminal outcomes, not momentum/FP accumulation rewards that encourage useless farming or permanent turtling.

## 9. Constructed validation required before gameplay adoption

The following are a **future test plan**, not tests added or run by this documentation PR. Use the existing headless checks in [`tests/headless/game.fpr`](../tests/headless/game.fpr) and shared resolution path; follow the repository's Sol tooling conventions for new committed drivers. Construct small positions whose intended choices and exact resulting state are inspectable.

| Area | Required constructed cases and assertions |
| --- | --- |
| Role visibility | Hidden/crippled/neutral providers absent; reveal activates; death/recall removes; moved distant provider still works; beneficiary cannot satisfy itself; duplicate providers do not double the effect |
| Role eligibility | Medic/Recon do not masquerade as doctrine Infantry; Armour excludes Hard support; multi-role provider can satisfy another card's two conditions; source-exclusion counts work with identical copies |
| Republic combat | Tank present/absent gives full/half overwatch before matchup; last tank killed by an earlier reaction disables later bonuses; Air loss invalidates new forward artillery targeting; Recon bonus never boosts HQ damage |
| Momentum timing | 0/1/2/3/4 participants yield 0/1/2/3/3; no same-turn unlock; duplicate attacks by one unit count once; shot killed before impact counts zero; Barrier-blocked positive hit counts one; both immediate and decay timelines match formulas |
| Offensive exclusions | Frag three victims counts one; overwatch, ambush, charge, neutral clearing, forced movement, upkeep and ENV give zero; enemy-side neutral occupant still gives zero; dead credited participants remain credited; invalid targets don't count |
| Economy recovery | M0 poor opening still receives HQ/Forward Depot income and delivery; stock cap and DRAIN unchanged; conditional production evaluated once at start; loss of industry never creates negative supply or infinite refunds |
| Grants and XP | Two Commissars plus Maximillan cannot grant twice; recipient must have spent natural action; freshly called units/commanders ineligible; MP/charge unchanged; Executors cannot Purge twice; duplicate AoE kills/extra actions respect XP cap; no age+combat double promotion |
| Damage | Exact integer truncation, AA/Heavy, armour floor, Barrier then FP then HP; raw-zero does not spend Barrier; first splash/second hit sequencing; ENV and upkeep bypass both pools; no doubled doctrine multipliers |
| FP lifecycle | 3/6 capacity; duplicate supports binary; +3 aggregate gain including overflow/stance; Mend missing-HP-first; normal repair HP-only; last Pylon loss clears, one-of-two loss does not; Sanctuary loss clamps; hide/cripple/recall/redeploy cannot refresh |
| Barrier lifecycle | One Boolean, first eligible hit only, per-target AoE interception; no renewal on heal/Pylon toggle/deploy; owner-start renewal once; last Pylon loss clears; pure displacement neither blocked nor consumes it |
| Relocation | All corners/rows, illegal structure/front destination, occupied slot, hidden/neutral target rejected atomically; no overwatch/ambush on forced moves; MP=0/charge=0/mode reset, readiness preserved; no income or renewal trigger |
| Throw | Both survive, each alone dies, both die, Barrier on either, FP on either, destination vacated/occupied, legal rear landing; frozen protection when collision kills Pylon; maximum 4 raw per target; no recursive collision; identical copies remain distinct targets |
| Enumeration and search | All legal pairs included once, bounds hold; symmetric swaps canonical; two spatial outcomes from one actor can both reach shortlist; forced End preserved; threshold attack/support kill/zero-damage lane-opening move retained |
| Privacy and persistence | Hidden identity substitutions leave public features/legal outcomes unchanged; mirrored seats agree; fixed-seed replay/save-load retains budgets, instance credit, FP/Barrier/M; obsolete feature models cannot load silently |

Add decision probes with multiple reasonable alternatives: kill a Pylon versus hit HQ; strip Barrier before Railgun; preserve a sole Recon versus trade it; risk a third participant versus save a veteran; charge artillery at M2 versus keep attacking; swap a wounded ally versus throw; attack supply versus cheap frontage. Require a tactical explanation from trace/derived values, not just a single hard-coded “correct action” when several lines win.

## 10. Paired balance trials and telemetry

### Experimental arms

Freeze the inspected main control, exact code revision, deck manifests, checkpoints, presets and seed schedule. Run independent levers first:

| Arm | Change |
| --- | --- |
| C0 | Unchanged baseline |
| S | Inert support fixes only: Registry and Salvage Crew |
| R | Republic existing-card doctrine/aura replacements; AT Section as separate R+ option |
| E1 | Empire stat cuts plus conditional economy, immediate M |
| E2 | E1 plus targeting/AoE |
| E3 | E2 plus capped commands |
| E4 | E3 using gradual decay; compare directly on identical deals |
| EX | Combat XP, then doubled-VET Squad as separate variants |
| N | Network optional local additions/caps, individually before any combined Network package |
| H1 | HCP Pylon/FP/healing economy and aura removals, no spatial powers/Barriers |
| H2 | H1 plus friendly relocation, enemy displacement and repulsion |
| H3 | H2 plus Barriers and revised Archangel Throw |
| HV | Vessel replaces the Interdiction Wing alongside one Archangel; compare against H3 |
| P | Surviving faction package, frozen controllers |
| PA | Same package with AI features/shortlist changes, then separately retrained models |

For H1, apply Pylon/Sanctuary/Sustaining/Mend plus Wardens, Vanguard and Preservation changes, remove Almoners' repair aura, and retain current Guard/Revelator auras and current Archangel stats/Smite. H2 adds the spatial changes for Cohort, Seraph, Dominion and Revelator, removing Revelator's aura; test the optional Specialist separately. H3 replaces Guard's aura with Barrier and adopts the Archangel stats/Throw/Barrier. This avoids deleting a card's only effect before its replacement stage. Record each stage's exact manifest, including any optional substitution. Standard and trained deck substitutions must both sum to their original sizes. Do not conflate deck adaptation with card strength; compare fixed decks first, then deck-search adaptation on training seeds.

Use common shuffled deals within each arm, both seats, all ten distinct pairings among the five currently playable factions, Levels 2 and 3 separately, Standard first and then Extended I–III. Keep ecology/shortfall settings fixed and recorded. A useful initial schedule mirrors the December study's 128 deal blocks × 10 pairings × 2 seats = 2,560 games per arm/controller; use independent held-out blocks for confirmation. Do not reuse held-out seeds for tuning. Report draws, timeouts and crashes separately; never hide them inside an aggregate win rate.

Report per-matchup and faction win scores, seat advantage, match length and paired changes with 95% intervals resampling whole deal blocks. Pooling unrelated games understates dependence. Compare frozen-controller results with feature-aware/retrained-controller results to distinguish weak cards from policies that cannot use them. Include human rematches on identical deals: the motivating concern is that a human can build GEN, preserve veterans and attack supply while the AI overvalues local damage or HQ pressure.

### Telemetry that explains behaviour

- **Card utility:** drawn, affordable/legal opportunities, deployed, activated, turns online, unused in hand, deaths and contribution before death. Distinguish a weak card from one rarely affordable or never shortlisted.
- **Republic:** role availability and redundancy, turns each clause enabled, last-provider kills, full-overwatch damage, conditional target use, Registry supply and frontline Engineer repair.
- **Empire:** distinct participants and actual attack events, M occupancy/transitions, projected versus realized income, gated GEN lost, zero-M recovery time, reckless trades at thresholds, useful/unused grants, XP/promotion timing and self-sustaining action attempts rejected.
- **Network:** connected local edges, bonuses after separation, repair useful/wasted, cumulative aura caps reached and candidate node-kill opportunities.
- **HCP:** setup turn, rear slots and supply committed, capstone affordability/deployment, FP generated/absorbed/stripped/wasted, HP healed, Barriers consumed and damage intercepted, Pylon-loss collapse, throw/repulsion use, opened lanes and enemy support disruption.
- **AI:** candidate count by type, shortlisted category and target-pair diversity, decisive actions pruned, nodes, median/p95 decision time and illegal/stale action rejection. Track which supports were targetable but ignored.
- **Shared health:** ENV progression, neutral HQ damage, upkeep shortfall, stalemates/timeouts, action count per turn, seat effect, long-game protection saturation and recovery after losing a front line.

A provisional screening band of 40–60% faction score is useful, consistent with the earlier study, but not sufficient: reject degenerate loops, inaccessible capstones, matchup locks, privacy leaks and unrecoverable opening economies even if aggregate scores look balanced. Require all constructed legality/cap tests to pass, paired confirmation to support the intended tradeoffs, and human-readable cards. Investigate regressions over 25% in matched Level 3 p95 decision time; this is a proposed investigation threshold, not an existing performance measurement. Wider shortlist experiments must report their added cost explicitly.

## 11. Recommended sequence and review decisions

1. Review the rules contract and proposed card text; settle momentum participant versus action counting, immediate versus gradual decay, and HCP immediate shield collapse before implementation.
2. Implement reusable conditions/damage previews and inert support fixes in a later code PR with constructed checks. Keep the unaffected baseline reproducible.
3. Trial Republic doctrine, Empire economy/stat cuts and HCP FP independently. Leave Network's retained effects as a stable comparator.
4. Add capped commands, spatial actions, Barriers and Archangel only after core phase/legality tests pass. Update UI, public observation, saves/replays and action enumeration together.
5. Add derived AI features and diverse candidates, evaluate frozen and retrained policies separately, then confirm the combined package on held-out paired deals and human play.

The recommended defaults in this document make a concrete first trial possible; listed alternatives require separate arms, not cumulative adoption. Further balancing may change numeric costs, caps and deck substitutions. Merging this document accepts a proposal for discussion, **not implementation approval or settled canon**. This documentation change adds no gameplay code, tests, checkpoint, deck edit or simulated result.
