# Terra II — AI Training Progress and Next Steps

**Date:** 2026-12-01

**Status:** Review and proposed direction

**Reference revision:** `ffcb74b575df`

## 1. Current Progress

Terra II now has a functioning foundation for competitive AI training:

* Deterministic native FP-RISC match simulation and parallel execution.
* Evolutionary optimisation of a five-weight attack-targeting policy.
* Neural network training through supervised distillation and backpropagation.
* Metal inference and Core ML training with Adam.
* Balanced model-versus-model tournaments, held-out seeds and immutable checkpoints.
* Initial REINFORCE training using terminal match rewards.
* Graphical spectator recordings verified against native simulation results.

### Experimental Results

| Experiment | Result |
| --- | --- |
| Extended evolutionary champion | 83.35% wins against original greedy AI |
| Extended champion vs previous champion | 56.1% wins |
| Small neural network (545 parameters) | 100% held-out teacher target agreement |
| Wide network (280,065 parameters) | 48.73% wins against small network |
| RL candidate vs initial ensemble | 50% wins across 512 games |
| Native small-network inference | 3,175 matches/sec on M4 |
| Metal small-network inference | 533 matches/sec on M4 |
| Large-batch GPU training | 1.47× speedup over CPU |

These results are recorded in the repository and have not been independently reproduced in this review.

## 2. Main Findings

The current bottleneck appears to be the scope of the learned policy rather than neural network capacity.

The learned models only select targets for ordinary attacks. Deployment, supply management, movement, abilities, artillery, action ordering and turn completion remain controlled by the original greedy planner.

Increasing model size has not produced stronger gameplay. The small neural network already reproduces the evolved teacher’s targeting decisions. Initial reinforcement learning has demonstrated a functioning training pipeline but no convincing competitive improvement.

There is also a substantial first-player advantage in the recorded neural tournament, with approximately 74.5% of games won by the first seat. Further experiments should track whether this persists under stronger policies.

## 3. Proposed Direction

Expand the AI from an attack-targeting model into a general game-playing policy capable of discovering its own strategies.

Retain the existing objective function:

* Victory: +1
* Draw: 0
* Defeat: −1

Supply, survival, damage and environmental conditions should initially remain observations and diagnostic metrics rather than independent rewards.

### 3.1 General Action Interface

Introduce a common interface for observing, enumerating and executing legal actions.

```text
observe : State -> Player -> Observation.
legalActions : Observation -> List Action.
step : State -> Action -> State.
choose : Genome -> Observation -> Action.
```

The AI should select individual actions and re-evaluate the resulting state rather than committing to an entire predetermined turn.

Include deployment, movement, attacks, artillery, abilities, overwatch and ending the turn. Preserve hidden-information boundaries and use the existing rules engine as the source of truth.

### 3.2 Expanded Observation

Introduce a structured representation of:

* All 20 battlefield slots.
* Own hand and available cards.
* Unit statistics, abilities, readiness and status.
* HQ health, supply, generation and drain.
* ENV, faction and turn information.
* Candidate action parameters.

Start with a small dense network of approximately 400–500 inputs and hidden layers of 64 and 32 neurons. Increase capacity only when experimental results justify it.

### 3.3 Policy and Value Networks

Separate two learning objectives:

* Action policy: Evaluate or assign probabilities to legal actions.
* State value: Estimate the expected eventual match outcome from the current observation.

Train the value network using observations captured during completed matches and their terminal outcomes.

### 3.4 Search

Introduce search incrementally:

1. Greedy action evaluation.
2. One-step successor-state evaluation.
3. Beam search over sequences of actions.
4. Monte Carlo Tree Search across turns.
5. Policy distillation from stronger search-generated decisions.

Search involving hidden information must sample plausible hidden states rather than access the opponent’s actual private state.

## 4. Training Strategy

Combine complementary learning methods:

* Evolution: Mutate and select policies through competitive tournaments.
* Reinforcement learning: Improve policies using actual match outcomes.
* Search-based learning: Generate stronger decisions and training targets.
* Historical self-play: Retain previous models to prevent overfitting to a single opponent.

The original AI, integer champions, small neural network, wide network and RL candidate should form the initial opponent league.

Use balanced faction and seating assignments, common evaluation seeds, separate validation and test sets, and cross-generation win-rate matrices.

## 5. Hardware and Distribution

Prefer native CPU execution for individual matches and small-network inference. Use GPU acceleration for sufficiently large batches where measured performance justifies it.

| Machine | Proposed role |
| --- | --- |
| Mac M4 | Orchestration, Core ML training and monitoring |
| Secondary Macs | Self-play and independent evolutionary populations |
| Ryzen workstation | Parallel simulation, search and tournaments |
| RX 7600 | Optional numerical acceleration, subject to backend validation |
| Workstation storage | Replays, datasets and historical model checkpoints |

The proposed `std/distributed` library can subsequently distribute match batches and evolutionary populations across LAN nodes.

Independent evolutionary islands should periodically exchange successful immutable models rather than synchronising gradients continuously.

## 6. Implementation Roadmap

| Stage | Deliverable |
| --- | --- |
| 1 | Complete legal-action enumeration and regression tests |
| 2 | Parameterised deployment and supply decisions |
| 3 | Action-by-action replanning |
| 4 | Full-action evolutionary policy |
| 5 | Structured observation and neural value network |
| 6 | Beam search and tactical evaluation |
| 7 | Historical opponent league and expanded self-play |
| 8 | MCTS and search-guided training |
| 9 | Distributed evolutionary islands and model migration |

Each stage should be independently benchmarked against the previous implementation before proceeding.

## 7. Recording and Evaluation

Continue capturing replayable matches and selectively exporting videos.

Record:

* Win rates by faction, opponent and seating order.
* Match duration, supply, ENV and unit survival.
* Action distributions and strategic behaviour.
* Policy disagreement and exploration rates.
* Matches, decisions and search nodes per second.
* Memory consumption and training throughput.
* Model checkpoints, seeds and rules versions.

Logical replays should support inspection of interesting matches, with optional neural evaluations and search diagnostics.

## 8. Immediate Next Milestone

Implement `terra-full-policy-v1`, initially using a lightweight evolutionary action scorer and the existing native parallel simulation infrastructure.

The first objective is to demonstrate that learning deployment, movement and action ordering produces a measurable improvement over the current attack-targeting champion.

Avoid further substantial increases in network size until the expanded decision space has been tested.

The priority is to increase the AI’s strategic freedom rather than its parameter count.
