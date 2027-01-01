# Terra II soundtrack

Each shuffle includes the five shared recordings and one theme per represented
faction with a score. Either player qualifies. A mirror match includes its
theme once. Hiveform and NER currently have no exclusive music. The title
screen uses only the shared tracks.

| Track | Eligibility | Loop length |
| --- | --- | ---: |
| Deep Current | Shared | 64.000 s |
| Ember Watch | Shared | 65.455 s |
| After the Snow | Shared | 80.000 s |
| Where the River Was | Shared | 194.430 s |
| The Sky We Carry | Shared | 218.182 s |
| [Sunday at the Airfield](sunday-at-the-airfield-bgm.mp3) | Republic VI | 200.000 s |
| [The Fifth Gate](the-fifth-gate-bgm.mp3) | Southern Empire | 200.000 s |
| [No Central Clock](no-central-clock-bgm.mp3) | Automaton Network | 200.000 s |
| [A Room for Every Name](a-room-for-every-name-bgm.mp3) | Human Continuity Project | 200.000 s |
| [The Second Shift](the-second-shift-bgm.mp3) | The Recreators | 192.000 s |

Music shuffles independently of terrain and card draws. Each track plays
once per shuffle. The last track cannot open the next shuffle. Changing
the eligible set starts a fresh shuffle and lets an eligible track finish.
Pause halves the volume. M toggles playback and unmuting restarts the
current track if it still qualifies.

During active battles, the current score fades over its final 1.6 seconds.
[Valley Current](valley-current.mp3) fills the next 16 seconds with flowing
water and a quiet low drone. Its [NeoMusic source](valley-current.neomusic)
uses two noise layers and a sine oscillator. The recording replaces the
procedural river during the interlude. Vehicles and combat remain audible.
The title screen skips the interlude. The older Valley Watch recording
includes bird calls and is no longer played.

The [original three scores](../../design/terrain-studies/README.md) and
[seven additional scores](../../design/doctrine-music/) use NeoMusic.
Six older inactive recordings remain here for reference.

Run `qos run` from the Terra II project root. From elsewhere, set
`FPR_ASSETS` to the absolute project root. For a standalone build, put
the eleven MP3s declared in `src/terra2.fpr` in `models/music/` beside the
.qa file.
