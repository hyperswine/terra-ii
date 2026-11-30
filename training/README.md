# Train the attack-target evaluator

This first experiment evolves a five-weight integer model against Terra II’s original greedy AI. It learns which legal target to attack. The existing planner chooses deployments, movement, abilities and which units act. Each ordinary attack is scored against the board at the instant it is executed. The simulator applies the same actions and rules as the game.

## Run

From the Terra II repository, with sibling `fprisc` (built `fpr` executable) and `qos` checkouts:

```sh
python3 -B training/train.py --backend sol --out build/train-sol
python3 -B training/train.py --backend native --workers 4 --pairs 128 --generations 12 --out build/train-native
```

The Python launcher stages imports, invokes the compiler or VM and saves JSON. Match execution, scoring, mutation and selection all run in the shared training program. The Sol reference executes bytecode with JIT and GPU disabled. The native backend compiles to host CPU code and runs independent matches through FP-RISC parallel vectors. Each generation has eight matches per seed pair across the four candidates. Use at least 64 pairs to give four native workers 128 jobs apiece. GPU kernels are outside this pilot.

A fresh output directory receives one checkpoint per generation and a held-out evaluation. To continue the pilot checkpoint for four more generations:

```sh
python3 -B training/train.py --backend native --workers 4 --pairs 128 --generations 16 --resume training/pilot/champion.json --out build/train-continued
```

## Model and experiment

The `terra-target-v1` weights multiply, in order, an HQ-target indicator, predicted HP removed, a lethal unit hit, exposed enemy ATK and exposed generator output. Inputs use raw board units. A lethal HQ hit has priority. The model uses visible board information and normal armour rules. A face-down unit has known occupancy and a fixed unknown-target score. Reaction fire and ambush are resolved by the simulator after a target is chosen. Candidate ties resolve in stable action order.

The learner sees its hand, public board, factions, ENV and turn information. Opponent hand contents, deck orders, private seed and face-down card stats are excluded from its view. The opponent runs the shipped greedy planner on its usual state. A startup fixture varies hidden identities, hands, decks and the seed and checks the public boards and decision for equality.

Each generation compares the current parent and three seeded mutations on identical deals against the greedy opponent. Each seed is played from both seats, keeping the faction and deck with the policy on the swap. A block of 16 seeds covers every ordered faction pairing, including mirrors. Fitness is wins minus losses. A match still running at the end of round 100 earns zero and is counted separately. Ties retain the earliest candidate. Held-out seeds are disjoint from training. Both the initial and selected policies are tested against the same greedy opponent.

## Selected five-weight model

Three native four-worker runs trained from the initial weights for 48 generations each, using 128 seed pairs per generation and starting seeds 16000, 32000 and 48000. Across 147,456 training games, nine checkpoints (generations 12, 24 and 48 from each run) qualified for comparison with the pilot on 2,048 common validation games. Generation 24 from seed 48000 won the most, 1,750. Its weights in schema order are `[-35, 12, 44, 16, -4]`. Lethal HQ damage retains explicit priority. [Selected checkpoint](target-v1/champion.json) · [Evaluation and seed schedules](target-v1/evaluation.json).

On a separate 4,096-game test against the greedy AI, the selected model won 3,414 and the pilot won 3,277 on identical deals. The gain was 3.34 percentage points (approximate paired 95% interval 2.65–4.04, grouping the two seats per deal and stratifying by faction pairing). On another 4,096 games directly against the pilot, the selected model won 2,298. Both sides used the same planner and public observations in that comparison. All test matches finished. A 32-game Sol bytecode check reproduced the native result, 25 wins and 7 losses.

To reproduce the selected training run from the initial weights:

```sh
python3 -B training/train.py --backend native --workers 4 --pairs 128 --seed 48000 --generations 24 --out build/target-v1-seed48000
```

## First run

On the local Apple M4, 12 generations of 128 pairs trained on 12,288 games. On the 256 held-out games, the initial weights won 146 (57.0%) and the selected weights won 195 (76.2%). Neither evaluation had a truncation. This measures targeting against one fixed opponent. A full policy network, learned opponents and replay verification remain future milestones. [Champion checkpoint](pilot/champion.json) · [held-out counts](pilot/held-out.json).

The pilot used Terra II rules from `c19ed17`, FP-RISC `8c972cfb` and QOS modules from `182aa4f`. The 12-generation native runs on one and four workers produced byte-identical checkpoints and held-out counts. A smaller three-generation run (16 pairs per generation) produced byte-identical files in pure Sol and native FP-RISC.

### Watch three held-out matches

These accelerated spectator recordings use the generation-12 pilot checkpoint. The header identifies its side. The near side is labelled “you” in the game HUD.

| Champion | Greedy opponent | Seed | Rounds | Full recording |
| --- | --- | ---: | ---: | --- |
| Human Continuity Project | Republic VI | 67075 | 11 | [Watch · 34 s](../evidence/trained-matches/01-continuity-republic.mp4) |
| Automaton Network | Southern Empire | 67078 | 8 | [Watch · 26 s](../evidence/trained-matches/02-network-empire.mp4) |
| Human Continuity Project | Southern Empire | 67079 | 5 | [Watch · 14 s](../evidence/trained-matches/03-continuity-empire.mp4) |

The graphical matches and independent native runs agreed on every combat log entry (132, 98 and 45), round count, winner and final HQ health.
