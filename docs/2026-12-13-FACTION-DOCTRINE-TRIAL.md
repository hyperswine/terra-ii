# Faction doctrines and trial results · 13 December 2026

[Proposal](2026-12-10-FACTION-DOCTRINE-REFACTOR.md) · [Early support experiment](2026-12-13-DOCTRINE-SUPPORT-TRIAL.md) · [Evidence](../evidence/doctrine-v1/)

**Doctrine is the approved default for new sessions.** Press **D** at faction select for **Classic**. Press it again for Doctrine. Press **C** to inspect the selected catalogue, including the Pylon on the next page of HCP cards. **1–3** still select difficulty, **E** still selects match length and **H** still changes the HUD. The setting applies to both sides. Classic uses the original cards, decks and frozen policies. A saved game resumes its own rules.

## What to try

- **Republic VI**. Put Armour anywhere face up to enable full Light Infantry overwatch. Put Engineering directly behind Armour to repair it. Logistics adds one starting MP to Mechanised Infantry. Recon improves rear battery damage and Air unlocks visible forward targets. With both Recon and Armour, Jake improves Triage. Infantry also enables Registry income and reduces incoming non-Heavy damage to the Battalion. Inspect a unit for its condition.
- **Southern Empire**. M is the number of distinct offensive participants from the last completed owner turn, capped at three. The unit count alongside it is for the current turn. A positive attack that meets a Barrier counts. Reactions and neutral targets do not. Field two attackers to unlock production, discounted Frag and Commissar commands next turn. At three, try forward artillery, splash, Maximillan or the Executors. All readiness grants share one allowance. Salvage pays only on the first qualifying kill with an online Crew.
- **Human Continuity Project**. Two Pylons (76) replace one Anointing and one Cohort in either deck. Each costs 3 and drains 1. One online rear Pylon renews 1 FP per eligible combat unit at owner start. Sanctuary raises capacity from 3 to 6 and Sustaining raises renewal to 2. Gains including excess Mend and Warden overwatch cap at 3 per turn. Barrier absorbs one positive packet before FP, then HP. Losing the last Pylon clears both. ENV still hits HP. The Pylon temporarily shares Sanctuary's artwork and model.
- **HCP movement**. Cohort can move diagonally into an empty slot. Dominion can push a surviving front target back. Select a Seraph, Revelator or Archangel and press **E**. Choose highlighted targets or destinations with arrows and Enter. Throw costs 2, deals 2 to a visible ground Heavy and 4 to nearby visible Infantry or Support, then moves the surviving Heavy only if the destination was vacated. The Archangel's printed cost is 6 and ATK is 4. Normal concealed rear deployment discounts still apply.
- **Automaton Network**. Existing repair and Sync remain. Adjacent Drone Fleets get +1 ATK. A Compliance Squad beside an online support gets +1 ATK. A Mechatron beside a Maintenance Relay saves one upkeep. Only immediate same-row neighbours count.

Doctrine snapshots use v9 and the replay tag is `terra-ii-doctrine-v1`. Action 14 stores the first target as row × 5 + column and the second in the usual destination fields. The owner-relative legal action list, review, playback and Level 3 determinizations use the trial rules. The optional `publicfeatures.doctrineState` exposes per-side and per-slot information after redaction. The existing value network and recorded legacy state vector keep their original widths. New training that needs FP or momentum should reconstruct the observation from the replay checkpoint and actions.

## Evidence and limits

