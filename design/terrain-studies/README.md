# Valley studies

Blackpine, Rustfall and Slate Gorge now rotate in the main game. The title
previews the first map. Restarts and side-swapped rematches draw again. The
original valley layout and meshes live in `models/terrain/legacy`.
The following tool pins a single map for comparisons.
Open [the comparison](../../evidence/terrain-studies/index.html) to slide
between the current map and each native capture.

To build a candidate from the current checkout, use a fresh directory outside
the game. The generator copies the game sources, models and host. It pins
the visible map only in those copies.

```sh
scratch=$(mktemp -d)
python3 design/terrain-studies/study.py "$scratch"
(cd "$scratch/fir" && sol project.sol build native && sol project.sol run native --no-build)
```

Replace `fir` with `rust` or `gorge` to try the others. Each has a separate
save directory when launched from its own copy. For matched comparisons, use
copies of one save in each candidate's data/terra2-native directory.

The added geometry goes into the static scene. The original animated water,
clouds, unit effects and selection logic remain active. The palettes change
the shared sunlight and ambient light, so unit colours shift with the weather.
The captures show early ENV. Check storm lighting and frame pacing before
adopting any variant.

## Music studies

The comparison page lets you change tracks independently of the map. Start
playback manually. These three loops form the active playlist.

* **Deep Current** (64 s) pairs a slowly detuned D with tremolo cellos, muted horn and distant drum.
* **Ember Watch** (65.45 s) sets a violin line against a seven-beat cello figure and bass pulses.
* **After the Snow** (80 s) leaves long gaps between harp, solo violin, strings and a soft synth.

Render from the Terra II root with NeoMusic 0.3 and the sibling VSCO 2 CE
sample set. Encode at 192 kbps for the listening copies.

```sh
export NEOMUSIC_SAMPLES="$PWD/../neomusic-samples:$PWD/../neomusic/examples/neomusic"
for piece in deep-current ember-watch after-the-snow; do
  neo-music render "design/terrain-studies/music/$piece.neomusic" --loop -o "$scratch/$piece.wav"
  ffmpeg -i "$scratch/$piece.wav" -b:a 192k "models/music/$piece.mp3"
done
```
