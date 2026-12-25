# Scrap recovery checks

24 December 2026 · FP-RISC 0.24.0

Compare [e312a62](baseline.csv) with the [crew placement change](crew-placement.csv).
The same Level 2 policies played deals 600 and 601 across all 30 ordered pairs
of distinct factions, using the four-faction rework and match length 2.
The new heuristic gives a deployment bonus to recovery crews and favours
columns in reach of existing wrecks or allied heavies. It only runs when
scrap is enabled. The new eligibility check also excludes neutral units and
decoys from repairs.

| Rules | Version | Games with crew | Games with legal recovery | Games using recovery | Scrap spent |
|---|---|---:|---:|---:|---:|
| Storage and scrap | Before | 13 | 1 | 1 | 1 |
| Storage and scrap | After | 22 | 3 | 3 | 6 |
| Combined logistics | Before | 4 | 0 | 0 | 0 |
| Combined logistics | After | 16 | 4 | 4 | 8 |

Only Republic VI and Southern Empire have recovery crews. Of the 120 games,
72 included at least one of those factions. All 48 other games matched
exactly. Seven games changed winner. These two deals demonstrate that the AI
can set up recovery more often. They give little evidence about win rates.

The final three columns in each CSV count decision points at which the
acting side had a legal recovery (`choices`), a living rear crew (`crew`),
or both a crew and any friendly pile (`withPile`). A pile can be out of
reach, or an engineer can lack a damaged vehicle. Repeated observations of
one opportunity can count multiple times.

From the repository root, reproduce the second CSV with the following commands.
The original comparison used the same counters in a standalone study against
the baseline sources.

```sh
export FPR_PATH="$PWD/native:$PWD/src"
mkdir -p build
fpr build tests/balance/logistics-study.fpr -o build/logistics-study
build/logistics-study recovery > build/crew-placement.csv
cmp evidence/logistics-v1/crew-placement.csv build/crew-placement.csv
```
