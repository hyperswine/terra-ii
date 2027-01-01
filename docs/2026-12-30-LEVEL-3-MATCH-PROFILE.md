# Native tick copies and QOS mesh lookup in a live Level 3 match

On the M4, median enemy-turn frame time fell from **57.05 to 18.23 ms on native** and from **59.09 to 22.41 ms on QOS Portable**. All eight measured runs reproduced the original 20 AI decisions.

## Match and controls

On December 30, 2026, the M4 Mac mini ran the same four opening rounds of Republic versus Empire as the earlier live profile. The near seat used the Level 2 policy. Empire used the production Level 3 search with two sampled worlds and depth two. Deal seeds were 8675309 and 4242. The fixture dispatched legal actions through the live game loop, skipped the title and saved-game load, and disabled replay journaling. The drawable measured 1920 × 1048 on both backends. Music, the 16 ms frame budget, and the 40 ms rules tick remained enabled.

The game source was Terra II `7640434`. Native used FP-RISC 0.24.0 with one hart. QOS ran the original, byte-for-byte unchanged instrumented Terra II app archive in two builds of the Portable 0.9.8 GL host. Both hosts used the SDK compiler and runtime source revision `d8fd5d3` and the SDK host source revision `b410a7d`. Only the mesh index changed between those two builds. The QOS implementation is recorded at `cae228f3`. Native used only the empty-effect change from that revision, with its original vendored renderer, to isolate the copying change.

Each backend ran twice per variant. The first pair used the original implementation first and the second pair used the revised implementation first. Game processes ran one at a time after compilation finished. Measurements cover only the enemy's turns, from taking control to handing it back. GLFW swap completion timestamps give the frame intervals. A Mach sampler collected per-thread user and system CPU every 10 ms, excluding itself. CPU percentages use one core as 100%. Frame percentiles use nearest rank across intervals completely inside the measured turns.

## Changes

Native called `perform` after an update even when its effect list was empty. The first iteration of `Sys.loop` returned immediately with the whole game state, which still crossed the runtime's state-copy boundary. An empty-list clause returns the same state directly. Nonempty effects follow the original loop, including queued task replies, ordering, and quit handling. The native probe accumulated the runtime's accepted `transfer_copy_in` count and byte size around each frame's entire `ticks` call. This counts state transfers during a tick batch, including effects and any search arenas used there. It excludes the outer frame loop and subsequent copies back to the caller's pool. Other memory traffic falls outside this counter.

QOS previously scanned the registered mesh array and measured candidate string lengths on every lookup. The new hash table stores one-based mesh slots and compares the full name and length on collisions. Mesh allocation, registration, replacement, and lazy built-ins share the index. Draw order still comes from the original mesh array. A focused check inserted 1,200 distinct names sharing more than 31 leading bytes, verified their slots through multiple resizes, replaced a mesh with two triangles, and requested the built-in cube twice. All checks passed on desktop GL.

## Results

The table pools the two runs of each variant. Thread counts exclude the sampler. CPU is weighted by enemy-turn wall time.

| Backend and variant | Frame intervals | Frame p50 / p95 / max (ms) | Render stage p50 (ms) | Threads | Process / swap-thread CPU | AI decision p50 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Native, before | 679 | 57.05 / 64.52 / 77.25 | 5.92 | 9–16 | 100.6% / 99.8% | 3.32 |
| Native, after | 1954 | 18.23 / 24.40 / 41.10 | 6.74 | 11–16 | 47.9% / 46.3% | 3.92 |
| QOS Portable, control | 736 | 59.09 / 65.67 / 71.03 | 37.08 | 17–24 | 102.8% / 97.7% | 4.52 |
| QOS Portable, indexed | 1480 | 22.41 / 25.30 / 32.52 | 0.58 | 17–24 | 103.3% / 91.5% | 4.46 |

| Native tick-batch transfers across two matches | Before | After |
|---|---:|---:|
| Tick batches | 687 | 1962 |
| Transfer calls | 571,100 | 567,759 |
| Total GiB | 33.39 | 1.38 |
| Mean MiB per batch | 49.77 | 0.72 |

Bypassing empty effects reduced average transferred bytes per tick batch by 98.6%. The remaining counted transfers include nonempty effects and the AI's search arenas. The counters accumulate bytes copied over time, so total GiB can exceed physical memory.

Native median frame time fell 68.0%, and p95 fell 62.2%. Process CPU fell to just under half a core. Native median AI call time rose by 0.60 ms across the two pairs.

QOS median frame time fell 62.1%, and p95 fell 61.5%. The draw stage fell from 37.08 to 0.58 ms. QOS still used about one core while it presented more than twice as many frames during the measured turns. Both revised medians remained above the 16 ms frame budget.

## Decision verification

Every measured run matched the earlier native and QOS recordings on all 20 ordered enemy decisions, including the round, step, action and target. All eight side-change records matched on round, side and HQ health. At the start of round 5, Republic had 20 HQ health and Empire had 22. This covers the opening of this seeded matchup.

The decision trace below hashes UTF-8 rows of the form `round step [action fields]`, joined by a newline with no trailing newline.

`556249643d52d55dd0671511d9bccc0c174f40e12f46dda3c7ae5a347c9ba10f`

The per-run data includes both run orders, counts and measured wall times. [Download the CSV](2026-12-30-LEVEL-3-MATCH-PROFILE.csv).

## 31 December: transitions with effects

The nonempty effects counted above still copied the game's state: about 16 MB while cards are on screen, 16 ms for each update that played a sound, printed a line or saved. The native runner now folds over a transition's effects instead of taking them round a `Sys.loop`. The change and its measurements are in the QOS record, `docs/2026-12-31-NATIVE-RUNNER-EFFECTS.md` in the qos repository.

A scripted Level 3 match of four turns, with a fixed deal, ran in a 1920 × 1080 window on the same M4 with FP-RISC 0.24.0. Old and new code were in one binary and the runs alternated, two of each. The game printed the same moves in all four.

| Native, frame to frame | Before | After |
|---|---:|---:|
| Median | 18.1 ms | 18.1 ms |
| 99th percentile | 40.7–41.1 ms | 26.4–26.5 ms |
| Longest | 45.8–84.2 ms | 28.1–28.2 ms |
| Frames over 33 ms | 68–72 | 0 |

These numbers do not compare with the tables above, which cover only the enemy's turns of another deal. The frame loop still copies the whole state every eighth frame, about 7 ms each time while cards are on screen.
