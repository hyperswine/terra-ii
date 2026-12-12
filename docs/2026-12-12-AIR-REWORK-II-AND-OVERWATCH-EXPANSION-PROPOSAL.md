# Terra II — Air Rework II and Overwatch Expansion

**Date:** 2026-12-12  
**Status:** Proposed  
**Scope:** Aircraft, artillery, Overwatch, defensive specialists, reaction resolution, AI and balance.

## 1. Intent

The purpose of this proposal is to make aircraft, artillery and defensive units more mechanically distinct while expanding the tactical significance of Overwatch.

The original air rework proposed explicit forward deployment, airborne states, sorties and withdrawal. Although these mechanics provide a degree of realism, they introduce additional player inputs and planning requirements that may not produce proportionate gameplay benefits.

This proposal replaces manual sorties with automatic sorties originating from the rear row.

It also expands Overwatch beyond conventional infantry reactions to encompass anti-air interception, reactive artillery and dedicated defensive units.

### Design objectives

- Make aircraft mechanically distinct from ordinary combat units.
- Avoid unnecessary movement and preparation commands.
- Make air defense a meaningful battlefield capability.
- Increase the usefulness of Overwatch.
- Introduce recognizable defensive unit roles.
- Make artillery useful in both offensive and defensive configurations.
- Encourage combined-arms warfare and support-unit targeting.
- Keep rules deterministic, understandable and computationally bounded.
- Avoid excessive defensive stacking and indefinite stalemates.

## 2. Aircraft rework

### 2.1 Deployment and positioning

Aircraft are deployed face-up in the rear row.

An aircraft occupies a normal battlefield slot and competes with support units, defensive artillery and other rear units for space.

Aircraft do not need to move into the forward row to attack.

Ordinary rear-row repositioning remains permitted, subject to movement costs.

### 2.2 Automatic sorties

An aircraft attack represents a complete sortie:

1. The aircraft departs its rear slot.
2. Applicable enemy anti-air reactions are resolved.
3. If the aircraft survives, it attacks its selected target.
4. The aircraft returns to its original rear slot.

The departure, flight and return are visual events rather than independent gameplay actions.

The entire sortie consumes one combat action and does not require MP.

Aircraft do not ordinarily require charging.

### 2.3 Targeting

Aircraft may target occupied enemy forward or rear slots regardless of their original deployment column.

Aircraft bypass ordinary forward-row cover when selecting rear targets.

This allows aircraft to specialize in attacking:

- Supply infrastructure.
- Artillery batteries.
- Defensive support units.
- Exposed specialist units.
- Enemy aircraft at their bases.

HQ attacks retain the existing open-lane requirement initially. Unrestricted HQ targeting is not part of the baseline proposal.

### 2.4 Aircraft vulnerability

Remove the existing universal aircraft half-damage modifier.

Aircraft based in the rear are subject to conventional rear targeting rules.

During sorties, aircraft are vulnerable to applicable anti-air reactions.

Ordinary ground Overwatch does not intercept aircraft during sorties unless the watching unit explicitly possesses an anti-air capability.

There are no persistent airborne or landed states between actions.

### 2.5 Aircraft design philosophy

Aircraft should generally possess moderate attack strength rather than the high concentrated damage associated with artillery.

Their primary advantage is operational flexibility.

Aircraft may eventually be divided into several specialist roles:

| Role | Intended capability |
|---|---|
| Strike aircraft | Flexible attacks against enemy units |
| Gunship | Effective attacks against light ground units |
| Bomber | Area damage or heavier attacks |
| Recon aircraft | Reconnaissance and targeting support |
| Fighter | Interception of enemy sorties |
| Transport aircraft | Friendly relocation or extraction |
| Stealth aircraft | Limited avoidance of anti-air reactions |

These roles are future extensions. The initial implementation should establish the common sortie mechanic first.

## 3. Anti-air Overwatch

### 3.1 Activation

Dedicated anti-air units automatically enter AA Overwatch at the end of their owner's turn.

Entering AA Overwatch:

- Does not consume a combat action.
- Does not require manual activation.
- Does not require an artillery charge.
- Does not ordinarily remove an existing artillery charge.

