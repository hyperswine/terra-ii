# Hiveform matchup training, 5 December 2026

The experimental ENV curve awards 1 ENV per soft death and ⅓ per hard death. Under that curve the Southern Empire won 65–76% against each established faction in the first confirmation. This follow-up tests whether Hiveform can counter Empire without compromising its other three matchups. The original rule and ENV acceptance blocks are in the [implementation report](2026-12-05-HIVEFORM-ECOLOGY-RESULTS.md).

## Experimental design

- **Deck composition.** The 64 candidates have 30 slots, all 16 Hiveform cards, exactly two Mutators and one copy of each of the four late cards. Each candidate played 16 games per opponent at Level 2. The five closest to the four matchup targets advanced alongside the catalogue deck. Each difficulty selected among those decks on 32 new games per opponent. Final comparisons used 96 further games per opponent with both seat assignments.
- **Action policy.** Four generations of 24 genomes varied the 12 general action weights used by Hiveform. Selection maximised wins against its weakest opponent, with total wins as the tiebreaker. The original 30-card deck, ecology-specific weights, opponent policies, and Level 3 value head stayed fixed. Level 3 used the candidate weights in its own rollout decisions and scored the opponent with the ordinary weights. Four survivors and the original policy faced a separate selection block before a further 96 games per opponent.
- **Raid targeting.** A separate matched run gave banked supply precisely half weight, including fractions on odd balances. A stock of three contributed 1½. The other terms retained their original weights. Each spawn used current board state. The learned value head retained its original inputs. This isolated how changing spawn targeting affects the outcomes.
- **Replays.** The deck screen, deck selection and deck confirmation start at seeds 1452000, 1553000 and 1754000. Action training starts at 1955000, with each generation advancing by 1000. Action selection and confirmation start at 2055000 and 2155000. The half-bank trial reuses seed 1285000 and both seats from the original ENV confirmation. Each paired faction keeps its shuffle seed across seats. Alternative decks keep the shuffle permutation while changing which cards occupy its slots.

## Results

Each entry below is Hiveform wins out of 96 per opponent. The opponent order is Republic VI, Southern Empire, Automaton Network, Human Continuity Project. Comparisons within a row use the same deals. The deck and action experiments have different confirmation seeds.

| Experiment | Difficulty | Catalogue control | Selected candidate |
| --- | ---: | --- | --- |
| Deck copies | 2 | 52, 25, 40, 52 | 56, 28, 43, 49 |
| Deck copies | 3 | 48, 27, 43, 47 | 65, 36, 49, 57 |
| Action weights | 2 | 59, 29, 35, 50 | 61, 38, 41, 48 |
| Action weights | 3 | 47, 20, 28, 35 | 49, 24, 35, 40 |

The selected decks raised Empire wins by 3 at Level 2 and 9 at Level 3. The Level 3 deck also raised Republic wins to 65/96. In defeats against Empire, the catalogue deck's most frequent casualties were Swarmlings (103 at Level 2 and 85 at Level 3), Brood Pools (91 and 69), and Acid Spitters (68 and 63). Each death is a separate event, including repeat losses of returned Swarmlings. Repeated deaths and deck copy counts both affect the totals. [Level 2 deck evidence](../evidence/hive-ecology-v2/env-deck-confirm-level-2.json) · [Level 3 deck evidence](../evidence/hive-ecology-v2/env-deck-confirm-level-3.json)

The newly trained action policy won more games than the original policy against each opponent at Level 3. Its weakest result was 24/96 against the Empire. Level 2 reached 38/96 with the fixed catalogue deck. [Level 2 action evidence](../evidence/hive-ecology-v2/env-action-confirm-level-2.json) · [Level 3 action evidence](../evidence/hive-ecology-v2/env-action-confirm-level-3.json)

Exact half-weight banked supply raised the initial raid leader's share from 548/918 (59.7%) to 614/939 (65.4%) at Level 2 and from 424/636 (66.7%) to 482/681 (70.8%) at Level 3. These denominators count spawns in matches with an initial leader under the respective scoring rule. Mob HQ damage with half weight was 6.1% and 3.1%. ENV 8 remained more frequent with Hiveform and median duration stayed at 10 and 9 rounds. Only Level 3 cleared the 70% targeting threshold. [Level 2 raid data](../evidence/hive-ecology-v2/raid-half-env-confirm-1285000-level-2.csv) · [Level 3 raid data](../evidence/hive-ecology-v2/raid-half-env-confirm-1285000-level-3.csv)

