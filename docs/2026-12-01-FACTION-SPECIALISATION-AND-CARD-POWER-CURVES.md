# Proposal: Terra II Faction Specialisation and Card Power Curves

**Date:** 2026-12-01

**Status:** Design proposal

**Scope:** Faction identity, card construction credits, scaling curves and simulation-driven balance.

## 1. Motivation

Terra II should move towards more distinct faction identities, where factions differ not only in their cards and abilities but also in how their strength develops throughout a match.

Some factions may excel at early aggression, while others depend on building infrastructure, surviving attrition or deploying increasingly powerful late-game units.

To support this systematically, introduce:

* Faction-specific card power budget curves.
* A design credit system for card statistics, traits and effects.
* Optional faction-specific attribute efficiencies.
* Measurements of realised faction strength throughout simulated matches.
* Automated balance audits and experimental calibration using trained AI opponents.

The objective is asymmetric but competitive gameplay, rather than making all factions equally powerful at every stage.

## 2. Design Credits

Introduce an internal currency called design credits, distinct from the supply used during gameplay.

Supply determines whether a player can deploy a card. Design credits determine how much power a card may contain at its supply cost.

Credits are a design-time mechanism and do not need to appear in the gameplay interface.

A card’s credit cost consists of:

```text
CardCredits =
    CombatCredits
  + LogisticsCredits
  + TraitCredits
  + AbilityCredits
  + InteractionCredits
  - DrawbackCredits
```

### 2.1 Initial Attribute Pricing

| Attribute | Design credits |
| --- | ---: |
| +1 HP | 1 |
| +1 ATK | 3 |
| +1 armour | 4 |
| +1 supply generation | 5 |
| +1 supply drain | −3 |
| Hard classification | 2 |
| Artillery capability | 5 |
| Passive adjacent-unit buff | 4–8 |
| Activated healing | 2–6 |
| Area damage | 4–10 |

These values are illustrative starting points, not empirically calibrated prices.

Drawbacks should only discount a card when they impose meaningful gameplay costs. Apply minimum budgets and appropriate constraints to prevent pathological card designs.

### 2.2 Nonlinear Pricing

Certain attributes have increasing marginal value or interact with other attributes.

Examples include:

* Armour becoming more valuable as it approaches common enemy attack values.
* High HP increasing the expected lifetime value of attack and abilities.
* Supply generation enabling further investments in military and economic power.
* Healing becoming more valuable when combined with armour and veterancy.
* Area effects increasing in value with the number of viable targets.

The pricing model should initially remain additive and interpretable, with nonlinear terms introduced where simulation demonstrates significant interactions.

Activated abilities should account for activation cost, readiness expenditure, targeting restrictions, cooldown, expected uses and effect magnitude.

## 3. Faction Power Budget Curves

Each faction defines a function mapping deployment supply cost to available design credits.

```text
budget : Faction -> SupplyCost -> Credits
```

For the existing five-cost tiers, this can initially be represented by a simple immutable table rather than requiring an analytical function.

### 3.1 Proposed Initial Curves

| Supply cost | Republic VI | Southern Empire | Automaton Network | Human Continuity Project |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 10 | 14 | 7 | 8 |
| 2 | 20 | 25 | 15 | 19 |
| 3 | 30 | 33 | 27 | 34 |
| 4 | 40 | 39 | 45 | 44 |
| 5 | 50 | 46 | 64 | 49 |

These curves define intended relative strengths and should be revised after auditing the existing cards.

### 3.2 Republic VI

Identity: Logistics, versatility and combined arms.

* Approximately linear power progression.
* Efficient supply infrastructure.
* Flexible units with few extreme weaknesses.
* Reliable performance across different game phases.
* Strong interactions between military and support units.

Republic VI serves as a useful reference faction against which more specialised curves can be compared.

### 3.3 Southern Empire

Identity: Early aggression and military tempo.

* Above-average budgets for inexpensive combat units.
* Efficient attack statistics and offensive abilities.
* Strong early battlefield presence.
* Diminishing relative advantage at higher supply costs.
* Limited preservation and recovery capabilities.

The Empire should be encouraged to establish an early advantage before slower factions reach their stronger regimes.

### 3.4 Automaton Network

Identity: Infrastructure, environmental resilience and late-game scaling.

* Below-average initial card budgets.
* Convex progression towards powerful expensive units.
* Efficient armour and hard-unit characteristics.
* Strong infrastructure and machine synergies.
* Vulnerability to disruption before establishing its economy.

The Network should become increasingly dangerous if opponents allow it sufficient time and resources to develop.

### 3.5 Human Continuity Project

Identity: Preservation, recovery and sustained battlefield cohesion.

* Relatively modest early-game strength.
* Strong mid-game power progression.
* Efficient healing and defensive abilities.
* Greater value from surviving units and accumulated veterancy.
* Strong formations and cooperative unit effects.

The faction should benefit from maintaining an established battlefield rather than continually replacing destroyed units.

## 4. Faction-Specific Attribute Efficiencies

In addition to different budgets, factions may have different costs for particular attributes.

