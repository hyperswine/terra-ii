# Battlefield ambience

The six NeoMusic scores supply short phrases for the QOS synthesizer. The game mixes these voices alongside the selected music track. M toggles the soundtrack so you can hear the battlefield alone.

Truck idle has a 49 Hz engine note and a 98 Hz cab rattle. Tank idle has a 41 Hz fundamental with rougher upper harmonics. The Human Continuity Project (Silver Angels) uses an open fifth with two struck metal partials. The river combines overlapping noise washes, occasional pitched ripples and answering reed birds.

The score instrument names select QOS oscillators. The bake reads pitch, linear glide endpoints, note lengths, gates, gains, velocities and offsets through NeoMusic. The QOS mixer supplies the live attack and release envelope. To regenerate the game data from the sibling NeoMusic checkout, run:

```sh
cabal exec -- runghc -package=neomusic ../terra-ii/models/ambience/Bake.hs ../terra-ii/models/ambience
```

The scheduler checks both armies once per 800 ms and emits one layer per visible unit family, regardless of how many matching units are deployed. Water and birds also play on an empty battlefield. Pausing or leaving the battlefield stops new pulses.
