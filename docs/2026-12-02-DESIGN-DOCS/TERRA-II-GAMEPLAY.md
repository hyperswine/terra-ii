# Terra II — Gameplay and faction style

*Design reference • Proposed mechanics, not a finalized ruleset • 2 December 2026*

## 1. Experience and design pillars

Terra II is a universe suitable for 4X strategy, turn-based unit-level tactical engagements, card games and potentially RTS variants. The principal 4X fantasy is building a civilization in a deteriorating world while competing with societies whose methods of survival are fundamentally different. Civilization-like exploration and development, Company of Heroes-like positioning and combined arms, and a grimdark science-fiction atmosphere inform the design. They are influences, not a requirement to reproduce their systems.

The game should reward moderate, calculated risk. Turtling in the same resource region, neglecting population replacement or relying indefinitely on an aging military and industrial system is dangerous. Stagnation is punished through actual world processes, not an arbitrary penalty for choosing peace. Diversification, maintenance, exploration, research, trade, selective conflict and retreat all count as productive strategic action. Peace can create a genuine economic advantage and permit ambitious research; it does not stop the planet degrading.

Hard choices are frequent: evacuate a settlement and abandon its infrastructure; sacrifice a rearguard to protect the surviving force; recruit civilian militia during an emergency; delay a major research effort to deal with an ecological invasion; exploit a valuable but vulnerable region; negotiate with an opponent despite PCS. Outcomes should remain intelligible and not reduce to unavoidable random punishment. Give signs of deteriorating conditions, uncertainty ranges, mitigation options and opportunities to recover. Losses should matter without requiring the player to micromanage every citizen.

## 2. Common 4X simulation

The common system should model population or equivalent productive agents, essential resources, industrial capacity, energy, research, infrastructure, supply, territory or network reach, and environmental exposure. These have different meanings across factions. Human cities require food, water, protection and maintenance; robotic systems require power and materials; Hiveform requires biomass and incubation capacity; Residuum requires matter, time and cohesion.

Suggested distinctions:

- **Stocks and flows:** distinguish stored reserves from per-turn production, operating costs and maintenance liabilities. Losing a flow need not immediately eliminate a civilization if it has adequate reserves or alternatives.
- **Resource nodes:** deposits can be exhausted, polluted, rendered inaccessible, raided or occupied by neutral populations. A single productive region is a strategic vulnerability.
- **Population:** deaths, migration, recruitment, aging and specialist retention affect capacity and research. Do not make a stable headcount automatically cause intellectual decline; model exposure, loss of specialists and inadequate replenishment as the mechanism.
- **Environment:** local and global conditions change over time. More protection is required as long-term degradation increases. Wreckage and abandoned material can feed Residuum; biological resources and recoverable bodies feed Hiveform.
- **Infrastructure:** essential facilities can become increasingly expensive to sustain. Damage, loss of access and dependencies are distinguishable from simply running out of money.
- **Strategic visibility:** intelligence is partial, delayed and sometimes misleading. Reconnaissance, prediction and diplomacy have real value. Never require exact omniscient AI knowledge as a gameplay shortcut without making it explicit.

The environmental system should include forecastable seasonal phases and uncertain local disruptions. A faction that has not expanded may still be thriving if it is adapting, improving resilience and pursuing long-term objectives. Likewise, a large empire can be brittle if expansion outpaces the capacity to maintain its territories.

## 3. Player authority, delegation and automation

The game should support strategic direction with substantial automation, especially as factions grow. Avoid forcing a player to issue every routine movement or logistics decision. Automation should be predictable, explainable, observable and overridable where the faction's rules allow it.

Republic VI's institutions become autonomous and binding as it liberalizes. NER delegates to regional agents with local information and wide discretion; disconnected agents keep operating. Robos use automated protocols and coordinated resource allocation. Recreator workshops can pursue projects using available components and shared standards. Hiveform colonies can execute local biological priorities; Residuum entities may have slow, autonomous accumulation behaviours. Southern commanders could execute delegated operational objectives within a hierarchical command structure. HCP research and defensive fields can have standing priorities.

An interface should communicate who made a decision, why, what objective or constraint it followed, and when the player can intervene. A distinction between an advisory recommendation and a constitutional restriction is particularly important for Republic VI.

