# Terra II armour studies

24 December 2026 · Concept review · Republic VI and Southern Empire

![Concept mockup of two formations by the river](concepts/river-formation.png)

These are generated design studies. The river scene approximates the camera and
terrain for comparison. It exaggerates the size of each miniature and shows
four columns. Test any prototype in the actual five-column game from both seats.

## First playable pass

[Compare the 1080p battlefield captures](../evidence/armour-valley/index.html).
The comparison uses the game renderer with a fixed formation and no HUD.
Select the full camera or either close view, then swap seats to check paint
under the same lighting. The terrain toggle holds the new models constant.

Combined Arms Battalion (11) has crescent guards around a single gun.
Citadel Battalion (16) carries a wider crown of overlapping plates. Heavy
Armour Division (33) has a twin gun and segmented guards. Imperial Breaker
(37) has a forked prow, central gun and twin cooling vanes. The older
meshes remain available. Iron Column joins in the fourth pass.

The [renderer](../src/armour.fpr) applies six materials independently to
the hull and turret. Enamel follows faction across seats. Tile and label
colours continue to identify ownership. Recoil, wear, acid, hit flashes and
detached turrets use the same parts. The Citadel plates are fixed to the
hull in this pass.

The three maps share low ridges with shallow troughs, grass on the
crests and wind-driven river reeds. The moving groups follow a gust that
travels across the bank and strengthens in storms. The playable grid stays
level. [Valley Watch](../models/music/README.md) fills the gap between
battle scores.

Rebuild the shared meshes and check the twenty-two miniatures from the project root.

```sh
python3 scripts/bake-armour.py
python3 scripts/bake-line.py
python3 scripts/bake-valley.py
FPR_PATH="$PWD/native:$PWD/src" fpr build tests/armour.fpr -o build/armour-check
build/armour-check
qos check
```

## What gets lost from above in the original models

The [Combined Arms Battalion](../art/cards/combined-arms-battalion.png)
uses the shared `tankModel` with a lamp and colour mix in
[unitmodels.fpr](../src/unitmodels.fpr). From above, the outline is still a
pair of straight tracks framing a conventional turret. The Empire's
[Heavy Armour Division](../art/cards/heavy-armour-division.png) already has
dedicated hull and turret meshes. Its roof and track edges could do more to
separate it from the Iron Column. The [scene](../src/scene.fpr) renders the
Citadel Battalion and Imperial Breaker using their
[parent models](../src/cards.fpr) at 116% scale. Size alone is a weak cue
when the parent is absent.

## First prototypes

![Ring turret and spearhead armour](concepts/ring-and-spear.png)

| Unit | Shape to preserve in silhouette | Detail visible from above |
|---|---|---|
| Combined Arms Battalion | Two crescent track guards around a round turret, daylight between the gun and guards | Broad cobalt arcs and a single gold collar around the turret |
| Heavy Armour Division | Pointed bow and three separated track pods on each side | Scarlet chevron, twin barrels and a narrow amber slit |
| Iron Column | Long, uninterrupted track guards, square nose | Repeated transverse ribs, one gun |

Start with the first pair. The pronounced gap between the Republic's curved
guards and the Empire's pointed prow reads even in the black silhouettes.
Borrow the curves of civic buildings for armour plating. Drop the literal
colonnades, trees and statues on the Republic study. Keep one working
direction for the gun, with a short counterweight at the rear. The river
mockup puts a barrel on both ends, which would make aiming hard to read.

## Reserve variants

![Petal armour and split siege hull](concepts/siege-armour.png)

Give Citadel Battalion overlapping plates on articulated track mounts.
Let them settle outwards during recoil. Give Imperial Breaker a forked
hull with a recessed central weapon and two upright cooling vanes. The
amber strip can brighten as the gun recoils. Keep the existing human
projectile effects. Use the actual firing direction for the movable gun
and the existing destruction pivot for the turret.

## Infantry

![Guard, assault and scout armour studies](concepts/infantry.png)

