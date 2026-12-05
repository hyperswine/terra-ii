# Faction balance pass, 6 December 2026

The owner approved buffs for Republic VI, a Hiveform tool aimed at the Southern Empire, another look at the Hard ENV increment, more second-seat compensation and Automaton Network buffs. Veteran Assault Squad is unchanged and no Empire card was buffed. Every lever was played on its own against the production baseline on paired deals, then in combined packages.

## Adopted changes

| Change | Before | After |
| --- | --- | --- |
| Mobile Convoy MkII (Republic) | GEN 1 | GEN 2. With delivery it generates 2, then 3, alternating |
| Republic Conscript | 1 ATK / 5 HP | 2 ATK / 5 HP |
| Persistent Drone Fleet (Network) | 1 ATK / 4 HP | 2 ATK / 4 HP |
| Acid Spitters (Hiveform) | 3 ATK / 3 HP | 3 ATK / 4 HP, plus Corrosive: +1 damage to a unit printed with 3 or more ATK |
| Second-seat opening grant | +1 supply | +2 supply. Opening supply is 2 for the first seat and 4 for the second |

The Hard ENV increment stays at ⅓ per Hard death. HQ HP is unchanged.

## Method

- Production rules at `1730abd`, seed block 3651000. Deal `j` (0–127) uses `design/ecology_study.deal(3651000 + j, a, b, swap)` for all ten pairings in both seats. That gives 256 games per pair and 2,560 games per arm at each level. Mobs and shortfall are on, and the policy weights are `evidence/hive-ecology-v2/policy-level-{2,3}.json`. The first 40 deals are the adopted acceptance deals. The baseline arm reproduced their recorded winners, rounds, ENV and losses.
- Each arm applies one or more exact source edits, listed in [arms.json](../evidence/faction-balance-v1/arms.json), to a staged copy of `src/` and builds `design/ecologyarena.fpr` natively. Faction intervals are 95% Wilson intervals. Paired changes use a 2,000-sample bootstrap over deals.
- All single levers ran at Level 2. The levers that stayed in contention, and every package, also ran at Level 3.
- The committed sources reproduce the chosen package (`pkB`) game for game at both levels: 0 of 2,560 games differ. The evidence is in `branch-level-{2,3}.csv`.
- The driver that applied the edits and ran the games was a scratch tool outside the repository, because repository scripts must be Sol. The edits, deals and policy inputs above are enough to rebuild any arm.

## Before and after

### Level 2

| Faction | Before (wins, 95% CI) | After | Paired change (95% CI) |
| --- | ---: | ---: | ---: |
| Republic | 354/1024, 34.6% (31.7–37.5) | 493/1024, 48.1% (45.1–51.2) | +13.6 (+10.1 to +16.9) |
| Empire | 712/1024, 69.5% (66.6–72.3) | 580/1024, 56.6% (53.6–59.6) | -12.9 (-16.8 to -9.0) |
| Network | 524/1024, 51.2% (48.1–54.2) | 559/1024, 54.6% (51.5–57.6) | +3.4 (-0.3 to +7.0) |
| HCP | 493/1024, 48.1% (45.1–51.2) | 480/1024, 46.9% (43.8–49.9) | -1.3 (-4.8 to +2.3) |
| Hiveform | 477/1024, 46.6% (43.5–49.6) | 448/1024, 43.8% (40.7–46.8) | -2.8 (-6.2 to +0.6) |
| First seat | 1537/2560, 60.0% (58.1–61.9) | 1316/2560, 51.4% (49.5–53.3) | |
| RMS of pairs from 50% | 14.6 pp | 6.2 pp | |

| Pair (first named faction’s win rate, 256 games) | Before | After |
| --- | ---: | ---: |
| Republic v Empire | 24.6% | 41.4% |
| Republic v Network | 37.5% | 45.3% |
| Republic v HCP | 32.4% | 50.4% |
| Republic v Hiveform | 43.8% | 55.5% |
| Empire v Network | 64.8% | 51.2% |
| Empire v HCP | 69.1% | 58.2% |
| Empire v Hiveform | 68.8% | 58.6% |
| Network v HCP | 52.0% | 55.9% |
| Network v Hiveform | 55.1% | 59.0% |
| HCP v Hiveform | 46.1% | 52.0% |