A unit must be alive, face-up and operational to provide AA coverage.

### 3.2 Coverage

AA Overwatch covers the unit's column and immediately adjacent columns.

Coverage applies to aircraft attacking either enemy row within those columns.

The target column determines interception eligibility. Physical flight paths are not simulated.

Coverage should be visible when selecting an aircraft attack target.

### 3.3 Resolution

AA interception occurs before the aircraft delivers its attack.

If the aircraft is destroyed, its attack is cancelled.

An aircraft attacking the AA battery itself remains subject to interception. The conventional direct-target Overwatch exemption does not apply to AA.

### 3.4 Reaction limits

The initial proposed limit is one interception per AA unit per opposing turn.

Multiple eligible AA units may intercept the same sortie, resolving in deterministic column order until the aircraft is destroyed or all applicable reactions have been resolved.

An alternative unlimited-interception variant should be evaluated during balance trials.

### 3.5 Damage

AA interception initially uses full effective ATK, subject to balance testing.

The previous automatic double-damage modifier against aircraft should be removed.

AA derives its value from interception and exclusive access to aircraft during sorties, rather than an additional universal damage multiplier.

### 3.6 Accessibility

Every faction should eventually have a meaningful answer to aircraft.

This does not require every faction to possess conventional AA artillery.

Alternative counters may include:

- Interceptor aircraft.
- Biological aerial defense.
- Gravitational interference.
- Electronic suppression.
- Specialized defensive units.

The initial roster review must ensure that existing factions are not left without practical counterplay.

## 4. Artillery operational roles

Artillery gains two principal operational configurations.

| Configuration | Position | Behaviour |
|---|---|---|
| Offensive artillery | Forward | Charge and fire |
| Defensive artillery | Rear, face-up | Reactive counter-fire |

This makes artillery placement a meaningful strategic decision.

Forward artillery delivers concentrated offensive damage.

Rear artillery sacrifices proactive bombardment capability in exchange for protection against enemy attacks.

Rear artillery also occupies space that could otherwise be used for supply generation, aircraft or support infrastructure.

## 5. Rear artillery counter-fire

### 5.1 Activation

A face-up artillery unit in the rear may enter Overwatch.

This uses the normal manual Overwatch action.

Unless otherwise specified by a card, rear artillery does not automatically enter counter-fire mode.

### 5.2 Trigger

Rear artillery reacts to the first eligible enemy attack within its coverage during the opposing turn.

The attack represents the enemy revealing its operational position.

The baseline counter-fire trigger includes:

- Ordinary ground attacks.
- Conventional artillery fire.

It excludes:

- Deployment.
- Ordinary movement.
- Environmental damage.
- Neutral attacks.
- Overwatch reactions.
- Aircraft sorties, which use AA interception.
- Non-damaging activated abilities.

Damaging abilities may be included in a separate experimental variant.

### 5.3 Coverage

Baseline coverage is the artillery unit's own column and immediately adjacent columns.

Coverage is determined by the attacking unit's position, rather than the position of its target.

A broader battlefield-wide counter-fire variant may be tested if local coverage proves too restrictive.

### 5.4 Timing

Counter-fire resolves after the triggering attack.

This distinguishes artillery retaliation from AA interception and conventional infantry suppression.

The enemy is permitted to conduct its attack, but exposes itself to retaliatory damage.

Only surviving, operational artillery units may retaliate. If the triggering attack destroys the artillery unit, that artillery cannot fire back.

### 5.5 Damage and frequency

Baseline counter-fire:

- Deals half effective ATK.
- Uses the existing positive-ATK minimum damage convention.
- Fires once per opposing turn.
- Does not require charging.

Specialist counter-battery units may instead use full effective ATK against enemy artillery.

### 5.6 Interaction with movement

Moving artillery clears its conventional charge and manual Overwatch state, consistent with existing movement rules.

Moving between forward and rear positions changes the operational role of the artillery.

No additional stance or mode-selection interface is required beyond the existing Overwatch and movement commands.

## 6. Conventional Overwatch

The existing conventional Overwatch mechanic remains the default for ordinary eligible combat units.

It provides local battlefield control by reacting to enemy deployments and attacks.

