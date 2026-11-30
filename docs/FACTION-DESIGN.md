# Faction specialisation experiment, 2026-12-01

The four-card **tempered** catalogue improved the balance of the six cross-faction matchups in the initial matched tests. Median duration stayed at nine rounds. The retrained general action scorer is the strongest of the evolved checkpoints tested on these rules. The catalogue and models are experimental. Production adoption requires a separate approval. [Design proposal](2026-12-01-FACTION-SPECIALISATION-AND-CARD-POWER-CURVES.md) · [Credit audit and plots](CARD-CREDIT-SYSTEM.md) · [Experiment evidence](../evidence/faction-design-v1/)

## From credits to card variants

The original budgets flagged 57 of 64 cards at the 25% deviation threshold. Only three cards cost more credits than their budgets: Persistent Drone Fleet, Cascading Probe Lattice and Sword Wardens. The Network's two five-cost cards used 13 and 19 credits against budgets of 64. Filling that entire gap would have made a large gameplay change based on an illustrative price list.

Two private packages tested a smaller change per faction. The tempered package increases Mobile Convoy MkII’s generation by one, Conscript Levy’s HP by one, The Remainder’s ATK by one and Sanctuary Guard’s HP by one. The specialised package gives the Levy one ATK instead of HP and also removes one HP from Persistent Drone Fleet. Each edit was tested on its own before comparing the packages. The scripts apply overlays in temporary copies of the catalogue. [Variant definitions](../design/variants.json) · [Tempered catalogue audit](../evidence/faction-design-v1/candidate-audit/card-credit-audit.csv)

## Matched faction results

Each profile used the same shuffles, faction assignments, policy seats and deck swaps. A split contains 64 deals, each played four ways. The frozen eight- and twelve-weight full-action scorers played both sides. Selection used seed 460000 onward; confirmation used 470000 onward. The selection criterion was the root-mean-square deviation of the six unordered cross-faction matchup scores from 50%. Mirror games are retained in the ledgers and excluded from that metric. Lower values indicate more even matchups.

| Profile | Selection deviation | Confirmation deviation |
| --- | ---: | ---: |
| Existing cards | 13.74 percentage points | 19.43 percentage points |
| Specialised | 13.86 percentage points | — |
| Tempered | 12.24 percentage points | 14.93 percentage points |

| Faction | Existing cross-faction score | Tempered cross-faction score |
| --- | ---: | ---: |
| Republic VI | 30.2% | 37.5% |
| Southern Empire | 55.2% | 57.3% |
| Automaton Network | 52.1% | 44.8% |
| Human Continuity Project | 62.5% | 60.4% |

Each displayed faction score covers 96 non-mirror observations on the confirmation split. First-seat wins across all 256 games moved from 79.3% to 76.6%. Seat advantage remains large. [Selection ledger](../evidence/faction-design-v1/selection.json) · [Matchups by seat](../evidence/faction-design-v1/matchup-matrix.csv) · [Individual games](../evidence/faction-design-v1/matched-games.csv.gz)

## Sensitivity and calibrated prices

One extra point of Levy ATK improved Empire score by 9.4 percentage points on the selection deals (paired deal bootstrap 95% interval +3.1 to +16.7). One extra Levy HP improved it by 2.1 points (0.0 to +5.2). The convoy generation probe shifted Republic score by +4.2 points (−1.0 to +10.4). The Remainder’s ATK and Sanctuary Guard’s HP produced no changed faction scores in that split. Some deployments, damage and survival observations still changed. The CSV records paired shifts in damage, generation, deployments of the edited card, its observed turns alive, duration, ability uses and board power. Observed living turns include survivors at match end. [Card sensitivity results](../evidence/faction-design-v1/card-sensitivity.csv)

An alternative price file takes the same-card ATK-to-HP score ratio of 4.5, shrinks it halfway toward the original 3 and rounds to four credits per ATK. It fits one common scale factor of 0.513 for the budgets, preserving the proposed relative faction shapes before integer rounding. With the revised attack price held fixed, leave-one-card-out mean absolute budget error fell from 14.19 to 3.98 credits. That measures fit to the catalogue. One Empire unit provides limited evidence about the value of attack for other factions or tiers. [Alternative prices](../evidence/faction-design-v1/calibrated-pricing.json) · [Fit](../evidence/faction-design-v1/credit-fit.json) · [Repriced cards](../evidence/faction-design-v1/calibrated-audit/card-credit-audit.csv)

## What happens on the board

Effective board power weights a living unit’s nominal credits by its remaining fraction of maximum HP and applies a 0.7 factor to a face-down unit. The round CSV records owner-turn-end snapshots, before ENV resolves. Stock is the remaining stock after actions. Generation and net income refer to the turn start. The ledger separates the acting side’s combat losses, enemy credits removed and subsequent ENV losses. Ability HP measures immediate healing or damage. Aura coverage sums potential attack and armour bonuses across occupied slots. Eventual score among surviving observations is an empirical outcome estimate. The trained value network is evaluated separately.