| Ecology | Before | After | Target |
| --- | ---: | ---: | --- |
| Games reaching ENV 8, Hiveform / other pairings | 66.7% / 48.3% | 63.7% / 45.2% | More often with Hiveform |
| HQ damage caused by mobs | 6.8% | 6.3% | Below 10% |
| Median rounds | 10 | 10 | 8–12 |
| Turns with upkeep shortfall | 0.5% | 0.5% | Below 15% |
| Spawns on the initial raid leader | 70.6% | 72.7% | At least 70% |

### Level 3

| Faction | Before (wins, 95% CI) | After | Paired change (95% CI) |
| --- | ---: | ---: | ---: |
| Republic | 366/1024, 35.7% (32.9–38.7) | 490/1024, 47.9% (44.8–50.9) | +12.1 (+8.6 to +15.4) |
| Empire | 711/1024, 69.4% (66.5–72.2) | 661/1024, 64.6% (61.6–67.4) | -4.9 (-8.4 to -1.0) |
| Network | 530/1024, 51.8% (48.7–54.8) | 493/1024, 48.1% (45.1–51.2) | -3.6 (-7.4 to +0.0) |
| HCP | 508/1024, 49.6% (46.6–52.7) | 493/1024, 48.1% (45.1–51.2) | -1.5 (-4.7 to +1.7) |
| Hiveform | 445/1024, 43.5% (40.5–46.5) | 423/1024, 41.3% (38.3–44.4) | -2.1 (-5.3 to +0.9) |
| First seat | 1567/2560, 61.2% (59.3–63.1) | 1149/2560, 44.9% (43.0–46.8) | |
| RMS of pairs from 50% | 14.4 pp | 10.0 pp | |

| Pair (first named faction’s win rate, 256 games) | Before | After |
| --- | ---: | ---: |
| Republic v Empire | 25.4% | 38.3% |
| Republic v Network | 36.7% | 49.6% |
| Republic v HCP | 33.6% | 50.8% |
| Republic v Hiveform | 47.3% | 52.7% |
| Empire v Network | 63.7% | 66.0% |
| Empire v HCP | 69.1% | 64.1% |
| Empire v Hiveform | 70.3% | 66.4% |
| Network v HCP | 50.4% | 50.8% |
| Network v Hiveform | 57.0% | 57.4% |
| HCP v Hiveform | 51.6% | 58.2% |

| Ecology | Before | After | Target |
| --- | ---: | ---: | --- |
| Games reaching ENV 8, Hiveform / other pairings | 50.4% / 35.0% | 53.1% / 35.8% | More often with Hiveform |
| HQ damage caused by mobs | 3.2% | 3.7% | Below 10% |
| Median rounds | 9 | 9 | 8–12 |
| Turns with upkeep shortfall | 0.4% | 0.5% | Below 15% |
| Spawns on the initial raid leader | 73.6% | 74.0% | At least 70% |

### Single levers and packages

