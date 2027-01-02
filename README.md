# Terra II

The original Terra II positional card game in a resizable 1920×1080 QOS Portable 3D window, including its embedded unit meshes.

[Balance results and instructions for playing the same deal with both HP variants](docs/BALANCE-CURVE.md).

[Train the attack-target model with Sol or native CPU workers](training/README.md) or [review the full-action policy, search and self-play results](docs/2026-12-01-FULL-POLICY-RESULTS.md).

On the title screen, press **1** for **Standard** (the default), **2** for **Trained**, or **3** for **Search**, then press **Enter**. Standard uses the original faction decks and existing enemy AI. Trained gives both sides their revised faction decks and uses the opponent trained on those lists. Search uses the trained decks, plays out this turn and the opposing reply, and scores the resulting positions with the 50,000-game card-memory network. Continuing a saved match restores its difficulty. [Level 2 deck lists and training results](docs/2026-12-03-AI-PLAYTEST-DECKS.md)

**[Doctrine](docs/2026-12-13-FACTION-DOCTRINE-TRIAL.md) is the default ruleset.** Press **D** on the title screen to switch both sides to **Classic**, or press it again to return to Doctrine. **C** shows the cards for the selected rules. Saved matches keep their original rules.

Press **E** on the title screen to cycle match length independently of difficulty, then **Enter** to play. Both sides use the selected rules. ENV increases as units are destroyed. At the first threshold, soft units take damage at the end of their side’s turn. At the second, all units do.

| Match length | Starting HQ HP | Extra HP per unit | ENV damages soft units | ENV damages all units |
| --- | ---: | ---: | ---: | ---: |
| Standard (default) | 22 | 0 | 8 | 16 |
| Extended I | 30 | +2 | 12 | 20 |
| Extended II | 40 | +4 | 16 | 24 |
| Extended III | 50 | +6 | 20 | 28 |

The second player receives one extra supply on their first turn. After a match, press **R** to play the other side of the same deal. Both factions keep their original shuffled decks and the opening faction still moves first. **Enter** deals a new game. The recap shows each side’s first combat hit on the enemy HQ, gross supply generated before drain, and first voluntary action by a five-supply combat unit. Older saves resume with partial recap totals. [Opening balance study](docs/2026-12-01-OPENINGS-AND-CARD-USAGE.md) · [Which legal cards the AI passes over](docs/2026-12-01-SECOND-SEAT-AND-PASSED-CARDS.md)

