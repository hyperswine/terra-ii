# Matched draw and deployment study

Terra II revision `1fcf4e4`. Run `python design/drawmatches.py` from Terra II with matplotlib, NumPy, the installed fpr and the sibling fprisc checkout.

The schedule uses 512 deal blocks, all six distinct faction pairings and both seat orders per block. Each faction keeps its deal when seats swap. The deployed generalist plays both sides under the current rules, including the second-seat supply grant. The three setups use the current shuffle, Python's seeded uniform shuffle, and the identical uniform permutations with one Republic Field Depot slot replaced by Mobile Convoy MkII. Games between non-Republic factions reproduced exactly across the two uniform setups.

The ledger records both seats in each match. Zero denotes an unreached milestone. Generator means positive printed generation. Heavy means the game's ground-heavy classification. Its first active attack, artillery shot or activated ability counts as action. Movement and automatic reactions are excluded. Percentages use all eligible sides. Median rounds use only sides that achieved the milestone. The win score awards half for a draw. All games ended decisively.

The summary includes wins by seat, opening affordability, deployments and heavy activity. Paired intervals resample whole deal blocks 2,000 times. The uniform rows compare against current and the convoy rows compare against uniform. Intervals are descriptive and unadjusted for multiple comparisons.

Uniform shuffling reduced the observed first-seat win rate from 61.5% to 60.1%. Republic remained the weakest in this policy matchup. Under uniform shuffling, swapping in the convoy increased affordable Republic generator openings from 63.8% to 70.5%, but turn-one generator deployments fell from 38.1% to 34.7%. Heavies acted in 49.9% of Republic games after the swap, down from 50.9%. The convoy swap does not meet the intended gameplay objective with this policy.
