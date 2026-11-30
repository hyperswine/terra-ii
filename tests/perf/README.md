# Desktop action benchmark

On macOS, build Terra II with QOS Portable 0.6.4. The driver uses Python 3, Homebrew GLFW, and Clang. Run from the project root and choose a fresh output directory for each run.

```sh
qos +0.6.4 build .
python3 tests/perf/actions.py . build/actions
python3 tests/perf/actions.py . build/action-stages --stages
python3 tests/perf/actions.py . build/action-long-hand --long-hand
```

The game starts at 1920×1080 with an isolated save. The driver places eight units, selects a tank, opens the hand preview, scrolls, casts Smite, ends the turn, and resizes the window from 1920×1080 to 1280×720 over 20 presented frames. The long-hand run deals three extra cards to exercise the card-art instance buffers.

`windows.csv` records the monotonic start and end of each action. `frames.csv` attributes each interval to the action active when its GLFW swap completed. `actions.csv` summarizes FPS, 95th percentile, maximum frame time and the count over 50 ms. Startup, board setup and gaps between actions are excluded.

`--stages` builds a temporary instrumented copy of the game and installed runner. `stages.csv` reports rule update, HUD preparation, 3D scene construction, renderer draw submission and presentation in milliseconds. The between-renders interval includes the application stages, message delivery, scheduling and pacing. Drawing and swap timings measure host calls and can include driver waits. Use the normal run for the player-facing FPS comparison. The stage log also records the fractional animation time sampled by each view.

## Apple M4 results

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