The baseline conventional rules should retain:

- Coverage of the unit's own and adjacent columns.
- Half effective ATK.
- Existing minimum damage behaviour.
- Existing direct-target exemption.
- Resolution before the triggering attack.
- Existing reaction-frequency rules for ordinary units.

Specialist Overwatch rules should be explicit exceptions rather than silently changing conventional Overwatch for every unit.

## 7. Defensive specialists

Dedicated defensive units should become recognizable through their behaviour, rather than solely possessing high DEF.

Two primary specialist properties are proposed.

### 7.1 Full Overwatch

A unit with Full Overwatch uses its full effective ATK instead of half ATK when resolving conventional Overwatch.

This is not a separate damage multiplier.

For example, a unit with 5 effective ATK deals 5 Overwatch damage rather than doubling a rounded half-ATK value.

### 7.2 Automatic Overwatch

Selected units automatically enter Overwatch at owner turn end.

Three activation policies are distinguished:

| Activation | Behaviour |
|---|---|
| Manual | Requires the existing Overwatch action |
| Auto Idle | Activates if the unit has not spent its combat action |
| Auto End | Activates regardless of whether the unit attacked |

Auto Idle is the preferred default for defensive infantry.

Auto End should be reserved primarily for dedicated defensive infrastructure and carefully selected specialist units.

Automatic Overwatch reduces repetitive inputs while preserving the distinction between attacking and defending.

### 7.3 Proposed defensive cards

The following statistics are initial design candidates, not balanced values.

#### Republic Gunner

- CALL: 2
- ATK: 2
- DEF: 3
- Class: Infantry

**Suppression:** Overwatch uses full ATK.

Alternative combined-arms variant: Full Overwatch requires a friendly Heavy unit to be deployed.

#### Republic Heavy Weapons Section

- CALL: 3
- ATK: 3
- DEF: 3
- Class: Infantry

**Combined Arms:** Automatically enters Overwatch when idle if a friendly Heavy unit is deployed.

#### Imperial Ironbox

- CALL: 3
- ATK: 3
- DEF: 5
- DRAIN: 1
- Class: Heavy

**Fortified Position:** Automatically enters Overwatch when idle if it has not moved this turn.

**Momentum 2:** Uses full ATK during Overwatch.

The momentum effect depends on adoption of the Southern Empire doctrine rework.

#### Imperial Suppression Battery

- CALL: 4
- ATK: 4
- DEF: 3
- DRAIN: 1
- Class: Artillery

**Retaliation:** Uses full ATK when conducting rear counter-fire.

#### Distributed Interception Node

- CALL: 3
- ATK: 2
- DEF: 4
- Class: Mechanical

**Network Defense:** Automatically enters Overwatch when idle if adjacent to another operational friendly combat unit.

#### Sanctuary Guardian

- CALL: 3
- ATK: 2
- DEF: 4
- Class: Infantry

**Protected Response:** Gains one point of Field Protection when entering Overwatch if a Forcefield Pylon is operational.

This card depends on adoption of the Human Continuity Project field-protection rework.

## 8. Unified reaction model

The different reaction mechanisms should share a small, closed representation.

Conceptual types:

```text
Trigger =
    EnemyDeployment
  | EnemyAttack
  | EnemyArtilleryFire
  | EnemySortie

Activation =
    Manual
  | AutoIfIdle
  | AutoAtEnd

Timing =
    BeforeAction
  | AfterAction

DamageRule =
    HalfAttack
  | FullAttack
  | FixedDamage Int

Coverage =
    LocalColumns
  | WholeBoard

ReactionSpec = {
    trigger,
    activation,
    timing,
    damageRule,
    coverage,
    reactionLimit
}
```

These types are illustrative rather than final FP-RISC declarations.

The engine should use typed, bounded effects rather than introduce a general-purpose event scripting system.

### 8.1 Reaction categories

| Category | Trigger | Timing | Default damage | Default limit |
|---|---|---|---|---|
| Conventional | Deployment or ground attack | Before | Half ATK | Existing |
| Suppression | Deployment or ground attack | Before | Full ATK | Experimental |
| Counter-fire | Ground attack or artillery fire | After | Half ATK | 1 |
| Counter-battery | Artillery fire | After | Full ATK | 1 |
| Anti-air | Aircraft sortie | Before | Full ATK | 1 |