The Guard's curved transparent shield and the Storm Battalion's stepped
pauldrons and short side cape are stronger identifiers than the chest plate.
Put the faction pattern across the crown and outer shoulders. Give Recon
Section a single raised optic, asymmetrical pack and ochre scarf. The
Empire scout study still mirrors the Republic too closely. Try a flat visor
and two rigid angular mantle panels in place of goggles and a trailing scarf.
Use the existing faction insignias when modelling. The generated marks are
approximations.

### Second playable pass

[Compare six infantry models](../evidence/line-infantry/index.html) from
either side. In the first view each faction faces the camera. Switch to the
rear view to check backpacks, the Guard’s shield and the flow of the capes.
The full-board views use the gameplay camera at 1920 × 1080.

| Card | Identifying details |
| --- | --- |
| Light Infantry (7) | Rounded shoulder plates, broad visor and wrist display |
| Republic Guard (8) | Gold rails, pulsing blue field, central lens and shield insignia |
| Recon Section (9) | Paired goggles, offset monocular, ochre scarf and scoped rifle |
| Ironclad Infantry (25) | Heavy brow, exhausts, squared gun jacket and armoured shoulders |
| Storm Battalion (28) | Three overlapping red shoulder plates and a short side cape |
| Veteran Assault Squad (26) | Flat visor, rigid split mantle and scoped rifle |

The Empire has no scout card. The Veterans use the marksman study as a visual
reference and retain their assault rules. Light Infantry, Storm Battalion
and Veteran Assault Squad each use a single larger figure in place of a
group. The previous models remain in the repository.

The [infantry renderer](../src/lineinfantry.fpr) anchors the legs while
the torso scans and the hands lift the weapon to fire. The crown uses the
original faction emblem. The [mesh generator](../scripts/bake-line.py)
checks horizontal clearance at full scale including the cloth swing. This
check covers a centred stance. It excludes deployment overshoot, knockback
and movement between tiles.

The captures use a fixed turn-seven formation in Slate Gorge at 2640 ms
with columns 2, 3 and 4 occupied. The images are named for the near seat.
The two live HUD captures use an independent match with the same six cards.

### Third playable pass · 25 December 2026

[Compare recruits and specialists](../evidence/corps/index.html). The
formation and lighting match the previous pass. Select a close-up to
compare a miniature with its card illustration. The camera looks at the
far row for the front and close views. The remaining views follow the near
side. The gallery includes separate in-game captures with each HUD layout.

| Republic VI | Southern Empire |
| --- | --- |
| Republic Conscript (4) wears a flared helmet with raised goggles and carries a radio pack. | Conscript Levy (24) wears a scarlet service coat with a strapped bedroll. |
| Field Medic (6) carries a scanner that tilts up during Triage. A medical star marks the helmet and a pair of glowing cylinders flank the pack. | Field Commissar (29) signals with a white glove. A double-sided standard, peaked cap and short sidearm distinguish the officer. |
| Civil Defence Corps (5) deploys behind a portable flood barrier. Its pump and coiled hose are visible from behind. | Grenadier Corps (27) carries a collared launcher, a bandolier of brass rounds and three capped tubes on the back. |

Each card uses one figure. The wall faces down its lane when the rifle
turns. It moves with the unit and has no separate rules or collision.
The Medic uses the same pose system as the rifle troops with a dedicated
scanner animation. Card statistics, abilities and deck contents stay the
same. The earlier models are retained.

### Fourth playable pass · 25 December 2026

[Compare vehicles and artillery](../evidence/motors/index.html) at the
same turn, camera positions and lighting as the third pass. The formation
uses columns 2–4 on both sides of the river. Switch seats for the rear
views, or select an individual vehicle to compare it with the card art.

| Republic VI | Southern Empire |
| --- | --- |
| Mobile Convoy MkII (0) has a split windscreen and a ribbed canvas bed. The load sways independently of the cab and breaks free in the truck blast. | Assault Gun (30) braces a low gun on four splayed legs. The red shoulder plates stay with the feet as the gun tracks a target. |
| Mechanised Infantry (10) rides in an eight-wheel carrier with a rear ramp and a small round autocannon turret. | Iron Column (32) carries twin standards above long ribbed track guards. Its paired guns match the two existing shell paths. |
| Coilgun Battery (12) has a raised induction ring, four supports and a collared barrel. | Railgun Battery (31) carries a pair of open rails on a six-wheel carriage. The amber strips mark the central firing channel. |

