# Terra II battlefield rework report

25 December 2026 · Republic VI, Southern Empire, Automaton Network and Hiveform

## Outcome

**The visual rework was successful.** The intent was to give Terra II a more
stylized look and make units, factions and headquarters harder to confuse
from the normal battlefield camera. The clearest improvement is visible in
a mirror match. Both armies keep the same distinctive armour and materials,
while the glow at ground level shows which side controls each piece.

![Identical Automaton units facing one another, with red enemy and blue friendly ground glows](../evidence/hq-study/team-colours.png)

## What changed

From above, the old tanks shared a similar hull and turret outline. Small
insignias were easy to miss, and tinting a whole model red or blue obscured
the colours in its card art. The new designs put the most recognizable
features on the roof, shoulders and outer edges. Three visual cues now
answer different questions.

- **Which faction?** Armour, materials and architecture stay recognizable on either side of the river.
- **Which unit?** Silhouette, formation and motion distinguish roles. The Persistent Drone Fleet has a winged leader and two banking escorts. The Cascading Probe Lattice has five linked probes that pulse toward the centre.
- **Whose side?** Blue marks friendly positions and red marks enemy positions. These colours stay fixed when the turn changes. The glow follows moving units and leaves the outer tile edges clear for targeting.

| Faction | Unit cue | Headquarters cue |
| --- | --- | --- |
| Republic VI | Overlapping Citadel armour plates in sandstone and navy | Brass ribs over a navy dome, cyan windows and a fenced civic plaza |
| Southern Empire | A forked prow on the Imperial Breaker and crimson panels on dark armour | A watchtower with amber windows above the barracks and motor pool |
| Automaton Network | White ceramic panels, amber optics and cyan links between machines | Glowing furnace stacks, an exposed conveyor and a moving inspection carriage |
| Hiveform | Teal hides, ivory blades and distinct hunting packs | Curved ribs shelter a breathing pool with amber nodes along its back |

## What the player sees

The front and rear of each HQ matter because the player normally sees the
enemy entrance and the back of their own building. The first comparison
revealed blank rear walls. A second pass added gallery windows, barracks
lights, service panels and a moving dorsal ridge to the four designs.

![Previous HQs compared with their redesigned enemy entrances and friendly rear views](../evidence/hq-study/comparison.png)

The Human Continuity Project and NER retain their existing buildings and
gain the same ownership glow. Neutral creatures and wrecks remain unmarked.
Face-down cards use a uniform ownership cue that reveals no unit type.
Destroyed HQs lose their glow.

## Verification and limits

The native build and QOS Portable check passed. All 202 [scene checks](../tests/armour.fpr)
passed, including checks for ownership during movement, concealment,
neutral creatures, HQ materials on both sides and heavy damage. The review
also covered both HUD layouts and [full battlefield views](../evidence/hq-study/battlefields.png).
The [damage comparison](../evidence/hq-study/damage.png) shows how the new
details darken and lower with the existing structures.

This is a visual assessment backed by rendering tests. We did not measure
player error rates. A useful follow-up would be to show players matched
before-and-after views without labels and record how often they correctly
identify the faction, unit and owner, especially on the far row.

The [armour studies](2026-12-24-ARMOUR-STUDIES.md) document the fourteen
model passes, their card references and the individual comparisons.