### 8.2 Deterministic resolution

For each action:

1. Validate the initiating action.
2. Resolve eligible before-action reactions.
3. Cancel the action if its source is destroyed.
4. Otherwise resolve the initiating action.
5. Resolve eligible after-action reactions.
6. Finalize deaths, resource effects and resulting state.

The exact ordering of existing ambushes, damage events and casualty processing must be preserved or explicitly amended where necessary.

Reactions of the same category resolve in deterministic board order.

### 8.3 No recursive reactions

Reaction damage does not trigger additional Overwatch, counter-fire or interception.

This prevents two artillery batteries from recursively retaliating against one another.

Reaction effects may still cause ordinary deaths, ENV changes and appropriate bounded casualty effects.

### 8.4 Reaction state

Specialist units may require small additional state:

```text
reactionsRemaining : Int
movedThisTurn      : Bool
```

Reuse existing readiness and movement information wherever possible.

Reaction allowances refresh at the end of the defending unit owner's turn, before the opposing turn begins.

Save and replay formats must preserve all reaction-relevant state.

## 9. Interaction with other faction mechanics

### Republic VI

Overwatch supports the proposed combined-arms doctrine.

Infantry may gain stronger defensive capabilities when Heavy armour is deployed. Aircraft may enable artillery targeting bonuses.

Defensive specialists should help protect economic and reconnaissance infrastructure.

### Southern Empire

Defensive units provide a means of consolidating territorial gains without making passive warfare the faction's optimal strategy.

Momentum may improve suppression and counter-fire capabilities.

Automatic reactions should not count as qualifying offensive actions for Imperial momentum.

### Automaton Network

Automatic Overwatch and overlapping coverage provide natural extensions of adjacency-based network mechanics.

Network bonuses must remain bounded and must not create recursive reaction activation.

### Human Continuity Project

Defensive specialists may benefit from renewable Field Protection and Barriers.

Displacement abilities may disrupt defensive positioning or remove units from coverage.

Forced movement should clear manual Overwatch where appropriate.

### Hiveform

Reactive attacks may eventually represent biological interception, acid discharge or defensive ambush behaviour.

The ordinary reaction model should support such effects without requiring separate faction-specific reaction engines.

### Northeastern Reconnaissance

The proposed automatic sortie system supersedes the manual forward-and-return sortie assumptions in the earlier NER intent.

NER can remain the primary aircraft faction through:

- Precision targeting.
- Reconnaissance aircraft.
- Stealth.
- Temporary AA suppression.
- Extraction and transport.
- Specialized interception.

Concealment must not provide permanent immunity to meaningful air-defense counterplay.

## 10. Player interface and presentation

The existing attack interface should remain sufficient for ordinary aircraft sorties.

When selecting an aircraft target, display:

- Legal target tiles.
- Applicable AA coverage.
- Expected interception damage.
- Remaining enemy interception opportunities.
- Whether the aircraft is expected to survive.

Overwatch units should display recognizable indicators for:

- Conventional Overwatch.
- Counter-fire readiness.
- AA readiness.
- Expended specialist reactions.

Aircraft animations should show departure, approach, interception where applicable, attack and return.

Rear artillery should visually orient toward and fire upon the enemy attacker after the triggering action.

Presentation must not change the deterministic outcome of the rules.

## 11. AI implications

The existing AI has historically underused Overwatch.

Earlier Level 3 experiments recorded very few Overwatch actions reaching the candidate shortlist relative to the number of legal opportunities.

Automatic defensive readiness partly addresses this issue by reducing the number of explicit defensive actions that must be selected.

However, the expanded reaction mechanics introduce additional strategic decisions.

The AI should consider:

- Whether a sortie will survive interception.
- Whether attacking an AA battery unlocks subsequent sorties.
- Whether a cheap attack can expend a defensive reaction.
- Whether rear artillery provides greater value than forward artillery.
- Whether automatic defensive readiness is more valuable than attacking.
- Whether an enemy support unit is protected by reactive artillery.
- Whether concentrated Overwatch can be bypassed through another column.