Both batteries now launch the shell, flash and trail from the same muzzle
position. The shell lands at the previous target height. The change is
visual only. The original meshes remain in the tree. The native scene
tests cover both seats, recoil, concealment, wreck parts and the convoy's
suspension.

### Fifth playable pass · 25 December 2026

[Compare the Hiveform heavies](../evidence/hive-heavy/index.html). Each
uses a dedicated body at authored scale. Chitin Crusher (90) punches with
two bronze-edged forearms. Roach Master (94) opens its mandibles before
a bite. Its Chitin Plating evolution adds six scutes along the flanks.
Rift Behemoth (96) keeps Roach Master's card illustration and gets its own
asymmetric ridge, illuminated seams and staggered digging claws.

The [generator](../scripts/bake-hive-models.py) retains the original
meshes and checks the new resting geometry against the tile bounds.
The [pose code](../src/unitmodels.fpr) plants the hind legs while
the body breathes and recoils. The gallery uses the same camera clock
for each revision with the three creatures facing Southern Empire
vehicles. The optional local video uses scripted poses at 25 fps.

Rebuild with `python3 scripts/bake-hive-models.py` before running
the native scene checks above.

### Sixth playable pass · 25 December 2026

[Compare the apex units and artillery](../evidence/hive-crown/index.html)
with their original models and the three card illustrations. For the still
comparison the units share a row in Slate Gorge. The normal match and the
scripted sortie put Apex Dragonflier in the rear.

* The Mother (93) flares a ribbed fan behind an ivory mask. Her legs turn
  with her body but stay level as the thorax rocks forward.
* Apex Dragonflier (95) banks along the existing flight path. The two rear
  wings lag behind the front pair. Each membrane, eyespot and vein shares
  the same pivot. The segmented tail swings independently.
* Acid Rain Cluster (91) compresses its amber sacs when it fires.
  Artillery and Acid Rain both use the central funnel for the launch point.

The generator retains the previous meshes and checks the resting geometry
against the tile boundary. The scene tests cover the new poses, concealment,
hit reactions and all four mutation signals on both apex creatures. Normal
rules, targeting costs and damage are unchanged.

### Seventh playable pass · 25 December 2026

[Compare the four Hiveform structures](../evidence/hive-roots/index.html)
in rear slots 1–4. The paired stills use Slate Gorge on turn seven.
The local video follows deployment, idle motion and impact for each
structure with the same camera and clock in both versions.

| Structure | Battlefield cues |
| --- | --- |
| Brood Pool (80) | The previous continuous mantle breathes between forked trees. Ripples expand and contract independently of the bank. |
| Biomass Vat (81) | Six arches enclose a pulsating amber heart. The glow follows actual rear supply production, including extended match delays and sabotage. |
| Mutator Structure (82) | A bright cleft separates two uneven spires. The leaf fans tilt in opposite directions. |
| Brood Genetic Splicer (83) | Six hooked arms stretch fine strands above the central sac. The hooks and strands share a transform so the ends remain attached. |

The [generator](../scripts/bake-hive-models.py) retains the old meshes.
The structures face down their lanes while the living parts move above
the roots. All four abilities remain passive. No rules or deck changes
are needed.

### Eighth playable pass · 25 December 2026

[Compare the Hiveform packs](../evidence/hive-pack/index.html) in the
first four forward slots. The camera and clock match across revisions.
The local animation comparison includes deployment, idle movement, an
ordinary attack and a hit. The labels and game rules still treat each
pack as one unit.