Press **A** with a ready rear strike aircraft to fly a sortie against either row.
AA batteries intercept in their own and adjacent target columns. Use **O** on revealed rear artillery for counter-fire, or advance to charge and bombard.
[Flight and reaction rules](docs/RULES.md#artillery-and-air-roster) · [Matched results](docs/2026-12-12-AIR-REWORK-II-RESULTS.md) · [Original proposal](docs/2026-12-12-AIR-REWORK-II-AND-OVERWATCH-EXPANSION-PROPOSAL.md)

## The Recreators (experimental)

Select the seventh faction with the title arrows. Select a ready unit and press **E**.
Choose a highlighted target with the arrows and press **Enter**. For Hoist or Reassemble,
choose the destination next. Ram uses left/right after choosing the defender.
Calibrate can cross to the other side with up/down. Refit targets its own unit.
Scrap remains on tiles with logistics off. Other factions still need logistics to recover it.

All 20 cards use their own illustrations in the hand and inspection panel.
Run `python3 scripts/bake-card-plates.py` with Pillow installed to rebuild
the embedded plates from `art/cards/`. Recreator guns use Republic-style
tracers, shells and muzzle flashes alongside the [mechanical cues](models/ambience/README.md#recreators).

[Rules and card list](docs/2026-12-31-RECREATORS-FACTION-PROPOSAL.md) · [Trial results](evidence/recreators/README.md) · [Verb policy](docs/2027-01-02-RECREATOR-VERB-POLICY.md) · [Reassemble and Ram](docs/2027-01-02-REASSEMBLE-AND-RAM.md)

## Install and run

Requires QOS Portable SDK 0.9.8 and FP-RISC 0.24.0, the versions `qos.toml` pins and the release notes name. Tested on macOS ARM64.

```sh
brew install hyperswine/tap/fprmeta hyperswine/tap/qosmeta
fprmeta install 0.24.0  # provides fpr and sol
qosmeta install 0.9.8
git clone https://github.com/hyperswine/terra-ii.git
cd terra-ii
sol project.sol run
```

The Sol launcher uses the installed `qos` command for both build and play. Run `qos --version` in this checkout to check the selected SDK. Every push and pull request runs the QOS Portable build and the headless game test on GitHub ([workflow](.github/workflows/ci.yml)).


Enter starts/continues a game. Arrow keys move the cursor; Enter picks/confirms; Space ends the turn. E activates the highlighted or selected friendly unit’s ability. For targeted abilities, aim with the arrows and confirm with Enter. Select a friendly unit, press G, use the arrows to choose a highlighted neighbour, then press Enter to move or swap. Each participating unit spends 1 MP. Vehicles refresh to 2 MP per turn and other units to 1. A attacks, O overwatches, R spends 1 MP to recall a face-up rear unit to hand, V advances, C charges and F fires artillery. Select a ready rear-row ground combat or artillery unit and press B to reveal it or set it face down. Flipping spends its action for the turn and costs no supply or MP. A unit set face down arms at the start of its owner’s next turn. New matches shuffle Blackpine, Rustfall and Slate Gorge. Resuming keeps the same battlefield. The [soundtrack](models/music/README.md) shuffles five shared tracks plus the themes of the factions in battle. Either side qualifies, and mirror matches include the theme once. M toggles music. Escape cancels/pauses; P captures a frame; Q quits.

**HUD layout.** Press H on the title screen or during play to switch between [Split corners](evidence/hud-studies/board-split.png) (default) and [Left rail](evidence/hud-studies/board-left.png). You can also pause with Esc, highlight HUD and press Enter. The profile remembers your choice across saves and new matches.

**Neutral raids.** When [Scavengers, Raiders or Brutes](evidence/neutral-mobs.jpg) appear, the inspection panel shows [their card](evidence/neutral-raid-cards.png), the affected side and the column for 2.6 seconds. Move the cursor to return to inspection immediately. Play continues throughout the reveal. The [three creature models](evidence/neutral-models.jpg) turn toward the lane they raid. Scavengers bite, Raiders swipe with alternating claws and Brutes thrust their horns.

[Battlefield rework report](docs/2026-12-25-BATTLEFIELD-REWORK.md) · A blue glow marks friendly HQs and units. Red marks the enemy. [Compare the four redesigned HQs](evidence/hq-study/comparison.png) to see how Republic VI, Southern Empire, Automaton Network and Hiveform keep their own materials on either side. Smoke, fire and structural collapse show the three damage stages. [Compare intact and heavily damaged HQs](evidence/hq-study/damage.png).

Units track their targets, settle back into faction-specific idle poses, and show wear as they lose health. The Eternal Archangel tilts its halo as Smite charges. [Watch a tank aim and the Archangel cast Smite](evidence/battlefield-motion.gif).

Infantry stagger back on impact and take a second step to recover. Destroyed armour throws its turret into a tumbling arc. Trucks erupt in a wider fireball and shed their canopy or equipment. [Watch one Smite hit all three](evidence/vehicle-destruction.gif).

Republic VI and Southern Empire infantry now wear the same faction colours as their heavy armour. The Republic Guard carries a curved energy shield, Recon Section wears an ochre scarf, and Storm Battalion has stepped red shoulders and a side cape. Compare [six vehicles and artillery pieces](evidence/motors/index.html), [six recruits and specialists](evidence/corps/index.html), [six line infantry models](evidence/line-infantry/index.html) and [four tanks and heavy reserves](evidence/armour-valley/index.html) from either seat. The [earlier battlefield study](evidence/unit-detail-comparison.png) shows the previous models.

[Compare the HCP specialists](evidence/hcp2/index.html). The battery has a rotating square sight, the Wing has forward-curving tips, and the Revelator carries two lights. The Pylon projects a violet field while online in the rear row.

[Compare the HCP infantry](evidence/hcp3/index.html). Look for the Acolytes’ casting hand, the Wardens’ split blade, the Vanguard’s kite shield and the Order’s green reliquary.

[Compare the last six HCP models](evidence/hcp4/index.html). The Cohort glides beside a spear-bearing Guard. Behind them are a ceremonial font, a vaulted Ministry, a hooded Almoner and a domed garden.

[Compare the NER headquarters and first four scouts](evidence/ner1/index.html). The bunker and field kit share violet armor, amber markings and cyan optics. Blue and red ground lighting identifies the owner.

[Compare the NER specialists and Covert Relay](evidence/ner2/index.html). Look for the Lancer’s induction coils, the Saboteur’s cyan key, the Jammer’s blade antennas and the Relay’s split roof.

[Compare the NER decoy, Shades, Pulse Battery and Ghost Marksmen](evidence/ner3/index.html). Look for the flickering projection, violet hoods, sliding fork and long rifles.

[Compare Courier Wing, Signals Intercept, Dead Drop and ECM Mast](evidence/ner4/index.html). The final NER group covers the twin fans, rotating dish, concealed data vault and interference field.

[Compare the first Human Continuity Project models and HQ](evidence/hcp/index.html). The Seraph flies low, the Dominion walks on four legs, the Archangel spreads six blades and the Throne of Dawn carries a rotating sun wheel.

[Compare the four Automaton logistics units](evidence/net-logistics/index.html). The Supply Relay scans the horizon, the repair truck swings its crane, the handler turns with a crate and the maintenance tower rotates its service ring.

[Compare the Automaton drones](evidence/net-drones/index.html). The Fleet banks in a group of three. The Lattice passes light between five spinning probes.

[Compare the Automaton infantry](evidence/net-line/index.html). A pair of sentries, a three-machine baton formation and a lone strider share the same amber sensor design.

[Compare the four Automaton specialists](evidence/net-special/index.html). The artillery disc, surveillance wing, linked crystal and cargo handler each have their own moving parts.

[Compare the four Automaton heavies](evidence/net-heavy/index.html). The Network walkers share a cyan chest emitter. Siege Mainframe has its own four-legged chassis and twin rails.

[Compare the last three Hiveform models](evidence/hive-last/index.html). Burrowers spin their jaws, Locusts bank in formation and Synaptic Clusters spread their luminous petals.

[Compare the Hiveform packs](evidence/hive-pack/index.html). Individual runners, armoured roaches, spitters and scythe-bearing Ravagers move on separate clocks within each tile. Ravagers glow warmer after friendly losses.

[Compare the four Hiveform structures](evidence/hive-roots/index.html). The Brood Pool breathes between dead trees, the Biomass Vat brightens when it earns extra supply, the Mutator fans out its leaves and the Genetic Splicer stretches luminous threads between its hooks.

[Compare The Mother, Apex Dragonflier and Acid Rain Cluster](evidence/hive-crown/index.html) against their previous models and card illustrations. The Dragonflier banks on its return flight, and the Cluster fires from its central funnel.

Hiveform heavies have distinct silhouettes and attacks. [Compare the three creatures](evidence/hive-heavy/index.html) from the front, behind or at play size. Roach Master grows extra side plates with Chitin Plating. Rift Behemoth has its own volcanic ridge and staggered claw strike.

Nine infantry squads now wear fitted torso armour over tapered bodies, with raised harnesses, boots, pouches and linked ammunition. [Compare the original squads (top) with the updated field kit (bottom)](evidence/infantry-field-kit.png).

Combat cues follow the acting unit across both armies. Listen for Republic radio chirps, the Empire’s falling brass rasp, the Network’s electronic pulses and the Human Continuity Project’s metallic fifth. In the sampler each faction attacks once, then uses an ability. [Play the four factions in order](evidence/faction-combat-audio.mp3).

Thirteen infantry squads have bent arms and gloved hands in a two-handed ready pose. [Compare the battlefield models before and after](evidence/infantry-arms.png).

Listen for a quiet radio check from Republic VI, a bellows and vent from Southern Empire, and paired relay ticks from Automaton Network. The sampler plays each idle, then its attack and ability at their in-game levels. [Listen to the faction idles](evidence/faction-idles.mp3).

Trucks and tanks have distinct low idles. Human Continuity Project units ring with a metallic fifth, while the river runs even on an empty board. Press M during a match to hear the battlefield with the soundtrack muted. [Listen to the Recreators’ gears](evidence/recreators/gears.mp3) · [NeoMusic sources](models/ambience/README.md).


Card texts, the Unsupplied rule and a mulligan remain outside this version.

### Logistics

New matches start with logistics on. Press **L** on the faction screen to
turn it off or on for a new match. With a save waiting, **Enter** continues
its original rules. **N** starts a fresh deal using the logistics choice
shown for new games, even when the save predates logistics. Changing the
selection leaves Continue, as with other match options. Both sides use the same rules. With no selection, **L** during your turn
draws one card for 2 supply plus your hand size, once per turn. You need
space in hand and a card in the deck. The HUD shows the price, supply
you can keep and total scrap. Online depots raise the carryover limit.
Destroying a marked logistics target awards its printed capture value.

Heavy wrecks leave brass markers on their tile. Select a ready Engineering
Corps or Salvage Crew and press **J**. Pick a highlighted pile with the
arrows and press **Enter** to spend one scrap, or **Esc** to cancel.
Crews reach their column and its neighbours on either friendly row.
Engineers repair up to 2 HP on a damaged vehicle in the pile's column,
preferring its tile. Salvage Crew gains 1 supply instead.

## Native build (no QOS)

```sh
sol project.sol build native   # build/terra2, a plain executable
sol project.sol run native
sol project.sol run native --no-build  # replay the last build without compiling source edits
```

The same sources build without QOS through the runner and host code vendored in [native/](native/README.md) (copies from the qos repository, refreshed with `sol project.sol sync-native QOS_CHECKOUT`; a proper package is the intention). Needs `fpr`, a C compiler and GLFW. Saves go to `data/terra2-native`. Tested on macOS ARM64.

## Match replays and decision review

Play normally. The victory or defeat screen shows how often your moves differed
from the reviewer. Use **Left / Right** to browse those decisions in order.
Level 1 and 2 games use the Level 2 reviewer. Level 3 games use the two-turn
Level 3 search with the player's own card memory. A different recommendation
shows another line of play.

With storage enabled, the game automatically appends both sides' orders, turn
starts, the starting position and the final result to `terra2/replays-v1`.
Continue restores the review at the saved checkpoint. New recordings begin
with this version, including when continuing an older save. Without a disk the
recap is available for the current session.

Run these commands from the Terra II directory to inspect your recordings.

```sh
python3 training/human_replays.py list
python3 training/human_replays.py watch 1
python3 training/human_replays.py verify 1
python3 training/human_replays.py export human-decisions.jsonl
```

`watch` prints the recorded moves. `verify` builds a small FP-RISC player,
executes those orders through the game rules and compares player observations
and the final HQs/result. Use `--file PATH` before the command for a different
native journal or the plain text returned by QOS `Game.replay`. The native
default is `data/terra2-native/terra2/replays-v1`.

Games edited through the developer console can be replayed and are excluded
from training exports. Export writes one JSON line per human decision from
completed games, including choices where you agreed with the reviewer. Each row contains the public integer observation used by
`training/fullimitation.py` (divide by 16 for that encoder), visible card
memory, legal actions, the player's choice, the reviewer's choice/level,
difficulty, match length setting, first seat and match result from the player's
perspective. Actions use the six integers in `src/fullfeatures.fpr`.
The private starting deal stays in the replay file. Group train/test splits
by game. A win or loss labels the whole match. To compare two moves, replay
both from the same position on matched seeds.

## Test

![Game captured by the Sol test harness](evidence/game.png)

The tests use `sol/lib/fifo` and `sol/lib/qos` from FP-RISC commit `8bf3d011` or later. With a matching Sol installation, run `sol project.sol test`. With an FP-RISC source checkout alongside Terra II, run the same checks directly:

```sh
qos build
FPR_HOME="$(cd ../fprisc && pwd)" ../fprisc/fpr sol tests/check.sol
```

The Sol GUI harness captures the original title and game screens, sends cursor/card/end-turn input, checks changed frames, and verifies a clean quit. It runs against a fresh temporary disk; screenshots and JSON results are retained under `evidence/`.

Builds can take several minutes for the larger applications. Build/test commands have explicit deadlines and return a failure when a child process fails. Generated binaries, caches, data, keys and raw logs are excluded from Git.

## Build tools

`qos.toml` (manifest 2, `kind = "app"`) describes the game. `qos build` compiles it with the SDK's own compiler, prelude and modules, links the SDK's private app-side platform files and the FP-RISC runtime that matches that compiler, checks a second link displaced by 256 MiB, and writes `build/terra-ii.qa`. `qos run` creates `data/terra-ii.disk` if needed and starts the SDK's `qosp-gl`. The project carries no copy of QOS's platform code and no build scripts; `sol project.sol build | run | test` only sequences those commands and the Sol test harness.

This game is large, so `qos.toml` sets `optimize = "checks-only"` and `compiler-memory-mb = 4096`. The compiler's heap is bounded at 4 GiB and its optional specialisation, inlining, reuse, vector and receive-turn optimisations are off. Type, safety and linearity checks stay on. The built archive records both settings.

The SDK's `qos` command needs Python 3.11+, Clang and lld. macOS `sips` exports test PNGs; a shell and standard utilities provide FIFO and descriptor plumbing for the tests.

## Source layout

`src/terra2.fpr` is the entry: the elm four (`init`, `update`, `subs`, `view`), the 40 ms tick and `run`/`main`. The rest of the game is beside it, one module per concern:

| module | what lives there |
| --- | --- |
| `src/prelude.fpr` | index math, list surgery, the LCG |
| `src/motion.fpr` | easing, integer trig, the clock's waves |
| `src/cards.fpr` | the two factions and what a card is |
| `src/board.fpr` | units, sides, supply, the walker's milli geometry |
| `src/palette.fpr` | every colour, named once |
| `src/model.fpr` | screens, selection, queued actions, the animation in flight |
| `src/rules.fpr` | validation, effects, the phases of a turn |
| `src/actions.fpr` | a queued action's animation, and the clock that plays it |
| `src/actionpolicy.fpr`, `src/fullactions.fpr`, `src/policy.fpr` | trained enemy policy, legal actions and public observations |
| `src/ai.fpr` | tactical hints and the historical training opponent |
| `src/save.fpr` | the profile and the live game on the disk |
| `src/scene.fpr` | the 3D board the walker draws |
| `src/ui.fpr` | the scene2d layer over it |
| `src/terminal.fpr` | the model as a data console |
| `src/input.fpr` | keys, the selection state machine, the lifecycle |

## Source and license

Extracted from [hyperswine/qos](https://github.com/hyperswine/qos/tree/7b5f9c122ada1fe429a865a0a48fdd59d2aa1e2f) at `7b5f9c122ada1fe429a865a0a48fdd59d2aa1e2f`. See [ORIGIN.md](ORIGIN.md) for the source map and local changes, and [LICENSE](LICENSE) for the upstream MIT license. No existing application data, private credentials, deployed host configuration or original source checkout is required.

## Rules and design

[docs/RULES.md](docs/RULES.md) describes the rules as the code plays them, what looks settled, and the open questions (deck size, zones, supply, factions, names). The design aggregation and dated documents in `docs/` are source material and history.

## Architecture proposal

[Migration to pure game MVU](docs/2026-11-12-GAME-MVU.md)

## Scripting

Scripts around this project (build, test, release and other tooling) are written in [Sol](https://github.com/hyperswine/fprisc), the scripting language of the FP-RISC toolchain, and run with `sol script.sol`. Write new scripts in Sol only: no new Bash or Python scripts. Bash and Python scripts already here stay until they are ported. This is about tooling scripts, not programs written in those languages.
