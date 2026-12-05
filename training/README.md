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

## Neural evaluator and Metal benchmark

The first accelerator experiment scores legal attack targets with a 32-input, 16-hidden-unit ReLU network and a scalar output. Its 545 weights and biases use deterministic random initialization (seed 545). This fixture measures backend agreement and speed. The five-weight champion remains the trained policy.

On an Apple M4, the pure Sol F64 reference and Metal F32 scorer chose the same target on all 572 decisions from 32 matches, including 433 decisions with multiple legal targets. The maximum absolute difference across 1,238 candidate scores was 5.27e-8. CPU F32 and Metal F32 also reproduced the same sequence of candidate groups and final outcomes in live matches. The parity thresholds are zero move disagreements and absolute error at most 1e-5.

| Candidates per batch | Pure Sol F64 | Metal F32 |
| ---: | ---: | ---: |
| 1 | 0.234 ms | 0.185 ms |
| 16 | 3.75 ms | 0.206 ms |
| 128 | 30.5 ms | 0.394 ms |
| 1,024 | 235.5 ms | 0.632 ms |

Sol timings cover the forward pass in the bytecode VM. Metal timings include Python packing, local pipe transfer, GPU submission, synchronization and score readback. Both use resident weights and exclude model loading. The Metal process compiles one fused scoring kernel and reuses three shared buffers. All four batch sizes use recorded candidates in stable order.

With four simulators playing live games, the native CPU neural scorer sustained 3,175 matches/s and Metal sustained 533 matches/s. The existing four-worker FP-RISC champion ran 7,175 matches/s. These are medians of six rotating-order runs of 256 matches on the same seeds. The two neural backends use identical weights, inputs, simulator code and process boundaries. The champion has a different policy, may play different-length games, and scores in-process. A single targeting decision, including the scoring round trip and first-best selection on already normalized inputs, took a median of 5.54 µs on native CPU and 131 µs on Metal. Four simultaneous games supply too few candidate rows to amortize GPU submission in this implementation. [Raw timings and trace digest](neural/m4-results.json)

### Reproduce on macOS

With the sibling checkouts described above and a Metal-capable Mac, run from the repository root:

```sh
python3 -B training/neural/bench.py --out /tmp/terra-neural.json --trace /tmp/terra-decisions.json
```

The benchmark builds the native simulator and Objective-C worker with the local FP-RISC compiler and macOS SDK. Pure Sol runs with the JIT, GPU and table optimizations disabled. The default trace covers both seats of seeds 72000–72015. Throughput runs extend that range through seed 72127. The recorded run used macOS 27.2.1 arm64, FP-RISC revision `2c639714` and QOS revision `182aa4ff`.

The feature schema `terra-target-features-v1` uses the acting seat’s masked board. Each legal target yields one row. The wire representation contains raw integers, and inference divides every value by 16. Feature order is defined below and implemented in [probe.fpr](neural/probe.fpr).

| Columns (1-based) | Values in order |
| --- | --- |
| 1–11 | Own and opposing HQ HP, own and opposing stock, own and opposing net income, own hand count, turn number, ENV, own faction, opposing faction |
| 12–16 | Attacker column, HP, effective ATK, veterancy, age |
| 17–24 | Target zone, column, signed column offset, HQ flag, rear flag, HP, ATK, effective armor |
| 25–32 | Target veterancy, face-down flag, mode, charge, generator output, estimated HP removed, estimated lethal hit, estimated lethal HQ hit |

HQ targets take HP from the opposing HQ and use zero for unit-specific stats. Face-down units use the shared public placeholder. The first highest-scoring target wins ties in the existing HQ, forward, rear enumeration order. The rule engine resolves the chosen attack, including reactions. Parameters are 16 bias-first hidden rows followed by one bias-first output row. The transport uses little-endian F32 on arm64 macOS. The experiment requires neither a QOS SDK change nor a GPU to play Terra II.

## Train and evaluate with Core ML

