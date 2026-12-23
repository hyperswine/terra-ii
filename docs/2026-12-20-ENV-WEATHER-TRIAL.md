# Terra II weather trial

20 December 2026 · [Proposal](2026-12-18-LOGISTICS-AND-ENVIRONMENT-REWORK.md) · [Matched results](../evidence/weather-v1/RESULTS.md)

**Try Moderate+ first.** At faction select press **W** once, **2** for the trained
opponent and **Enter** to play. Use **Y** before Enter to try the experimental
shelter policy. Changing W resets the policy to the frozen opponent. **E** still
sets length and **D** still selects Doctrine or Classic. Original ENV and frozen
weights remain the defaults. A resumed game keeps its own settings.

## 1. Control and compatibility

Base `04c5611ea374`, FP-RISC 0.24.0-dev (sibling checkout `c1d20df5c1e6`),
vendored QOS native runner `13b4b53d8488`. The migration updates the string
operations and matches the runner to the new standard library. Compare the
[original 2,160 games](../evidence/doctrine-v1/final.csv) with the commands below.
All 2,160 matched byte for byte on the final rules engine. They cover
Classic and Doctrine, all lengths and both Levels 2 and 3. The focused
checks passed 20 weather cases and 31 Doctrine cases.
`weather=0` preserves original ENV damage, income and raid rules. The original
action weights, search network and decks stay fixed for the curve comparison.

## 2. Forecast and terrain

One 14-round cycle governs both players. Rounds 1–4 are Temperate, 5–8 UV
High, 9–10 Temperate and 11–14 Snowball. A scenario may offset this by
0–13 rounds. The first seat advances the calendar before income. Both HUDs
show the current phase and tier, the next transition round, and effective
supply rate. Inspect a visible unit for exposure, shelter and any ATK loss.

At tier 1, UV adds warm light and rising motes. Snowball cools the light,
accumulates snow on the ground and adds ice to the river. The effects use
the existing map and animation clock. Movement, collision and match RNG
are unchanged. [UV High](../evidence/weather-v1/uv.png) ·
[Snowball](../evidence/weather-v1/side.png). The screenshots use the native
game with scripted units and round counters to make both phases easy to inspect.
The final 1440 × 900 Level 3 session verified 22 replay steps including both
player decisions, the two weather phases and the intervening raids.

## 3. Severity

| Profile | Standard tier thresholds | Extra per extended level |
|---|---|---|
| Proposed / Proposed+ | 4, 8, 12, 16 | 4 / 2 |
| Moderate / Moderate+ | 3, 6, 9, 12 | 4 / 2 |
| Aggressive / Aggressive+ | 2, 5, 8, 11 | 4 / 2 |

Whole ENV determines the tier. Casualty thirds are retained. Temperate
suppresses the penalties even at high ENV. In hazardous weather, tier 2
reduces support GEN by one per side, floored at zero, with the two HQ
supply and scheduled deliveries preserved. Tier 3 also reduces effective
ATK by one on exposed units, including reactions. Zero stays zero and
positive ATK retains a minimum of one. The printed card keeps its base stats.

## 4. Exposure

At each owner start, count consecutive exposed starts in the current phase,
capped at three. At tier 4 the third and every subsequent exposed start
cost one HP. Exposure can accumulate before tier 4. Apply all hits before
readiness, healing, veterancy and income, then collect deaths in column order.
There is no end-turn ENV damage in weather games. Exposure bypasses attack
barriers, never triggers Overwatch and cannot raise ENV. Normal death
bookkeeping, including Hiveform death traits, still runs.

Only face-up forward units qualify. UV affects infantry and biological
Hiveforms, including hard creatures. Snowball affects ground units. Machines
are immune to UV. Aircraft, concealed units and neutral mobs are exempt.
New units start at zero. Shelter, protection or Temperate at owner start
resets the counter independently of age. A phase change clears both boards.
A brief move to the rear and back between owner starts gives no free reset.

## 5. Protection and ecology

Use existing operational, visible cards to test protection without changing
deck composition. Effects are binary.

| Faction | Trial protection |
|---|---|
| Republic VI | Rear Engineering Corps shelters its own column. |
| Southern Empire | Forward Depot cancels Snowball GEN loss. |
| Automaton Network | Deterministic Maintenance Relay shelters machines in its own and adjacent columns from cold. |
| Human Continuity Project | Active Field Protection with an online Pylon prevents exposure without spending FP. |
| Hiveform | Mutator Structure shelters against UV. Adapted Metabolism covers both phases. |
| NER | Rear shelter and concealment. The configurable apparatus remains deferred. |

Raids keep their original ENV gates and targeting, including in Temperate.
At most one spawn attempt per incoming turn and two live mobs per side.
Raid casualties cannot raise ENV in weather games. The stronger-species
experiment adds four effective ENV for species choice after unlocking raids.
The frequency experiment permits tied raid scores. These are independent
simulation options. The main game keeps the ordinary schedule.

## 6. Paired results