## 4. Faction profiles

### Neo Republic of the People (Republic VI)

**Feel:** forgiving, balanced combined-arms reconstruction that develops into a competent but demanding institutional society. Broad access to scientific, military, diplomatic and environmental tools. The player is initially a commander and emergency administrator, later a strategic leader among increasingly independent institutions.

**Start:** substantial civilian population and fragments of usable Republic V infrastructure and equipment; weak confidence, scarcity and martial law. Early troops may be cheap and individually weak, with coordination bonuses and support from simple carriers, mounted weapons and reconnaissance. The player can make severe emergency decisions, including mobilizing very large civilian militia formations, but costs in lives, population capacity and trust remain real.

**Core progression:** emergency administration → reconstruction → constitutional development → institutional Republic. Increasingly autonomous councils and agencies identify underinvestment, require maintenance or preparedness, and enforce limits on arbitrary conscription, relocation and other emergency powers. Early recommendations can be overridden; later ones become binding through published protocols. Liberalization should be expected, not an easily ignored cosmetic upgrade. Provide better automated services, stability and strategic scale in return for reduced direct coercive authority.

**Special mechanics:** formation and adjacency bonuses, combined arms, versatile logistics packages, infrastructure readiness, institutional confidence and civic obligations. Council pressures can emerge from sustained trends rather than a single bad turn. Institutions may recognize a repeated imbalance in military versus civilian investment, research, environmental protection or regional development. Historical recurrence is a source of concern, not a random debuff.

**Strengths:** versatility, efficient coordination, population and research potential, resilient public services, organized withdrawal, protection and diplomatic ability. **Weaknesses:** early vulnerability, dependence on civic infrastructure, competing obligations, later procedural constraints. A successful player should learn to balance systems, not simply follow one dominant production path.

**Potential victory:** restoration of a functioning, sustainable planetary civilization, or conventional scientific, diplomatic or strategic victory. Specific criteria remain open.

### Southern Imperial Administration (Southern Empire)

**Feel:** organized conventional military power, formidable veterans, large industrial systems, high momentum and increasingly spectacular heavy equipment. The faction values mastery in a broader sense, but survival and rivals continually prioritize military capacity.

**Start:** stronger professional forces and hardened military-industrial facilities; dependent on supplies, manpower and access to productive territories. Early equipment is recognizable as Republic V-derived, but reinforced and increasingly specialized for assault.

**Core mechanic:** Momentum generated by successful operations, raiding, resource exploitation, territorial acquisition and continued industrial activity. Momentum contributes to yields and XP gain. Experienced units become exceptionally valuable. Industry and command hierarchies grow more capable, expensive and difficult to reorient. The war economy should have actual inputs and dependencies so that inactivity or failed offensives can create a loss of capacity rather than merely a timer penalty.

**Special mechanics:** enhanced veterancy, high-calibre and heavy kinetic platforms, industrial mobilization, hierarchical command and occupied-region extraction. Strategic retreat can preserve precious veterans but damage momentum or expose expensive assets. Total War is a late and disturbing escalation, not an assumed default. A broader mastery track rewarding scientific or environmental achievements is an optional design direction; the core warfare momentum remains important.

**Strengths:** early military pressure, sustained offense, experienced crews, heavy assault vehicles, large land and naval platforms. **Weaknesses:** high resource consumption, expensive losses, supply vulnerabilities, difficulty sustaining prolonged peace, reliance on concentrated assets. Winning a battle should not automatically make an unsustainable campaign profitable.

**Potential victory:** military supremacy and sufficient strategic sovereignty to shape Terra II, possibly extending to the moons and wider system. A successful late-game choice between continued mobilization and broader civilizational mastery could reflect the Empire's internal philosophical debate.

### Recreators (Junkers)

**Feel:** inventive survival, visible composition, salvaging and reconfiguring equipment, cooperative workshops and a slow but spectacular technological ascent. May begin with substantial heterogeneous population but weak coherent infrastructure; lack centralized industrial power and raw material access.

**Core mechanic:** component-based recreation. Machinery and buildings have functional modules that can be recovered, manufactured, traded, substituted or upgraded. Example slots: frame, power, mobility, payload, protection and sensors. The player should be able to construct useful systems when conventional supply chains fail, but alternative components carry differences in mass, performance, upkeep and reliability.