## Combined deck and policy

A final four-way comparison applied both selected changes on seed block 2255000. Each difficulty played 1,536 games. The same 96 games per opponent were replayed under each configuration.

| Configuration | Level 2 wins, Republic / Empire / Automaton / HCP | Level 3 wins, same order |
| --- | --- | --- |
| Catalogue deck and original policy | 42 / 27 / 41 / 43 | 41 / 32 / 37 / 33 |
| Catalogue deck and trained policy | 51 / 33 / 45 / 44 | 43 / 26 / 35 / 38 |
| Selected deck and original policy | 46 / 34 / 43 / 41 | 56 / 32 / 51 / 48 |
| Selected deck and trained policy | 56 / 37 / 45 / 49 | 59 / 41 / 50 / 45 |

The combination improved the Empire matchup at both levels. Both levels also exceeded 55% against Republic. At Level 3 the trained policy with the catalogue deck lost six more Empire games on this block than the original policy. Paired with the selected deck, it gained nine. The result depends on the cards available. Neither combined candidate qualified for promotion. [Level 2 results](../evidence/hive-ecology-v2/env-joint-level-2.json) · [Level 3 results](../evidence/hive-ecology-v2/env-joint-level-3.json)

## What the original AI did

An action-by-action replay of the 800 confirmation games per difficulty checked every legal decision. All winners, final ENV values, round counts, side death counts, spawn totals and turn counts matched the archived games. A newly spawned mob is reachable if a legal clearing action targeted its column at any point during its first owner turn. The audit counts each such mob once, including turns where the AI had to deploy or move before it could clear.

| Observation | Level 2 | Level 3 |
| --- | ---: | ---: |
| New mobs reachable on their first turn | 531 of 1,061 | 359 of 746 |
| New mobs attacked on their first turn | 177 | 115 |
| New mobs gone by that turn's end | 167 | 113 |
| Crippled generator recalled, per eligible owner turn | 10 of 37 | 3 of 19 |
| Overwatch armed against Hiveform, per eligible owner turn | 0 of 2,164 | 0 of 2,064 |

The original scorer gives entering overwatch a negative score at both difficulties. Level 3's search starts from the highest-ranked actions. Clearing was chosen against roughly a third of reachable new mobs. Recall counts measure legal opportunities, whereas economic benefit depends on exposure to another raid. The extra upkeep for the current turn is already charged when the player first gets to choose recall. [Level 2 behavior](../evidence/hive-ecology-v2/behavior-level-2.json) · [Level 3 behavior](../evidence/hive-ecology-v2/behavior-level-3.json)

### Overwatch challenger

Six candidate scorer settings were screened at each difficulty. The new overwatch term values half attack and the number of lanes where a future enemy call or attack could trigger a reaction. Two further terms reward a lethal clearing hit and protection of an exposed HQ lane. Opposing seats use their ordinary trained weights. Both policies played both seats and both sides of every Hiveform matchup. The same-policy control therefore won exactly half.

The best candidate that entered overwatch used a weight of 8 on lane coverage and zero on the two extra clearing terms at both levels. On 256 fresh games at each difficulty, it won 123 games at Level 2 and 125 at Level 3, against controls of 128. When facing Hiveform it entered overwatch on 148 of 1,062 eligible turns at Level 2 and 127 of 913 at Level 3. In this sample, increasing use of the mechanic did not yield a competitive improvement. [Level 2 challenger](../evidence/hive-ecology-v2/tactics-level-2.json) · [Level 3 challenger](../evidence/hive-ecology-v2/tactics-level-3.json)

## Containment and second-apex outcomes

On 400 fresh deal blocks starting at seed 2600000, Hiveform faced each of the four existing factions in both seats. The catalogue decks and original trained policies played 3,200 matches per difficulty under the experimental ENV curve. The instrumented death handler counts a Mutator destroyed while the resulting ENV is still below eight, including deaths during upkeep. Recalls never count. The evolution ledger counts the three distinct apex card IDs, with one copy of each in the deck. Recalling and evolving the same card again leaves that count unchanged.