| Card | Battlefield cues |
| --- | --- |
| Swarmlings (84) | Four narrow runners with flared shoulder spurs and staggered leaps. |
| Roach Brood (85) | Three low copper shells, long antennae and short lunges. |
| Acid Spitters (86) | Two tall throats with bright cheek sacs. The projectile leaves the leader's mouth. |
| Ravager Pack (89) | Three teal hunters with curved ivory blades. Eye and flank markings warm with the existing friendly loss bonus. |

The [generator](../scripts/bake-hive-models.py) retains the original
groups and builds one mesh per species and material. The [renderer](../src/unitmodels.fpr)
places each animal separately. Local offsets rotate with the leader.
Forearms and blades share a transform. When adjusting the Spitter's jaw,
keep the launch position in `spitOrigin` in sync with the lead animal.

### Ninth playable pass · 25 December 2026

[Compare the final three Hiveform models](../evidence/hive-last/index.html)
from both player perspectives. The three creatures on each tile share
one card and one health bar. The local silent clip shows idle motion,
an attack and a hit reaction for each card. The stills use a single
rank for comparison. The sortie starts in the rear row.

| Card | Battlefield cues |
| --- | --- |
| Burrower Cluster (87) | Nested rings of teeth rotate around the mouth as the plated body rises from the soil. |
| Locust Wing (92) | One large flier and two escorts beat their amber wings at staggered intervals. |
| Synaptic Cluster (88) | Root arches hold up a luminous canopy. The petals spread around an amber core while filaments sway above it. |

The original meshes remain in the [generator](../scripts/bake-hive-models.py).
The [specialistPose function](../src/unitmodels.fpr) uses the existing
sortie path and rotates the escort offsets with the flight heading.
The tests in [armour.fpr](../tests/armour.fpr) check the material groups,
formation counts, concealment and motion on the game rendering path.

### Tenth playable pass · 25 December 2026

[Compare the four Network heavies](../evidence/net-heavy/index.html) on
Slate Gorge. Both versions use the same formation and clock. The local
silent clip shows deployment, an idle scan, a shot and a hit reaction.

| Card | Battlefield cues |
| --- | --- |
| Secondary Sequence Mechatron (50) | Broad ivory shoulder guards, recessed amber eye and cyan exhaust vents. |
| Calibrated Response Automaton (51) | Long scanning sensor bar, narrow legs and an open hand holding a cyan sphere. |
| The Remainder (55) | Swept shoulder fins, a forward optic and an oversized right claw. |
| Siege Mainframe (56) | Four braced legs and two vented dorsal rails that slide back in sequence. The card keeps its parent illustration. |

The [generator](../scripts/bake-network.py) builds five moving groups per
chassis. Keep the cyan socket on the chest aligned with the firing origin
in [walkers.fpr](../src/walkers.fpr). Both the charge and the beam follow
the same recoil. The rails on the reserve move with that discharge.
The [scene tests](../tests/armour.fpr) check both seats, diagonal aim,
concealment, moving parts and the detached sensor head.

### Eleventh playable pass · 25 December 2026

[Compare the Network specialists](../evidence/net-special/index.html) against
the same Slate Gorge backdrop. The formation stills place the Wing in line
with the ground units. In the local silent clip it launches from a rear slot
and the camera follows the sortie. The artillery target is in the rear row.

| Card | Battlefield cues |
| --- | --- |
| Distributed Fire Platform (52) | Four braced legs, a rotating disc with paired fins and a recoiling amber lens. |
| Continuous Surveillance Wing (53) | Tapered ivory edges, inset cyan strips, a recessed amber eye and twin streaks along the flight path. |
| Central Consensus Node (54) | Opposing crystal halves open around a bright core. Moving lights follow four sagging links to the pylons. |
| Sequential Retention Corps (48) | A rotating amber halo above a quadruped lifting a striped cargo pod. |

Keep the laser sockets in [specialists.fpr](../src/specialists.fpr)
aligned with the [baked geometry](../scripts/bake-specialists.py).
The artillery disc recoils separately from its base. Its wreck reuses
those same parts. The wing's emitter follows pitch and heading during
the banking turn. The crystal's centre follows the shared hover clock.

### Twelfth playable pass · 25 December 2026

