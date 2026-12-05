# Hiveform and neutral ecology implementation, 5 December 2026

The fifth faction is playable from faction select at all three difficulties. Swarmlings return to the deck, the Mother calls them after the draw, Ravagers gain temporary attack from friendly losses and Biomass Vats scale with ENV. The three neutral tiers, Raider cripple, supply shortfall and their HUD and save support are in the game. Controls and exact timing are in [Rules](RULES.md#hiveform-and-neutral-mobs-5-december-2026).

The implementation and matched evaluation are complete. Three balance targets were deferred after two further attempts each, and the owner accepted the measured second-apex rate. On 5 December the owner adopted 1 ENV per Soft death, ⅓ per Hard death, and one-quarter weight for banked supply in the raid score across all factions. Production uses the published 30-card Hiveform deck, adjacent clearing by ordinary fighters and tier ATK for raids against an empty HQ lane. The alternative decks and rule variants below are experimental.

## Delivery and remaining balance differences

| Phase | Delivered and checked |
| --- | --- |
| H0 and N0 | The original 640-game pilot isolated shortfall and recorded the Hiveform baseline. The native fixture checks covered upkeep, selection order, starvation and maximum HP. [Pilot](2026-12-05-HIVEFORM-SHORTFALL-PILOT.md) |
| H1 and N1 | Faction selection, legal Evolve and Clear actions, GENE caps and recall, Scavenger spawning, raid targeting, rewards, concealment, ENV exemptions and player controls run through the shared game rules. [Headless checks](../evidence/game-headless.log) · [Recorded Level 1 match](../evidence/hive-evolution-v1/README.md) |
| H2 and N2 | Respawn, deck-out prevention, Mother spawning, Ravager attack and Vat income are covered, along with Raider cripple, zero-MP recall, recovery, Brute spawning and save persistence. [Headless checks](../evidence/game-headless.log) |
| H3 and N3 | Levels 2 and 3 use Hiveform-inclusive policy training and public ecology observations. Level 3 also uses the trained value correction and samples hidden decks while preserving returned Swarmlings. All 16 catalogue IDs and 30 copies are covered in both credit profiles. Spawn and Respawn have explicit audit exceptions. [Value training](../evidence/hive-ecology-v2/value-head.json) · [Credit audit](../evidence/hive-ecology-v2/hive-card-credits.csv) |

The 45–55% matchup band, leading all factions in casualties, and reliable selection of opponent-specific evolutions at both levels each missed after two attempts. Production retains the catalogue deck, the original Mother and Pool spawning behavior, and the existing evolution scorer. The second-apex ceiling was waived following paired replays. [Matchup, attrition and evolution trials](2026-12-05-HIVEFORM-MATCHUP-TRAINING.md)

On the three quarter-weight raid blocks (1285000, 3105000 and 3651000), Hiveform won 0/24 Level 2 games after both Mutators died before ENV 8, versus 421/936 other games. The Level 3 split was 0/2 versus 397/958. This supports the containment pattern at Level 2. Two qualifying Level 3 games give very little precision. These are conditional outcomes and can also reflect a position already lost before the second Mutator died.

## Adopted rules verification

The main rules reproduced the archived experimental results for all 800 Level 2 and 800 Level 3 games on deal block 3651000. The native comparison checked 18 fields per game, including the winner, final ENV, turn count, both sides’ losses, mob damage, raid distribution and first-spawn forecast. It builds the acceptance arena directly against the game sources. Run `python3 design/ecology_adopted.py` from the repository root. [Parity report](../evidence/hive-ecology-v2/adopted-rules-parity.json)

## Production acceptance on matched deals

Block 3651000 contains 800 standard-length games at each difficulty, with all ten faction pairings, both seats and 40 shuffle deals. Two further arms played all six original-faction pairings with mobs off, toggling only shortfall. Each arm contained 480 games per difficulty. All 3,520 games used the adopted ENV curve. Each faction kept its shuffle seed between seats and between rules variants.

| Production measure | Level 2 | Level 3 | Target |
| --- | ---: | ---: | --- |
| HQ damage caused by mobs | 6.4% | 3.4% | Below 10% |
| First-spawn recipient wins / original forecast | 21.5% / 23.1% | 22.3% / 26.6% | Within 5 points |
| Spawns on the initial raid leader | 70.9% | 73.3% | At least 70% |
| Turns with upkeep shortfall | 80/16,505 | 66/14,768 | Below 15% |
| Largest absolute change in original-faction win rate from shortfall alone | 0 points | 0.42 points | At most 3 points |
| Median rounds, full rules / control | 10 / 10 | 9 / 9 | Within 8–12 |
| Games reaching ENV 8, Hiveform / other pairings | 63.1% / 47.1% | 49.1% / 37.9% | More often with Hiveform |

Shortfall changed zero of 480 winners at Level 2 and seven of 480 at Level 3. Faction wins moved in both directions. The largest shift in the table is the net change for a single faction. The updated native starvation fixture passed ahead of its 640-game pilot, including the new one-third ENV award for a dying Hard unit, highest-drain selection and covered upkeep. [Level 2 acceptance](../evidence/hive-ecology-v2/adopted-acceptance-level-2.json) · [Level 3 acceptance](../evidence/hive-ecology-v2/adopted-acceptance-level-3.json)

The same 800 games per level were replayed action by action. The audit verified each game's winner, round count, final ENV, both loss counts, turns and spawns. Against Hiveform, AI opponents directly attacked a visible Mutator or Splicer on 288/614 eligible decisions at Level 2 and 129/349 at Level 3. They entered overwatch on 0/2,140 and 1/1,988 eligible turns respectively. On turns starting at ENV 6 or 7, the active side finished below the opponent's raid priority on 847/1,597 and 763/1,516 turns, up from 546 and 560 at turn start. These counts describe play; they cannot establish whether a particular action was chosen to reduce raid risk.

Of newly spawned mobs reachable on their first turn, 145/490 and 107/302 were gone by turn end. The AI recalled a crippled generator on 20/72 and 4/16 eligible owner turns. Eligibility measures the option to recall. Its economic benefit depends on subsequent raids and the supply cost to deploy the unit again. [Level 2 decisions](../evidence/hive-ecology-v2/adopted-behavior-level-2.json) · [Level 3 decisions](../evidence/hive-ecology-v2/adopted-behavior-level-3.json)

Use `python3 design/ecology_accept.py ARENA LEVEL --adopted --blocks 40` for each difficulty and `python3 design/ecology_behavior.py ARENA --production` for the decision audit. Build ARENA from the production sources as shown under Reproduction.

## Regression checks

The rebuilt QOS test cartridge passed 179 headless checks, including fractional ENV save/restore, Mutator threshold crossing, exact negative and tied raid scores, permanent unpaid maximum HP across a save, Raider cripple, Mother spawning and neutral clearing. The native search passed the horizon, score perspective and terminal-priority checks, and all 32 sampled Level 3 decisions matched the floating-point reference.

## Training and evaluation

Level 2 scores legal actions with five additional weights. Level 3 uses its two-turn search and a learned correction to the existing 50,000-game value network. The correction uses actor-visible features including GENE, upgrade counts, crippled units, neutral positions and ENV. On 3,882 positions from 200 held-out games, its Brier score fell from 0.10070 to 0.09674 after training on 12,266 positions from 640 separate games. This measures outcome prediction. Matchup strength is evaluated separately. [Value checkpoint](../evidence/hive-ecology-v2/value-head.json)

The policy search used six candidate weight vectors, with both seat assignments. The Level 2 weights for economy, apex deployment, adaptation, clearing, and support targeting were 15, 24, 24, 8, 32. Level 3 selected −12, 36, 72, 6, 24. The audit prices all 16 Hiveform cards, accounting for all 30 deck slots. Spawn and evolution prices are provisional. [Level 2 checkpoint](../evidence/hive-ecology-v2/policy-level-2.json) · [Level 3 checkpoint](../evidence/hive-ecology-v2/policy-level-3.json) · [Credit audit](../evidence/hive-ecology-v2/hive-card-credits.csv)

## Independent acceptance block

For each difficulty, 24 fresh deals per pairing were played in both seats. Each faction retained its own shuffle seed when seats changed. This gives 480 full-rule games across ten pairings, plus 288 original-faction games each with upkeep off and upkeep on, mobs disabled. All games used standard match length. The comparator for duration is the original-faction control under the same difficulty.

| Acceptance measure | Level 2 | Level 3 |
| --- | ---: | ---: |
| Hiveform wins against Republic VI | 27/48 | 29/48 |
| Against Southern Empire | 15/48 | 14/48 |
| Against Automaton Network | 21/48 | 24/48 |
| Against Human Continuity Project | 28/48 | 26/48 |
| HQ damage from mobs, target below 10% | 24.4% | 16.3% |
| Spawns received by initial raid-score leader, target at least 70% | 57.7% | 65.4% |
| First-spawn recipient wins / forecast | 23.8% / 25.6% | 24.3% / 30.0% |
| Turns with a shortfall, target below 15% | 2.0% | 2.5% |
| Largest original-faction win-rate shift with shortfall alone | 1.39 points | 2.78 points |
| Median rounds, full rules / control | 10 / 10 | 9 / 9 |
| ENV reached 8 in Hiveform / other games | 96.9% / 100% | 92.2% / 96.5% |

Hiveform lost 6.75 units per game at Level 2 and 5.66 at Level 3. Republic VI had the highest losses at both levels. Level 2 chose plating nine times against Republic and acid three times against Automaton. Spore Sacs went unused in both blocks. The first pilot counted Mutators leaving the rear and first evolutions on deployed bodies. Recall could affect both counts. The later event audit counts actual Mutator deaths and distinct apex card IDs. The per-matchup band is 45–55%. The requirement to reach ENV 8 more frequently in Hiveform matches remains in effect.

[Level 2 acceptance data](../evidence/hive-ecology-v2/acceptance-level-2.json) · [Level 3 acceptance data](../evidence/hive-ecology-v2/acceptance-level-3.json)

## Sensitivity experiments

On the separate 160-game development block per difficulty, mob HQ damage was 23.6% at Level 2 and 14.8% at Level 3. Capping each mob hit on the HQ at one reduced it to 17.8% and 11.0%. Giving banked supply half weight as well reduced it to 16.1% and 10.2%. Adding unrestricted column reach for ordinary front-line fighters brought the shares to 15.5% and 9.3%. The initial raid-score leader received 66.4% and 68.0% of the spawns in that variant. A separate clearing-priority sweep also reduced damage as priority increased. Neither intervention on its own demonstrated the below-10% target at both levels.

Five 30-card compositions retained all 16 cards and one copy of each apex. On 48 fresh games per opponent, the pressure deck raised Level 2 wins against the Empire from 15 to 22, but also raised wins against the Republic from 28 to 29 and against HCP from 21 to 28. Level 3 selected the original deck in development and won only 14/48 against the Empire on confirmation. No experimental deck qualified across all four pairings. [Level 2 decks](../evidence/hive-ecology-v2/decks-level-2.csv) · [Level 3 decks](../evidence/hive-ecology-v2/decks-level-3.csv)

## Reproduction

From the repository root, with the native FP-RISC compiler on PATH, build the simulation in an empty temporary directory and keep the resulting executable for the commands below. The trainer stages the same rule and search modules used by the game.

```sh
arena_dir=$(mktemp -d)
PYTHONPATH=design python3 -c 'from ecology_study import build; from pathlib import Path; import sys; build(Path(sys.argv[1]))' "$arena_dir"
python3 design/ecology_accept.py "$arena_dir/arena" 2
python3 design/ecology_accept.py "$arena_dir/arena" 3
python3 design/ecology_decks.py "$arena_dir/arena" 2
python3 design/ecology_decks.py "$arena_dir/arena" 3
python3 design/ecology_variants.py "$arena_dir/arena"
```

The action-weight training split starts at seed 74000, rule trials at 265000, deck selection at 440000, deck confirmation at 510000 and acceptance at 689000. The CSVs include both faction seeds for each match. An initial raid-score tie has no leader and is excluded from the leader-share denominator. First-spawn forecast calibration compares the recipient's observed win frequency with its mean public value prediction.

## Global ENV progression experiment

The acceptance target is the frequency of reaching ENV 8. All variants apply the same rule to both players and all five factions. Neutral deaths and deaths from ENV retain their existing exemptions. Fractions carry across qualifying deaths, so two half-point deaths award exactly one ENV. Level 3 sees the current remainder in its simulated worlds. The value checkpoint and deck lists stay fixed across variants.

Each 12-deal development block covers 240 matches per curve and difficulty. The first four alternatives apply soft/hard increments of ½ and 1, ½ and ½, ⅔ and ⅓, or ½ and ¼. The original increments are 1 and 2. The ⅔ and ⅓ candidate advanced on its Level 2 development result to a fresh 32-deal block, 640 matches per curve and difficulty. A separate 20-deal exploratory block compares universal card-cost rules, because a swarm of inexpensive casualties might drive ENV more consistently than the soft classification alone.

To reproduce the original selection and fresh comparison, use the same temporary experiment binary for both runs.

```sh
env_work=$(mktemp -d)
python3 design/ecology_env.py --work "$env_work" --curves original half equal_half soft_weighted soft_half_hard_quarter
python3 design/ecology_env.py --binary "$env_work/env-arena" --seed 991000 --blocks 32 --curves original soft_weighted
python3 design/ecology_env.py --binary "$env_work/env-arena" --seed 1024000 --blocks 20 --curves original cheap_attrition cheap_soft_attrition
python3 design/ecology_env_report.py evidence/hive-ecology-v2/env-*.csv
```

| Fresh 32-deal confirmation | Hiveform reached ENV 8 | Other pairings reached ENV 8 | Gap, percentage points | Mob share of HQ damage | Median rounds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Level 2, original | 93.0% | 99.0% | −6.0 | 24.4% | 10 |
| Level 2, soft ⅔ and hard ⅓ | 30.5% | 28.4% | +2.1 | 2.9% | 10 |
| Level 3, original | 82.4% | 97.1% | −14.7 | 14.9% | 9 |
| Level 3, soft ⅔ and hard ⅓ | 19.5% | 13.0% | +6.5 | 0.9% | 9 |

Resampling whole 20-match deal blocks gives a 95% interval of −5.1 to +9.5 percentage points for the Level 2 candidate gap and +0.8 to +12.0 for Level 3. The Level 2 development gap of +18.4 points shrank considerably on confirmation. Hiveform won 21/64 games against Southern Empire at Level 2 and 13/64 at Level 3 under the candidate. The experiment therefore found a way to control mob HQ damage, with a cost in how often neutral tiers appear and unresolved faction balance. [Level 2 confirmation](../evidence/hive-ecology-v2/env-confirm-991000-level-2.json) · [Level 3 confirmation](../evidence/hive-ecology-v2/env-confirm-991000-level-3.json)

Weighting cost alone produced the wrong ordering on both difficulties. Giving every destroyed unit of supply cost 2 or less ¾ ENV and every other unit ¼ ENV put Hiveform 12.7 points behind at Level 2 and 5.2 points behind at Level 3. Requiring the inexpensive unit also to be soft, granting it 1 ENV and everything else ¼, put Hiveform ahead by 4.6 and 12.9 points. In those runs only 41.2% and 35.0% of Hiveform games reached the first neutral tier. [Level 2 cost experiment](../evidence/hive-ecology-v2/env-confirm-1024000-level-2.json) · [Level 3 cost experiment](../evidence/hive-ecology-v2/env-confirm-1024000-level-3.json)

Keeping hard deaths at ⅓ ENV and increasing soft deaths to 1 ENV gave a better compromise on a separate 24-deal block. At Level 2, 66.7% of Hiveform games reached ENV 8 versus 55.9% for other pairings. At Level 3 the rates were 51.6% versus 40.3%. Mob shares were 8.0% and 3.8%, and median length remained ten and nine rounds respectively. Raising soft deaths further to 1⅓ ENV breached the Level 2 mob-damage limit at 12.7%. The 1 and ⅓ curve was selected for a new 40-deal confirmation before changing any gameplay defaults. [Level 2 comparison](../evidence/hive-ecology-v2/env-confirm-1140000-level-2.json) · [Level 3 comparison](../evidence/hive-ecology-v2/env-confirm-1140000-level-3.json)

```sh
python3 design/ecology_env.py --binary "$env_work/env-arena" --seed 1140000 --blocks 24 --curves original soft_one soft_four_thirds
python3 design/ecology_env.py --binary "$env_work/env-arena" --seed 1285000 --blocks 40 --curves soft_one
```

**Independent confirmation.** On 800 fresh matches per level, the 1 and ⅓ curve cleared both the ENV-frequency and mob-HQ-damage thresholds. Hiveform reached ENV 8 in 216/320 games compared with 228/480 for other pairings at Level 2. The difference was +20.0 percentage points (95% deal-block bootstrap interval +12.9 to +26.9). At Level 3 the figures were 150/320 and 166/480, a difference of +12.3 points (+4.8 to +19.6). Mob HQ damage was 5.9% and 3.6%. Median duration was ten and nine rounds. Hiveform won 18/80 and 19/80 against the Southern Empire respectively. The curve is an experimental baseline for further matchup work. [Level 2 confirmation](../evidence/hive-ecology-v2/env-confirm-1285000-level-2.json) · [Level 3 confirmation](../evidence/hive-ecology-v2/env-confirm-1285000-level-3.json)

On those same confirmation deals, the initial raid-score leader received 59.7% of eligible spawns at Level 2 and 66.7% at Level 3, both below the 70% target. First-spawn recipient win rate was 1.5 and 3.6 points below the forecast, within the five-point target. Shortfall occurred on 0.41% and 0.29% of turns. The original deployment-based counter flagged four Level 2 games and one Level 3 game for a second evolution on an unupgraded body. These results left raid targeting and faction balance open. The subsequent paired replay study records the owner’s decision on second-apex outcomes.

### Southern Empire matchup

The Empire also led the three established factions on the 40-deal confirmation. It won 60/80 against Republic, 61/80 against Automaton and 56/80 against HCP at Level 2. At Level 3 it won 58/80, 52/80 and 52/80 respectively. Hiveform lost against the Empire in either seat. Its first-seat and second-seat wins were 12/40 and 6/40 at Level 2, and 11/40 and 8/40 at Level 3. This makes the three other matchups necessary controls for any Hiveform deck change.

The [matchup training follow-up](2026-12-05-HIVEFORM-MATCHUP-TRAINING.md) tests deck changes, Hiveform action weights and an exact half weight for banked supply in raid targeting.
