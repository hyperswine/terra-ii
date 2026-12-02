# Terra II AI playtest decks

3 December 2026

Each deck has 30 cards and includes every unit in its faction catalogue. These copy counts were selected in matched self-play with the existing shuffle and tested together. The exact order of the 30 slots before shuffling is recorded in the [deck manifest](../evidence/deck-mix-v1/selected-decks.json).

The four decks increased the share of drawn copies deployed by 1.0 to 2.4 percentage points when tested together. Empire gained 4.4 points of match score and HCP lost 4.2. The main game uses these lists for both sides on difficulty 2 (Trained). [Deck selection results](../evidence/deck-mix-v1/results.csv)

## Republic VI

One Engineering Corps copy becomes Light Infantry. One Field Medic copy becomes Mobile Convoy MkII.

| Card | Copies |
|---|---:|
| Mobile Convoy MkII | 4 |
| Field Depot | 2 |
| Engineering Corps | 1 |
| Civil Registry | 2 |
| Republic Conscript | 2 |
| Civil Defence Corps | 2 |
| Field Medic | 1 |
| Light Infantry | 3 |
| Republic Guard | 2 |
| Recon Section | 2 |
| Mechanised Infantry | 2 |
| Combined Arms Battalion | 2 |
| Coilgun Battery | 2 |
| Strategic Air Wing | 1 |
| Commander Jake | 1 |
| Fuel Dump | 1 |
| **Total** | **30** |

## Southern Empire

One War Industry Depot copy becomes Conscript Levy. One Salvage Crew copy becomes Forward Depot.

| Card | Copies |
|---|---:|
| Forward Depot | 4 |
| War Industry Depot | 1 |
| Salvage Crew | 1 |
| Exploitation Post | 1 |
| Conscript Levy | 3 |
| Ironclad Infantry | 2 |
| Veteran Assault Squad | 2 |
| Grenadier Corps | 2 |
| Storm Battalion | 2 |
| Field Commissar | 2 |
| Assault Gun | 2 |
| Railgun Battery | 2 |
| Iron Column | 2 |
| Heavy Armour Division | 1 |
| Lt. Maximillan | 1 |
| The Executors | 1 |
| Imperial Gunship | 1 |
| **Total** | **30** |

## Automaton Network

One Distributed Repair Convoy copy becomes Primary Sequence Infantry. One Sequential Retention Corps copy becomes Terminal Supply Relay.

| Card | Copies |
|---|---:|
| Terminal Supply Relay | 4 |
| Distributed Repair Convoy | 1 |
| Standing Allocation Corps | 2 |
| Deterministic Maintenance Relay | 1 |
| Persistent Drone Fleet | 2 |
| Cascading Probe Lattice | 2 |
| Primary Sequence Infantry | 4 |
| Terminal Compliance Squad | 2 |
| Sequential Retention Corps | 1 |
| Deterministic Advance Unit | 2 |
| Secondary Sequence Mechatron | 2 |
| Calibrated Response Automaton | 2 |
| Distributed Fire Platform | 2 |
| Continuous Surveillance Wing | 1 |
| Central Consensus Node | 1 |
| The Remainder | 1 |
| **Total** | **30** |

## Human Continuity Project

One Radiant Almoners copy becomes The Sustaining.

| Card | Copies |
|---|---:|
| The Anointing | 4 |
| Ministry of Sanctuary | 2 |
| Radiant Almoners | 1 |
| The Sustaining | 3 |
| Strike Acolytes | 1 |
| Sword Wardens | 1 |
| Glorious Vanguard | 3 |
| Preservation Order | 2 |
| Seraphic Cohort | 2 |
| Sanctuary Guard | 2 |
| Assault Seraph | 2 |
| Assault Dominion | 2 |
| Holy Reckoning | 2 |
| Celestial Interdiction Wing | 1 |
| The Revelator | 1 |
| Eternal Archangel | 1 |
| **Total** | **30** |

## AI training result

A single 12-weight full-action policy started from the live generalist and trained on all four lists for 16 evolutionary rounds. Candidates faced the frozen live policy. The selection rule maximised validation match score among candidates whose deployment rate was within one percentage point of the opponent or higher, and whose ground-heavy action rate was within two points or higher. The evaluation used 512 fresh deal blocks, each covering all six faction matchups, both seat orders and both policy assignments.

| Held-out metric | Trained AI | Live AI |
|---|---:|---:|
| Games won | 8,495 | 3,793 |
| Drawn copies deployed at least once | 73.3% | 66.5% |
| Games with a ground-heavy attack or activated ability | 72.3% | 66.4% |

The trained AI won 69.1% overall, with a paired deal-block 95% interval of 68.2–70.0%. Its win rate was 78.2% in the first seat and 60.1% in the second. The comparison measures strength against this opponent on the four playtest decks.

[Trained checkpoint](../training/deck-mix-v1/champion.json) · [Metrics by faction](../training/deck-mix-v1/factions.csv) · [Training history and evaluation](../training/deck-mix-v1/evaluation.json)