| Arm | Level | Rep | Emp | Net | HCP | Hive | First seat | RMS | ENV 8 Hive/other | Mob HQ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| base | 2 | 34.6 | 69.5 | 51.2 | 48.1 | 46.6 | 60.0 | 14.6 | 66.7/48.3 | 6.8 |
| convoy2 | 2 | 43.8 | 67.1 | 49.0 | 45.5 | 44.6 | 60.3 | 11.4 | 67.4/49.3 | 6.8 |
| r_li | 2 | 48.0 | 66.2 | 48.1 | 43.8 | 43.8 | 60.7 | 10.8 | 66.2/47.9 | 6.9 |
| r_con | 2 | 48.7 | 66.2 | 47.6 | 43.8 | 43.7 | 60.9 | 10.8 | 66.2/48.0 | 6.9 |
| h_spit | 2 | 33.5 | 68.9 | 50.0 | 47.9 | 49.7 | 60.7 | 14.5 | 64.0/48.3 | 6.7 |
| h_rain | 2 | 34.6 | 69.5 | 51.2 | 48.1 | 46.6 | 60.0 | 14.6 | 66.6/48.3 | 6.8 |
| h_both | 2 | 33.5 | 68.9 | 50.0 | 47.9 | 49.7 | 60.7 | 14.5 | 63.9/48.3 | 6.7 |
| h_heavy | 2 | 34.6 | 69.1 | 51.1 | 48.1 | 47.1 | 60.2 | 14.4 | 66.6/48.3 | 6.8 |
| h_atk3 | 2 | 34.3 | 68.5 | 51.0 | 48.0 | 48.2 | 60.3 | 14.1 | 65.0/48.3 | 6.7 |
| h_atk3x2 | 2 | 34.1 | 68.4 | 50.6 | 47.9 | 49.1 | 60.6 | 14.1 | 64.1/48.3 | 6.7 |
| h_mid | 2 | 34.3 | 68.9 | 51.1 | 48.1 | 47.6 | 60.1 | 14.4 | 66.2/48.3 | 6.9 |
| h_rain3 | 2 | 36.3 | 69.6 | 52.0 | 50.7 | 41.4 | 60.5 | 14.7 | 64.1/48.3 | 6.4 |
| h_hp2 | 2 | 34.1 | 68.9 | 50.0 | 47.7 | 49.3 | 60.0 | 14.4 | 65.0/48.3 | 6.8 |
| hard23 | 2 | 33.4 | 68.8 | 52.7 | 47.9 | 47.1 | 59.9 | 14.8 | 74.8/70.9 | 10.3 |
| hard1 | 2 | 34.3 | 68.8 | 53.1 | 48.2 | 45.6 | 58.9 | 14.5 | 85.4/87.4 | 14.7 |
| open2 | 2 | 36.2 | 61.8 | 56.0 | 51.7 | 44.3 | 51.8 | 11.3 | 64.2/44.9 | 6.3 |
| first1 | 2 | 31.6 | 69.1 | 49.5 | 53.3 | 46.4 | 36.7 | 15.3 | 64.6/44.6 | 6.7 |
| first0 | 2 | 37.3 | 63.4 | 51.0 | 50.7 | 47.7 | 25.8 | 10.8 | 55.6/38.6 | 5.7 |
| draw2nd | 2 | 33.9 | 68.7 | 51.4 | 49.3 | 46.8 | 54.5 | 14.3 | 66.3/48.8 | 7.2 |
| n_drone | 2 | 34.1 | 67.9 | 54.0 | 47.7 | 46.4 | 60.2 | 14.3 | 66.2/47.7 | 6.7 |
| n_squad | 2 | 34.5 | 68.2 | 54.5 | 47.4 | 45.5 | 60.8 | 14.5 | 66.3/47.0 | 6.8 |
| n_mech | 2 | 32.1 | 65.6 | 63.7 | 45.0 | 43.6 | 58.6 | 16.5 | 68.4/48.0 | 6.9 |
| n_node | 2 | 34.0 | 69.1 | 52.8 | 47.8 | 46.3 | 59.9 | 14.7 | 66.1/48.4 | 6.9 |
| n_adv | 2 | 33.4 | 67.5 | 56.2 | 47.5 | 45.4 | 60.0 | 14.8 | 66.8/46.8 | 6.8 |
| n_da | 2 | 32.7 | 66.2 | 58.9 | 46.8 | 45.4 | 60.1 | 15.1 | 65.6/46.7 | 6.7 |
| pk_con | 2 | 49.1 | 58.1 | 55.2 | 47.6 | 40.0 | 51.6 | 8.0 | 65.4/45.2 | 6.4 |
| pk_li | 2 | 48.8 | 57.8 | 55.4 | 47.7 | 40.3 | 51.4 | 7.8 | 65.4/45.4 | 6.8 |
| pkA | 2 | 48.9 | 57.3 | 55.2 | 47.3 | 41.3 | 51.8 | 7.4 | 64.6/45.2 | 6.3 |
| pkB | 2 | 48.1 | 56.6 | 54.6 | 46.9 | 43.8 | 51.4 | 6.2 | 63.7/45.2 | 6.3 |
| pkC | 2 | 48.0 | 56.6 | 54.4 | 46.4 | 44.5 | 51.5 | 6.0 | 62.8/45.2 | 6.3 |
| pkD | 2 | 47.9 | 56.3 | 54.8 | 47.0 | 44.0 | 51.4 | 6.0 | 64.0/45.4 | 6.8 |
| pkE | 2 | 48.9 | 61.5 | 50.2 | 44.0 | 45.3 | 54.0 | 8.2 | 64.2/48.1 | 6.9 |
| pkF | 2 | 47.5 | 56.3 | 57.1 | 46.1 | 43.0 | 52.3 | 7.3 | 63.9/45.4 | 6.3 |
| pkG | 2 | 47.6 | 60.2 | 55.1 | 42.8 | 44.4 | 54.3 | 8.7 | 65.0/47.3 | 6.7 |
| base | 3 | 35.7 | 69.4 | 51.8 | 49.6 | 43.5 | 61.2 | 14.4 | 50.4/35.0 | 3.2 |
| r_con | 3 | 51.0 | 65.6 | 47.4 | 45.8 | 40.2 | 62.1 | 11.1 | 51.9/34.2 | 3.2 |
| r_li | 3 | 51.1 | 66.3 | 47.9 | 44.5 | 40.2 | 62.7 | 11.4 | 50.5/35.5 | 3.4 |
| open2 | 3 | 33.6 | 70.1 | 50.9 | 54.8 | 40.6 | 44.0 | 16.2 | 54.3/34.4 | 3.4 |
| draw2nd | 3 | 32.2 | 68.5 | 53.5 | 51.2 | 44.6 | 55.2 | 15.2 | 54.4/35.2 | 3.6 |
| n_drone | 3 | 34.4 | 68.2 | 55.0 | 49.5 | 43.0 | 61.2 | 14.7 | 50.7/35.5 | 3.2 |
| h_atk3 | 3 | 35.7 | 68.5 | 52.1 | 49.6 | 44.1 | 61.2 | 14.0 | 50.5/35.0 | 3.3 |
| h_hp2 | 3 | 34.8 | 67.9 | 51.2 | 49.2 | 47.0 | 61.3 | 13.7 | 48.5/35.0 | 3.2 |
| h_rain | 3 | 35.7 | 69.4 | 51.8 | 49.6 | 43.5 | 61.2 | 14.4 | 50.4/35.0 | 3.2 |
| hard23 | 3 | 35.4 | 69.4 | 51.4 | 50.0 | 43.8 | 61.8 | 14.4 | 61.7/57.4 | 5.1 |
| pkB | 3 | 47.9 | 64.6 | 48.1 | 48.1 | 41.3 | 44.9 | 10.0 | 53.1/35.8 | 3.7 |
| pkD | 3 | 48.2 | 64.6 | 47.4 | 49.3 | 40.4 | 44.8 | 10.3 | 52.5/36.8 | 3.4 |
| pkE | 3 | 50.1 | 62.8 | 47.5 | 44.5 | 45.1 | 55.2 | 8.8 | 52.4/36.0 | 3.3 |
| pkF | 3 | 46.8 | 64.0 | 53.1 | 46.2 | 39.9 | 44.3 | 10.6 | 52.3/37.2 | 3.7 |
| pkG | 3 | 50.2 | 61.4 | 49.3 | 44.8 | 44.2 | 54.5 | 8.0 | 53.2/36.7 | 3.4 |

