# Terra II faction music

## Current faction loops

Each recording lasts 3 minutes 20 seconds. Five 40-second sections develop
the opening theme and lead back to the first bar. Each join preview plays
the last twelve seconds followed by the first twelve.

| Faction | Recording | Files | Gain (dB) | LUFS | dBTP |
|---|---|---|---:|---:|---:|
| Republic VI | [Sunday at the Airfield](sunday-at-the-airfield-bgm.mp3) | [Score](sunday-at-the-airfield-bgm.neomusic) · [Master](sunday-at-the-airfield-bgm.wav) · [Join](sunday-at-the-airfield-bgm-join.mp3) | -0.5 | -20.0 | -2.7 |
| Southern Empire | [The Fifth Gate](the-fifth-gate-bgm.mp3) | [Score](the-fifth-gate-bgm.neomusic) · [Master](the-fifth-gate-bgm.wav) · [Join](the-fifth-gate-bgm-join.mp3) | -1.3 | -20.0 | -3.5 |
| Automaton Network | [No Central Clock](no-central-clock-bgm.mp3) | [Score](no-central-clock-bgm.neomusic) · [Master](no-central-clock-bgm.wav) · [Join](no-central-clock-bgm-join.mp3) | +2.4 | -20.1 | -1.4 |
| Human Continuity Project | [A Room for Every Name](a-room-for-every-name-bgm.mp3) | [Score](a-room-for-every-name-bgm.neomusic) · [Master](a-room-for-every-name-bgm.wav) · [Join](a-room-for-every-name-bgm-join.mp3) | -5.1 | -20.0 | -7.6 |

With the sample path below, use NeoMusic 1.0.5.0 and FFmpeg. Set the name,
title and gain from the table. For No Central Clock append
`,alimiter=limit=0.79:attack=5:release=65:level=0:latency=1` to the volume
filter to catch short synth peaks.

```sh
name=the-fifth-gate-bgm
title="The Fifth Gate"
gain=-1.3
export NEOMUSIC_SAMPLES="$PWD/../../../neomusic-samples:$PWD/../../../neomusic/examples/neomusic"
neomusic check "$name.neomusic"
neomusic render "$name.neomusic" --loop -o "$name.wav"
ffmpeg -i "$name.wav" -af "volume=${gain}dB" -c:a libmp3lame -q:a 1 -metadata title="$title" -metadata album="Terra II" "$name.mp3"
cp "$name.mp3" ../../models/music/
```

The previous recordings remain here for comparison. See also
[The Second Shift](#the-second-shift--the-recreators) for the Recreators.

## Four Signals · early sketches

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

## The Second Shift · The Recreators

[Game recording](the-second-shift-bgm.mp3) · [NeoMusic score](the-second-shift-bgm.neomusic) · [24-bit master](the-second-shift-bgm.wav) · [Loop transition](the-second-shift-bgm-join.mp3)

A marimba leaves gaps for the plucked cello. A ratchet winds up before
the downbeat, then slips back. The clarinet passes the tune to the horn
as the workshop fills with strings, brake drum and anvil. At bar 49 the
bass drops out for eight bars before the machinery starts up again.

The loop runs for 96 bars in 4/4 at 120 BPM. The transition preview joins
the last and first 12 seconds. With the sample path above and NeoMusic
1.0.5.0, run the following from this directory.

```sh
neomusic check the-second-shift-bgm.neomusic
neomusic render the-second-shift-bgm.neomusic --loop -o the-second-shift-bgm.wav
ffmpeg -i the-second-shift-bgm.wav -af volume=-0.5dB -c:a libmp3lame -q:a 1 \
  -metadata title="The Second Shift" -metadata album="Terra II" the-second-shift-bgm.mp3
cp the-second-shift-bgm.mp3 ../../models/music/
```

The game MP3 measures −20.0 LUFS integrated with a −2.6 dBTP true peak.