[Compare the Network infantry](../evidence/net-line/index.html) from
either side of the board. The local silent clip shows each formation
deploying, scanning, firing across the river and reacting to an impact.

| Card | Battlefield cues |
| --- | --- |
| Primary Sequence Infantry (46) | Two sentries with exposed hands, staggered sensor scans and alternating steps. |
| Terminal Compliance Squad (47) | Three machines in a wedge. The amber batons rise in sequence during an attack. |
| Deterministic Advance Unit (49) | A single long-legged strider with an extended optic and linked amber foot markers. |

The [mesh generator](../scripts/bake-network-line.py) sets each leg's
pivot at the hip and each arm's pivot at the shoulder. The [formation
renderer](../src/networkline.fpr) places the beam on the leader's eye
using the same bearing and recoil as the body. Each group is still a
single card with one attack and one health bar.

### Thirteenth playable pass · 25 December 2026

[Compare the drone formations](../evidence/net-drones/index.html) at
battlefield scale from either seat. The silent preview shows deployment,
idle flight, firing and hit reactions.

| Card | Battlefield cues |
| --- | --- |
| Persistent Drone Fleet (44) | A twin-finned leader with a spike underneath. Two smaller escorts bank independently and spread as the leader fires. |
| Cascading Probe Lattice (45) | Five spinning diamonds form a shallow V. Pulses travel along four cyan links toward the central sensor. |

The [mesh generator](../scripts/bake-network-drones.py) separates the
armour and lit surfaces. The [renderer](../src/networkdrones.fpr)
samples the lead sensor's height and recoil at the same instant for the
model and its laser. The escorts share the lead unit's health and attack.

### Fourteenth playable pass · 25 December 2026

[Compare the four logistics units](../evidence/net-logistics/index.html)
from either seat. The silent clip pairs the previous and current models
at the same camera position and time. These are support cards with zero
attack, so the clip shows deployment, work and recovery from a hit.

| Card | Battlefield cues |
| --- | --- |
| Terminal Supply Relay (40) | A ribbed dish with an amber receiver sweeps above two cargo pods. |
| Distributed Repair Convoy (41) | A six-wheel workshop carries a jointed crane with a lit tool head. |
| Standing Allocation Corps (42) | A single amber-eyed handler turns with a striped crate between its grippers. |
| Deterministic Maintenance Relay (43) | A segmented ring rises and turns over a column flanked by service arms. |

The [generator](../scripts/bake-network-logistics.py) separates each
machine into a base and an upper assembly. The [renderer](../src/networklogistics.fpr)
keeps their bearing aligned as the unit lands and recoils. Neither the
crate nor the repair tools change supply or healing rules.

### Headquarters · 25 December 2026

[Compare the original buildings, new enemy entrances and friendly rear views](../evidence/hq-study/comparison.png).
[View all four mirror matches at battlefield scale](../evidence/hq-study/battlefields.png).
The perimeter glow uses the same seat colours as units. HCP and NER keep
their previous buildings. An HQ at zero health loses its glow.

| Faction | Details visible from the board |
| --- | --- |
| Republic VI | Brass ribs over a navy dome, sandstone cornices and cyan glazing on both sides of the hall. |
| Southern Empire | A crimson observation tower over the motor pool, with paired antennae and amber slit windows in the barracks. |
| Automaton Network | White ceramic chimney collars, amber furnace cores and an illuminated service bay behind the moving line. |
| Hiveform | Curved ivory ribs enclose the pool. A line of amber nodes rises and falls with the teal mantle. |

The [mesh generator](../scripts/bake-hq-details.py) groups fixed details
by material. The [building renderer](../src/headquarters.fpr) scales
them with the roof through [heavy damage](../evidence/hq-study/damage.png).
The ownership glow stays at ground level beneath the targeting outline.

### Fifteenth playable pass · Human Continuity Project · 25 December 2026

[Compare four heavies, both sanctuary views and the damaged HQ](../evidence/hcp/index.html).
The local silent clip shows deployment, gravity waves and hit reactions,
followed by the sanctuary. The [matched battlefield view](../evidence/hcp/after-opponent.png)
shows the same lineup on both sides.

