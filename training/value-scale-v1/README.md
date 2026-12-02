# Value network data scaling, 2026-12-03

The 422 → 64 → 32 → 1 network (29,185 parameters) learned to predict Level 2 self-play outcomes more accurately at every increase in data. Its score as a move selector stayed close to even against Level 2.

| Training matches | Turn starts | Best epoch | Test MSE | Winner accuracy | Opening MSE | Wins / games vs Level 2 |
|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 20,641 | 9 | .4185 | 84.78% | .8399 | 395 / 768 |
| 5,000 | 104,674 | 16 | .3848 | 86.00% | .8238 | 393 / 768 |
| 50,000 | 1,041,019 | 22 | .3444 | 87.47% | .7899 | 381 / 768 |

![Held-out error and tournament scores](scaling.png)

## Design

Both seats used the current Level 2 decks and scorer to generate training games. Draws use the game's seeded shuffle. The smaller datasets are exact prefixes of the 50,000-match dataset. A shuffled cycle covers all 12 ordered cross-faction matchups. The training, validation and test schedule seeds are 641109, 741109 and 841109. Each acting player contributes its observation at turn start with its eventual outcome (+1, 0 or −1). MSE and accuracy pool all 50,100 turn starts from the same 2,400 independent test matches. Opening MSE uses just the first observation of each match. The validation set contains 1,200 matches. None of the test games ended in a draw.

All fits used the same initial weights, feature normalization, ReLU layers, linear output and NumPy float32 Adam implementation (learning rate .003, batch size 512). Validation MSE selected the checkpoint with eight epochs of patience. A second comparison trained from the same initialization for exactly 1,024 optimizer updates at each scale. Test MSE was .4302, .4043 and .3756, respectively. Thus broader data improved forecasts even at matched update count. The main 5k → 50k reduction in MSE was .0403 (95% paired match-bootstrap interval .0343 to .0467).

## Playing test

Each checkpoint played the same 32 independent deal blocks against the ordinary Level 2 scorer. Each block covers six faction pairings, both faction orders and both challenger seats, for 768 games per checkpoint. The opponent and both decks stay fixed across models. Raw results in league-*.json are signed challenger outcomes in block order, then ordered faction permutations, then challenger seat. The schedule seed is 941109.

At each decision the challenger shortlists Level 2's preferred action, up to five distinct action groups and ending the turn. It samples one plausible hidden world from the decks and current observation, without a casualty history. After each candidate it finishes its turn with Level 2, then ranks the resulting opponent turn starts by the negative predicted opponent value. Immediate terminal outcomes take precedence. This evaluates one concrete use of the network. Training positions come from ordinary Level 2 games and do not explicitly teach it to rank alternatives at the same decision.

The paired change from 5k to 50k was −1.56 percentage points (95% deal-block bootstrap interval −3.91 to +0.65). Prediction gains are clear within this self-play distribution. Evidence for stronger move selection would require a different result. A focused next experiment would compare the 50k model's preferred move to Level 2's at positions where they disagree, using multiple paired continuations to measure which choice actually improves the outcome.

## Reproduce

With NumPy, Matplotlib and the sibling FP-RISC toolchain, run from the repository root using a fresh scratch directory. The driver builds a native simulator, gathers all three splits, fits six runs, writes the three validation-selected checkpoints, runs the tournaments and generates summary.json and the figure. The experiment uses the working-tree rules and Level 2 decks.

```sh
VECLIB_MAXIMUM_THREADS=2 OPENBLAS_NUM_THREADS=2 python3 design/value_scale.py --work /tmp/terra-value-reproduction
```