On macOS 15 or later with a Swift toolchain, the neural trainer uses Core ML tensors for both the forward pass and backpropagation. Select `coreml` for the CPU-and-GPU policy or `coreml-cpu` for CPU-only execution. The Swift worker retains FP32 parameters and Adam state between updates. The default network has 545 parameters. Both backends read and write the same checkpoint format. The battle simulator and live game's targeting policy are independent of this training backend.

```sh
python3 -B training/train.py neural --backend coreml --seed 240000 --pairs 256 --out build/coreml-fit
python3 -B training/train.py neural --backend coreml-cpu --evaluate training/neural/coreml-v1/champion.json --seed 256384 --pairs 256 --out build/coreml-check
```

Training distills the five-weight champion. The teacher plays both seats against the greedy opponent and labels every legal attack target with its score under the shipping policy. The learner minimizes mean squared error on those scores, capped at 512 for lethal HQ attacks and divided by 128. Training shuffles candidate rows each epoch and updates on batches of 512. Validation counts multiple-choice attacks where the network selects any highest-scoring teacher target. Equal teacher scores can yield different subsequent games. The trainer keeps the checkpoint with the best agreement and breaks ties by validation loss. It stops after 16 epochs without a cumulative gain of 0.1 percentage point, or at the epoch limit. The run report identifies which condition fired. Training, validation and test use disjoint deals. The final test includes live games from each seat.

The M4 run used 22,416 candidate rows from 512 training games. It reached 100% validation agreement at epoch 42 and stopped at epoch 58. On unseen deals the checkpoint chose a top-scoring teacher target in 8,088 of 8,088 multiple-choice decisions. Against the greedy AI on 512 held-out games, the initial network won 266, the selected network won 436, and the teacher won 431. This measures transfer of the teacher's policy. The five-win difference is too small to establish superiority. [Selected checkpoint](neural/coreml-v1/champion.json) · [Epoch history and test results](neural/coreml-v1/evaluation.json)