| Attribute | Republic VI | Southern Empire | Automaton Network | Human Continuity Project |
| --- | ---: | ---: | ---: | ---: |
| Attack | 1.0 | 0.8 | 1.0 | 1.2 |
| HP | 1.0 | 1.1 | 0.8 | 0.9 |
| Armour | 1.0 | 1.0 | 0.8 | 1.0 |
| Supply generation | 0.8 | 1.2 | 1.0 | 1.0 |
| Healing | 1.0 | 1.4 | 1.0 | 0.7 |
| ENV resistance | 1.0 | 1.2 | 0.7 | 0.9 |

A multiplier below one makes the attribute cheaper to purchase with design credits.

This allows factions to have similar nominal budgets while investing those budgets into substantially different capabilities.

Attribute discounts and increased budgets can compound. Introduce them independently and measure their effects before combining them extensively.

## 5. Card Construction and Constraints

Every card should have an auditable design specification.

```text
CardDesign = {
  faction : Faction,
  supply : Int,
  hp : Int,
  attack : Int,
  armor : Int,
  generation : Int,
  drain : Int,
  traits : List Trait,
  abilities : List Ability
}.
```

A design audit calculates:

```text
Budget = factionBudget(card.faction, card.supply)
Used = calculateCredits(card)
Remaining = Budget - Used
Efficiency = Used / Budget
```

Cards may intentionally fall above or below their assigned curve.

Exceptions should be explicitly documented, particularly for commanders, specialised support units and cards whose strength depends heavily on other cards.

Deck composition and copy counts should also be considered. An unusually efficient card with one copy may have a different strategic impact from an equally efficient card with three copies.

Additional constraints should prevent:

* Unbounded supply-generation loops.
* Excessive armour on inexpensive units.
* Dominant cards without meaningful trade-offs.
* Abilities that bypass their intended activation costs.
* Combinations that remove meaningful opportunities for counterplay.

The credit system should guide design rather than eliminate deliberate exceptions or creative card mechanics.

## 6. Realised Power Curves

A faction’s card budget curve does not directly determine its actual strength at a given turn.

Realised strength depends on:

* Available supply and net income.
* Cards drawn and retained in hand.
* Deployment opportunities.
* Unit survival and accumulated damage.
* Veterancy.
* Environmental conditions.
* Formation and ability synergies.
* Decisions made by the player or AI.

Track several distinct curves during simulation.

| Curve | Description |
| --- | --- |
| Design budget | Available credits per supply tier |
| Deployed power | Total nominal credits of deployed living units |
| Effective power | Deployed power adjusted for damage and operational status |
| Economic power | Supply stock, generation and purchasing capacity |
| Attrition | Power lost through combat and ENV |
| Ability utilisation | Frequency and impact of activated and passive effects |
| Strategic value | Estimated expected match outcome |

A simple initial board power metric could be:

```text
BoardPower(turn) =
    sum(effectiveCredits(unit, turn)
        for each living deployed unit)
```

This is a diagnostic approximation, not a complete measure of strategic advantage.

A future learned value network could provide an additional estimate of actual positional strength.

When aggregating curves, report both the number of matches still active at each round and the distribution of match outcomes. Otherwise, late-game measurements may be biased towards factions that survive longer.

## 7. Existing Balance Infrastructure

Reuse the existing Terra II balance simulator and the work documented in [docs/BALANCE-CURVE.md](BALANCE-CURVE.md).

The existing framework already measures:

* Match duration.
* Heavy-unit affordability and deployment.
* Time until heavy units first act.
* Ability utilisation.
* Unit survival and veterancy.
* ENV progression.

Extend this infrastructure with faction-specific credit and power telemetry.

Existing results indicate a median match duration of approximately eight rounds under the documented balance profile, with a median first heavy-unit action around turn five among sides reaching that milestone.

These measurements provide a reference for defining early-, mid- and late-game regimes, rather than assuming that expensive cards automatically become relevant.

## 8. Simulation-Driven Credit Calibration

The credit prices should initially be selected manually and subsequently calibrated using controlled AI-versus-AI experiments.

### 8.1 Card Sensitivity Analysis

Create private experimental variants that alter one attribute or effect at a time.

Examples:

* Increase a unit’s attack by one.
* Increase its HP by one.
* Add armour.
* Change supply generation or drain.
* Adjust an ability’s activation cost.
* Alter the number of copies in a deck.

Run matched tournaments using identical seeds, faction assignments and seating orders.

Measure the marginal effect of each change on:

* Win rate.
* Unit lifetime.
* Damage dealt.
* Supply generated.
* Deployment frequency.
* Match duration.
* Ability utilisation.
* Realised faction power.

The resulting measurements can inform revisions to the credit pricing function.

These marginal effects are contextual. A statistic’s value may depend on the faction, supply tier, other cards and the strength of the opponent.

### 8.2 Separate AI and Game Optimisation

Maintain two distinct optimisation processes.

**AI optimisation:** Maximise competitive performance under fixed rules.

**Game optimisation:** Produce balanced, diverse and interesting faction strategies.