| Conditional Hiveform wins | Level 2 | Level 3 |
| --- | ---: | ---: |
| All games | 1,394/3,200 | 1,250/3,200 |
| Both Mutators destroyed before ENV 8 | 1/61 | 0/4 |
| All other games | 1,393/3,139 | 1,250/3,196 |
| Two or more distinct apexes evolved | 47/50 (94.0%) | 12/19 (63.2%) |

Early loss of both Mutators was associated with a much lower Level 2 win rate. Only four Level 3 games met the condition. The second-apex win rate exceeds the below-75% acceptance threshold at Level 2. [Level 2 matches](../evidence/hive-ecology-v2/rare-events-level-2.csv) · [Level 3 matches](../evidence/hive-ecology-v2/rare-events-level-3.csv)

Every qualifying two-apex game was replayed on the same deal. At the first attempted evolution of a second distinct apex, the engine restricted further evolutions to the first apex's card ID and the AI picked another legal action. The restriction stayed in effect for the rest of that match, including simulated continuations. The median intervention round was 12 at Level 2 and 10 at Level 3.

All 50 Level 2 winners stayed the same. At Level 3, 18 of 19 winners stayed the same and one Hiveform defeat became a victory. These results explain why weakening the second evolution alone is unlikely to fix the Level 2 statistic. Positions where the policy chose it already strongly favoured Hiveform. On 5 December the owner accepted leaving the observed second-apex rate after these trials. Further tuning to reach 75% is deferred. [Level 2 paired replays](../evidence/hive-ecology-v2/apex-counterfactual-level-2.csv) · [Level 3 paired replays](../evidence/hive-ecology-v2/apex-counterfactual-level-3.csv)

## Reproduction

From the repository root, build the experimental scorer in a new directory. The resulting executable supports both the catalogue scorer and the additional Hiveform weights. Both studies write their results under `evidence/hive-ecology-v2/`.

```sh
matchup_work=$(mktemp -d)
PYTHONPATH=design python3 -c 'from ecology_env import build; from pathlib import Path; import sys; build(Path(sys.argv[1]),train_actions=True)' "$matchup_work"
python3 design/ecology_matchup_decks.py "$matchup_work/env-arena"
python3 design/ecology_matchup_policy.py "$matchup_work/env-arena"
python3 design/ecology_joint.py "$matchup_work/env-arena" 2
python3 design/ecology_joint.py "$matchup_work/env-arena" 3
python3 design/ecology_env.py --half-bank --seed 1285000 --blocks 40 --curves soft_one
```

The behavior audit, tactics challenger and rare-event counterfactual use separate staged binaries. Run from the repository root.

```sh
trial_build() {
  PYTHONPATH=design python3 -c 'from ecology_env import build; from pathlib import Path; import sys; build(Path(sys.argv[1]), **({sys.argv[2]: True} if len(sys.argv)>2 else {}))' "$@"
}
behavior_work=$(mktemp -d)
trial_build "$behavior_work"
python3 design/ecology_behavior.py "$behavior_work/env-arena"
python3 design/ecology_rare.py "$behavior_work/env-arena"
tactics_work=$(mktemp -d)
trial_build "$tactics_work" tactics
python3 design/ecology_tactics.py "$tactics_work/env-arena"
counter_work=$(mktemp -d)
trial_build "$counter_work" counterfactual
python3 design/ecology_apex_counterfactual.py "$counter_work/env-arena" 2
python3 design/ecology_apex_counterfactual.py "$counter_work/env-arena" 3
```

## Concealed cards and neutral raids

An audit found that the neutral rules used a face-down unit’s printed cost when picking a spawn and its artillery classification when picking a raid target. Spawn ranking now treats a face-down rear card as occupied, without using its printed generation or cost. A concealed unit blocks an empty-rear HQ raid. Mobs can attack a revealed support or artillery unit behind them, or select the weakest adjacent forward fighter when the rear unit is concealed.

