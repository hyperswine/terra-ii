# Terra II release notes

## Unreleased

- **Recreator verbs as data.** Each card's verb is declared in one table
  and the rules no longer compare card ids. Play is unchanged: 192 study
  games printed the same lines before and after. The AI now hoists a fighter
  to a tile where it has a target, presses a unit it is about to lose, and
  rams cover aside for a second attacker. Hoist and Press are used more
  often; the Recreators' win rate is unchanged (186 of 384 before and after).
  [Results](docs/2027-01-02-RECREATOR-VERB-POLICY.md)
- **Reserve costs.** Citadel Battalion costs 8 (was 6), Siege Mainframe 4
  (was 6), Throne of Dawn 4 (was 5) and Rift Behemoth 3 (was 4). In the original
  Level 2 validation without logistics, factions deployed their reserve in
  65% to 83% of sides. Automaton Network managed 41% before. On fresh deals with logistics on, the
  range was 53% to 79%. Reserves remain optional.
- **Logistics on by default.** A new match starts with requisition,
  capture, depot storage and scrap. **L** on the faction screen turns them
  off. Continue keeps saved rules. New Game uses the session choice even
  when an older save is waiting. Reserves and logistics light up independently.
- **Logistics decisions.** Paired trials kept the requisition price, the
  once-a-turn cap, immediate uncapped capture and scrap without decay. In
  a logistics match Levels 1 and 2 and the Level 3 search prior value
  captures more highly. Logistics no longer enables weather scoring when
  Weather AI is off.
- See the
  [30 December trials](docs/2026-12-30-LOGISTICS-AND-RESERVES-TRIALS.md).
- **Less to copy each frame.** The desktop game held a hand's card faces
  three times in the state the runner copies every few frames. It holds
  them once now: 7.2 MB instead of 16.0 MB with six cards in hand
  (`tests/perf/statesize.fpr`). What is drawn is unchanged.
- **Level 3 on two cores.** The search scores its two sampled worlds on two
  cores where the machine has them, and chooses the same actions: 2.15 ms a
  decision instead of 3.80 ms on an M4 (`tests/perf/searchshare.fpr`). The
  native build now has two harts.
- **Small parallel studies.** Eleven balance drivers and the computed
  league policies now split 2–255 independent jobs between two harts when
  available. Larger schedules keep FP-RISC's chunked parallel map. Output
  stays in schedule order. Interactive league policies remain serial.
- **Native sync.** Preview and apply check the complete source list before
  staging. Apply exchanges the prepared directory and its revision record
  together. See [native setup](native/README.md) for platform requirements.
- **Parallel checks.** CI compares Level 3 decisions and league results
  across one and two harts. The Level 3 probe rejects single-hart runs.

## 1.0.0 · 30 December 2026

The first tagged release. `terra-ii.qa` is built with QOS Portable SDK 0.9.8
(FP-RISC 0.24.0). Install it on a Main disk with
`qos disk add MAIN.disk terra-ii.qa`, or build and play a checkout with
`sol project.sol run`.

### Tooling

- **Scripts in Sol.** Three balance reports and fourteen mesh bakers moved
  from Python to Sol. New scripts are written in Sol only.

### Battlefield visuals

- Republic VI, Southern Empire, Automaton Network and Hiveform have redesigned
  units and headquarters. Blue and red ground glows identify friendly and enemy
  positions across all factions. See the [rework report and comparisons](docs/2026-12-25-BATTLEFIELD-REWORK.md).

### Building and testing a checkout

Terra II targets **FP-RISC 0.24.0** and QOS Portable. Run the build and
headless game check from the repository root:

```sh
fpr sol project.sol build
cd tests/headless && qos build && qos run
```

### Engine, language and type-safety changes

- **FP-RISC 0.24.0 migration and `List.fold` accumulator order (`3325cad`, `ff02fc4`).**
  Moving to FP-RISC 0.24.0 aligned native `List.fold` with Sol and `std/list`
  (`fn acc x -> ...`). The NER relay and drone folds still used the old
  argument order and were updated so native and Sol agree.
- **Type-level refinements on motion, UI blending and turn-net layers.**
  Easing and alpha-blending helpers silently accepted out-of-range inputs, which
  hid a real animation bug in `src/headquarters.fpr` where `Mo.tri` returned
  `-1000..1000` directly into `Mo.easeInOut` (which assumes `0..1000`). Adding
  `Permille`, `Period`, and `HalfWave` in `src/motion.fpr` (plus `PosInt` on
  `layer` in `src/turnnet.fpr`) caught the bug at compile time:
  ```fpr
  # src/motion.fpr
  Permille = Refine (k : Int | k >= 0 and k <= 1000).
  Period   = Refine (p : Int | p > 0).
  easeInOut : Permille -> Int .

  # src/headquarters.fpr — bug caught by Permille refinement:
  # Before: Mo.tri returned -1000..1000 into easeInOut, inverting half the cycle.
  swell t = Mo.easeInOut (Mo.tri period t);
  # Now: remapped to 0..1000 and checked at compile time.
  swell t = Mo.easeInOut (Mo.clampK ((Mo.tri (if period > 0 then period else 1) t + 1000) / 2));
  ```
- **Shared MVU contract (`4f5ea79`, `0351c1a`).** Terra II moved off the
  retired custom game adapter onto FP-RISC's shared `std/mvu` driver with a
  named subscription callback and updated typed storage fixtures.

### Gameplay, AI and balance changes

- **Opt-in logistics rework (`e312a62`).** Late-game economies previously
  stalled when front-line heavy units were lost without a recovery loop.
  `src/logistics.fpr` (gated by `m.logistics` bitmask, with v11 save/load
  round-trip) adds emergency requisition, player-attributed captured logistics,
  depot storage carryover, and persistent heavy-unit scrap recovered by the
  Engineering Corps and Salvage Crew. Covered by
  `tests/balance/logistics-check.fpr` and `tests/balance/logistics-study.fpr`.
- **Weather-aware AI retreat ordering (`e312a62`).** Under hazardous weather,
  the AI previously retreated before firing or failed to step laterally into
  shelter, throwing away free attacks and losing exposed units. The AI now
  orders attacks before retreating, prioritises lethal-exposure urgency, and
  uses lateral shelter moves.
- **NER outpost, reserves and balance pass (`ccd6de5`, `e312a62`).** Added the
  NER outpost, optional round-six reserves, and weather trials. NER precision
  now pierces heavy armour, Empire/Hiveform reserve costs and drain access were
  tuned, HCP Throne of Dawn tempo was adjusted, and `heavyUsed` recognises
  reserves.
- **Terra II Classic for QOS Portable and RV32 (`9cf0c8f`, `c26be74`).**
  Added the Classic port targeting Spectre-MPU / RV32 with reproducible seeds,
  mesh baking, and unified Classic seed handling alongside weather saves and
  replays.

### Earlier milestones

| Date | Change |
| --- | --- |
| 14 December | Air and overwatch rework (`936c518`), faction doctrines and matchup-aware music rotation. |
| 12 December | Playable NER (`2a67e68`), air and ambush rules, neutral encounters and battlefield presentation updates. |
| 11 December | FP-RISC style pass (`50c618f`) adding module intent headers and low-context structure. |