### 11.1 Derived features

Expose bounded, reusable features to the policy and value models:

```text
aaCoverageByColumn
aaDamageByColumn
counterFireDamageByColumn
remainingInterceptions
remainingCounterFire
activeDefensiveUnits
uncoveredEnemyColumns
safeAircraftTargets
```

These features must derive exclusively from information available to the acting player.

### 11.2 Candidate generation

Aircraft attacks, rear artillery deployment and defensive actions should receive adequate representation in the candidate shortlist.

The search should not rely solely on immediate damage scores.

Candidate diversity and wider-search experiments are recommended alongside the reaction rework.

### 11.3 Computational bounds

The battlefield contains five columns and ten slots per player.

Reaction eligibility can be evaluated using a bounded scan of the defending board.

Coverage summaries may be computed once per evaluated state and reused across candidate actions.

Automatic sorties eliminate the need to search through separate takeoff, attack and return movement sequences.

No continuous flight-path simulation is required.

## 12. Balance considerations

### 12.1 Aircraft dominance

Aircraft can bypass conventional frontline cover and directly threaten economic infrastructure.

Potential balancing levers:

- Lower printed ATK.
- Appropriate CALL and DRAIN.
- Rear-slot competition.
- AA coverage.
- Restricted HQ targeting.
- Limited aircraft availability in decks.

### 12.2 Defensive dominance

Excessive reactive damage may make offensive actions irrational.

Potential balancing levers:

- Local rather than global coverage.
- Limited specialist reaction counts.
- Half-ATK baseline counter-fire.
- Counter-fire resolving after attacks.
- Rear-slot opportunity costs.
- Direct attacks against ordinary watchers.
- Existing environmental and deck-exhaustion pressures.

### 12.3 AA saturation

One AA reaction per turn permits deliberate exhaustion of interception capacity.

Unlimited reactions may provide stronger deterrence but could make aircraft entirely unusable in certain matchups.

Both should be evaluated rather than assumed balanced.

### 12.4 Faction balance

Aircraft and defensive specialists must be evaluated across all playable factions.

Particular attention should be given to:

- Factions lacking conventional AA artillery.
- Southern Empire offensive momentum.
- Republican combined-arms formations.
- Network adjacency effects.
- Silver Angel defensive infrastructure.
- Hiveform's expendable attackers.

## 13. Experimental plan

Preserve the current main ruleset as the control.

| Arm | Changes |
|---|---|
| Control | Existing air and Overwatch rules |
| A | Automatic sorties and conventional rear vulnerability |
| B | A plus automatic AA Overwatch |
| C | B with alternative AA damage and reaction limits |
| D | Rear artillery counter-fire |
| E | Full-ATK defensive specialists |
| F | Automatic-when-idle defensive specialists |
| G | Combined air and Overwatch rework |
| H | Combined rework with updated AI search |
| I | Combined rework with retrained models |

Run paired deals across both seating orders, relevant faction matchups and match-length presets.

Evaluate frozen AI controllers before retraining to distinguish mechanical changes from learned improvements.

### Measurements

- Overall and faction-specific win rates.
- Starting-seat advantage.
- Match duration.
- Aircraft deployment and sortie frequency.
- Aircraft survival.
- Successful and cancelled sorties.
- AA reactions and damage.
- Counter-fire reactions and damage.
- Conventional Overwatch utilization.
- Defensive specialist deployment rates.
- Support unit survival.
- Supply generation and expenditure.
- HQ damage distribution.
- ENV progression.
- AI candidate admission rates.
- AI decision latency.
- Frequency of prolonged defensive stalemates.

## 14. Regression tests

Construct deterministic positions covering at least the following cases.