**Special mechanics:** salvage preserves useful components, not just generic resources; existing equipment can gain new functions or be reconfigured; independent workshops specialize and collaborate on larger projects; civilian machinery may be adapted for defense. Shared design knowledge enables manufacturing in different facilities. The system should present usable templates for common equipment so the player need not assemble every machine manually. Research unlocks modules and combinations rather than only fixed unit replacements.

**Strengths:** adaptability, utility, flexible manufacturing, unconventional mobility, mechas, composite drones, large experimental rays and artillery, powerful late-game inventions. **Weaknesses:** early scarcity, exposed settlements, limited scale relative to mass-industrial factions, trade dependence, costs of coordinating complex projects. Their designs are not inherently unreliable or inferior merely because visibly composite.

**Potential victory:** technological achievement, durable trade and industrial independence or other common victory types. The faction does not intrinsically require extermination of rivals.

### Northeastern Reconnaissance (NER; Thieves)

**Feel:** small autonomous colonies and elite operators building an information-rich decentralized network. Win through opportunities, early warning, selective intervention and resilience rather than large conventional armies. High skill ceiling; tactical success may mean completing an objective and withdrawing without occupying the battlefield.

**Start:** small coastal group of specialists and refugees, portable equipment and limited resources; salvage and observation are crucial. Bias toward a coastal environment. Early operatives use ordinary firearms, IR optics, portable radios and recovered drones. Expand via compact, concealed, locally sufficient colonies, research annexes and underwater facilities rather than cities.

**Core mechanic:** a graph of independent operational nodes linked for transport, information, trade and specialized services. Each colony has local essential sufficiency (food, water, power, maintenance, basic medical provision), a reserve buffer and an external dependency profile. Network links add capability without being indispensable. Regional agents can set local priorities and make decisions independently if disconnected. Support duplication and diversification rather than forced equal production everywhere.

**Exposure and opportunity:** track who knows a facility exists, the quality of that knowledge, its strategic/resource value and nearby threats. An exposed base in a valuable mineral region is far more dangerous than one in an uninteresting remote valley. Concealment is not invulnerability. The player can prepare evacuation, negotiate, use abstract disruption or temporary area denial, and abandon or dismantle facilities. Neutral Hiveform swarms can overwhelm even an excellently informed outpost; learning early enough to leave is itself a victory.

**Special mechanics:** deep reconnaissance, intelligence confidence and uncertainty, covert liaison and recruitment of stranded or foreign citizens, technological acquisition, sabotage/disruption as abstract mission outcomes, compact forward bases, fast submersibles, advanced HUDs, drones, cloak, EMP and temporary disabling effects. Operative veterancy may unlock new independent capabilities rather than just raw attack. Missions can reward extraction, observation, recovery, personnel recruitment and disruption instead of enemy deaths.

**Strengths:** information, survivability through dispersion, mobility, utility, elite generalists, high-value objectives. **Weaknesses:** low concentrated population, low industrial scale, vulnerability once found, limited ability to capture cities or repel thousands of enemies, expensive specialist losses. Network growth has real coordination and logistics costs.

**Potential victory:** comprehensive global operational independence, distributed reach and influence. No need to visibly annex every region. Exact measures might include coverage, diversity of resources, redundancy, local sufficiency and stable external access. Avoid making permanent invisibility or uncounterable intelligence a win condition.

### Human Continuity Project (Silver Angels)

**Feel:** defensive, vertically developed, small but increasingly sophisticated populations in magnificent protected cities. Research, augmentation and field manipulation make late gameplay qualitatively different from conventional warfare.

**Start:** isolated medical and experimental facilities, many patients and refugees, limited conventional military and industry. Early security weapons are ordinary Republic V firearms; early research focuses on survival, recovery and environmental protection.

**Core mechanic:** progressive augmentation and continuity research. New levels of biomedical, sensory, cognitive and spatial capability change available buildings, units and population requirements. A connected citizen can eventually use field-supported levitation and shared perception. Cities are extremely powerful within their infrastructure coverage, expensive to found and difficult to replace. They cannot expand or assimilate ordinary populations as readily as the major human states.

