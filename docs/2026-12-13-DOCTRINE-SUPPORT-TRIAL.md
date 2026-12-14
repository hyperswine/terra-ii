# Doctrine trial S · 13 December 2026

[Proposal](2026-12-10-FACTION-DOCTRINE-REFACTOR.md) · [Paired results](../evidence/doctrine-support-2026-12-13.csv) · [Checks](../tests/balance/support-check.fpr)

## Scope

Only the native [study](../tests/balance/support-study.fpr) and constructed checks enable `supportTrial`. The ordinary game stays on the [Air Rework II rules](2026-12-12-AIR-REWORK-II-RESULTS.md). The trial has no player setting, save format, replay version or UI. Do not resume a trial through the normal save loader.

- **Civil Registry** generates one supply at owner start per online rear Registry with at least one eligible Republic Infantry anywhere on its side. Extra Infantry provide redundancy. The [role list](../src/doctrine.fpr) distinguishes printed roles from combat classes and excludes the recipient's own instance. Hidden, dead, neutral and crippled providers contribute nothing.
- **Salvage Crew** can recover one supply immediately after the first opposing faction casualty caused by a voluntary attack, sortie, bombardment or damaging ability on the owner's turn. The first such kill closes the opportunity for the turn even without an online Crew. This interpretation rules out collecting on a later kill after deploying a Crew. Multiple victims and duplicate Crews cannot increase the payment. A hidden, jammed, crippled or sabotaged support is offline.
- Combat resolution and AI previews share matchup and armour calculations. The frozen targeting heuristic retains its original one-point score floor on zero ATK. Removing that floor changed 36 of 1,968 reference games, including one winner. After restoring it, the control matched all 23 non-timing columns for all 1,968 games at Levels 1–3.

## Standard-length trial

Each arm played 1,152 games with the existing Level 1 and 2 policies and decks. Each level used 32 deals for all nine pairings involving Republic or Empire, in both seats. Faction seeds are `8675309 + 1973 * deal + 997 * faction`. Republic vs Empire appears in both faction totals. The first eight deals overlap the earlier air study. This is an exploratory comparison.

| Faction | Level | Games per arm | Control wins | Trial wins | Loss to win | Win to loss | Games receiving bonus | Supply added |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Republic | 1 | 320 | 178 | 183 | 6 | 1 | 123 | 560 |
| Republic | 2 | 320 | 191 | 195 | 4 | 0 | 136 | 639 |
| Empire | 1 | 320 | 147 | 146 | 1 | 2 | 35 | 101 |
| Empire | 2 | 320 | 186 | 187 | 1 | 0 | 34 | 83 |

Registry generated supply in 259/640 games. Republic wins increased from 369 to 378. Salvage paid in 69/640 games. Empire won 333 games in each arm. First-seat wins moved from 594 to 598 and mean rounds from 9.68 to 9.58. The policies did not learn new deployment priorities. Measure draw, affordability, deployment and online timing before changing Salvage's value.

## Next decisions

1. Trial the existing Republic roster independently. Keep the current aircraft matchup, interception and counter-fire rules. Check the Coilgun's Air requirement again after pre-fire reactions. Compare Civil Defence Corps protection against its existing full Overwatch separately. Do the same for Guard healing and its automatic watch. Avoid stacking both sets by default.
2. Trial Empire momentum with distinct voluntary participants, immediate replacement first and gradual decay as a separate arm. This needs per-instance participation that survives movement, death and grants.
3. Keep Network as the comparison faction. For HCP, implement packet ordering and simultaneous target snapshots before adding Pylons or Barriers. Start with immediate collapse on loss of the last Pylon.
4. Before any adoption, add inspection text, per-card generation, save and replay support, and test independent held-out deals and match lengths.

## Reproduce from the repository root

```sh
out=$(mktemp -d)
export FPR_PATH="$PWD/native:$PWD/src"
fpr build tests/balance/support-check.fpr -o "$out/check" && "$out/check"
fpr build tests/balance/support-study.fpr -o "$out/study" && "$out/study" > "$out/results.csv"
cmp "$out/results.csv" evidence/doctrine-support-2026-12-13.csv
fpr build tests/balance/air-study.fpr -o "$out/control" && "$out/control" > "$out/control.csv"
cut -d, -f1-23 "$out/control.csv" > "$out/gameplay.csv"
cut -d, -f1-23 evidence/air-ii/final-study.csv | cmp - "$out/gameplay.csv"
```
