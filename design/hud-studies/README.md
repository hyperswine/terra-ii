# Battlefield HUD archive

The main game now uses split corners and left rail. Press H to switch.
The four-way comparison below is an isolated historical study.

[Compare the captures](../../evidence/hud-studies/index.html) or build a separate
playable copy. Run these commands from the Terra II checkout. The scratch
directory holds the sources, build and a new save disk.

```sh
scratch=$(mktemp -d)
python3 design/hud-studies/study.py "$scratch/game"
cd "$scratch/game"
qos build
qos run --disk "$scratch/disk"
```

Switch during gameplay without restarting the match.

| Key | Layout |
| --- | --- |
| F2 | Original top bar |
| F3 | Split corners, player above the hand and opponent above the inspection panel |
| F4 | HQ readouts, wider framing and HP and supply anchored to the bases |
| F5 | Left rail with the turn and ENV between the teams |

The HQ study keeps the hand, targeting and inspection panel but hides the message line and the persistent
turn, ENV, deck, hand count, GENE and raid display. This is a visibility
experiment. The other studies retain those readouts and show HQ damage with
a meter rather than a text category.