On the confirmation deals, Republic’s mean round-five effective power increased from 42.9 to 50.0 credits. All 128 Republic side observations still contributed at that point. By round 12 only 17 tempered Republic side observations remained. The round CSV includes distinct active matches, side observations and their eventual wins, draws and losses. These counts matter when comparing late-game trajectories. [Realised curves](../evidence/faction-design-v1/realised-curves.png) · [Round telemetry](../evidence/faction-design-v1/faction-power-curves.csv)

The independent replay driver consumed both players’ stored actions, checked that each was legal in the expected round and seat, and reproduced the outcomes of all 77 recorded matches. In deal 470006 the extra Levy HP let it attack the HQ in round eight. The Network still won in round 13. In deals 470001 and 470011 the reviewed action sequences and winners were identical under both catalogues. These examples illustrate why aggregate win rate and within-match observations both matter. [Review transcripts](../evidence/faction-design-v1/reviewed-matches.txt) · [Recorded actions](../evidence/faction-design-v1/logical-replays.json.gz)

## Results after retraining

| Matched evaluation under tempered rules | Result |
| --- | --- |
| Retrained generalist against archived full-action scorer | 698–326 over 1,024 fresh games (68.2%, whole-deal 95% interval 66.0–70.3%). It also beat the five-weight targeting champion 630–394 on a separate test. |
| Faction-specialised scorers | 681–343 against the archived generalist, then 484–540 against the retrained generalist. The latter scored 47.3% for the specialists (45.8–48.6%). |
| Historical league | The retrained full-action policy beat greedy 56–8, the small neural opponent 39–25, the wide opponent 40–24 and the historical RL candidate 39–25. Each pairing covers 16 deals. |
| Neural value | On the same 5,087 fresh observations, outcome mean squared error fell from 0.477 for the archived model to 0.463 for the retrained model. Choosing the highest-valued immediate successor still lost 2–62 in the small action test. |
| Search and distillation | The MCTS teacher beat the new generalist 39–25 on 16 held-out deals. Its student agreed with 960 of 1,589 teacher decisions (60.4%). The evolved prior agreed on 1,417 (89.2%). |
| Frozen neural student | On 64 additional deals against the new generalist, the retrained student won 105/256 (41.0%) and the archived student won 66/256 (25.8%). The generalist remains the stronger direct player. |

The generalist is the experimental reference. A further 1,024 games **per catalogue** pitted it against the archived scorer on identical unseen deals starting at 440000. Cross-faction matchup deviation improved from 12.21 to 10.63 percentage points. The paired 95% interval for the change was −3.02 to +0.18 points. It includes zero, so the stronger-AI test leaves the size and reliability of the balance gain open. Republic against the Project still scored only 29.7% in both catalogues. Human playtesting and broader deal coverage are warranted before adopting these changes.

[Generalist and specialist duels](../evidence/faction-design-v1/models/tempered/specialists.json) · [Historical league](../evidence/faction-design-v1/models/tempered/league/matrix.json) · [Matched value test](../evidence/faction-design-v1/models/tempered/matched-value.json) · [Search student](../evidence/faction-design-v1/models/tempered/student/evaluation.json) · [Frozen student test](../evidence/faction-design-v1/models/tempered/retrained-student-duel.json) · [Stronger-AI balance confirmation and seed ledger](../evidence/faction-design-v1/models/tempered/balance-confirmation.json)

## Reproduction

The action scorer starts from the archived full-policy checkpoint and evolves for 24 generations. Four independent faction weight vectors then undergo 16 rounds of mutation and per-faction validation against historical and current opponents. The state-value network learns terminal outcomes. The action network learns from root-sampled MCTS. Both neural networks train through the existing macOS Core ML worker. The reward remains +1 for victory, 0 for a draw and −1 for defeat. Training uses the private overlay for all simulators, MCTS rollouts and evaluations. [Catalogue fingerprint and rules](../evidence/faction-design-v1/models/tempered/rules.json) · [Checkpoints](../evidence/faction-design-v1/models/tempered/)

The recorded run used the Terra II source tree at `98a68e1`, FP-RISC `6630a8e6` and QOS `e71e042` on the M4. The selection ledger contains 2,816 games across both splits, excluding repeated controls and the separate model-training tournaments.

From the repository root with matplotlib on the active Python path, run the following into a fresh output tree. The calibrate command produces the audits, matched games, diagnostics, fit and replays. Training uses the catalogue selected in that output tree. Neural training needs the macOS Core ML worker and its runtime cache.

```sh
sol design/audit.sol --out build/faction-design-v1
sol design/calibrate.sol --out build/faction-design-v1
python3 -B design/experiment.py train --out build/faction-design-v1
python3 -B tests/balance/design_check.py build/faction-design-v1
```