| Test | Expected result |
|---|---|
| Aircraft attacks an enemy rear unit | Attack bypasses ordinary cover |
| Aircraft attacks an uncovered column | No AA interception |
| Aircraft attacks a covered column | AA resolves before strike |
| Aircraft destroyed by AA | Strike is cancelled |
| Aircraft directly targets AA battery | AA can still intercept |
| Second sortie against expended AA | No additional interception |
| Multiple overlapping AA batteries | Deterministic reaction order |
| Aircraft survives sortie | Returns to original rear slot |
| Based aircraft attacked conventionally | No universal half-damage modifier |
| Aircraft attempts illegal HQ attack | Action rejected |
| Rear artillery observes deployment | No counter-fire |
| Rear artillery observes ground attack | Counter-fire after attack |
| Rear artillery destroyed by attack | No retaliation |
| Second enemy attack | Expended artillery cannot react |
| Reaction damages another watcher | No recursive reaction |
| Full-ATK specialist reacts | Full effective ATK used |
| Auto Idle specialist attacks | Does not automatically enter Overwatch |
| Auto Idle specialist remains idle | Enters Overwatch |
| Face-down specialist | Does not automatically provide coverage |
| Artillery changes position | Charge and manual Overwatch cleared |
| Saved match resumes | Reaction state preserved |
| Human and AI execute identical actions | Identical resulting state |

## 15. Implementation phases

### Phase 1 — Automatic aircraft sorties

- Restrict aircraft to face-up rear operation.
- Add unrestricted unit targeting.
- Remove universal aircraft damage reduction.
- Preserve legal HQ targeting.
- Update animations and card descriptions.

### Phase 2 — Anti-air reactions

- Implement automatic AA readiness.
- Implement local interception coverage.
- Introduce bounded reaction allowances.
- Audit existing faction AA availability.
- Add coverage indicators.

### Phase 3 — Reactive artillery

- Enable rear artillery Overwatch.
- Add after-action counter-fire.
- Establish deterministic reaction ordering.
- Add non-recursion guarantees.

### Phase 4 — Defensive specialists

- Introduce Full Overwatch.
- Introduce Auto Idle and Auto End.
- Refactor suitable existing cards.
- Add defensive units where justified by roster requirements.

### Phase 5 — AI and balance

- Add reaction-aware features.
- Expand candidate selection.
- Run constructed-position tests.
- Conduct paired tournaments.
- Retrain models where appropriate.

## 16. Open decisions

The following should be resolved through implementation trials rather than prematurely fixed:

1. Whether AA damage should use full or half ATK.
2. Whether AA should intercept once, twice or without a fixed limit.
3. Whether rear counter-fire should cover adjacent columns or the entire board.
4. Whether damaging activated abilities trigger counter-fire.
5. Whether Full Overwatch specialists require their own reaction limits.
6. Whether dedicated AA units should remain eligible in both rows.
7. Whether newly deployed specialists should automatically become ready at turn end.
8. Whether fighters should be introduced immediately or deferred.
9. Whether aircraft may attack the HQ through open lanes or should be restricted to battlefield units.
10. Which existing cards should become defensive specialists before adding new cards.

## 17. Acceptance criteria

The rework is successful if:

- Aircraft provide meaningful tactical flexibility without additional repetitive commands.
- Air-defense infrastructure creates identifiable protected and exposed regions.
- Artillery has meaningful offensive and defensive configurations.
- Overwatch becomes more frequently useful without making attacking irrational.
- Defensive specialists have distinct and understandable roles.
- Existing faction identities are reinforced.
- All reactions remain deterministic and bounded.
- Human and AI players operate under the same rules.
- Search performance remains practical.
- The game does not exhibit unbounded reaction chains or permanent defensive stalemates.

## 18. Summary

The revised military roles are:

| Unit class | Primary role |
|---|---|
| Infantry | Establish and control positions |
| Defensive infantry | Suppress enemy activity |
| Armour | Break through defended positions |
| Offensive artillery | Deliver concentrated bombardment |
| Defensive artillery | Retaliate against exposed attackers |
| Aircraft | Strike vulnerable targets across the battlefield |
| Anti-air | Deny aerial access to protected regions |
| Support | Sustain battlefield capabilities |

The objective is not to simulate every physical operation involved in warfare.

It is to represent the strategically meaningful consequences of those operations through a small set of consistent, composable mechanics.

Aircraft sorties, anti-air interception and artillery counter-fire should make Terra II's battlefield feel more integrated, while reducing unnecessary player inputs and preserving the simplicity of the underlying card system.