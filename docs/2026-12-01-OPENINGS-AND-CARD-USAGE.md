# Terra II openings, rematches and card usage

The live generalist played 13,056 cross-faction games. All 64 cards reached the board under the current rules. Several were rarely picked even when the AI had a legal deployment. Giving the second player one opening supply made heavies more common and reduced the opening advantage, but widened the Republic VI deficit against the Human Continuity Project.

The second-seat supply profile was subsequently adopted for normal play. [Current rule and follow-up experiments](2026-12-01-SECOND-SEAT-AND-PASSED-CARDS.md)

## Matched opening experiments

The discovery set contained 64 deal seeds starting at 965000. The holdout used 256 fresh seeds starting at 975000. Each seed covered the six distinct faction pairs, twice per pair with the same shuffled decks exchanging seats. Both seats used the shipping 12-weight generalist and public legal actions. Each holdout row below used the same 3,072 games, including 512 Republic–Project games. The supply bonus applies once after second-seat opening income. The extra card comes off the second player's own deck before the normal first draw.

| Holdout rules | First-seat wins | Median rounds | Sides with a heavy action | Republic wins vs Project |
|---|---:|---:|---:|---:|
| Current | 82.0% | 9 | 15.7% | 35.9% |
| Second seat gets one supply | 66.1% | 10 | 19.3% | 27.0% |
| Second seat gets one card | 80.5% | 9 | 15.2% | 34.4% |
| Recon Section gains one HP | 82.5% | 9 | 15.7% | 37.9% |

Among sides that used a five-supply combat unit, the median first action was round seven in every profile. The supply adjustment increased how often sides reached that milestone. Its paired effect on first-seat wins was −15.9 percentage points (95% interval −17.5 to −14.2). The extra card yielded −1.5 points (−2.4 to −0.6). Intervals use 2,000 bootstrap resamples of entire deal seeds, keeping all faction and seat assignments together. These estimates describe one fixed policy. Human players and retrained opponents may choose different openings.

## Republic VI against the Project

Republic won 45 of 128 discovery games against the Project. At the end of Republic’s fifth turn, its average board lead was 3.04 living units in wins and a deficit of 0.62 in losses. In those losses the opposing HQ averaged 21.98 of 22 HP. Recon Section deployed in 100 of the 128 games. Its low cost and frequent deployment made one extra HP a focused test of whether keeping an early body alive helps.

In the held-out matchup, the Recon change raised Republic from 184 to 194 wins out of 512. The paired difference was +2.0 points (95% interval +0.2 to +3.5). The supply experiment alone cost Republic 46 wins on those same deals. The combined changes have yet to be tested. A paired combined run and human side-swapped playtests would be appropriate before adopting either change. All three candidate profiles are experimental.

## Which cards get played?

Each card had 1,536 eligible games under the baseline, counting only games featuring its faction. All 64 deployed at least once. Sixty deployed in at least 5% of eligible games. The four below that descriptive threshold were Lt. Maximillan (18 games), War Industry Depot (56), Central Consensus Node (69) and Continuous Surveillance Wing (72).

![Per-card draw, legal deployment, deployment and action coverage across four factions](../evidence/opening-v1/card-usage.png)

| Five-supply combat card | Drawn | Legal deployment available | Deployed | Acted |
|---|---:|---:|---:|---:|
| Strategic Air Wing | 723 | 573 | 248 | 144 |
| Commander Jake | 784 | 610 | 163 | 108 |
| Heavy Armour Division | 712 | 431 | 120 | 103 |
| Lt. Maximillan | 738 | 412 | 18 | 12 |
| The Executors | 799 | 453 | 87 | 53 |
| Continuous Surveillance Wing | 742 | 593 | 72 | 45 |
| The Remainder | 823 | 668 | 315 | 261 |
| Celestial Interdiction Wing | 761 | 645 | 110 | 56 |
| Eternal Archangel | 808 | 680 | 310 | 248 |

Lt. Maximillan deployed in only 4.4% of games in which the generalist had a legal opportunity to call it. The Remainder deployed in 47.2% of its corresponding opportunities. Reviewing which actions displaced Maximillan, and replaying the best alternative on identical states, would distinguish a pricing problem from a policy preference.

The per-card CSV counts each stage at most once per card per owning-side game, regardless of copies. Drawn includes the opening hand. Affordable means enough stock for the cheapest deployment. Legal also requires a valid slot. Deployed counts a call even if a reaction immediately destroys the unit. Present counts survival to at least one end-of-owner-action-phase observation. Acted covers a voluntary attack, movement, artillery charge or fire, overwatch toggle, or activated ability. Passive supply, auras and automatic reactions can contribute without an action. The separate calls column counts repeated deployments. Matchup board averages include only games that reached the listed observation and are grouped by eventual result.

## Reproduction

Use revision `93f2b57` for the recorded results, which predate the adoption of the Empire card changes.

Run from the Terra II root with the sibling FP-RISC checkout configured as for the existing design experiments. The Recon edit is applied inside a temporary build. The plot command requires Matplotlib.

```sh
python3 -B design/opening.py --out /tmp/terra-openings
MPLBACKEND=Agg python3 design/usage_plot.py /tmp/terra-openings/holdout-baseline-cards.csv /tmp/terra-openings/card-usage.png
```

The paired ledger includes round count, score, first combat hit on the enemy HQ and first heavy action per seat. Zero means the side never reached the milestone. [All evidence](../evidence/opening-v1/) · [Per-card baseline counts](../evidence/opening-v1/holdout-baseline-cards.csv) · [Paired results](../evidence/opening-v1/matched-games.csv.gz)
