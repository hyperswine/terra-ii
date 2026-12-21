# Terra II Classic on QOS

Classic is a silent Republic versus Empire duel. The same ExtBase source
runs with the Portable and RV32 backends. It calls the existing input,
game, greedy AI, rules, animation and save codec modules. It omits the
title menu, hints, decision review, music, campaign and network play.
The greedy opponent can make different decisions from the desktop
policy. This is a turn-based profile with a compact HUD.

## Build

Use the development QOS SDK staged with the matching single-hart runtime,
actor ABI 8 and message ABI 3. Install a copy of this tree with its
sibling src directory. From classic, with SDK and OUT absolute paths,
bake the banks and build the packages.

```sh
python3 ../scripts/bake-classic.py "$OUT/models"
"$SDK/bin/qos" build
"$SDK/bin/qos" build --target riscv32-qos --board tangnano20k
```

The resulting packages are build/terra.qa and
build/riscv32-qos/tangnano20k/terra.qa. The board instructions are in
QOS bsp/spectre-mpu/README.md. For Portable, from the QOS source root
prepare a new QLog with the same ten banks. The example uses a POSIX
shell with FP-RISC on PATH and CLASSIC set to this directory.

```sh
set --
for i in 0 1 2 3 4 5 6 7 8 9; do
  set -- "$@" --record "terra/units$i" "$OUT/models/units$i"
done
fpr sol tools/mkdisk.sol "$@" "$OUT/classic.disk" 8
cd "$CLASSIC"
"$SDK/bin/qos" run --disk "$OUT/classic.disk"
```

## Controls and save scope

Arrows move between cards and rows. The number keys 1 through 5 select
columns. Enter chooses a card, then confirms a destination. Backspace
cancels. Space ends a turn. Escape or Q asks to leave at a safe boundary.
A live match appends a snapshot to terra/match. Reopening on the same
volume resumes it. Leaving a finished match does not overwrite the last
checkpoint. Use a fresh test volume for a fresh match. A board reset or
another UART volume upload discards the RAM save.

The repeatable test uses seeds 1 and 110352. Press 5, Enter, Enter
to deploy Light Infantry for two points. End the turn, save on turn 2,
relaunch and end the remaining turns. The HUD includes the unit ID,
abbreviated name, attack and health. Hand labels start with cost.
A colored bar indicates a unit flash.

F9, F10 and F11 show a synthetic full board at low, medium and high
detail on a ready turn. F12 restores the match. The fixture sets both
damage and healing flashes and uses 20 occupied positions. It does not
consume a card or change the match. These previews are also useful for
checking the camera and text on a physical panel.

## Assets and time

The baker projects source triangles at a fixed camera, clusters vertices,
retains visible faces and picks the closest silhouette within each
12, 24 and 48 triangle limit. Each bank has four big-endian base-128
lengths interleaved with the corresponding bodies. Each body concatenates
three levels of vertex count, face count, xyz triples and index triples.
All fields are bytes. Coordinates span 0 to 63. The runtime keeps active
banks only. A missing mesh draws a colored square. A refused detailed
frame is retried once at low detail. A rejected low-detail frame fails
the session, leaving the previous front page intact.

Each simulation step advances the deadline by 40 ms. Display work can
delay a step. The loop catches up without skipping logical steps and
coalesces animation poses. Frame counts include only acknowledged draws.
The input timer starts at the poll that received the key. It excludes
host transmission and time queued before that poll.

A changed animation can present on each current 40 ms tick. There is
no extra 200 ms wait after rendering. When behind, the worker catches
up before drawing another intermediate pose. Turn boundaries still draw
immediately. The exit report includes the longest input poll and the
longest normal Play.present round trip in milliseconds. The latter
includes the Graphics service and any fallback, excluding the initial
scene construction, asset loading, preview hotkeys and debug prints.

## Optional Blender bake

From classic, use a fresh output directory. Set BLENDER to the Blender
executable. The ordinary Python build still produces the original banks.

```sh
"$BLENDER" --background --factory-startup --threads 2 --python-exit-code 1 \
  --python ../scripts/bake-classic.py -- "$OUT/blender" --blender
```

Use that directory for MODELS when preparing the game volume. This bakes
the 33 original Classic models. Collapse Decimate welds coincident input
vertices and competes with grid clustering for each detail level. Both
use the original projection bounds and the same 64 by 64 coverage test.
The method for each winner is recorded in stats.json. The score measures
projected occupied pixels and says little about colour or interior detail.

With Blender 5.3.1, Collapse won 70 of 99 comparisons. The ten banks grew
from 13,748 to 15,197 bytes. The deployed Republic Light Infantry at
high detail kept 45 faces with 70.54% overlap, up from 42 and 66.45%.

| Per-unit limit | Original mean overlap | With Blender candidates | Blender selections |
|---|---:|---:|---:|
| 12 | 52.77% | 58.63% | 23 |
| 24 | 70.78% | 75.73% | 21 |
| 48 | 80.74% | 86.46% | 26 |

The game still uses its fixed three-quarter view and existing HUD. The
earlier spinning Blackpine pack uses a different world-space renderer.
