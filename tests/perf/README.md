# Desktop action benchmark

On macOS, build Terra II with QOS Portable 0.6.5. The driver uses Python 3, Homebrew GLFW, and Clang. Run from the project root and choose a fresh output directory for each run.

```sh
qos +0.6.5 build .
python3 tests/perf/actions.py . build/actions
python3 tests/perf/actions.py . build/action-stages --stages
python3 tests/perf/actions.py . build/action-long-hand --long-hand --steady-seconds 60 --pixels
```

The game starts at 1920×1080 with an isolated save. The driver places eight units, selects a tank, opens the hand preview, scrolls, casts Smite, ends the turn, and resizes the window from 1920×1080 to 1280×720 over 20 presented frames. The long-hand run deals three extra cards to exercise the card-art instance buffers.

`windows.csv` records the monotonic start and end of each action. `frames.csv` attributes each interval to the action active when its GLFW swap completed. `actions.csv` summarizes FPS, 95th percentile, maximum frame time and the count over 50 ms. Startup, board setup and gaps between actions are excluded.

`--stages` builds a temporary instrumented copy of the game and installed runner. `stages.csv` reports rule update, HUD preparation, 3D scene construction, renderer draw submission and presentation in milliseconds. The between-renders interval includes the application stages, message delivery, scheduling and pacing. Drawing and swap timings measure host calls and can include driver waits. Use the normal run for the player-facing FPS comparison. The stage log also records the fractional animation time sampled by each view.

The optional `--pixels` probe saves raw RGBA hand and preview crops at the start and end of scrolling. It reads the framebuffer between timing windows. Compare the corresponding files from two runs with `cmp`. Each run needs a fresh output directory and save disk.

The instrumented run also writes `frame_trace.csv`. Join records by frame number to follow input polling, worker dispatch, draw, swap, reply and pacing. Timestamps use 10,000 guest ticks per millisecond. The `requested-sleep` value is a duration. The interval between `sleep-start` and `wake` measures elapsed pacing time. Graphics pool cleanups longer than 1 ms appear in `play.log` with their start and end ticks.

## Nine-card results on Apple M4 with QOS 0.6.5

Three independent runs at 1920×1080 used the installed macOS ARM64 release and a fresh disk per run. Each steady window lasted 60 seconds. The frame timer measured completed GLFW swaps.

| Run | Steady intervals | FPS | p95 (ms) | Longest (ms) | Over 50 ms |
|---|---:|---:|---:|---:|---:|
| 1 | 2,827 | 47.11 | 21.70 | 27.83 | 0 |
| 2 | 2,829 | 47.15 | 21.72 | 30.40 | 0 |
| 3 | 2,824 | 47.07 | 21.73 | 29.27 | 0 |

The instrumented 0.6.4 baseline recorded 33 steady intervals over 50 ms and peaked at 107.24 ms. A graphics-service trace showed a large cleanup every 90 frames. On frame 1539 the swap had finished, the service spent 40.30 ms reclaiming old render messages, and the MVU loop requested zero pacing sleep. QOS 0.6.5 releases each message after rendering and replying.

In separate instrumented runs, nine-card scrolling HUD preparation fell from 11.485 ms p95 on Terra II `a55dfd4` with QOS 0.6.4 to 3.752 ms p95 with reusable card-local artwork and QOS 0.6.5. Hand and preview crops matched the baseline byte for byte before and after scrolling on all three release runs. All three also completed Smite, the turn change and the resize sequence without a measured interval over 50 ms.

## Earlier seven-card results on Apple M4

One matched seven-card run per build, QOS SDK 0.6.4. The baseline was Terra II commit `d673b06`. Numbers are 95th-percentile swap intervals in milliseconds. Short action windows make individual outliers sensitive to timing.

| Action | Baseline | Cached label heights alone | Final build |
|---|---:|---:|---:|
| Steady battlefield | 23.6 | 23.4 | 23.1 |
| Open preview | 29.8 | 28.0 | 30.0 |
| Scroll hand | 29.4 | 29.9 | 30.3 |
| Smite | 23.8 | 23.7 | 22.2 |
| End turn | 24.0 | 23.9 | 22.7 |
| Resize | 23.9 | 23.6 | 23.0 |

Steady throughput was 47.5 FPS before and 47.6 FPS after. Both six-second samples contained three intervals over 50 ms. In the separate final instrumented run, the time between renderer calls reached 57.4 ms during steady play. The maximum measured steady HUD preparation, draw submission and presentation times were 0.04 ms, 3.81 ms and 3.37 ms respectively. Opening the preview took up to 18.9 ms of HUD preparation. Hand scrolling took up to 18.0 ms.

The steady section sampled 149 fractional poses between 145 tick-boundary poses. The nine-card stress run completed Smite, the turn change and all 20 resizes. The baseline hit the SDK mesh instance limit on that hand.

## Probes with no window

Both build natively with FP-RISC and print CSV.

```sh
FPR_PATH=native:src fpr build tests/perf/statesize.fpr -o build/statesize && build/statesize
FPR_PATH=native:src fpr build tests/perf/searchshare.fpr -o build/searchshare --harts 2 && build/searchshare
```

`statesize` reports the bytes of each part of the state the desktop loop carries between frames, with a first hand dealt. On 31 December 2026 the card faces were in it three times (16.0 MB in all); held once, the state is 7.2 MB: 4.4 MB of faces as drawn, 2.7 MB of artwork spans, and under 0.2 MB for the rest.

`searchshare` plays twelve matches in which both sides use the Level 3 search, makes every decision on one core and on two, and fails if any pair differs. On the M4 all 1,509 decisions agreed; the mean fell from 3.80 ms to 2.15 ms and the longest from 12.8 ms to 6.6 ms.

### Parallel regression checks

`searchshare` requires at least two harts. A single-hart invocation must
fail so the serial fallback cannot accidentally satisfy the comparison.
The timed comparison is for the sampled matches, not a frame-rate test.
CI also compares the default 64-match computed league schedule byte for
byte. To repeat it after creating `build/`:

```sh
export FPR_PATH=native:src
fpr build tests/perf/schedules.fpr -o build/schedules --harts 2
fpr build training/leagueprobe.fpr -o build/league --harts 2
for h in 1 2; do
  FPR_HARTS=$h build/schedules
  FPR_HARTS=$h build/league 0 64 0 1 > "build/league-$h"
done
cmp build/league-1 build/league-2
```

`src/matchjobs.fpr` takes pure callbacks for independent simulations.
With at least two harts, 2–255 jobs use one fork and join. From 256 jobs
onward the runtime chooses the number of lanes. An empty schedule or a
single job runs locally. Interactive training stays on the calling hart.