Base checkout 2a67e68 plus the local Air Rework II and support changes. The 1,968 Air control games matched [the reference](../evidence/air-ii/final-study.csv) across columns 1–23, excluding the two timing fields. The new checks exercise role loss, command limits, ordered targets, shield collapse, movement, redaction and save round trips. A fresh QOS session started in Doctrine. The scripted playthrough switched to Classic and back, inspected the Pylon, [selected both Throw targets](../evidence/doctrine-v1/throw.png) and [verified the Heavy moved into the destroyed Fuel Dump's rear slot](../evidence/doctrine-v1/landing.png). The console supplied the test units and the player used the normal action controls. Native replay verification reproduced 14 steps including both player decisions. These are scripted checks. Human playtesting is still needed.

[Component pilot](../evidence/doctrine-v1/pilot.csv) used Standard length, levels 1 and 2 and deals 0–7. Each faction had 160 games per relevant arm. Control is 0 and combined is 5. Both sides used frozen weights.

| Faction | Control wins | Isolated wins | Combined wins |
|---|---:|---:|---:|
| Republic (1) | 65 | 73 | 76 |
| Empire (2 immediate, 6 gradual) | 107 | 88 each | 86 |
| Network (4 together, 7–9 individually) | 104 | 104 each | 108 |
| HCP (3) | 68 | 71 | 74 |

Use immediate replacement for M. Gradual decay produced the same aggregate win count. The Network pilot gives no evidence of a win-rate gain from the three local changes. The pilot tested complete faction packages, without isolating every card or the intermediate E1/E2 and H1/H2 bundles. Optional XP, AT Section, Vessel and graph-wide links remain outside this trial.

### Training

[Training](../evidence/doctrine-v1/train.csv) screened six signed mutations plus the frozen baseline, each on 400 games across deals 100–104. The six extra weights score first Pylon deployment, Republic combinations, Network placement, low-M mobilisation, additional offensive participants and attacks on Barriers. The selection criterion was wins alone. Candidate 6 won 228 vs 217 for the baseline. Its vector is `[-20,10,42,80,18,24]`. It augments the level-specific action scorer in the combined trial and the Level 3 search prior and turn completion policy. No neural network weights changed.

[Holdout](../evidence/doctrine-v1/held.csv) used deals 300–315 with the same decks, factions, sides, and frozen opponent for each pair. Only the designated side changed policy. A frozen policy can exceed 50% because the candidate seat is limited to the original four factions. Whole deals were resampled 5,000 times with replacement.

| Candidate seat | Frozen wins | New wins | Paired change in percentage points (95% interval) |
|---|---:|---:|---:|
| Republic | 187 | 187 | 0.00 [−0.94, +0.94] |
| Empire | 168 | 219 | +15.94 [+9.38, +23.44] |
| Network | 154 | 154 | 0.00 [−0.94, +0.94] |
| HCP | 199 | 199 | 0.00 [0, 0] |
| Total | 708/1,280 | 759/1,280 | +3.98 [+2.27, +6.02] |

### Combined balance

[Final comparison](../evidence/doctrine-v1/final.csv) paired control and trial on every ordered pairing of six factions at all four match lengths. Level 2 used deals 500–507, 960 games per arm. Level 3 used deal 500, 120 games per arm. Treat Level 3 as a search compatibility check only. Changes below include both rule and controller changes.

| Faction | Level 2 control | Level 2 trial | Level 3 control → trial |
|---|---:|---:|---:|
| Republic | 195/320 | 213/320 | 20 → 28 of 40 |
| Empire | 203/320 | 194/320 | 23 → 26 |
| Network | 146/320 | 145/320 | 25 → 25 |
| HCP | 158/320 | 150/320 | 15 → 11 |
| Hiveform | 196/320 | 197/320 | 34 → 29 |
| NER | 62/320 | 61/320 | 3 → 1 |

At Level 2, first-seat wins fell from 530 to 509 of 960 and mean rounds rose from 13.54 to 13.61. All six paired faction change intervals include zero. Republic, Empire and Hiveform exceeded the 60% screening ceiling and NER stayed well below 40%. Do not infer overall balance from the scorer gain.

Archangel appeared in hand in 187 trial HCP games, had a legal placement in 107 and deployed in 88. Control counts were 185, 165 and 127. Pylons deployed in 72 trial games. Positive FP was observed in 30, and only five included a spatial action. These are games with at least one occurrence. The new scorer discourages early Pylons and the six-cost Archangel is less accessible. Defer further tuning after the pilot and confirmation. Priorities for the next approved pass are HCP infrastructure timing, Archangel affordability, Republic strength and NER competitiveness.

## Reproduction

Run from the repository root with the native dependencies installed. The training driver prints two CSV tables separated by the second header. The report reads the checked-in tables.

```sh
export FPR_PATH="$PWD/native:$PWD/src"
out=$(mktemp -d)
for name in support-check doctrine-check doctrine-study doctrine-train doctrine-final air-study
do
  fpr build "tests/balance/$name.fpr" -o "$out/$name" && "$out/$name" > "$out/$name.csv" || exit 1
done
head -n 2801 "$out/doctrine-train.csv" > "$out/train.csv"
tail -n +2802 "$out/doctrine-train.csv" > "$out/held.csv"
python3 tests/balance/doctrine_report.py
```

For deals numbered d and faction f the seed is 8675309 + 1973d + 997f. Both orders reuse those seeds. After reviewing Republic performance and Archangel availability, the owner approved Doctrine as the default with Classic retained. Explicit simulation constructors stay on Classic for historical comparisons. Use `M.trialMatch 5` to reproduce the live Doctrine package.
