# Level 2 short-lookahead experiments

Run `python design/lookstudy.py` using the deck-study Python environment and sibling FP-RISC compiler. The tournament uses the Level 2 checkpoint and the four ordered Level 2 deck lists on both sides. No policy weights are retrained. A deal block covers every distinct faction matchup with both seat orders and both policy assignments. Seeds for discovery and confirmation are separate. Intervals resample whole deal blocks. The parity run uses Level 2 on both sides and checks the mirrored outcomes.

The root shortlist keeps the ordinary Level 2 action, at most five high-scoring actions with different deployment, attack, movement or ability keys, and ending the turn. Root alternatives use the same sampled board. Later actions follow the existing Level 2 policy. Ending the turn starts the opponent's turn within the remaining depth. Depth counts individual actions, including the candidate. The general variants choose the largest terminal or material evaluation and prefer the Level 2 action on a tie. The material score values HQ health, units, income, stock and artillery charge. These experiments evaluate short rollouts, distinct from the earlier MCTS evaluator.

| Mode | Rule |
|---|---|
| 0 | Level 2 parity control |
| 2 | Evaluate two actions when more than one action is legal |
| 3 | Evaluate three actions when more than one action is legal |
| 4 | Evaluate three actions if either HQ has at most eight HP, a visible ground heavy is in front, or Level 2 would end its turn |
| 5 | Override only for a predicted terminal win within three actions, confirmed in a second sampled world |
| 6 | Also permit escaping a predicted terminal loss, with agreement across both worlds |

The tactical results assume the modeled continuation from the other player. A predicted win is not a proof against every reply. Search samples from the correct Level 2 list after subtracting the visible board, the actor's hand and recorded visible deaths. Previously recalled or re-concealed identities and discarded cards are not fully tracked. Search never reads the actual order of either deck or the opponent's hidden card identities.

Decision timing uses a native monotonic microsecond clock around observation and choice, including simulation and allocation. The benchmark runs up to four independent single-match workers on this Mac and excludes animation, rendering and output. Percentiles cover all decisions, including those that skip search. The disagreement fraction is the share of all acting decisions that depart from Level 2's preferred action. The heavy metric tracks at least one ground-heavy attack or activated ability, and deployment counts each drawn physical copy on its first call only.

[Aggregate scores and timing](results.csv) · [Seats and factions](groups.csv) · [Matched games](matches.csv)

## Results

The two-action and three-action general rollouts scored 32.3% and 30.0% in discovery. The triggered three-action model scored 37.5%, then 872 wins in 2,304 fresh games (37.85%, deal-block interval 36.20–39.50%). It changed 43.0% of its decisions and deployed fewer drawn cards than the opponent (67.5% versus 71.3%).

The two terminal-only variants tied in discovery. The finishing-attack variant won the deterministic simpler-mode tie-break and then won 3,075 of 6,144 fresh games (50.05%, interval 50.00–50.11%). Its 614 changes across 257,102 decisions produced no meaningful overall advantage. Its p95 decision latency was 275 microseconds versus 23 for Level 2. Neither confirmation supports promoting a new difficulty level.
