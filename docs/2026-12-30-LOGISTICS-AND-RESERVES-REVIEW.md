# Logistics and reserves review

30 December 2026 · Follow-up to the review of `13a4bf5..5834f27`

This covers the rules, scorer, title settings and evidence in the
[trials report](2026-12-30-LOGISTICS-AND-RESERVES-TRIALS.md).
At review time, main (`2ac8300`) included the cost and scorer changes.
The default-on change (`5834f27`) was on the trials branch. The green
main build does not cover these follow-up changes.

## Gameplay and UI

- **Weather scoring leaked into logistics.** Logistics pads the score
  vector through the five climate slots. Length alone therefore stopped
  identifying whether the player selected Weather AI. A threatened ready
  unit can receive a climate bonus of at least one even with zero weights.
  In the original reproduction this triggered the free-shot override and
  took its retreat score from 3 to 0. Both paths in
  [actionpolicy.fpr](../src/actionpolicy.fpr) now require Weather AI.
  [weather-study](../tests/balance/weather-study.fpr) opts its candidate
  seat in explicitly. [weather-check](../tests/balance/weather-check.fpr)
  crosses both toggles at Levels 1 and 2 and retains the shot and shelter
  test. Level 3 uses the Level 2 prior.
- **Waiting saves controlled new deals.** A pre-logistics save correctly
  loaded with logistics off, but N inherited that value. The title now
  keeps the session choice for new deals separate from the saved match.
  Enter resumes the original rules. N or a faction change uses the
  session choice. L explicitly changes it. Restart and rematch retain
  the active rules. No save format change is needed.
- **Title highlighting.** Reserves and logistics previously shared the
  reserve colour. Each now has an independent label and colour. With a
  waiting save the logistics label identifies the new-game choice.
  [Headless checks](../tests/headless/game.fpr) cover input and state.
  They do not inspect the rendered pixels.

## Regression tests and trial mechanics

- The [capture test](../tests/balance/logistics-check.fpr) previously
  attacked an already dead unit and accepted unchanged stock. It now
  requires the two-supply cap to be full, the count to clear across the
  turn boundary, and a third live target to pay exactly two more supply
  (12 to 14). The cap remains a research variant.
- The [summary runner](../tests/balance/logistics-trials.fpr) used an
  eager fallback match outside the simulation arena. Matching the first
  result directly removes one redundant game per deal and ordered pair.
  A missing control is an error.
- The README now describes requisition. The release notes identify both
  direct scorers and the Level 3 prior. Neither the rules nor the UI give
  players access to the experimental enemy salvage variant.

## Evidence

The original reserve evidence holds logistics off. It cannot establish
reserve access with the new default. The follow-up uses the same costs,
independent deals, four rule combinations and all four lengths. See
[raw games and length totals](../evidence/logistics-reserves/README.md).
The older AI study had two candidates above half on both training lengths,
and a salvage change affected decisions without changing winners. Its
published intervals ignore within-deal dependence. The trials report now
states those limitations and distinguishes storage from scrap.

On the 40 new Level 2 deals, adding reserves with logistics enabled
changed 511 of 4,800 winners. It widened the faction spread from 319 to
343 wins. NER deployed in 53.1% of sides while Network had the largest
win decline (82 of 1,600). A lower cost for the least deployed reserve
alone would not address the largest decline. Keep reserves optional until
a new cost search is validated on separate deals.

## Verification method

Build the native runners with FP-RISC 0.24.0 as in the trials report.
Run the following from the repository root for the additional checks.

```sh
export FPR_PATH="$PWD/native:$PWD/src"
mkdir -p build
fpr build tests/balance/weather-check.fpr -o build/weather-check && build/weather-check
fpr build tests/balance/weather-study.fpr -o build/weather-study
build/weather-study test 5 7 > build/weather.csv
build/logistics-trials arms 4000 4000 0 0:0 7:0
build/logistics-trials summary 4000 4000 0 0:0 7:0
build/logistics-trials shipped 4000 4000 0 0:0 7:0
build/reserves summary 4000 4000
(cd tests/headless && unset FPR_PATH && qos build && qos run --disk "$(mktemp -d)/test-disk")
```

On deal 4000, the frozen summary matched direct game records for
winners, flips, rounds and the per-seat counters. The shipped summary
matched the reserve-free rows of the matrix. The original reserve
summary agreed with the logistics-off rows on wins, affordability
and deployment. A separate repeat of the deal produced identical rows.

The native runs passed 17 logistics checks, 22 weather checks and all six
reserve fixtures. The 6,000-game Standard shipped comparison reproduced
`combined-shipped-0.csv` byte for byte. The final QOS Portable 0.9.8
headless run reached `terra2 game: done` with 244 checks and no failures.
It covers the title key dispatcher including switching Classic and
Doctrine, loading an older save, continuing, starting a new match and
retaining an explicit opt-out. Level 3 completed all 480 paired games.
One deal is a compatibility check only.

The 1,920 weather test games matched a fresh build of `5834f27` on
all 23 non-timing columns. Against the older `evidence/weather-v1/test.csv`,
656 rows differed, including 254 winners. This predates the scoring fix.
Keep the old file as historical evidence. Rebuild the earlier revision
and compare columns 1–23 to reproduce the regression check.