| Card | Distinguishing feature |
| --- | --- |
| Assault Seraph (70) | Prone pilot with a forward palm and three swept vanes on each side |
| Assault Dominion (71) | A domed chapel with lit windows riding a four-legged chassis |
| Eternal Archangel (75) | Standing armour, radial wing blades and a halo that contracts during Smite |
| Throne of Dawn (77) | Seated figure, twin sceptres and a rotating sun wheel on a floating dais |

The [Throne of Dawn illustration](../art/cards/throne-of-dawn.png) shows the seated regent and sun wheel. The [mesh generator](../scripts/bake-hcp.sol)
gives the reserve a separate model. The [renderer](../src/hcp.fpr) also
reuses the Seraph wings and Dominion chapel as debris. The old meshes
remain in the tree. The [sanctuary](../src/headquarters.fpr) now has
a gold-edged crescent, orbiting crystals and a rear gallery. Its windows
dim and the crystals stop moving at heavy damage.

### Sixteenth playable pass · HCP specialists · 25 December 2026

[Compare the four specialists](../evidence/hcp2/index.html) at matching
angles or [see the mirror match](../evidence/hcp2/after-opponent.png).
The local clip follows the Wing through its attack run. It shows the Pylon
under fire because the Pylon has no attack of its own.

| Card | How to read it from above |
| --- | --- |
| Holy Reckoning (72) | A square rotating sight surrounds a vertical bore on a stepped base. The sight separates on destruction. |
| Celestial Interdiction Wing (73) | Forward-curving tips frame the canopy. Twin violet engines and the wings bank with the hull. |
| The Revelator (74) | Two lights float above open hands. A violet visor and segmented collar stand out against the pleated robe. |
| Forcefield Pylon (76) | Three buttresses surround a suspended prism. Its field drops when the Pylon goes offline. |

The [Forcefield Pylon illustration](../art/cards/forcefield-pylon.png) shows the same three arched supports and suspended crystal as the battlefield model. Its local glow indicates force-point generation eligibility.
It does not imply area protection or change any combat rules.

## Seventeenth playable pass, HCP infantry

[Compare four infantry models](../evidence/hcp3/index.html) from both seats.
At battlefield distance, the carried item and the cut of the cloak distinguish
these four figures even when the ownership rings are hidden.

| Card | Silhouette and movement |
| --- | --- |
| Strike Acolytes (64) | A broad white hood and split trailing mantle frame the raised casting hand. |
| Sword Wardens (65) | A topknot and layered shoulder plates sit behind a forked blade that cuts diagonally. |
| Glorious Vanguard (66) | A violet cape opens behind a gold-edged kite shield that turns into the attack. |
| Preservation Order (67) | The hooded keeper raises a green, gold-framed vessel with both hands. |

The hands and equipment share one pivot so the grips stay together through a
swing or hit. The green light identifies the vessel and has no gameplay effect.

## Eighteenth playable pass, HCP front line and support

[Compare the final six HCP models](../evidence/hcp4/index.html) against the
previous silhouettes and their card illustrations. The preview places the
same two combatants and four support cards on each side.

| Card | What to look for |
| --- | --- |
| Seraphic Cohort (68) | Both arms trail behind the gliding figure. Five feathers on each wing fan out on the attack. The unit still counts as a ground target. |
| Sanctuary Guard (69) | A closed helm and purple mantle frame the long gold spear. The Guard lowers the point to strike. |
| The Anointing (60) | A sculpted head turns beneath a gold spout while the frame stays planted. |
| Ministry of Sanctuary (61) | A ribbed barrel vault spans the moving gate. The door closes when the facility goes offline. |
| Radiant Almoners (62) | A hooded figure raises an amber offering in both hands for Mend. |
| The Sustaining (63) | Six buttresses surround two green terraces. The skylight turns beneath the dome. |

The three buildings dim when offline or outside the rear row. The garden
dome is a visual cue for an active facility and grants no protection.
All eighteen HCP cards now have dedicated battlefield models. The older
meshes remain available in the tree.