With the same 800 deals per level, the before-and-after comparison produced the same winner in all 1,600 games. Using the experimental ENV curve and exact half-weight banked supply, the initial raid leader received 615/941 spawns (65.4%) at Level 2 and 480/675 (71.1%) at Level 3. Mob HQ damage was 6.1% and 3.1% respectively. [Level 2 matches](../evidence/hive-ecology-v2/visible-raid-half-env-confirm-1285000-level-2.csv) · [Level 3 matches](../evidence/hive-ecology-v2/visible-raid-half-env-confirm-1285000-level-3.csv)

```sh
python3 design/ecology_env.py --half-bank --seed 1285000 --blocks 40 --curves soft_one --output-prefix visible-
```

## Balance experiment stopping rule (2026-12-05)

Starting with the next experiment, spend at most two new tuning attempts per unresolved balance target. Count each distinct adjustment evaluated against the baseline on matched deals as one attempt. Record the adjustment, seeds, measured result and target after each attempt. If the second adjustment still misses, mark the target deferred, keep the measured shortfall in this log and move to the next item. The second-apex win rate is already deferred.

### Raid targeting, attempt 1 of 2

Banked supply contributed one quarter of a point per unit of stock. Each face-up rear generator contributed one point and each living forward fighter subtracted one. The simulator compared the exact scores, with ties producing no spawn. For each variant, the initial leader was whoever led under that variant's score when ENV reached 8. Games tied at that point are excluded from its leader share. The frozen value network kept its trained inputs.

| Seed block | Difficulty | Leader spawns with half-weight stock | Leader spawns with quarter-weight stock | Mob share of HQ damage, quarter weight | Median rounds |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1285000 | 2 | 615/941 (65.4%) | 659/927 (71.1%) | 6.2% | 10 |
| 1285000 | 3 | 480/675 (71.1%) | 488/672 (72.6%) | 3.2% | 9 |
| 3105000 (fresh) | 2 | 628/931 (67.5%) | 659/914 (72.1%) | 6.0% | 10 |
| 3105000 (fresh) | 3 | 406/599 (67.8%) | 438/622 (70.4%) | 3.2% | 9 |

Each row compares 800 identical deals across the two variants, verified by both faction IDs and both shuffle seeds. On the fresh block, two winners changed at each difficulty. Quarter-weight stock met the 70% raid target in both blocks at both difficulties, narrowly at Level 3 on the fresh block. This closes tuning for the raid target after one attempt under the experimental ENV curve. The owner subsequently adopted this rule and the tested ENV curve for the main game.

Reproduce each quarter-weight block with `python3 design/ecology_env.py --bank-divisor 4 --seed SEED --blocks 40 --curves soft_one`, substituting either seed above. For the comparator, replace `--bank-divisor 4` with `--half-bank --output-prefix visible-`. [Fresh Level 2 matches](../evidence/hive-ecology-v2/raid-bank-4-env-confirm-3105000-level-2.csv) · [Fresh Level 3 matches](../evidence/hive-ecology-v2/raid-bank-4-env-confirm-3105000-level-3.csv)

### Other acceptance measures on the fresh raid block

With catalogue cards and quarter-weight banked supply on seed block 3105000, upkeep exceeded available supply on 0.39% of Level 2 turns and 0.36% of Level 3 turns. First-spawn recipients won 15.4% of 390 Level 2 games against a forecast of 19.5%, within five points. At Level 3 they won 16.6% of 283 games against a forecast of 23.3%, a 6.7-point gap. The Level 3 forecast criterion remains open on these deals.

Hiveform lost 6.80 and 6.07 units per game at Levels 2 and 3. Republic had the most losses at both levels, 9.49 and 7.23, across 320 games per faction per level. Neutral deaths are excluded. Hiveform chose Chitin Plating six times against Republic and Acid Glands six times against Automaton at Level 2. At Level 3 both counts were two. At both difficulties the reverse choices were zero. Spore Sacs went unused across all four opponents. The observed matchup preference rests on few evolutions.

### Hiveform matchup band, deferred after two attempts

