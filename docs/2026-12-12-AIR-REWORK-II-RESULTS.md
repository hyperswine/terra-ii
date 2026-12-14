# Air Rework II and Overwatch Expansion

12 December 2026 · [Proposal](2026-12-12-AIR-REWORK-II-AND-OVERWATCH-EXPANSION-PROPOSAL.md) · [Playing rules and roster](RULES.md#artillery-and-air-roster)

## What changed

A ready aircraft can reach either row with one **A** order. It remains based face-up in the rear. A normal hit now deals ordinary damage to a based wing. HQ access still depends on an open lane near the base. The Recon Drone only scans. Activated abilities never launch a sortie.

AA protects the target column and its immediate neighbours, including a direct attack on an AA battery. For HQ attacks the base determines coverage. Each revealed, operational battery arms at owner end in either row, including on the deployment turn. Full effective ATK applies once per opposing turn. A protected base near an active ECM Mast avoids interception. Resolve columns left to right, front then rear, stopping at lethal damage. Animation and fast simulation both resolve interception on departure before the strike.

Rear artillery uses **O** to cover the same three-column span around itself. It counters surviving ground attackers and bombarding artillery after impact, once per opposing turn. Normal counter-fire uses half ATK, with full ATK for Railgun Battery. Charge, AA and counter-fire allowances are independent. Abilities, movement, calls, raids, ongoing damage and reactions cannot start counter-fire. Each reaction resolves damage directly. Conventional front watch can fire on each eligible event, with at most three watchers per event. At most six batteries intercept a sortie and at most three return ground fire.

### Counterplay by faction

| Faction | AA card | Other defensive options |
|---|---|---|
| Republic VI | 12 Coilgun Battery | 5 Civil Defence Corps fires full watch. 8 Republic Guard auto-watches when idle with an operational Heavy. |
| Southern Empire | 31 Railgun Battery, newly AA | Full counter-fire. 32 Iron Column auto-watches when stationary and idle. |
| Automaton Network | 52 Distributed Fire Platform | 48 Sequential Retention Corps needs an adjacent operational front combat unit and an unused action. 54 Central Consensus Node can watch after acting. |
| Human Continuity Project | 72 Holy Reckoning, newly AA | 69 Sanctuary Guard auto-watches when idle. |
| Hiveform | 91 Acid Rain Cluster, newly AA | Two strike aircraft can exploit a spent allowance. |
| Northeastern Reconnaissance | 113 Pulse Battery | ECM Mast protects nearby bases. Courier Wing can use EMP. |

All six factions have two copies of their AA card in both standard and trained decks. These are existing cards. No new fighter class, doctrine cards, deck changes or printed stat increases were needed for this pass.

### Persistence and AI

Replay rules are tagged `terra-ii-air-v2`. Action 7 now includes the source row. Use the original build for old recordings. Existing saves reuse unit mode (0 off, 1 manual, 2 automatic, 3 spent counter) and the readiness flag on revealed AA. Hidden units use that flag for ambush. Older forward wings move to the same rear column or the first free rear slot on load. If the rear is full, the wing returns to hand as a fresh card. Concealed aircraft are revealed.

All difficulty levels use the same legal actions and resolver. Scoring considers lethal interception, expected damage, AA targets and exposed ground attacks. Search distinguishes source rows and excludes aircraft from hidden rear guesses. Existing weights and network dimensions were retained. Level 3 still searches two turns with two sampled worlds. Results measure rule and decision changes together. There was no neural retraining.

## Paired evidence

[Summary](../evidence/air-ii/summary.csv) · [Paired changes by level and length](../evidence/air-ii/paired.csv)

The first 960-game pilot compared 2a67e68 against sorties plus the three original AA cards before adding counter-fire and specialists. Aircraft attacks rose from 812 to 1,044 and rear attacks from 93 to 171. The combined pilot recorded 863 attacks, 164 against the rear. The pilot CSVs are historical snapshots (`base`, `sorties`, `combined`) from the smaller [driver](../tests/balance/sorties.fpr).

The larger study used the same 1,968 games per build. Each of Levels 1 and 2 played 30 ordered non-mirror matchups across four lengths and eight deals. Level 3 played 48 games across the four lengths, one deal and six neighbouring faction pairs in both seat orders. Seeds travel with factions using `8675309 + 1973 * deal + 997 * faction`. Level 3 is a smoke sample.

| Levels 1 and 2 combined | Control | Combined candidate | Final |
|---|---:|---:|---:|
| First-seat wins / 1,920 | 1,163 | 1,086 | 1,091 |
| Mean round at finish | 14.19 | 13.75 | 13.76 |
| Games beyond round 30 | 25 | 12 | 13 |
| Aircraft calls | 2,297 | 1,875 | 1,877 |
| Aircraft attacks | 4,113 | 4,159 | 4,134 |
| Rear targets | 412 | 943 | 960 |
| AA allowances spent | 0 | 251 | 285 |
| Counter-fire allowances spent | 0 | 1,465 | 1,391 |
| Manual front watch orders | 0 | 0 | 423 |
| Rear watch orders | 0 | 524 | 531 |

The first combined scorer never chose front watch at Levels 1–2. The scoring revision increased the value of covering several threats, full watch and avoiding counter-fire, and included armour in the AA forecast. Orders include stance changes in either direction and exclude automatic activations. Reactions are observed from readiness and mode transitions. The cancellation column checks whether the attacking slot emptied during the action.

Rear targets rose from 10.0% to 23.2% of aircraft attacks despite fewer aircraft calls. First-seat advantage narrowed from 60.6% to 56.8%. Of the changed results, 127 flipped to the second seat and 55 to the first. All games finished, with a maximum of 39 rounds. No final AI sortie was cancelled. The scorer discourages lethal launches, so AI games alone cannot establish how punishing AA feels to humans.

The final wins per 640 appearances were Republic 266, Empire 377, Network 427, HCP 318, Hiveform 348 and NER 184. Network and NER remain far apart (control 426 and 184). Leave faction tuning for a separate balance pass. The data do not isolate each mechanic, alternate AA strengths, individual reaction damage, specialist deployment rates or search admission rates.

Mean decision time rose from 17.1 to 24.3 microseconds for Levels 1–2 and from 5.21 to 5.93 milliseconds for Level 3. The slowest final Level 3 decision took 187 ms. These are native policy timings during concurrent builds, excluding rendering. The paired file reports the 95th percentile across match averages, plus surviving units, supply, ENV and winner HQ health.

## Reproduction

Run from the repository root with FP-RISC on PATH. Keep the archived candidate CSV for the historical comparison. Timing columns will vary.

```sh
work=$(mktemp -d)
mkdir "$work/control"
git archive 2a67e68 src native | tar -xf - -C "$work/control"
cp tests/balance/air-study.fpr "$work/control/study.fpr"
(cd "$work/control" && FPR_PATH="$PWD/native:$PWD/src" fpr build study.fpr -o ../control-run)
FPR_PATH="$PWD/native:$PWD/src" fpr build tests/balance/air-study.fpr -o "$work/final-run"
"$work/control-run" > evidence/air-ii/control-study.csv
"$work/final-run" > evidence/air-ii/final-study.csv
python3 tests/balance/air_report.py
(cd tests/headless && qos build && qos run . --disk "$work/test-disk")
```

A second native run of the final 1,968 deals matched every recorded field through ENV (columns 1–23). Only the timing fields were excluded.

The report rejects missing or duplicate deals and unfinished games. The simulator also fails on stalled actions or excessive action counts. The QOS headless suite passed 232 checks. In a scripted QOS match a Courier Wing at 2 HP took 5 damage before striking. A Strategic Air Wing then dealt 3 damage to the same protected Fuel Dump after the battery spent its allowance.

| Predicted lethal interception | Second sortie after AA was spent | Return to base |
|---|---|---|
| ![Three protected columns](../evidence/air-ii/coverage.jpg) | ![Wing over the target](../evidence/air-ii/flight.jpg) | ![Wing back in column four](../evidence/air-ii/returned.jpg) |
