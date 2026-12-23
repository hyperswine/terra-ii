# ENV v1 paired results

Each row covers 960 matches. Changes count winner flips from Original for weather or from Moderate+ for ecology. GEN and ATK count matches affected. Hits count matches and individual damage packets. Time covers action selection.

| Rules | Rounds | First wins | Changes | GEN | ATK | Hits | Spawns | Raid HQ | µs/action |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 13.61 | 509 | 0 | 0 | 0 | 0 / 0 | 663 | 709 | 16.0 |
| Proposed | 13.74 | 509 | 10 | 207 | 70 | 24 / 112 | 683 | 731 | 17.1 |
| Moderate | 13.78 | 511 | 12 | 322 | 168 | 51 / 256 | 697 | 698 | 17.0 |
| Aggressive | 13.81 | 510 | 13 | 394 | 206 | 68 / 314 | 697 | 698 | 17.0 |
| Proposed+ | 13.78 | 511 | 12 | 316 | 140 | 37 / 193 | 675 | 716 | 17.0 |
| Moderate+ | 13.83 | 510 | 11 | 475 | 267 | 100 / 488 | 697 | 717 | 17.0 |
| Aggressive+ | 13.87 | 511 | 18 | 583 | 310 | 120 / 582 | 692 | 699 | 17.0 |
| Stronger raids | 13.83 | 508 | 12 | 474 | 266 | 93 / 466 | 730 | 1307 | 17.0 |
| More raids | 13.84 | 511 | 1 | 476 | 267 | 101 / 484 | 721 | 735 | 16.9 |

## Phase duration and impact

240 games per length. Starts count individual owner turns. Severe includes critical. Both counts require hazardous weather. ATK counts weakened unit observations at turn start.

| Rules | Length | Rounds | First wins | Starts | UV | Cold | Severe | Critical | GEN lost | ATK | Hits |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | Standard | 9.96 | 123 | 4657 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Original | Extended I | 12.24 | 128 | 5746 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Original | Extended II | 14.75 | 130 | 6948 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Original | Extended III | 17.48 | 128 | 8260 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Proposed | Standard | 9.93 | 120 | 4644 | 1813 | 348 | 125 | 33 | 252 | 193 | 8 |
| Proposed | Extended I | 12.34 | 130 | 5794 | 1984 | 811 | 126 | 51 | 221 | 170 | 17 |
| Proposed | Extended II | 14.95 | 129 | 7047 | 2134 | 1390 | 140 | 89 | 182 | 193 | 36 |
| Proposed | Extended III | 17.75 | 130 | 8387 | 2445 | 1848 | 111 | 56 | 176 | 210 | 51 |
| Moderate | Standard | 10.06 | 121 | 4707 | 1832 | 374 | 373 | 130 | 478 | 612 | 60 |
| Moderate | Extended I | 12.40 | 130 | 5824 | 1995 | 817 | 254 | 131 | 336 | 397 | 61 |
| Moderate | Extended II | 14.89 | 129 | 7019 | 2131 | 1378 | 191 | 124 | 249 | 268 | 57 |
| Moderate | Extended III | 17.78 | 131 | 8402 | 2455 | 1847 | 199 | 110 | 264 | 342 | 78 |
| Aggressive | Standard | 10.09 | 121 | 4721 | 1831 | 381 | 452 | 189 | 628 | 735 | 101 |
| Aggressive | Extended I | 12.43 | 130 | 5834 | 1990 | 824 | 319 | 145 | 414 | 541 | 75 |
| Aggressive | Extended II | 14.93 | 129 | 7035 | 2132 | 1378 | 225 | 141 | 302 | 328 | 57 |
| Aggressive | Extended III | 17.79 | 130 | 8407 | 2455 | 1846 | 237 | 129 | 321 | 405 | 81 |
| Proposed+ | Standard | 9.93 | 120 | 4644 | 1813 | 348 | 125 | 33 | 252 | 193 | 8 |
| Proposed+ | Extended I | 12.43 | 132 | 5834 | 1997 | 822 | 206 | 99 | 337 | 303 | 33 |
| Proposed+ | Extended II | 14.95 | 129 | 7049 | 2134 | 1381 | 229 | 130 | 376 | 326 | 60 |
| Proposed+ | Extended III | 17.79 | 130 | 8409 | 2453 | 1850 | 341 | 158 | 497 | 528 | 92 |
| Moderate+ | Standard | 10.06 | 121 | 4707 | 1832 | 374 | 373 | 130 | 478 | 612 | 60 |
| Moderate+ | Extended I | 12.44 | 130 | 5840 | 1990 | 823 | 396 | 191 | 486 | 681 | 96 |
| Moderate+ | Extended II | 15.02 | 130 | 7079 | 2148 | 1392 | 420 | 235 | 580 | 710 | 139 |
| Moderate+ | Extended III | 17.82 | 129 | 8424 | 2469 | 1841 | 555 | 346 | 666 | 873 | 193 |
| Aggressive+ | Standard | 10.09 | 121 | 4721 | 1831 | 381 | 452 | 189 | 628 | 735 | 101 |
| Aggressive+ | Extended I | 12.50 | 132 | 5866 | 2003 | 827 | 495 | 236 | 603 | 932 | 126 |
| Aggressive+ | Extended II | 15.03 | 129 | 7085 | 2155 | 1389 | 522 | 278 | 675 | 935 | 144 |
| Aggressive+ | Extended III | 17.86 | 129 | 8444 | 2470 | 1847 | 638 | 417 | 788 | 1017 | 211 |
| Stronger raids | Standard | 10.05 | 118 | 4708 | 1831 | 372 | 370 | 125 | 470 | 575 | 42 |
| Stronger raids | Extended I | 12.45 | 132 | 5846 | 2000 | 819 | 402 | 197 | 482 | 708 | 107 |
| Stronger raids | Extended II | 15.02 | 128 | 7081 | 2147 | 1397 | 424 | 239 | 584 | 712 | 131 |
| Stronger raids | Extended III | 17.80 | 130 | 8416 | 2467 | 1844 | 556 | 347 | 669 | 875 | 186 |
| More raids | Standard | 10.07 | 121 | 4713 | 1835 | 375 | 377 | 134 | 481 | 617 | 62 |
| More raids | Extended I | 12.44 | 131 | 5841 | 1991 | 823 | 397 | 189 | 487 | 682 | 93 |
| More raids | Extended II | 15.02 | 130 | 7079 | 2151 | 1390 | 421 | 236 | 580 | 707 | 136 |
| More raids | Extended III | 17.82 | 129 | 8424 | 2469 | 1841 | 555 | 346 | 666 | 873 | 193 |