Each private variant started from the catalogue deck and trained policies, with the experimental soft/hard ENV increments of 1 and ⅓ and quarter-weight banked supply. Attempt 1 increased Brood Pool's printed generation from 1 to 2. Attempt 2 restored its generation to 1 and reduced Acid Spitters' deployment cost from 2 to 1. The private builds played 1,280 games in total. The comparator was the 640 Hiveform games from the archived quarter-weight catalogue run. Both faction IDs, both shuffle seeds and seating matched in every comparison.

| Hiveform wins per 80 games | Republic VI | Southern Empire | Automaton Network | Human Continuity Project |
| --- | ---: | ---: | ---: | ---: |
| Level 2 catalogue | 45 | 19 | 41 | 38 |
| Level 2 Brood Pool income | 58 | 29 | 52 | 48 |
| Level 2 Acid Spitters cost | 50 | 28 | 47 | 44 |
| Level 3 catalogue | 48 | 21 | 30 | 32 |
| Level 3 Brood Pool income | 56 | 26 | 45 | 44 |
| Level 3 Acid Spitters cost | 54 | 29 | 38 | 47 |

The target was 36–44 wins in every column. Both changes helped against the Empire, but neither reached 36 wins at either difficulty. They also increased Hiveform's existing advantage against Republic. Matchup tuning is deferred under the two-attempt limit. Production retains the catalogue cards.

Reproduce with `python3 design/ecology_env.py --seed 3105000 --blocks 40 --curves soft_one --bank-divisor 4 --card-trial brood-income`, then repeat with `--card-trial spitter-cost`. [Brood Pool L2](../evidence/hive-ecology-v2/brood-income-raid-bank-4-env-confirm-3105000-level-2.csv) · [Brood Pool L3](../evidence/hive-ecology-v2/brood-income-raid-bank-4-env-confirm-3105000-level-3.csv) · [Acid Spitters L2](../evidence/hive-ecology-v2/spitter-cost-raid-bank-4-env-confirm-3105000-level-2.csv) · [Acid Spitters L3](../evidence/hive-ecology-v2/spitter-cost-raid-bank-4-env-confirm-3105000-level-3.csv)

### First-raid forecast, attempt 1 of 2

The Level 3 value head overestimated the first mob recipient's win rate by 6.3 points across 559 qualifying games on blocks 1285000 and 3105000. An adjustment fitted on those two blocks multiplies the forecast odds by 0.329. This adjustment applies only to reporting at the first raid. The gameplay search kept its original value function. Level 2 retained its original forecast.

A new block starting at 3651000 supplied 800 games per difficulty, with 40 distinct deals per pairing in both seats. The fit and evaluation shared no match keys. All three forecasts below use the board state immediately after the first spawn and before the recipient chooses an action.

| Forecast | First-spawn recipient wins | Mean forecast | Forecast minus observed | Brier score |
| --- | ---: | ---: | ---: | ---: |
| Level 2 original | 85/395 (21.5%) | 23.1% | +1.53 points | 0.0447 |
| Level 3 original | 67/301 (22.3%) | 26.6% | +4.31 points | 0.0658 |
| Level 3 calibrated | 67/301 (22.3%) | 19.6% | −2.62 points | 0.0584 |

Both original forecasts met the five-point criterion on this block. The adjusted Level 3 forecast undershot the observed rate but reduced absolute error and Brier score. Forecast tuning stops after one attempt. The initial leader also received 732/1,033 and 493/673 eligible spawns. Mob damage accounted for 6.4% and 3.4% of HQ damage.

**Paired first-raid replay.** The simulator replayed all 696 qualifying games. At the first actual mob spawn it removed that mob before either side could act, preserving supply, draw, faction spawns and subsequent raid opportunities. Every replay verified exactly one removal, on the same recipient side as in the baseline. At Level 2 the winner changed in 12/395 games. Removing the mob turned seven recipient losses into wins and five wins into losses, for a net gain of 0.5 percentage points. At Level 3 the winner changed in 16/301 games, with 13 gains and three losses, a net gain of 3.3 points. These pairs measure the effect of the first spawn, including downstream responses. Later mobs can still affect either outcome.

