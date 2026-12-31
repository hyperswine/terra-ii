# The Recreators | first balance pass

## Decision

Use the five-card adjustment and retain all eleven support copies for the experimental deck. The [current credit audit](credits.csv) covers the revised list. Across all arms we validated 3,360 game records, including 480 controls, plus 192 instrumented repeats. Matched arms share deals.

| Five-card trial | Level 2 wins / 96 | Level 3 wins / 96 | Median rounds, both levels |
|---|---:|---:|---:|
| 11 supports | 55 (57.3%) | 51 (53.1%) | 9 |
| 11 supports, Refit off | 55 | 51 | 9 |
| 9 supports | 61 | 58 | 9 |
| 7 supports | 59 | 58 | 9 |

The 11-support configuration was inside both observed control win ranges. The other two were above them. Level 3 took 2.600 ms per decision with a 5.306 ms peak. Some control games overlapped the stronger trial on the same host, so use timing as a budget check, not as a precise relative speed comparison.

The deck still misses two design goals. Refit appeared in 45 and 38 games, but changing its availability flipped no Level 2 results and one result in each direction at Level 3. The Level 3 paired 95% half-width is about 3.72 percentage points. Zero differences at Level 2 give no useful variance estimate. More seeds would be needed to establish a small benefit.

| Games using each verb | Level 2 | Level 3 |
|---|---:|---:|
| Press | 7 | 8 |
| Hoist | 9 | 5 |
| Overclock | 29 | 31 |
| Reassemble | 2 | 2 |
| Calibrate | 35 | 30 |
| Ram | 2 | 3 |

Only two verbs reached 24 games per level. The target was four. Active abilities including Refit averaged 2.38 and 2.11 per game, above the observed control maxima of 1.07 and 1.18. Median length matched Level 3 controls and was one round shorter than the Level 2 control medians. Avoid another general stat increase.

## Standard game settings

The [standard-settings check](default.csv) uses the same seed block as the five-card trial, switching to ordinary Doctrine, all three logistics features, no weather and no round-six reserves. The selected deck won 54/96 at Level 2 and 49/96 at Level 3. Median duration was eight and nine rounds. Level 3 averaged 2.650 ms and peaked at 6.102 ms. This check changes two settings together and cannot attribute the difference to either one alone.

## What was tested

Native FP-RISC 0.24.0 on the M1 mini, two harts. Except for the standard-settings check, AI controllers played both sides at Level 2 or Level 3, with the round-six reserve rules, normal length, weather and logistics off. Each deck faces all six other factions. A seed fixes the two deals, then the players exchange seats while keeping their deals. Each 96-game cell contains eight seeds × six opponents × two seats. The two-seat result includes first-mover effects in both directions.

Mode 0 uses all 11 supports. Mode 1 disables the verbs and Refit. Mode 2 disables only Refit. Mode 3 replaces a second Press and Rig with Rivet Gang and Calibration Crew. Mode 4 additionally exchanges a Caravan and Workshop for a Drone and Walker. The seven-support change reduces income and increases fighting strength, so the result cannot isolate slot pressure.

The [separate baseline](baseline.csv) ran before rule integration. [Original cards](matches.csv) and [stronger cards](tuned.csv) use seeds 0–7. The [five-card trial](middle.csv) uses fresh seeds 8–15. Compare arms within each run. Estimates across runs also reflect different deals. [Controls](control.csv) use seeds 0–3 with each existing faction as the focal player against each other faction, in both seats. Including both roles gives 80 games per faction per level.

## Original card list

| Treatment | Level 2 wins / 96 | Level 3 wins / 96 |
|---|---:|---:|
| Separate data-only baseline | 19 | 18 |
| All abilities, 11 supports | 19 | 15 |
| Refit disabled | 18 | 16 |
| Nine supports | 29 | 21 |
| Seven supports | 38 | 28 |

The control win ranges were 37.5–57.5% at Level 2 and 40–58.75% at Level 3. The original 11-support deck fell below both. Its rear was full on just 8.7% and 2.9% of its completed turns. Improving the combat draw appears more promising than adding rear slots. A stranded support here means a support in hand while the rear is full, regardless of affordability.