## Faction wins out of 320

| Rules | Republic | Empire | Network | HCP | Hiveform | NER |
|---|---:|---:|---:|---:|---:|---:|
| Original | 213 | 194 | 145 | 150 | 197 | 61 |
| Proposed | 212 | 197 | 143 | 149 | 198 | 61 |
| Moderate | 213 | 196 | 144 | 148 | 196 | 63 |
| Aggressive | 213 | 197 | 144 | 148 | 196 | 62 |
| Proposed+ | 212 | 197 | 142 | 149 | 200 | 60 |
| Moderate+ | 214 | 195 | 145 | 149 | 195 | 62 |
| Aggressive+ | 214 | 198 | 142 | 147 | 198 | 61 |
| Stronger raids | 213 | 197 | 144 | 150 | 196 | 60 |
| More raids | 214 | 195 | 145 | 148 | 195 | 63 |

## Training against frozen Level 2

960 matches per candidate. Candidate 8 is the zero-weight control. Ties prefer fewer exposure packets across both sides and then fewer active weights.

| Candidate | Wins | Packets |
|---|---:|---:|
| 1 | 478 | 642 |
| 2 | 478 | 669 |
| 3 | 480 | 654 |
| 4 | 480 | 682 |
| 5 | 477 | 621 |
| 6 | 479 | 665 |
| 7 | 480 | 654 |
| 8 | 480 | 676 |

## Held-out candidate 7

959 wins in 1920 games. The winner changed on 1 of 960 deals when swapping controllers.

| Length | First seat / 240 | Second seat / 240 | Total / 480 |
|---|---:|---:|---:|
| Standard | 115 | 125 | 240 |
| Extended I | 123 | 117 | 240 |
| Extended II | 118 | 121 | 239 |
| Extended III | 119 | 121 | 240 |

## Level 3 search compatibility

120 wins in 240 games. The winner changed on 2 of 120 deals when swapping controllers. One seed per ordered matchup and length. Timings include both seats.

| Length | Wins / 60 | Mean ms/action | Slowest ms |
|---|---:|---:|---:|
| Standard | 31 | 3.27 | 8.87 |
| Extended I | 30 | 3.67 | 15.95 |
| Extended II | 30 | 3.97 | 26.93 |
| Extended III | 29 | 4.34 | 22.19 |