Reproduce the baseline with `python3 design/ecology_env.py --bank-divisor 4 --seed 3651000 --blocks 40 --curves soft_one`, then run `python3 design/ecology_raid_forecast.py` and `python3 design/ecology_first_raid.py`. [Forecast evidence](../evidence/hive-ecology-v2/first-raid-forecast.json) · [Level 2 paired replays](../evidence/hive-ecology-v2/first-raid-paired-3651000-level-2.csv) · [Level 3 paired replays](../evidence/hive-ecology-v2/first-raid-paired-3651000-level-3.csv)

### Swarm attrition, deferred after two attempts

On block 3651000, The Mother first gained an additional opportunity to call a deck Swarmling on face-up deployment after overwatch resolved. In the separate second build her original timing was restored and a face-up rear Brood Pool could hatch a returned Swarmling on turn start when no Mother was present. Both trials consumed an actual deck card and required an empty forward slot. Each trial replayed all 320 Hiveform games per difficulty. The other six pairings used their identical catalogue results, yielding 320 appearances for every faction per difficulty.

| Rule | Level 2 losses per game, Hiveform / Republic | Level 3 losses per game, Hiveform / Republic |
| --- | ---: | ---: |
| Catalogue | 6.83 / 9.69 | 5.61 / 7.90 |
| Mother on deployment | 6.89 / 9.72 | 5.73 / 7.95 |
| Brood Pool hatches returned Swarmlings | 7.17 / 9.76 | 5.74 / 7.94 |

Republic had the most casualties under every configuration. Median Hiveform game length stayed at ten rounds on Level 2 and nine on Level 3. The Brood Pool trial raised Level 2 wins against Republic from 47 to 51 per 80 matches. The target of leading all factions in losses per game is deferred. Both private spawning variants were discarded. [All faction losses, wins and match durations](../evidence/hive-ecology-v2/hive-swarm-attrition.json)

Reproduce each trial using `python3 design/ecology_env.py --bank-divisor 4 --curves soft_one --seed 3651000 --blocks 40 --card-trial TRIAL`, substituting `mother-arrival` and `pool-respawn`, then run `python3 design/ecology_attrition.py`.

### Evolution choices, deferred after two attempts

The catalogue policy rewards Adapted Metabolism at ENV 8 even when a Mutator protects the apex or the apex is Hard. The first private scorer rewarded Spore Sacs when the apex could reach a forward target with a neighbor and gave the ENV bonus only when Metabolism would actually prevent damage. The second scorer also saved the GENE whenever Metabolism would prevent no current damage. Other evolution choices and the learned action weights stayed fixed.

| Block and policy | Level 2 Hiveform wins / 320 | Level 2 uses, Plating / Acid / Spores / Metabolism | Level 3 wins / 320 | Level 3 uses, same order |
| --- | ---: | --- | ---: | --- |
| 3651000, catalogue | 144 | 8 / 13 / 0 / 35 | 144 | 6 / 0 / 1 / 19 |
| 3651000, tactical score | 144 | 10 / 12 / 2 / 32 | 145 | 5 / 0 / 1 / 19 |
| 3651000, save GENE | 146 | 15 / 13 / 3 / 11 | 147 | 4 / 2 / 1 / 6 |
| 3928000, catalogue | 136 | 15 / 8 / 0 / 31 | 130 | 10 / 3 / 2 / 48 |
| 3928000, save GENE | 136 | 19 / 10 / 0 / 14 | 131 | 12 / 3 / 7 / 21 |

On the independent block, saving GENE reduced Metabolism purchases at both difficulties. At Level 2 every winner stayed the same. Against Republic the challenger chose Plating 14 times and Acid once; against Automaton it chose Acid four times and Plating once. At Level 3 three winners changed, for one net additional win. Against Automaton it still chose Plating four times and Acid only once. Neither challenger established the requested faction-specific pattern across both difficulties. The production scorer stays in place and this target is deferred. [Level 2 confirmation](../evidence/hive-ecology-v2/evolution-reserve-3928000-level-2.csv) · [Level 3 confirmation](../evidence/hive-ecology-v2/evolution-reserve-3928000-level-3.csv)

Reproduce attempt one with `python3 design/ecology_evolution_policy.py` and attempt two with `--reserve`. For the independent block run with `--seed 3928000` once with `--catalogue` and once with `--reserve`.
