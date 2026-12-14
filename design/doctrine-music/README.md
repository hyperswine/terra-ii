# Terra II · Four Signals

Four short standalone faction themes. Each starts from the same melodic idea, a leap up a fifth followed by a fall to the second and a step up to the minor third. The Empire compresses the second to a semitone. The Network shifts the accents against groups of seven eighths.

| Order | Score | Faction | MP3 trim |
|---|---|---|---|
| 1 | Crossing at Daybreak | Republic VI | −1.4 dB |
| 2 | The Ninth Bell | Southern Empire | −0.5 dB |
| 3 | A Light Left On | Human Continuity Project | −2.9 dB |
| 4 | Missing Tooth | Automaton Network | +0.3 dB |

The previews are mastered around −20 LUFS. They include natural endings and are separate from the game playlist. Source scores use the Fashionbass, VSCO, rock and acoustic libraries. Samples are external. With the NeoMusic checkout and prepared sample library beside the Terra II checkout, run from this directory with the NeoMusic CLI on PATH.

```sh
export NEOMUSIC_SAMPLES="$PWD/../../../neomusic-samples:$PWD/../../../neomusic/examples/neomusic"
neo-music check missing-tooth.neomusic
neo-music render missing-tooth.neomusic -o missing-tooth.wav
```