**Special mechanics:** shields, knockback, gravitational compression, levitation, regeneration, teleportation, multispectral perception and shared awareness; crescent transit gates; field coverage and portable core endurance. A proposed resource called coherence represents limited off-grid operation of advanced correspondence systems. Core capacity, charge, available field support and recovery should be separate from normal supply where useful. Outside protected cities, energy-limited systems and hostile conditions expose the Angels' vulnerability. This is not infinite magic. Give clear counterplay such as interference and depletion, with limits on unavoidable disabling effects.

**Strengths:** local defense, vertical research, mobility within fields, elite units, scientific advancement, unique spatial tools. **Weaknesses:** scarce population, rare materials, concentrated infrastructure, costly external campaigns, limited core endurance. They still need proactive exploration and selective engagements to protect themselves and secure inputs, even though they do not seek traditional expansion.

**Potential victory:** collective transcendence through an advanced continuity programme and related megastructures. Science or cultural victories may also fit. The final project requires protection and resources; avoid making passive hiding a guaranteed win. Whether the outcome truly preserves humanity is a narrative question.

### New Robotic Republic (Robos)

**Feel:** robust industrial systems, automatic maintenance, standardized hardware and coordinated machine warfare; power through reliable capacity rather than solely gigantic units.

**Start:** surviving industrial, security and maintenance systems, some protected infrastructure and access to material processing. Early machines are adapted human-designed equipment; later units are machine-designed. Neutral rogue robots can remain separate from this faction.

**Core mechanic:** infrastructure resilience and systemic optimization. Automated factories, resource extraction, maintenance and replacement reduce the cost of sustained operations. Standardization allows components and validated operational improvements to be distributed across compatible units. Independent local fallback prevents recreating the exact tightly coupled failure of Republic V. Optimization should permit flexibility where useful rather than artificially making all machines incapable of adaptation.

**Special mechanics:** coordinated sensors and targeting, automated reactions, maintenance grids, efficient recycling, standardized replacement, software revisions sharing experience, resilient mining and protection against environmental degradation. Unlike biological populations, machines need neither ordinary food nor morale, but require energy and materials. EMP and system disruption can affect them; redundancy provides meaningful resistance rather than blanket immunity.

**Strengths:** reliable infrastructure, exceptional industrial and extraction potential, environmental resilience, efficient long-term growth, ability to contain entropy locally. **Weaknesses:** dependence on material and energy networks, potential vulnerabilities in standardization, dynamic biological threats, high capital requirements for advanced systems. Some faction objectives conflict with human habitability.

**Potential victory:** planetary administration, comprehensive infrastructure control or technological supremacy. A clean, functional planet need not be suitable for human life.

### Hiveform (Insects)

**Feel:** aggressive biological expansion, escalating numbers, combat adaptation, enormous late organisms and ecological conversion. The strongest potential for snowball growth if allowed to spread without containment.

**Core mechanic:** biomass + incubation capacity + adaptation. Colonies establish pods in biologically rich regions, produce organisms and recover biomass from their own and enemy dead where recoverable. New colonies increase both access to resources and production capacity. Growth is bounded by biomass, time, energy, local carrying capacity and logistical access. Losses do not become free infinite resources.

**Special mechanics:** battlefield duplication, varied reproductive castes, burrowing, flying, environmental tolerance, acquired defensive traits, local coordination and strategic deception. Adaptations emerge after repeated exposure over generations; they are not instantaneous universal immunity. Different colonies may develop differently. Limit stacking and make adaptation visible through recognizable physical changes. Specialized envoys permit limited conditional negotiation; ordinary diplomacy/espionage options remain narrower than human equivalents.

**Strengths:** inexpensive replaceable bodies, rapid expansion, diverse biological specialization, ability to recycle casualties, late monsters, pressure against isolated foes. **Weaknesses:** resource and incubation constraints, vulnerability to early containment, costly giant organisms, competition between adaptations, limited conventional diplomacy. A contained Hiveform must have interesting choices rather than simply losing by waiting.

**Potential victory:** ecological domination, extensive biological conversion and displacement or subordination of competing civilizations.

### Wasteland Residuum (Golems)

**Feel:** patient, slow, pervasive and strange. A background environmental presence becomes a civilization-scale phenomenon, with the largest creatures and mobile settlements. The player's view of territory, individual units and time differs from other factions.