Each configuration uses Level 2 Doctrine and the same 960 matches. Every
ordered pairing of different factions plays eight deals at each length.
Deck seed = `8675309 + 1973 × deal + 997 × faction`. All 18,240 Level 2
rows reproduced on a second run, excluding elapsed time and peak time.

| Variant | Mean rounds | First wins | Games losing GEN | Games losing ATK | Games with exposure damage |
|---|---:|---:|---:|---:|---:|
| Original | 13.61 | 509 | 0 | 0 | 0 |
| Proposed | 13.74 | 509 | 207 | 70 | 24 |
| Moderate+ | 13.83 | 510 | 475 | 267 | 100 |
| Aggressive+ | 13.87 | 511 | 583 | 310 | 120 |

These columns count the new weather effects only. Moderate+ changed 11
winners. Exposure damage reached 17, 24, 26 and 33 games out of 240 by
increasing length. It gives a wider playtest sample than Proposed while
keeping first-seat wins close to the control. Existing faction imbalance
persists. Republic won 214/320 and NER 62/320 under Moderate+.

Stronger mobs raised aggregate raid HQ damage from 717 to 1,307. Allowing
ties raised it to 735. Neither experiment is promoted. The report separates
phase occupancy, number of affected games and actual damage packets.
`weakened` samples units at turn start, so it measures potential ATK loss.
`retreats` counts a retreat while any friendly unit has two or more ticks
at critical severity. It does not prove the retreat saved that unit.

## 7. AI and persistence

An eight-candidate signed weight search uses the existing scorer and the
redacted board. Features cover projected GEN, exposed deployment or
advance, retreat before a damaging tick, attacks on exposed targets and
protection infrastructure. Deals 600–603 train against frozen Level 2
with each controller in each seat. Four candidates tied at 480/960,
including the zero vector. The exploratory tie break favors fewer total
exposure packets and then fewer active weights. Candidate 7, `[0,0,32,0,0]`,
favors shelter for threatened veterans and fragile units.

On unseen deals 700–707, candidate 7 won **959/1,920**. Swapping controllers
changed the winner of just one deal. This is no evidence of an advantage.
The opt-in policy feeds Level 3's opening choices and rollout policy. Its
original 50,000-game value network keeps its trained input shape and weights.
A stronger training test would deliberately sample positions where retreat
changes the projected outcome, then evaluate on untouched full matches.

The [Level 3 check](../evidence/weather-v1/search.csv) repeats deal 700
with the same faction and length grid, swapping the prior between seats.
The candidate won 120/240, with just two winner changes in 120 paired
deals. Mean decision time ranged from 3.27 ms on Standard to 4.34 ms on
Extended III on this M4. This small sample establishes search compatibility.
It cannot establish competitive improvement.

Weather snapshots use v10 with the calendar offset, profile, ecology,
controller and twenty exposure counters. Earlier saves resume with Original
ENV. Replay rules are `terra-ii-weather-v1`. The 112 new public values
extend `publicfeatures.weatherState` and the 422-field human decision
vector. Weather exports have 534 fields under `terra-human-weather-v1`.
Hidden enemy slots carry no identifying weather data. Keep schemas
separate when training. The save/resume replay fixtures for Levels 2 and 3
verified both decisions per game under each schema. The console command
`set tno` resets exposure when jumping rounds because intermediate owner
starts are skipped.

## Reproduction

Run from Terra II with a matching FP-RISC checkout. The native build needs
[GLFW](../native/README.md). The direct test builds use the same modules.

```sh
export FPR_HOME="$PWD/../fprisc"
export PATH="$FPR_HOME:$PATH"
export FPR_PATH="$PWD/native:$PWD/src"
mkdir -p build/env
sol project.sol build native
for name in doctrine-check weather-check doctrine-final weather-study weather-search
do
  fpr build "tests/balance/$name.fpr" -o "build/env/$name"
done
build/env/doctrine-check
build/env/weather-check
build/env/doctrine-final > build/env/base.csv
cmp build/env/base.csv evidence/doctrine-v1/final.csv
build/env/weather-study curves > build/env/curves.csv
build/env/weather-study ecology 5 > build/env/ecology.csv
build/env/weather-study train 5 > build/env/train.csv
build/env/weather-study test 5 7 > build/env/test.csv
build/env/weather-search > build/env/search.csv
python3 tests/balance/weather_report.py build/env --repeat evidence/weather-v1
fpr build training/human_playback.fpr -o build/env/playback
fpr build tests/live_replay.fpr -o build/env/journal
for mode in original weather
do
  build/env/journal "$mode" > "build/env/$mode.log"
  for game in 1 2
  do
    python3 training/human_replays.py --file "build/env/$mode.log" verify "$game" --engine build/env/playback
  done
  python3 training/human_replays.py --file "build/env/$mode.log" export "build/env/$mode.jsonl"
done
```

All checks here target the macOS native executable. QOS Portable and
physical boards remain unverified. The logistics, requisition, capture and
scrap changes are separate proposals.
