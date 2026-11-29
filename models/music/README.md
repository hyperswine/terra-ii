# Terra II soundtrack

The game shuffles these six NeoMusic recordings. Each plays once per shuffle,
and the final track of one shuffle cannot open the next. Music continues at
half volume on pause. M toggles playback; unmuting restarts the current track.

| Track | Loop length |
| --- | ---: |
| Front Line | 1:56 |
| Skyward, Little World | 1:35 |
| Last Convoy | 1:20 |
| Lantern Ferry | 1:05 |
| Names in Glass | 1:00 |
| Switchyard Seven | 1:05 |

The scores are in the sibling NeoMusic repository. The four convoy pieces
use the `examples/neomusic/terra-*.neomusic` scores and MP3 loop exports.
The game uses a separate random seed for music, independent of the card draw.

Run `qos run` from the Terra II project root. To launch from another
directory, set `FPR_ASSETS` to the absolute Terra II project root so QOS can
resolve the six `models/music/` paths. For a standalone build, place that
directory alongside the .qa file.