In paired 11-support games Refit flipped one loss to a win at Level 2 and one win to a loss at Level 3. Estimated changes were +1.04 and −1.04 percentage points, each with approximate 95% half-width 2.46 points. We used a t interval over the eight seed means to account for seed reuse. This small block cannot establish a reliable benefit.

The [original credit audit](credits-original.csv) applies the proposal's tentative per-use prices to the 16 shuffled designs, with live combat HP and the air pricing profile. Refit, recurring use, Lucas and synergistic effects have no separate option value in this model. Treat low prices as prompts for experiments.

## Stronger cards

The [trial overlay](../../tests/balance/recreators-candidate.py) raised income and several combat stats and reduced deployment costs. The 11-, 9- and 7-support decks won respectively 73/67, 79/79 and 88/82 games at Level 2/3 out of 96 each. All exceeded the control range. Refit gained two net wins per level, with approximate 95% half-widths 3.22 and 4.93 percentage points. These cards are too strong as a package.

## Legal opportunities

A separate [instrumented repeat](opportunity.csv) checked the public action list before every Recreators decision. Its non-timing match fields agree with the 192 selected-deck games above. Counting a game once even if the same action was available several times gives the following numbers.

| Games with a legal action | Level 2 | Level 3 |
|---|---:|---:|
| Press | 34 | 31 |
| Hoist | 18 | 12 |
| Overclock | 33 | 37 |
| Reassemble | 3 | 3 |
| Calibrate | 70 | 63 |
| Ram | 26 | 25 |
| Refit | 64 | 66 |

A scoring adjustment alone would have a limited effect on Reassemble. Investigate how often the Line is deployed, survives to readiness and has both enough accessible scrap and a destination. For Ram, compare the value of the displaced lane against the direct attack the unit gives up. Press has a similar opportunity cost in keeping an ally alive. Hoist and Reassemble cannot reach 25% on these trajectories without changing earlier decisions.

## Measurement notes

[Summary](summary.csv) shows wins, median rounds, full-rear fraction, stranded cards per completed turn, gross stock spent per game (positive action costs only), mean active abilities and games using each verb. Ability counts include Refit. Control ability counts include targeted and spatial actions by the focal player. Each verb column counts games, not activations. The Level 3 timer covers both players' choices, excluding execution. Means are weighted by decisions. Peaks include scheduling noise on a shared machine. The 11-support original measured 2.435 ms mean and 5.091 ms peak against limits of 4.3 and 13.2 ms. The disabled arm had a 28.428 ms outlier. The timing gate is per playable deck.

## Reproduction

Run from the repository root. The comparison programs accept no network input. Use two harts for shared Level 3 search.

```sh
export FPR_PATH=native:src FPR_HARTS=2
fpr build tests/balance/recreators-check.fpr -o build/check-rec
build/check-rec
fpr build tests/balance/recreators.fpr --harts 2 -o build/rec
python3 -B tests/balance/recreators-candidate.py build/original original
build/original > evidence/recreators/matches.csv
build/rec controls > evidence/recreators/control.csv
python3 -B tests/balance/recreators-candidate.py build/strong
build/strong candidate > evidence/recreators/tuned.csv
build/rec confirm > evidence/recreators/middle.csv
build/rec opportunities > evidence/recreators/opportunity.csv
build/rec default > evidence/recreators/default.csv
python3 -B tests/balance/recreators-report.py
python3 -B design/recreators.py
```

The archived first baseline predates the trial selector. Mode 1 is the comparable rerun. The first two integrated matrices predate the extra total-abilities field, so the summary sums the six verbs and Refit for those games. Raw timing varies between runs.

## Verification

The native desktop build completed. The QOS Portable headless run passed 374 checks including artwork resolution for IDs 120–139. The local SDK compiler needed the bundled FP-RISC 0.24.0 library directory on DYLD_LIBRARY_PATH for libgit2 1.9. No system libraries were changed. The existing counter-fire test now expects the attacker to be marked as having acted. The focused suite passed 24 checks, including a depth-four supply and refund bound on two boards, and the existing logistics suite passed 18. The Level 2 and Level 3 journal fixtures each replayed two player decisions with matching public observations. This verifies the scripted cases only. Artwork uses existing models and plates. No manual playtest was performed.