A Metal capture on the M4 recorded the Core ML backward pass, including Metal Performance Shaders matrix buffers and compute pipelines. The selected checkpoint's scores agreed with pure Sol to within 2.35e-7 on the held-out reference batch. All 545 gradients agreed with an independent scalar derivative to within 7.46e-8. To capture a gradient locally, set `MTL_CAPTURE_ENABLED=1` and `TERRA_GPU_CAPTURE` to a fresh absolute path ending in `.gputrace` when invoking the GPU backend. The native runtime chooses device placement within Apple's selected compute policy. [Apple compute-unit documentation](https://developer.apple.com/documentation/coreml/mlcomputeunits/cpuandgpu)

At the training batch size of 512, median round-trip gradient latency was 0.65 ms with Core ML CPU-only and 1.52 ms with GPU enabled on this M4. This comparison alternated backends for 50 measured batches with identical rows and weights and includes host packing and readback. CPU-only is the faster choice for the current small network on this machine.

### Larger networks on the M4

Use `--hidden 512,512 --batch-size 16384` for the measured GPU training configuration. The model has 32 inputs, two 512-unit ReLU layers, one scalar output and **280,065 parameters**. It uses the same features, teacher, data splits and tie-aware validation as the 16-unit model. Both backends use FP32. Each epoch processes the final partial batch. The worker keeps model and optimizer state across batches and exports the selected weights. The CLI reads both the original JSON checkpoint and larger checkpoints with explicit layer widths, including gzip-compressed JSON.

| Hidden units | Batch rows | CPU epoch | GPU-enabled epoch | Paired training speedup |
| --- | ---: | ---: | ---: | ---: |
| 16 | 512 | 44.7 ms | 84.8 ms | 0.52× |
| 16 | 16,384 | 32.5 ms | 35.9 ms | 0.91× |
| 256, 256 | 16,384 | 67.5 ms | 55.6 ms | 1.22× |
| 512, 512 | 512 | 592.7 ms | 619.9 ms | 0.95× |
| 512, 512 | 16,384 | 121.5 ms | 82.7 ms | **1.47×** |

Each configuration ran one warm-up epoch and ten timed paired epochs. CPU-only and GPU-enabled Core ML received identical initial weights, labels and shuffled row orders, alternating which backend ran first. Epoch time includes shuffling, packing, IPC, forward/backward passes, Adam and validation across 22,416 training rows and the validation split. Compilation, corpus generation, checkpoint I/O and held-out games occur outside these timings. At 512,512 and batch 16,384, the slowest paired speedup was 1.43×. Median standalone gradient latency, including weight upload and gradient readback, was 77.5 ms on CPU and 48.6 ms on GPU. [All paired timings](neural/coreml-wide/m4-scaling.json)

Training stopped after 83 epochs and selected epoch 81. The network agreed with the teacher on 8,052 of 8,088 held-out multiple-choice decisions (99.55%). It won 437 of 512 games against the greedy opponent. The small model won 436 on the same games and agreed with the teacher on all 8,088 decisions. The evidence favors the GPU for training this larger network. The 16-unit CPU model still uses less time per epoch and has comparable playing strength. [Wide checkpoint](neural/coreml-wide/champion.json.gz) · [Training and test report](neural/coreml-wide/evaluation.json)

From the repository root:

```sh
python3 -B training/train.py neural --backend coreml --hidden 512,512 --batch-size 16384 --out build/wide-fit
python3 -B training/train.py neural --backend coreml-cpu --evaluate training/neural/coreml-wide/champion.json.gz --batch-size 16384 --seed 256384 --pairs 256 --out build/wide-check
(cd training && python3 -B -m neural.scale --out /tmp/terra-scaling.json)
```

### Play two checkpoints against each other

From the repository root, put model A first and model B second. The report counts wins, losses and round-limit draws from A’s perspective.

```sh
python3 -B training/train.py duel training/neural/coreml-wide/champion.json.gz training/neural/coreml-v1/champion.json --seed 320000 --deals 256 --out build/wide-vs-small.json
```

Each checkpoint selects ordinary attack targets from its own public board view. Both seats use the same planner for other decisions. Each seed produces four games so each model plays both seats with each faction and shuffled deck. The command runs a same-model mirror control and checks that reversing the checkpoint arguments on one deal reverses the results. Core ML CPU-only is the default for these small inference batches. Use `--backend coreml` for the GPU-enabled policy.

On seeds 320000–320255, the 16-unit model won 525 games and the 512×512 model won 499, with zero draws. The small model scored 51.27% with an approximate 95% interval of 50.39–52.15%, resampling whole four-game deals together. This is a modest advantage in this targeting matchup. The report includes checkpoint hashes, per-seat totals and all four outcomes for each deal. [Head-to-head results](neural/duels/wide-vs-small-320000.json)

### Reinforcement learning from match outcomes

The `reinforce` command starts a new attack-targeting policy from the two saved champions. Its two 528-unit hidden layers contain both networks. An identity layer passes through the small network’s nonnegative ReLU activations, and the output averages the parents’ scores. Cross-connections start at zero and can learn during training. The original checkpoint files are read-only inputs. Their Git revision, paths and SHA-256 digests are pinned in the [foundation manifest](neural/rl-pilot/foundations.json).

```sh
python3 -B training/train.py reinforce --seed 400000 --out build/rl-first
python3 -B training/train.py reinforce --start build/rl-first/candidate.json.gz --seed 500000 --out build/rl-next
```

The second command continues from the saved weights with a fresh optimizer and new deals. Use `--parents PATH_A PATH_B` to choose the two frozen opponents. Without `--start`, those checkpoints also initialize the learner.

During rollout only the learner samples targets, using a softmax over legal moves at temperature 0.2. The opponent plays greedily according to its checkpoint. Each deal runs with both seat and deck assignments. The terminal reward is +1 for a win, −1 for a loss and 0 at the round limit. REINFORCE applies that result to the log probability of the learner’s sampled actions, with one Adam update per round at learning rate 0.0001. Inference during matches uses CPU-only Core ML. Batched updates use the GPU-enabled Core ML backend by default. Both sides use the shipping planner for all decisions other than ordinary attack targeting.

Every fourth round and at the end, the trainer evaluates greedy play on fixed validation deals against both parents. It saves the highest-scoring trained checkpoint, retaining the earlier one on ties. Only after selection does it test that candidate and its initialization on separate deals. The saved candidate can be loaded by the existing `duel` command.

The first pilot ran 12 updates from 576 games. Rounds 4, 8 and 12 tied on the validation pool, so round 4 was retained. On 512 fresh games per opponent it won 259 against the small parent and 257 against the wide parent. The initial ensemble won 258 and 256 on the same deals. In a separate direct matchup the RL candidate and its initialization split 256–256. This pilot verifies the training and checkpoint workflow. It provides no evidence for replacing either parent. A fresh CPU-only round also successfully loaded and updated the selected candidate. [Candidate](neural/rl-pilot/candidate.json.gz) · [Training and held-out results](neural/rl-pilot/evaluation.json) · [Direct duel](neural/rl-pilot/vs-initial.json)

## Full-action policy and search

The native full-action experiments let either side choose deployment, movement, attacks, artillery, abilities, overwatch or the end of its turn. The eight-weight checkpoint is the reference for the value, league and search studies. Each command below creates a fresh output directory. The value and distillation runs use the macOS Core ML worker. [Dated results and limitations](../docs/2026-12-01-FULL-POLICY-RESULTS.md) · [Checkpoints and evaluations](full-v1/)

```sh
policy=training/full-v1/champion.json
python3 -B training/train.py full --seed 630000 --out build/full-evolution
python3 -B training/train.py full --start "$policy" --rounds 16 --seed 780000 --out build/full-movement
python3 -B training/train.py confirm --out build/full-confirmation.json
python3 -B training/train.py value --policy "$policy" --out build/full-value
python3 -B training/train.py search --policy "$policy" --out build/full-search
python3 -B training/train.py league --policy "$policy" --out build/full-league
python3 -B training/train.py distill-search --policy "$policy" --value training/full-v1/value/value.json --out build/full-distillation
python3 -B training/train.py play-full-model training/full-v1/distillation/policy.json --opponent "$policy" --out build/student-duel.json
python3 -B training/train.py replay training/full-v1/distillation/replay.json
python3 -B training/islands.py --policy "$policy" --out build/full-islands
```

For two physical workers, add `--remote user@host` to the islands command. The remote worker needs Python 3, SSH access and a compatible simulator binary. Use `--remote-binary PATH` for a different target architecture. The coordinator checks candidate scores against its local simulator before admitting the worker.

The [faction design study](../docs/FACTION-DESIGN.md) retrains the general policy, faction-specific scorers, state-value network and search student on an isolated experimental catalogue.

The [December AI playtest decks](../docs/2026-12-03-AI-PLAYTEST-DECKS.md) have a dedicated [full-action checkpoint](deck-mix-v1/champion.json). To reproduce its evolutionary training and held-out tournament, run `python design/train_deckmix.py` from the repository root with the deck-study dependencies.

## Level 2 value network data scaling

The [December 3 comparison](value-scale-v1/README.md) evaluates the same network on 1,000, 5,000 and 50,000 self-play matches with held-out prediction, equal-update controls and matched games against Level 2.

The [public battlefield observation pilot](public-value-v2/README.md) adds explicit effect, targeting, movement and board information to the value-guided AI and compares it on the same 5,000-match split.

The [50,000-match card-memory study](memory-value-v3/README.md) compares a player that remembers revealed units with a matched public-board control on two Level 2 tournament schedules.

The [paired move study](memory-preferences-v1/README.md) trains a selector on terminal rollouts from positions where the memory checkpoint and Level 2 disagree.

The [Extended Mode training study](extended-mode-v1/README.md) compares three preset-specific challengers against Level 2 on matched deals.

The [five strategic inputs study](strategic-inputs-v1/README.md) trains signed weights independently against each prior Extended Mode checkpoint.

The [whole-turn search study](whole-turn-v1/README.md) uses the frozen 50,000-match card-memory network to compare plans across alternating player turns.

The [Level 3 strategic-weight tournament and Overwatch audit](search-weights-v1/README.md) tests the five additional terms inside two-turn search against the shipping AI on all four match lengths.
