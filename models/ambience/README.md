# Battlefield ambience

The NeoMusic scores here supply short phrases for the QOS synthesizer. The game mixes these voices alongside the selected music track. M toggles the soundtrack so you can hear the battlefield alone.

Truck idle has a 49 Hz engine note and a 98 Hz cab rattle. Tank idle has a 41 Hz fundamental with rougher upper harmonics. The Human Continuity Project (Silver Angels) uses an open fifth with two struck metal partials. The river combines overlapping noise washes and occasional pitched ripples.

Each faction has a short strike and a longer ability phrase. The sampler plays both in that order for the Republic, Empire, Network and Human Continuity Project. [Listen to the QOS synth recording](../../evidence/faction-combat-audio.mp3).

The score instrument names select QOS oscillators. The bake reads pitch, linear glide endpoints, note lengths, gates, gains, velocities and offsets through NeoMusic. The QOS mixer supplies the live attack and release envelope. To regenerate the game data from the sibling NeoMusic checkout, run:

```sh
cabal exec -- runghc -isrc ../terra-ii/models/ambience/Bake.hs ../terra-ii/models/ambience
```

The scheduler checks both armies once per 800 ms and emits one layer per visible unit family, regardless of how many matching units are deployed. Water also plays on an empty battlefield. Pausing or leaving the battlefield stops new pulses.

Republic VI has a brief field-radio carrier, Southern Empire a bellows and vent, and Automaton Network a pair of quiet relay ticks. The four faction idles have staggered slots about nine seconds apart per faction. Visible units from either side share a single phrase. The scheduler skips faction phrases during action animations or on a tick with queued effects. [Compare each new idle with its attack and ability](../../evidence/faction-idles.mp3).

The Automaton Network’s Continuous Surveillance Wing plays `airShort.neomusic` when it breaks up. Three staggered noise bursts run over a square-wave arc and a descending motor tone. The cue plays once, at destruction, and only for a revealed aircraft.

Hiveform uses a quiet chitin rustle on beats 4 and 17. Revealed deployments
and attacks select a brood call by anatomy, with lower tuning for the larger
cards. Acid spitters and artillery hiss, fliers buzz, and the two armoured
ground beasts strike with a low crunch. Evolution, impact and destruction have
separate cues. [Hear the NeoMusic source sampler](../../evidence/hiveform-voices.mp3)
in this order: idle, hatch, bite, spit, wing, crush, pulse, molt, impact, rupture.


## Neutral wildlife

[Listen to all twelve cues through the game synthesizer](../../evidence/neutral-voices.mp3).
Each four-second group plays spawn, idle, attack and death in order.

| Start | Creature | Voice |
| --- | --- | --- |
| 0 s | Scavengers | Quill rattle, double sniff and snapping teeth |
| 4 s | Raiders | Rising call, quiet chirrup and paired claw sweeps |
| 8 s | Brutes | Low horn, chest rumble and a delayed impact |

Successful spawns and lethal hits select a voice by creature ID. The attack
cue follows the same event as the lunge, including a Raider disabling a
generator. Simultaneous attacks by the same species share one sound.
Each species has two quiet slots in the 23-beat ambience loop. Both sides
share these slots. Concealed or dead creatures are silent, and an animation,
active raid or queued sound suppresses a competing idle call.

## Recreators

[Hear the six cues](../../evidence/recreators/gears.mp3) through the native
mixer. Each starts one second after the previous cue. The order is Polished
Walker, Deep-Core Crab, Salvage Frame, Grand Walking Engine, ability ratchet
and idle gears. The first two share their drive sounds with their original
chassis. The Gauge Battery layers the Republic artillery cue over the Engine
report. Direct attacks open with the Republic rifle or cannon sound. The
mechanical cue follows at impact, with a ratchet for units without their
own drive sound.

Beats 2 and 13 play one quiet escapement for both armies together if a
Recreator is visible and combat is quiet. An empty board has only the
river and ripples. The old reeds score is excluded from the bake.
