# Proposal: Terra II self-play trainer and FP-RISC distributed computation

**Date:** 2026-11-30  
**Status:** Draft for discussion; proposed APIs, not implemented contracts  
**Scope:** Terra II learning, replay and capture; a reusable distributed computation bundle for FP-RISC/Sol.

A first local attack-target trainer now runs in Sol bytecode and compiled multicore FP-RISC. [Run the pilot and inspect its held-out results](../training/README.md).

## 1. Intent

Build a small autonomous system that plays Terra II against itself, discovers strategies through competition, retains interesting matches, and can use spare compute on heterogeneous LAN machines. The training algorithm should remain independent of machine placement. The distributed mechanism should be useful for other workloads (simulation, numerical sweeps, procedural generation) rather than being an ML-specific runtime.

The initial system should work on one CPU, scale using local parallel collections, and subsequently distribute immutable jobs across machines. No changes to production game balance are implied by training experiments.

### Existing foundation

- Terra II: [rules](https://github.com/hyperswine/terra-ii/blob/main/src/rules.fpr), [AI](https://github.com/hyperswine/terra-ii/blob/main/src/ai.fpr), [headless tests](https://github.com/hyperswine/terra-ii/blob/main/tests/headless/game.fpr), [hosted match workload](https://github.com/hyperswine/terra-ii/blob/main/tests/balance/matches.fpr), and [benchmark driver](https://github.com/hyperswine/terra-ii/blob/main/tests/balance/run.py).
- FP-RISC/Sol: [neural network example](https://github.com/hyperswine/fprisc/blob/main/sol/examples/nn.sol), [matrix library](https://github.com/hyperswine/fprisc/blob/main/sol/lib/matrix.sol), [ML pipeline](https://github.com/hyperswine/fprisc/blob/main/sol/examples/mlpipe.sol), [parallel collection implementation record](https://github.com/hyperswine/fprisc/blob/main/docs/2026-11-15-PARALLEL-MAP-FOLD.md), and [GPU dispatch](https://github.com/hyperswine/fprisc/blob/main/sol-vm/Sol/Gpu.hs).
- The parallelism document records 512 heuristic matches in 20.67 ms on four native harts and 3.447 s using four Sol bytecode workers on an M4. These are repository-reported historical benchmarks, not measurements of neural inference, search, replay or distributed execution.

## 2. Terra II trainer

### 2.1 Core interfaces

Extract or wrap the existing gameplay transitions so the hosted simulator, graphical game and replay player share the same authoritative rules. Do not fork gameplay into a Python simulator. Keep visual/audio effects and persistence outside the logical transition boundary. Validate accelerated actions against the existing tick-driven execution path.

Illustrative FP-RISC-style interfaces (syntax and concrete types subject to implementation):

```haskell
initMatch : MatchSpec -> State.
observe : State -> Player -> Observation.
legalActions : State -> Player -> List Action.
step : State -> Action -> Result State RuleError.
choose : Genome -> Observation -> List Action -> Seed -> Action.
playMatch : MatchJob -> MatchResult.
```

Legal action enumeration must not reveal hidden information; it must include an end-turn action and be deterministic in ordering. The policy sees only player-visible information, not the opponent's hidden hand, actual deck order, face-down identity or private random state. Search samples plausible hidden states from known information. Re-evaluate after each action, not just once per turn. If multiple actions occur before control passes, search must retain the same player's perspective until the actual turn boundary.

Keep the original greedy AI as a frozen baseline and support mixed opponents. The current side-1 planner can be reused through a perspective swap and translation of all action constructors; verify completeness against the current action type, including abilities.

### 2.2 Model and objective

Start with a feature-weighted evaluator as a sanity baseline, then a 32-input, 16-hidden-unit ReLU network with a scalar output. The latter has 545 parameters including biases (4,360 bytes at F64). Features include own and opponent public HQ health, stock, net supply, generator output, drain, occupied slots, HP, attack, soft/hard counts, readiness, overwatch, charged artillery, public faction information, hand counts and ENV. Include own known hand where practical; define normalization, feature ordering and schema version explicitly. Aggregate features will miss tactical geometry; add per-slot features later rather than assuming the initial model is sufficient.

```haskell
Genome = { w1 : List F64, b1 : List F64,
           w2 : List F64, b2 : F64 }.

evaluate genome observation =
  x = features observation;
  h = reluLayer genome.w1 genome.b1 x;
  dot genome.w2 h + genome.b2.
```

Fitness is +1 for victory, -1 for defeat, 0 for a genuine draw. The learning objective is expected competitive return, not raw damage or supply. Record truncated matches separately; use a predeclared training treatment (initially zero reward, but report truncation rate and do not count these as actual draws). Reject policies that exploit invalid actions or persistent no-op loops. Terminal wins/losses override learned position estimates.

For first implementation, score legal successor positions under a fixed budget of sampled hidden states and choose the highest score, with stable ties or explicit seeded exploration. Compare against a cheaper action-feature evaluator if successor enumeration is expensive.

### 2.3 Evolutionary loop

```haskell
generation executor config seed population archive =
  jobs = tournamentJobs config seed population archive;
  outcomes = executor.map playMatch jobs;
  ranked = rankPopulation population outcomes;
  elites = selectElite config.elites ranked;
  next = elites + mutateChildren seed config elites;
  (next, updateArchive archive elites, summarize outcomes).
```

Initial defaults (experiment settings, not tuned): 32 models, 8 elites, 100 generations, 8 seed replicates per pair with both seating orders. This is 7,936 matches/generation before historical opponents or additional faction repetitions. Balance faction assignments across generations, include mirror matches and keep an independent held-out evaluation schedule. Freeze each generation before running its jobs; apply results in canonical job order. Mutate using independently derived seeds per offspring and weight, not shared mutable RNG. Start with mutation-only selection; avoid naive crossover of independently learned hidden units.

Maintain immutable champion checkpoints and a historical opponent pool. Evaluate against the original AI and older models; use cross-generation win matrices as well as ratings to detect non-transitive strategy cycles. Record objective and telemetry separately. Report confidence intervals or seed-level uncertainty where useful, with paired seat-swapped comparisons.

### 2.4 Search and gradient learning

- V0: feature weights, evolutionary selection, one-step search.
- V1: small neural value evaluator, same tournament machinery.
- V2: bounded beam search; compare at fixed compute budgets.
- V3: information-set-aware MCTS or sampled hidden-state search. Avoid strategy fusion and privileged information; use explicit search RNG, stable action ordering, iteration budgets and bounded memory. Start with 16–64 simulations per decision and benchmark.
- V4: fit value predictions to eventual returns using existing `nn.sol` manual backpropagation, then evaluate improved models in tournaments. Keep training and held-out observations separated by complete match/seed.
- V5: optional policy/value learning and search-guided policy targets, only if warranted by performance.

An ensemble can average evaluations from independently evolved models, provided their outputs are comparably calibrated. Island populations can migrate champions periodically (e.g. two every ten generations). Mixture-of-experts by faction or ENV regime is an optional later experiment, not required infrastructure.

### 2.5 Implementation layout

```text
terra-ii/
  src/                      # authoritative game rules and presentation
  training/
    observation.fpr         # player-visible features
    network.fpr             # model inference and weights
    search.fpr              # legal action selection / later MCTS
    match.fpr               # bounded hosted game loop
    evolution.fpr           # mutation, selection, historical archive
    tournament.fpr          # jobs, scoring and aggregation
    replay.fpr              # replay schema / logical recorder
    trainer.sol             # orchestration, reports, checkpoints
  tests/training/           # deterministic fixtures and comparisons
```

Use compiled FP-RISC for hot simulation and inference if warranted; Sol can orchestrate, explore parameters and train numerical batches. Avoid requiring a native module loader or advanced JIT for V1. Existing Sol parallel workers execute bytecode and exclude JIT/GPU caches; don't assume combining these APIs automatically accelerates a match. The current generic GPU tier covers eligible F64 elementwise maps, not general GPU matrix multiplication; macOS generic GPU dispatch is disabled by default in the inspected backend. Benchmark CPU first, then consider Accelerate/BLAS, Metal or another numerical backend with explicit strict/fast floating-point contracts.

## 3. Match capture, replay and video

### 3.1 Canonical replay is a game record, not a video

Every completed match should have a replayable logical record by default (configurable retention). Capture the actual applied action stream, not just a seed and a winner. This allows playback without rerunning the AI or relying on its future implementation. A video is a derived representation and should not be required to reconstruct a match.

```haskell
ReplayHeader = {
  version : Int,
  rules : Hash,
  cards : Hash,
  initialState : DataRef,
  seedA : Int, seedB : Int,
  factionA : Int, factionB : Int,
  modelA : Hash, modelB : Hash,
  policyVersion : Hash,
  observationVersion : Hash,
  numericContract : String
}.

ReplayEvent = {
  index : Int,
  round : Int,
  player : Int,
  action : Action,
  randomOutcome : Option Bytes,
  stateDigest : Hash
}.
```

Record explicit turn start/end events, calls, attacks, moves, abilities, draws or other externally resolved randomness as required by the rules, and outcome/termination reason. Preserve the exact initial state or an immutable reference to it (including shuffled decks), along with the rules/deck snapshot or resolvable dependency manifest. Record rejected actions in optional diagnostics, not as successful transitions. Hash the canonical logical state, excluding camera, animations, logs, clocks and transient presentation fields. Use canonical serialization and versioned schemas. Replay verification stops at the first divergent event and reports its index and expected/actual digest.

Store compressed chunks of events, plus periodic state checkpoints (e.g. every 25 actions or round boundaries) for seeking. Start with a simple framed binary or JSONL representation using an available compressor; choose compact binary only after measurement. Keep private card information in full replay files, and expose a player-view mode that hides it until revealed. Only share full records intentionally.

### 3.2 Recording modes and retention

| Mode | Contents | Intended use |
|---|---|---|
| Off | Match result only | High-throughput benchmarks |
| Actions (default) | Header, event stream, final state/outcome | Replay of every training match |
| Trace | Actions plus observations, scores and optional search diagnostics | Selected debugging/training matches |
| Video | Actions plus rendered MP4 | Selected showcases, live spectating |

Keep action replay enabled for ordinary training. Allow a bounded storage budget, age/generation-based retention, and explicit pinning of interesting matches. If retention removes old replays, preserve their summaries and record that replay bytes are no longer available. Do not silently claim every historical match is still replayable after eviction. Trace and video should be opt-in or sampled (champions, surprising upsets, long matches, new strategies). Store records on the Ryzen machine or configurable local storage; avoid transferring every frame over LAN.

A replay manifest could include match ID, factions, model hashes, seed, result, rounds, capture status, replay hash and optional video hash. Match IDs derive from experiment identity, seed, seats, rules and policy configuration; retries use the same logical identity. Commit replay chunks atomically, mark incomplete streams as such, and deduplicate identical results.

### 3.3 Graphical replay

Add a replay input source to the existing Terra II MVU application. Rather than letting user input or AI generate moves, feed recorded actions into the same presentation and animation machinery. Gameplay decisions remain entirely controlled by the recorded stream. Support pause, step by action/turn, speed multiplier, seek using checkpoints, public/player/full-information views and an optional AI decision overlay. Seeking should rebuild presentation state as needed without changing the logical state. Validate the rendered replay against canonical state digests.

### 3.4 Optional live feed and video capture

Two useful modes:

1. **Live spectator capture:** subscribe to a selected match's ordered action/telemetry feed, render locally, and optionally encode frames to disk as the match unfolds. The live feed can be action events rather than raw pixels; buffer or slow playback if training is faster than display.
2. **Offline export (preferred default):** replay a completed match at a chosen speed in a graphical or offscreen renderer and pipe frames to an encoder. This avoids slowing headless simulation and produces video only when wanted.

Example proposed commands:

```sh
sol training/trainer.sol --capture actions --out runs/exp-001
terra-ii replay runs/exp-001/matches/<id>.replay
terra-ii replay <id>.replay --export match.mp4 --fps 30 --speed 2
terra-ii spectate <job-id> --record match.mp4
```

Initial export: 1280x720, 30 fps, H.264 MP4 (optional audio later), fixed presentation ticks. A host-side encoder such as FFmpeg can accept raw frames via a pipe, avoiding intermediate PNG sequences. An illustrative command, assuming RGBA frame output:

```sh
ffmpeg -f rawvideo -pixel_format rgba -video_size 1280x720 \
  -framerate 30 -i pipe:0 -c:v libx264 -pix_fmt yuv420p \
  -crf 23 -movflags +faststart match.mp4
```

Renderer/host integration and encoder availability need verification; this command is an interface sketch, not an existing Terra II feature. Prefer an optional external encoder process over adding video encoding to FP-RISC std. Capture should have a bounded queue, backpressure policy and explicit failure status; encoder failures must not invalidate match results. For offline export, use a fixed frame clock and no frame drops; for live viewing, drop presentation frames if needed rather than dropping authoritative action events. Finalize the file before publishing it; interrupted video may be unusable, while the logical replay should remain recoverable.

Storage example: at an assumed 2 Mbit/s, a 5-minute video is about 75 MB (decimal, excluding overhead); thousands of videos quickly exceed available storage. Measure replay bytes/match, compression throughput and video overhead before choosing retention defaults. The replay itself is expected to be much smaller but has not been benchmarked.

## 4. Distributed computation library

### 4.1 Scope and placement

Start as a standalone `distributed` bundle with the intention of graduating stable, general abstractions into ExtBase `std/distributed`. The API depends on network transport, serialization, authentication and service lifecycle, so it does not belong in Builtin. Separate the client API from the node daemon and management application. FPRLive can be a user-facing name for the daemon/CLI, not a required language construct.

The M4 is the initial coordinator and may also execute jobs. Other Macs (16 GB RAM) and the Ryzen 5 3600/RX 7600 workstation (32 GB RAM, larger storage) join as workers. All can run the same node program. Advertise actual capabilities rather than assuming GPU support. Use local CPU workers first; schedule by measured throughput, available memory and cache locality.

```text
Application / Sol script
  -> Distributed client API
  -> local node service (localhost:5761)
  -> authenticated LAN transport
  -> local or remote execution worker
```

A separate LAN endpoint is advertised by mDNS; the management endpoint binds to loopback by default. mDNS discovers candidates, not trusted identities. Pair nodes explicitly, authenticate connections and authorize execution. Start with one coordinator, a flat tree, and a single LAN.

### 4.2 Public surface

Illustrative interfaces; do not introduce general-purpose Promise semantics simply to support remote work. `Job` is a typed service handle; completion can be reported as an actor message or awaited through a bounded service call.

```haskell
Distributed = use "std/distributed".

node     : NodeConfig -> Result NodeHandle DistError.
discover : DiscoveryConfig -> List NodeInfo.
connect  : Endpoint -> Result Cluster DistError.
nodes    : Cluster -> List NodeInfo.
send     : Cluster -> FunctionRef a b -> a -> Result (Job b) DistError.
await    : Job b -> Result b DistError.
status   : Job b -> JobStatus.
cancel   : Job b -> Result Unit DistError.
map      : Cluster -> FunctionRef a b -> List a -> Result (List b) DistError.
mapReduce : Cluster -> FunctionRef a b -> Reducer b -> b
            -> List a -> Result b DistError.
```

Actual effects/safety annotations and types need adapting to FP-RISC conventions. All transport/serialization failures are explicit. `map` preserves input order. `mapReduce` requires an associative combiner and two-sided identity; order-sensitive associative reductions preserve chunk order. Floating-point addition is not associative: strict reproducibility requires a fixed reduction tree or canonical serial combination. Do not promise transparent remote execution of arbitrary closures or linear resources in V1.

```haskell
job = Distributed.send cluster mytraininglib#<hash>.train data;
result = Distributed.await job.
```

The hash-qualified syntax is proposed, not assumed to exist. Initially use an explicit typed reference constructor if easier. An executor record can abstract local, parallel and distributed implementations without baking networking into the trainer. Account for different effect signatures at that boundary.

### 4.3 Code and data identity

```haskell
FunctionRef a b = {
  moduleHash : Hash,
  exportName : String,
  signatureHash : Hash
}.

JobSpec = {
  jobId : JobId,
  function : FunctionRef a b,
  input : DataRef,
  resources : ResourceSpec,
  executionContract : Contract
}.
```

Use immutable content-addressed module bundles with explicit transitive dependency manifests and typed serializable inputs/outputs. Include runtime/compiler/ABI requirements and numerical semantics. Module identity is portable; compiled artifact keys include target architecture, toolchain, options and dependency hashes. V1 supports named exports and first-order serializable arguments, not process-local pointers, actors, open files or arbitrary closures. Verify hash, type compatibility and authorization before execution. A hash identifies content; it is not a proof of safety.

Start by registering trusted exports or building cached executable wrappers around hashed modules. Later support Sol interpretation, expanded JIT or native compilation on demand. Keep compiler/runtime caches local and bounded. Large datasets and model populations can be stored by hash and fetched only when absent; use explicit cache leases/pinning and garbage collection. Avoid copying a full population into every match job: submit model references and seed batches.

### 4.4 Protocol, scheduling and failure

Initial wire messages: Hello, Capabilities, Submit, Accepted, FetchContent, ContentChunk, Progress, Completed, Failed, Cancel, Heartbeat. Version and frame the protocol; bound message sizes and validate inputs. Use authenticated encrypted transport, replay protection, timeouts, restricted effects, process isolation, memory/fuel limits and explicit FFI policy. Start with an allowlist of trusted computation modules and no arbitrary network/filesystem effects from jobs.

A coordinator maintains a durable job journal: Pending -> Leased -> Completed/Failed/Cancelled. Expiring leases may return retryable work to Pending. Every attempt has a separate attempt ID; commit one result per logical job ID, reject stale lease results or reconcile identical results. Pure deterministic tasks may execute more than once, but results are committed idempotently. Do not promise exactly-once physical execution. For effectful jobs, require explicit idempotency/transaction semantics; otherwise do not automatically retry.

Schedule compatible jobs by available capacity, observed runtime and cache locality, with bounded queues and batch sizes. Use progress/heartbeat messages, cancellation and graceful worker drain. Persist coordinator state so restarting the M4 does not discard queued work. Worker failures are reported independently from valid game losses. A match result with replay capture must include capture state; retry incomplete capture separately where possible.

For strict determinism, pin rule/model/data versions, seeds, action ordering and numerical contract. Floating-point differences across CPU/GPU architectures may change decisions: test cross-node equivalence, use fixed-point inference or reference kernels if bitwise reproducibility is required. Never confuse deterministic result ordering with deterministic arithmetic.

### 4.5 Recursive nodes and P2P

A worker may also act as a hub. A flat star is a tree of depth one. In the initial recursive design each node has at most one active upstream parent; advertise local and aggregated capacity separately. A hub can partition a batch among its own workers, aggregate results and return them upstream.

```text
M4 coordinator
  |-- local CPU pool
  |-- secondary Mac
  `-- Ryzen hub
       |-- local CPU/GPU pool
       `-- future downstream nodes
```

Use bounded delegation depth, stable node IDs, lineage/path checks, explicit lease ownership and per-subtree quotas. Do not double-count capacities, treat total RAM as one address space, or allow cycles. Root-owned job identities and indexed shards make recursive map/reduce composable. Subtree loss can cause retries; deduplicate at the root. Keep control-plane messages small and data transfers locality-aware. Defer arbitrary P2P routing, distributed consensus, multiple coordinators and automatic root failover until a concrete need arises. P2P discovery and direct data transfers can be independent future extensions without changing the computation API.

### 4.6 Relationship to Server.qa

Keep Server.qa's LAN IoT and device-management semantics separate from finite computation jobs. Share reusable node identity, pairing, discovery, encrypted transport, service registry, event logging and optionally hierarchical routing. Device operations may have physical side effects and cannot inherit the compute service's retry policy. Separate service capabilities, authorization domains and APIs; sharing a transport does not mean exposing every device to every compute worker.

Potential QOS-style management paths:

```text
/services/distributed/nodes
/services/distributed/jobs/<id>/status
/services/distributed/jobs/<id>/logs
/services/distributed/content/<hash>
/services/distributed/metrics
```

A CLI or MVU management UI can display node capabilities, queue depth, job progress, cache usage, logs, failed attempts and training results. A selected match can be observed through its replay/event stream without coupling game rendering to the computation service.

## 5. Implementation milestones and acceptance criteria

| Milestone | Deliverable | Acceptance criteria |
|---|---|---|
| A | Local hosted simulator and replay | Same seeded results as original reference where applicable; action playback reconstructs final state; divergence detected; invalid/terminal actions handled; bounded match duration |
| B | Evolutionary trainer | Seeded mutation, local serial/parallel agreement, checkpoints/resume, original-AI benchmark and held-out evaluation; no hidden-information leakage |
| C | Replay viewer and optional video | Seek/pause/step; same logical outcome at different speeds; selected match exports playable MP4 on supported host; encoder failure isolated; storage retention tested |
| D | Distributed node V1 | Pair two heterogeneous machines, discover over LAN, submit one typed named computation, fetch missing code/data once, execute, retrieve result; unauthorized and incompatible requests rejected |
| E | Distributed collection execution | Ordered map results match local reference; reduce contract tested; worker termination/retry and duplicate result tested; coordinator restart resumes journal; benchmark dispatch overhead |
| F | Search and independent islands | Compare one-step, beam and MCTS at stated budgets; migrate immutable genomes; evaluate against historical opponents and held-out seeds |
| G | Recursive hubs and optional numerical acceleration | Three-level delegation without cycles or double counts; subtree failure recovery; benchmark CPU/accelerators with explicit numerical semantics |

Milestones A–C are independently useful and can proceed before networking. Start D with a trivial pure function such as an integer sum or trajectory sweep, then run match batches. Do not require the trainer to depend on distributed deployment to work.

### Measurements to retain

- Training: matches/s, decisions/s, search nodes/s, memory, CPU/GPU utilization, bytes per match, invalid actions, truncations, checkpoint sizes and convergence curves.
- Competitive evaluation: win rate by faction/seat/opponent, held-out seeds, cross-generation matrices, HQ/supply/ENV/survival trajectories. Compare alternative ENV rules only under explicitly versioned experiments; keep deck-size audit separate.
- Distribution: wall time, throughput by node, startup/compile time, cold/warm cache transfers, queue latency, retries, duplicates, failure recovery and network bytes.
- Replay: event count, compressed bytes/match, replay verification failures, seek latency, video encoder throughput, disk usage and training slowdown under capture modes.

## 6. Open decisions

1. Whether the stable distributed API belongs in ExtBase or remains a separate bundle after prototyping.
2. Canonical serialization/hash format and module reference syntax; coordinate with existing package/versioning conventions.
3. Which trusted module execution mechanism is easiest to ship first on hosted macOS and Linux.
4. Exact state/observation split and the semantics of hidden-information sampling for Terra II.
5. Whether to keep full replays indefinitely on the Ryzen storage or define an explicit retention policy; default proposal is all logical replays within a configured budget, selected videos only.
6. Whether existing graphics capture hooks can provide raw frames/offscreen export, and which encoder integrations are available on target hosts.
7. Whether deterministic cross-architecture inference is required for all training or only reference and regression runs.

## 7. Non-goals and verification status

No production ENV/deck rule changes, general distributed shared memory, distributed gradient synchronization, automatic arbitrary closure migration, unrestricted remote code execution, general tensor framework or always-on video recording are required for the first version. No new benchmarks or implementation claims are made here. The API sketches and video pipeline require compilation, integration and testing. Repository links and historical measurements are taken from the earlier source review; this draft does not pin a new repository snapshot or modify either repository.