# Paired logistics and reserve trials

FP-RISC 0.24.0 on macOS, native build. From the repository root:

```sh
export FPR_PATH="$PWD/native:$PWD/src"
mkdir -p build
fpr build tests/balance/reserves.fpr -o build/reserves
build/reserves
build/reserves matrix 2 4000 4039 | cmp - evidence/logistics-reserves/level2.csv
build/reserves matrix 3 4100 4100 | cmp - evidence/logistics-reserves/level3.csv
```

Each deal includes tiers 0–3, both orders of every pair of different
factions and all four combinations of logistics (0 off, 7 on) and
Doctrine arm (5 regular, 10 reserves). The seed for faction f is
8675309 + 1973 × deal + 997 × f. No weather, trial flags or cost changes.
The winner is 1 for first seat, 2 for second. Factions 0–5 are Republic,
Empire, Network, HCP, Hiveform and NER. Suffixes 0 and 1 denote seats.
Affordability means supply covered a held reserve at least once, even if
there was no room. Called means deployed at least once.

The [length summary](by-length.csv) groups games by level, tier,
logistics and arm. Sum rounds, both seats' affordability and deployment
flags, and first-seat wins. Count flips by matching each winner to arm 5
with the same level, deal, tier, faction order and logistics. All 480
keys per deal must occur exactly once. No reserve may deploy without a
prior or simultaneous affordable state.

For the Level 2 intervals, compute each faction's difference in wins
(arm 10 minus 5 with logistics 7) on each of the 40 deals, keeping
all tiers and opponents together. Resample 40 deal vectors with
replacement 10,000 times, summing each sample. The reported endpoints
are ranks 250 and 9,750 inclusive (one-based, sorted ascending) for
each faction. The analysis used MT19937 with seed 4100 and equal-weight
`random.Random(4100).choices` draws from ascending deals, advancing a
single generator across samples. These marginal intervals are exploratory
and do not adjust for testing six factions. Level 3 has only one deal,
so no uncertainty interval or balance conclusion is appropriate.