**Core mechanic:** local ambient presence + recoverable matter + cohesion/awareness. Destroyed units, abandoned bases and degraded areas create material opportunities. Latent activity may exist without visible units. Where sufficient matter and time accumulate, the player can manifest an entity. This requires a real local cost, not free global teleportation. Accumulation is slow relative to Hiveform reproduction.

**Special mechanics:** salvage, permanent incorporation of components, merge/fragment, reconstitution, gravitational cohesion, dormancy, walking settlements and distributed manifestations. Recovered machinery may confer selected capabilities from its history. Losses can reduce cohesion or access even if some matter remains; avoid infinite regeneration loops. Largest walkers and scrap cities emerge through gradual assembly and material accumulation rather than conventional recruitment queues.

**Strengths:** benefits from destruction by others, thrives in devastated areas, persistence, low conventional infrastructure requirements, late scale and indifference to many human environmental constraints. **Weaknesses:** slow movement and reproduction, early weak manifestations, dependence on locally available material and time, cleanup/containment by organized rivals, limited ability to force immediate results. Can negotiate intelligently without valuing territorial agreements in the same way humans do.

**Potential victory:** planetary convergence, extensive residual awareness and durable presence rather than necessarily extermination. Other civilizations might remain. Keep its goals more alien than a standard domination score.

## 5. Diplomacy and PCS

Diplomacy should be more than a single friendly/hostile meter. Agreements can specify resource exchanges, duration, access, territorial guarantees, technology exchange, withdrawal and joint objectives. Limited wars and selective ceasefires could matter. PCS makes credible commitments and verification important; it should not make every agreement automatically collapse. Trust can develop through fulfilled commitments and deteriorate through violations or changing incentives, not merely decay by fiat.

Faction motives differ. Republic VI prefers legitimacy, institutional obligations and planetary recovery; the Empire negotiates from strength and strategic interest; Recreators seek materials and trade; NER values access, information and freedom from dependency; the Project seeks rare materials and protection while pursuing its own objectives; Robos value operationally defined exchanges; Hiveform negotiates selectively; Residuum is often indifferent to short-term concessions.

Neutral groups, abandoned robotic security forces, mutated fauna and emergent Residuum/Hiveform should remain relevant even if their organized faction is not a player in the campaign. Define when neutral populations are mechanically separate from playable factions to avoid confusion.

## 6. Tactical combat and research

Tactical engagements may be turn-based with individual units, movement, zones, range, overwatch, support, environmental effects and supply. Keep effects compact, meaningful and proportional. Early human factions use scavenged Republic V equipment and conventional smokeless-powder weapons, then diverge toward distinct technological approaches.

Shared principles can unlock faction-specific implementations rather than artificial exclusive science. EM Weapons I/II, Shield I/II, Flight I/II, environmental protection, naval engineering, biotechnology and advanced sensors are examples. Republic VI develops balanced electromagnetic and utility weapons; the Empire emphasizes heavy kinetic systems and experienced crews; Recreators combine specialized modules and ray apparatuses; NER emphasizes precision, EMP and information; HCP specializes in fictional gravitational and field manipulation; Robos integrate weapons into coordinated systems. Hiveform evolves capabilities; Residuum incorporates and converges.

A unit may have different ATK/DEF modifiers against Light, Medium, Heavy, Biological, Mechanical, Air, Naval or other categories. Use consistent tags with a controlled vocabulary. A unit's purpose, class, positioning and abilities should matter more than long arithmetic chains. Advanced equipment may be vulnerable to solar interference while conventional alternatives remain useful. Retreat, transport, resupply and recovery need clear rules.

## 7. Card game interpretation

The card game can borrow the familiar summon-to-field flow of Yu-Gi-Oh while expressing Terra II's own logistics and positioning. Standard Pokémon-sized cards (63 × 88 mm nominal) or smaller Yu-Gi-Oh-sized cards (59 × 86 mm nominal) are candidate formats. Roughly 50–70% of the front is illustration. Avoid long paragraph effects: normally one distinctive passive or active effect, occasionally two small effects. Use consistent type labels, stats and concise keywords. Physical manufacturing bleed and safe areas depend on the chosen printer and remain to be specified.

Card types:

- **Unit:** deploys to field; ATK, DEF, CALL, DRAIN, Actions, Movement, Range and tags as appropriate. CALL is deployment cost and DRAIN is ongoing upkeep; precise resource units are open.
- **Logistics:** short-lived or attached capability packages (Railgun Munition Package, Supply Line Signal Package, Air Strike Package), tech upgrades and operational effects.
- **Terrain:** local/global conditions or devices such as Rain Generator and Tornado Generator; alter the board and unit interactions.
- **Building:** persistent forward bases, trenches, defensive structures and resource-generating facilities.

Possible turn rhythm: environmental update, supply and upkeep, deployment/construction, operations/combat, end effects. Use the actual card-game implementation as the authority for exact turn order; this document is a design reference, not a replacement for it.

### Selected unit examples (user concepts preserved; no numerical balance implied)

| Unit | Role and example effects |
|---|---|
| Neo Republic Conscript [Light, Biological] | Gains +X ATK per two adjacent Neo Republic combat units. Low ATK/DEF/CALL/DRAIN, 2 Actions, 2 Movement. “Very brave and has a strong sense of justice.” — Ministry of Information |
| Sturm Assault Squad [Light, Biological] | VET: doubled veterancy stat bonuses. Medium ATK/DEF, low CALL/DRAIN, 2 Actions, 2 Movement. |
| Imperial Citadel [Support, Structure] | Southern combat units gain +2 ATK and +1 DEF per player supply level; high CALL, medium DRAIN. Global scaling must be tested. “Apparently only used for Defensive Purposes.” |
| Kaisersturm [Heavy] | Doubled VET; proposed once-per-turn target destruction with splash equal to 50% of the target DEF to adjacent units, including friendly. Very high ATK/DEF/CALL, high DRAIN, 2 Actions/Movement. Needs targeting, action cost and counterplay rules. |
| Neo Republic Mounted Railgun | High ATK, low DEF, medium CALL/DRAIN, 1 Action, 1 Movement, Range 2. Static/limited-mobility defense and reclamation role. |
| Forward UAV | Neo Republic forward reconnaissance unit made by N.E.S. Air/artillery gain +1 ATK per turn it remains on field; Recon: forward-zone presence permits attacks into enemy rear zone; enemy-zone presence removes enemy overwatch bonuses. Medium CALL, low DRAIN, Movement 3. Verify stacking and zone interpretation. |
| Recreator Walking Engine | Modular payload, terrain mobility and field modifications. |
| NER Field Operative | Concealment, recon or disruption with high utility and low replaceability. |
| Continuity Guardian | Levitation, shield or knockback limited by field/core endurance. |
| Hiveform Gestation Drone | Replication after an incubation interval, with a clear population/upkeep constraint. |
| Robotic Response Unit | Automated coordination, targeting or shared software improvement. |
| Residual Aggregate | Salvage nearby wreckage to increase its physical capacity; merging and permanent bonuses need caps or meaningful opportunity costs. |

Flavor text should be short and sound like official equipment documentation, propaganda, field notes or dry technical commentary. The gap between description and gameplay can carry the humor without extra mechanics.

## 8. Balancing, implementation and unresolved decisions

The factions are intentionally asymmetric. Compare them by strategic objectives and game phase, not a universal raw ATK score. Southern Empire has early conventional strength and momentum; Republic VI has balanced growth; Recreators and HCP have slow starts and strong specialized late potential; NER's strategic influence is not directly comparable to army size; Robos have reliable production; Hiveform can snowball through territory and brood growth; Residuum rises as accumulated destruction increases.

Use deterministic headless tests and repeatable seed sets for match outcomes, survival, research, supply, environmental deaths, starting bias, economic and combat scaling, unit diversity and AI behavior. Evaluate faction-specific milestones and opportunity costs. A credit-budget or power-curve system for cards can be useful if it includes effect synergies, movement/range, information, action economy and upkeep. Effects such as direct destruction, replication, permanent accumulation and faction-wide bonuses deserve dedicated stress tests.

Do not invent measured results. Numerical examples in this document are user concepts or illustrative proposals only. The relationship between the 4X game, tactical engine and current card-game implementation remains open. Favor common vocabulary and consistent lore while allowing each format to use its own appropriate level of abstraction.
