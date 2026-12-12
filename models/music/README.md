# Terra II soundtrack

The active playlist shuffles three NeoMusic recordings independently of
battlefield selection and card draws. Each plays once per shuffle, and the
last track cannot open the next shuffle. Pause halves the volume. M toggles
playback and unmuting restarts the current track.

| Track | Loop length |
| --- | ---: |
| Deep Current | 64.000 s |
| Ember Watch | 65.455 s |
| After the Snow | 80.000 s |

[Scores and rendering instructions](../../design/terrain-studies/README.md)
use NeoMusic and VSCO 2 CE samples. The six previous recordings remain in
this directory for reference. They are excluded from the playlist and QOS
music declarations.

Run `qos run` from the Terra II project root. From elsewhere, set
`FPR_ASSETS` to the absolute project root. For a standalone build, put the
three active MP3s in `models/music/` alongside the .qa file.
