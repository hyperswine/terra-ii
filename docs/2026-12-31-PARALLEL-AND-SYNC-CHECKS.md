# Terra II integration checks, 31 December 2026

The integration starts at main `8a930a6` and merges the logistics trials
through `1922465`. The summary runner retains parallel scoring and explicitly
rejects a missing control arm when reducing a deal. The CLI and CI use
FP-RISC 0.24.0. The headless game uses QOS Portable 0.9.8.

## Game and AI

- The QOS headless run finished with 354 passing checks and no failures.
  This includes starting with logistics on, resuming a legacy game with
  logistics off, and retaining the player's explicit opt-out.
- Weather and logistics checks passed, including the case where a ready
  unit can shoot the opposing HQ before retreating. Enabling logistics
  alone no longer turns on weather scoring.
- All six reserve checks passed. The two-hart Level 2 matrix for deal
  4000 matched the first 480 games in
  [the stored results](../evidence/logistics-reserves/level2.csv) byte for
  byte. This samples one deal of the larger trial.
- Level 3 made the same decisions in all 1,509 comparisons over 12 matches.
  Forcing a single hart failed the probe as intended. See the
  [probe instructions](../tests/perf/README.md).

## Scheduling

With `build/league 0 64 0 1`, the M4 took a median 41.0 ms with one hart
and 24.5 ms with two (1.67×). Six runs per setting alternated in blocks
of 1, 2, 2, 1. Wall time included process startup and collecting output.
All 64 rows matched in order on every run. The M1 also produced identical
output on three paired runs. These are computed policies with no interactive
input. Other workloads and machine load can change the speedup.

The scheduling probe covered 0, 1, 2, 3, 64, 255 and 256 jobs. The
logistics summary for deal 1000 with rules 0 and 7 matched across both
hart counts. The 80 NER matches also matched byte for byte.
All eleven modified balance drivers passed FP-RISC compiler
checks on the M1. The full historical study corpus was not regenerated.

## Native publication

The [sync test](../tests/sync-native.sol) passed on macOS with a path
containing spaces, a missing final source, a failed exchange after staging,
an existing and a missing destination tree, and an unsafe destination link.
It checked preview integrity, preservation of local files and cleanup.
The real QOS checkout was used for preview only.

Workflow YAML and embedded shell syntax were checked locally. The ARM64
Linux job, including the Linux directory exchange, needs a hosted run.