## Nineteenth playable pass, Northeastern Reconnaissance

[Compare the first four scouts and the outpost](../evidence/ner1/index.html).
The same violet panels, amber markings and cyan optics appear on both sides.
Blue and red ground lighting identifies ownership. Unit labels are hidden
in the close-ups and retained in the two live HUD captures.

| Model | Read at play distance |
| --- | --- |
| Spotter Team (103) | A flared hood and twin blue lenses separate the observer from the radio operator with paired aerials. |
| Recon Drone (104) | The broad swept wing, marked tips and large forward camera bank together during Scan. |
| Ghost Sniper (105) | A scalloped white mantle, bipod and luminous scope follow the rifle recoil. |
| Analyst Jack (106) | The tall collar frames a wide console with rising cyan terrain contours. |
| Headquarters | Armored shoulders surround a marked entrance. The five dish drives stall under heavy damage while the satellite and patrol drone continue moving. |

The [field kit generator](../scripts/bake-scouts.sol) uses the original crew
pivots. The older aircraft remains in the NER mesh library. The outpost
retains its moving equipment and gains a separate layer of fixed fittings
that follows the damaged building height.

## Twentieth playable pass, NER specialists and Covert Relay

[Compare the next four NER models](../evidence/ner2/index.html) with their
illustrations. The preview uses matching clocks, lighting and camera paths.
The close-ups hide unit labels. Both live HUD captures retain them.

| Card | What to watch |
| --- | --- |
| EMP Lancers (107) | A windblown cowl and bright induction coils frame the palm. Disable emits a pair of concentric rings. |
| Saboteur (108) | The operator lifts a rotating cyan key during Cut supply. The case stays planted through the gesture. |
| Signal Jammer (109) | Five blade antennas fan out above the visor. The signal trace rises from the tablet during Jam. |
| Covert Relay (110) | Amber braces flank the split roof. The receiver parks and its lights dim when disabled. |

The Relay uses the existing support eligibility check for the receiver.
Jam alone leaves its supply income intact. Sabotage stops production.
The preview applies Jam shortly before impact so the two states can be compared.

## Twenty-first playable pass, NER concealment and fire support

[Compare cards 111–114](../evidence/ner3/index.html) at the same instant on Slate Gorge. The Dummy Emplacement breaks up into cyan fragments around a physical tripod. The projection follows the same visibility rules as the model. Shade Operatives wear violet hoods and amber masks under a veil that fades as they shoot. Ghost Marksmen use cyan helmet optics and long, gold-banded suppressors to give the two pairs different silhouettes from above.

The Pulse Battery shows charge along its fork. The barrel recoils along its aim while the outriggers stay planted. Horizon Bastion retains the moving fork and adds two planted radar towers with violet armour and cyan optics. These changes leave game rules and card values intact.

## Twenty-second playable pass, NER aviation and installations

[Compare cards 115–118](../evidence/ner4/index.html) from both seats on Slate Gorge. The Courier Wing keeps the rotors visible through violet intake rings. Its swept fins and compass insignia bank with the fuselage. Signals Intercept carries its feed, braces and illuminated ring on the dish pivot so the bunker remains still.

Dead Drop uses a bright diamond under the stone lid and floating strips on the data stack. ECM Mast projects thin arcs above its buttresses to keep the board visible. Jamming the mast cuts the arcs and rising rings until service returns. The physical spire stays visible.

This completes the 16 NER catalogue models and their outpost. The [reserve portrait](../art/cards/horizon-bastion.png) shows its paired radar towers. The original meshes remain available. The game rules are unchanged.

## Check at play size

Compare the old and proposed models at 1080p with the default camera and
both HUDs, including the far row on the darkest terrain. Cover the insignia
and check whether the faction, role and direction are still clear. Swap
player colours and check again. Keep track guards, capes and gun recoil
inside one tile, leave room for targeting rings and scrap markers, and
verify that adjacent silhouettes stay separate during movement and hits.