Arm names: `convoy2` is Convoy GEN 2. `r_con` and `r_li` add Conscript 2 ATK or Light Infantry 3 ATK to it. `h_*` are Hiveform tools: `h_spit` gives Spitters +1 against Hard targets, `h_rain` gives the Acid Rain ability +1 against Hard targets, `h_atk3` is Corrosive, `h_hp2` is Spitters +1 HP, and `h_rain3` makes Acid Rain Cluster cost 3. `hard23` and `hard1` set the Hard death increment to ⅔ and 1. `open2` is the +2 grant. `first1` and `first0` cap the first seat's opening supply at 1 or 0. `draw2nd` gives the second seat an extra card on its first turn. `n_*` are Network buffs: Drone 2 ATK, Compliance Squad 3 ATK, Mechatron cost 3, Consensus Node cost 3, Advance Unit cost 2, and `n_da` combines Drone and Advance Unit. Package contents are in `arms.json`. `pkB` was adopted.

## Rejected levers

- **Hard ENV ⅔ or 1.** At Level 2, mob HQ damage rose to 10.3% and 14.7%, which breaches the 10% limit. ENV 8 became nearly as common without Hiveform: 74.8% with Hiveform against 70.9% without at ⅔, and 85.4% against 87.4% at 1, which loses the Hiveform identity. Faction win rates barely moved: Empire −0.7 at Level 2 and 0.0 at Level 3 for ⅔. The increment stays at ⅓.
- **Light Infantry 3 ATK.** It was equivalent to Conscript 2 ATK at Level 2 (`pk_li` against `pk_con`, and `pkD` against `pkB`). The Conscript package had slightly lower RMS and a better Hiveform result at Level 3: 10.0 against 10.3 RMS, and 41.3% against 40.4% for Hiveform.
- **Spitters +1 against Hard, Hard midrange or heavy targets.** The Hard-target version gained most against the Network, which is all Hard (Hiveform's Network pair went from 44.9% to 49.6%), and only 2.4 points against the Empire. The heavy and cost-3+ Hard versions barely moved anything. Corrosive (3+ printed ATK) was the most Empire-specific: Empire v Hiveform went from 68.8% to 64.5% at Level 2, and the other three Hiveform pairs moved 1.2 points or less.
- **Acid Rain ability +1 against Hard.** No game changed at either level. The policies do not use that ability on these deals.
- **Acid Rain Cluster cost 3.** Hiveform fell 5.2 points.
- **Corrosive +2.** No better against the Empire than +1 inside the package (`pkC`).
- **First seat opens on 1 or on 0.** Large overshoots: the first seat won 36.7% and 25.8% at Level 2.
- **Extra card for the second seat (`draw2nd`, `pkE`, `pkG`).** It was milder than +2 supply. The first seat won 54.5% at Level 2 and 55.2% at Level 3. In packages it left the Empire at 61.5% (`pkE`) or 60.2% (`pkG`) at Level 2 and pushed HCP to 44.0% or 42.8%. `pkG` had the lowest Level 3 RMS (8.0, against 10.0), but no faction set was inside the band at both levels. `pkB` was the only package with all five factions inside 40–60% at either level.
- **Network: Mechatron cost 3** (+12.5 for the Network, which then beat HCP 64.5% and Hiveform 67.2%). **Advance Unit cost 2** helped against the Empire at Level 2, but in `pkF` it pushed Network v Hiveform to 62.1% and added nothing against the Empire at Level 3. **Squad 3 ATK** and **Node cost 3** were less Empire-specific than Drone 2 ATK. On its own, Drone 2 ATK cut Empire v Network from 64.8% to 58.2% at Level 2 and from 63.7% to 58.6% at Level 3. Its other Network pairs moved by at most 2 points at Level 2. At Level 3, Republic v Network fell from 36.7% to 31.2%.

## Open risks

- **Level 3 Empire stays high, at 64.6% (61.6–67.4).** Search play does not respond to the second-seat grant the way the Level 2 policy does. `open2` alone moved the Empire −7.7 at Level 2 and +0.7 at Level 3. Inside the package, Empire v Network rose from 63.7% to 66.0% at Level 3, because the Republic buff takes Network wins. Reaching the band at Level 3 probably needs the excluded Empire tempo cut (Veteran Assault Squad or Gunship) or retrained Level 3 weights.
- **Level 3 first seat is now 44.9%** (43.0–46.8), down from 61.2%. It overshoots by about 5 points in the other direction. The extra-card variant sits at about 55% at both levels if a milder grant is preferred.
- **Hiveform sits at 41.3% at Level 3**, near the band's lower edge. HCP v Hiveform rose to 58.2%.
- **The trained Level 2 and Level 3 weights were not retrained** for the new cards. The AI may undervalue Corrosive, Convoy GEN 2 or the bigger grant.
- **The headless QOS suite was not run on this machine** because no QOS SDK is installed. Its expectations for the second-seat grant (stock 4) and Convoy delivery (2, 3, 2, 3) were updated by hand. Run `sol project.sol test` before merging.