The AI objective remains:

```text
Victory = +1
Draw    =  0
Defeat  = -1
```

The game design objective may combine several losses:

```text
DesignLoss =
    w1 * MatchupImbalance
  + w2 * CurveDeviation
  + w3 * DurationDeviation
  + w4 * IdentityDeviation
  + w5 * StrategyDominance
```

Do not automatically adopt rule or card changes solely because they improve an aggregate numerical objective.

Use automated evaluation to identify promising changes for human review and playtesting.

## 9. Interaction with AI Training

The proposed full-action AI is particularly important for evaluating faction specialisation.

A targeting-only AI cannot reliably discover strategies involving:

* Deliberately saving supply for expensive units.
* Early infrastructure investment.
* Aggressive deployment.
* Retreat and preservation.
* Timing abilities around favourable conditions.
* Exploiting environmental resistance.
* Adapting to the opposing faction’s scaling curve.

Train both general-purpose and potentially faction-specialised policies.

Maintain a historical opponent league and evaluate proposed card changes against several independent strategies. This reduces the risk of balancing the game exclusively around one AI’s weaknesses.

Independent evolutionary populations could specialise in different factions or strategic approaches, with tournaments identifying their relative strengths.

## 10. Proposed FP-RISC Implementation

Keep the credit system separate from the gameplay rules initially.

```text
design/
  credits.fpr
  curves.fpr
  factions.fpr
  audit.fpr
  audit.sol
  calibrate.sol
tests/balance/
  curve.fpr
  curve.py
  sensitivity.fpr
docs/
  FACTION-DESIGN.md
  CARD-CREDIT-SYSTEM.md
evidence/
  card-credit-audit.csv
  faction-power-curves.csv
  card-sensitivity.csv
  matchup-matrix.csv
```

Illustrative interfaces:

```text
FactionDesign = {
  curve : List Int,
  prices : CreditPrices,
  modifiers : AttributeModifiers
}.
budget : FactionDesign -> Int -> Int.
credits : FactionDesign -> CardDesign -> Int.
audit : FactionDesign -> List CardDesign -> List CardReport.
boardPower : State -> Player -> PowerMetrics.
```

Use integer credits or fixed-point arithmetic where practical to preserve reproducibility across execution backends.

Keep pricing definitions and faction curves immutable and versioned so that previous experiments remain reproducible.

### 10.1 Audit Output

The audit tool should generate per-card reports containing:

* Faction
* Card ID
* Card name
* Supply cost
* Combat credits
* Logistics credits
* Trait credits
* Ability credits
* Interaction credits
* Total credits
* Available budget
* Budget deviation
* Deck copies
* Exception justification

Generate scatter plots of the existing cards against both their current fitted curves and the proposed faction curves.

This should be the first step before redesigning any cards.

## 11. Implementation Roadmap

| Stage | Deliverable |
| ---: | --- |
| 1 | Common additive credit pricing model |
| 2 | Audit all existing cards and deck compositions |
| 3 | Plot existing card power distributions |
| 4 | Define intended faction-specific scaling curves |
| 5 | Add optional faction attribute efficiencies |
| 6 | Produce experimental redesigned card sets |
| 7 | Record realised power curves in simulated matches |
| 8 | Conduct controlled card sensitivity experiments |
| 9 | Evaluate with improved full-action AI policies |
| 10 | Calibrate credit prices and faction curves |
| 11 | Review recorded matches and selectively adopt changes |

Each stage should produce reproducible evidence and remain independently useful.

## 12. Acceptance Criteria

The initial implementation should:

* Calculate a reproducible credit breakdown for every existing card.
* Identify cards significantly above or below their intended faction curves.
* Generate per-faction card budget scatter plots.
* Support alternative curves and prices without modifying production rules.
* Measure realised faction strength over time.
* Compare experimental variants using balanced factions, seats and seeds.
* Preserve replayability and versioned experimental results.
* Require explicit approval before adopting production card changes.

The eventual design should demonstrate meaningful differences between faction progression and strategic behaviour without consistently dominant or noncompetitive factions.

## 13. Open Questions

* Should support units and combat units use separate budget curves?
* Should certain abilities have faction-specific prices?
* How should activated abilities be valued relative to passive abilities?
* How should hard-unit ENV resistance and environmental consequences be priced together?
* Should rarity and deck copy counts affect individual card budgets?
* How much first-player advantage is acceptable?
* What match duration best accommodates meaningful faction progression?
* Should expensive cards represent a faction’s highest individual unit power or enable powerful combinations of cheaper units?

## 14. Immediate Next Step

Implement a read-only card credit audit against the current Terra II catalogue.

Produce a scatter plot for each faction showing all cards, their supply costs, estimated design credits and intended power budget curves.

Use the audit to identify existing implicit faction identities, unusually efficient cards and significant opportunities for specialisation.

Do not change the existing card statistics, abilities, decks or gameplay rules during this initial stage.

The longer-term goal is to make Terra II’s factions represent distinct strategic trajectories, supported by an explicit design framework and continuously evaluated through competitive AI self-play.
