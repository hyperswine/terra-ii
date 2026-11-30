# Southern Empire credit-curve playtest

The adopted design spends five extra common design credits on each card. War Industry Depot keeps its four-supply cost and generates two supply per turn. Lt. Maximillan keeps his five-supply cost and army-wide attack aura, gaining one attack and two HP. His effective printed stats become 4 ATK and 8 HP. These are the standard game stats. The original trial can also be reproduced on a separate disk.

| Card | Common credits used / tier budget | Legal deployment opportunities, current → trial | Games deployed, current → trial | Games with an action, current → trial |
|---|---|---:|---:|---:|
| War Industry Depot | 12/39 → 17/39 | 640 → 643 | 49 → 100 | Passive generator |
| Lt. Maximillan | 27/46 → 32/46 | 399 → 401 | 20 → 66 | 15 → 57 |

These counts come from the independent 1,536-game confirmation set. Each count is games with at least one occurrence. The Depot deployed in 15.6% of its legal games in the trial, up from 7.7%. Maximillan rose from 5.0% to 16.5%. The share of all Empire games in which he deployed was 4.3%. Most of the change came from choices made while the card was already playable.

## Why this point on the curve?

The common pricing model assigns five credits to one supply generation, three to one attack and one to one HP. The existing Empire five-cost combat cards range from 20 to 27 credits against a nominal budget of 46. Maximillan already led that group. Filling the entire gap would give him a substantial advantage over his peers. The Depot’s recurring generation also helps finance other deployments, so its match impact can exceed what its additive credit total suggests. The faction curve and unit prices are fixed across the tests.

We tested the changes individually, then in combination, alongside cheaper deployments and a larger five-cost commander. On the initial 1,536 deals, moving the Depot to tier three with two generation and giving five-cost Maximillan 5 ATK and 10 HP raised their deployments to 549 and 224, respectively. Empire wins rose from 59.2% to 62.2%. The smaller pair produced 119 and 79 deployments with a 59.9% win rate. These outcomes favour the smaller pair for a first playtest given the Empire’s existing strength.

On independent confirmation deals the smaller pair won 923 of 1,536 matches against 924 for the current cards. The paired win-rate difference was −0.07 percentage points (95% interval −0.46 to +0.26). The stronger pair gained 1.17 points (−0.07 to +2.41). These estimates use the frozen live generalist. Human opponents may extract different value from the extra income and the attack aura. When playtesting, watch whether holding four supply for the Depot feels worthwhile and how often Maximillan gets to support an ally’s attack.

## Play and reproduce

Run `sol project.sol run` from the Terra II root to play the adopted cards. To rebuild the historical playtest separately, choose a new output directory:

```sh
python3 -B design/empire_curve.py --playtest combined-modest --out build/empire-credit-playtest
qos run build/empire-credit-playtest
```

Choose Southern Empire on the faction screen. After a game, R swaps sides on the same deal. The archived `current` profile reproduces the original control. The shipping catalogue uses `combined-modest`.

Each sample uses 256 seeds, three Empire opponents, and both seats with the same shuffled decks. Both sides use the live generalist and the shipping second-seat opening grant. Each listed variant plays the identical schedule within its sample. Paired confidence intervals resample whole seeds. Ten profiles including the control were tested on the initial sample and five on the confirmation sample, for 23,040 simulated games in total.

```sh
python3 -B design/empire_curve.py --out /tmp/empire-initial
python3 -B design/empire_curve.py --out /tmp/empire-confirm --seed 1005000 --variants depot-generation commander-veteran combined-modest combined-heavy
```

[Initial variants and win rates](../evidence/empire-curve-v1/variants.csv) · [Card designs and outcomes](../evidence/empire-curve-v1/cards.csv) · [Confirmation card counts](../evidence/empire-curve-v1/confirmation/cards.csv) · [Confirmation win rates](../evidence/empire-curve-v1/confirmation/variants.csv) · [Confirmation by opponent](../evidence/empire-curve-v1/confirmation/matchups.csv)
