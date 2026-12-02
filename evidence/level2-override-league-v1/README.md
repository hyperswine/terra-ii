# Historical league test of the frozen Level 2 override model

Both challengers play each of the seven opponents registered in Terra II's historical league. The controls are the current Level 2 generalist and that same generalist with its previously fitted override tree at threshold zero. No fitting or opponent-specific tuning occurs during evaluation.

The schedule uses 64 new deal blocks, six cross-faction pairings, both seat orders and both policy assignments. Each opponent plays 1,536 games against each challenger. All players use the current rules and Level 2 deck lists. The historical policies retain their original planning and target-selection routines. The neural entries use the exact frozen small, wide and reinforcement-learning weights with their Core ML CPU inference path. The full-action entry uses its archived eight-weight checkpoint. Public casualty tracking for the gate observes each challenger action and the endpoints of each historical opponent turn.

The main comparison is the change in challenger match score on the same deals against the same opponent. A win scores one and a draw scores half. Intervals resample whole deal blocks, keeping faction, seat, both challenger results and all seven opponents together. Each opponent has equal weight in the overall result. Individual intervals are descriptive and unadjusted for multiple comparisons. Heavy participation is the fraction of games where a ground heavy attacked or used an ability. Deployment is the fraction of drawn physical card copies deployed at least once.

Run `python design/override_league.py` from the repository root with the deck-study environment, native FP-RISC compiler and local Core ML support. [Per-opponent results](results.csv) · [Faction and seat comparisons](groups.csv) · [Per-game ledger](matches.csv.gz) · [Seed and artifact hashes](schedule.json)

## Independent confirmation

The initial equal-opponent difference was +0.85 percentage points (95% interval −0.36 to +2.02). A second fixed-size run uses 256 independent blocks, with seed 20261220, and identical challengers, opponents, decks and rules. Each opponent plays each challenger 6,144 times. Report the confirmation separately from the initial schedule. Reproduce with `python design/override_league.py --confirm` and generate the comparison figure with `python design/override_league_plot.py`.

[Confirmation results](confirmation/results.csv) · [Confirmation faction and seat breakdown](confirmation/groups.csv) · [Matched per-game confirmation ledger](confirmation/matches.csv.gz)

In confirmation, the override won 72.11% against Level 2's 71.54%, a gain of 0.57 percentage points (paired 95% interval +0.01 to +1.11). Its greedy matchup fell 5.75 points. It gained 1.71–1.94 points against the targeting champion, full-action champion and three neural opponents. Across factions the largest gain was Southern Empire (+2.30 points). Drawn copies deployed fell from 73.10% to 69.30%, and ground-heavy action coverage rose from 72.08% to 72.40%. The repeated greedy regression and lower card use warrant review before promotion.
