# Intent: bake the human armoured vehicles into models/units/armour.fpr. X right, Y up, -Z
# forward, millitiles; local forward is -Z.
#
# Each paint is one draw per rigid body. Preserve the space between the tracks at tile
# scale and pivot the entire upper assembly on the detachable bearing: every vehicle is a
# hull and a turret, the turret drawn about its mount height. Run from the repository root:
#
#   sol scripts/bake-armour.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

paint = ["iron", "steel", "plate", "stripe", "gold", "light"].

sides = [-1.0, 1.0].

# Dimensions are half extents, consistent with the other miniature bakers.
tread : F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
tread x z w d m =
  m = P.boxCut "iron" x z w d 48.0 312.0 0.09 66.0 m;
  # The front and back cleats are exposed beneath the curved skirts.
  m = S.each sides (fn side m -> (
      m = S.each [94.0, 174.0, 254.0] (fn y m -> (
          P.boxBevel "steel" x (z + side * d) (w - 55.0) 19.0 y (y + 32.0) 0.0 m)) m;
      m)) m;
  m.

gun : F64 -> F64 -> Bool -> S.Sculpt -> S.Sculpt .
gun x tip siege m =
  # Match the muzzle centre and twin spacing in scene.fpr.
  w = (if not siege then 89.0 else 106.0);
  m = P.boxCut "iron" x (-522.0) (w + 53.0) 229.0 630.0 868.0 0.14 38.0 m;
  m = P.boxCut "plate" x (-584.0) (w + 28.0) 168.0 770.0 910.0 0.2 28.0 m;
  m = P.boxBevel "steel" x ((-(tip + 584.0)) / 2.0) w ((tip - 584.0) / 2.0) 690.0 830.0 0.24 m;
  m = P.boxBevel "gold" x (-777.0) (w + 9.0) 30.0 678.0 844.0 0.09 m;
  m = P.boxCut "plate" x ((-tip) + 97.0) (w + 15.0) 97.0 668.0 852.0 0.18 24.0 m;
  m = P.boxBevel "iron" x (-tip) (w - 16.0) 10.0 700.0 820.0 0.0 m;
  m = P.boxBevel "light" x ((-tip) - 12.0) (w - 43.0) 6.0 738.0 782.0 0.0 m;
  m = P.boxBevel "light" x (-593.0) 34.0 96.0 910.0 923.0 0.0 m;
  m = if siege then (
      P.boxBevel "light" x ((-(tip + 780.0)) / 2.0) 42.0 ((tip - 830.0) / 2.0) 831.0 845.0 0.0 m)
    else m;
  m.

badge : F64 -> Bool -> S.Sculpt -> S.Sculpt .
badge y empire m =
  # A raised winged pillar / sword occupies the roof instead of a tiny side decal.
  mat = (if empire then "gold" else "plate");
  m = P.plateBevel mat [(0.0, -236.0), (-33.0, -150.0), (-27.0, 160.0), (27.0, 160.0), (33.0, -150.0)] y (y + 15.0) 0.0 m;
  m = P.boxBevel mat 0.0 126.0 (if empire then 73.0 else 49.0) 17.0 y (y + 18.0) 0.0 m;
  m = if empire then (
      # Spread the sword's wings wider than the Republic's upright feathers.
      m = S.each sides (fn s m -> (
          m = S.each (S.count 3.0) (fn i m -> (
              a = 68.0 - i * 60.0;
              b = 231.0 - i * 41.0;
              P.plateBevel mat (List.map (fn (u, v) -> (s * u, v)) [(52.0, a), (b, a + 112.0), (b - 27.0, a + 25.0), (52.0, a - 45.0)]) y (y + 15.0) 0.0 m)) m;
          m)) m;
      m)
    else (
      m = S.each sides (fn s m -> (
          m = S.each (S.count 3.0) (fn i m -> (
              a = 85.0 - i * 66.0;
              b = 201.0 - i * 25.0;
              P.plateBevel mat (List.map (fn (u, v) -> (s * u, v)) [(54.0, a), (b, a + 84.0), (b - 14.0, a + 21.0), (54.0, a - 53.0)]) y (y + 15.0) 0.0 m)) m;
          m)) m;
      m);
  m.

arc : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
arc mat s start stop inner outer lo hi count m =
  # Sweep a bevelled track guard around the turret, leaving an open nose.
  section = [(inner, lo), (outer, lo), (outer, hi - 16.0), (outer - 15.0, hi), (inner + 15.0, hi), (inner, hi - 16.0)];
  # The mirrored side walks the section backwards so that the faces still look outwards.
  walked = if s < 0.0 then L.reverse section else section;
  rings = List.map (fn i -> (
      a = S.radians (start + (stop - start) * i / count);
      List.map (fn (r, h) -> (s * r * Num.cos a, h, 1.07 * r * Num.sin a)) walked)) (S.count (count + 1.0));
  # Close each end on the centre of its ring.
  cap = (fn ring -> List.map (fn _ -> S.centre ring) section);
  S.rings mat (List.concat [List.map cap (List.take 1 rings), rings, List.map cap (List.take 1 (L.reverse rings))]) m.

battalion : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
battalion h t =
  h = P.disc "iron" 602.0 100.0 414.0 h;
  h = P.disc "steel" 561.0 408.0 496.0 h;
  h = S.each sides (fn s h -> (
      h = S.each [-455.0, 455.0] (fn z h -> (
          tread (s * 590.0) z 171.0 378.0 h)) h;
      h = P.boxCut "steel" (s * 729.0) 0.0 122.0 536.0 126.0 322.0 0.09 86.0 h;
      h = arc "iron" s (-59.0) 74.0 497.0 947.0 265.0 389.0 16.0 h;
      h = S.each [(-59.0, -24.0), (-23.0, 26.0), (27.0, 73.0)] (fn (a, b) h -> (
          h = arc "plate" s a b 506.0 939.0 361.0 556.0 8.0 h;
          h = arc "stripe" s (a + 1.0) (b - 1.0) 645.0 831.0 551.0 584.0 8.0 h;
          arc "gold" s (a + 1.0) (b - 1.0) 590.0 632.0 552.0 578.0 8.0 h)) h;
      h = P.boxBevel "light" (s * 432.0) (-793.0) 74.0 31.0 463.0 538.0 0.0 h;
      # Raised service cassettes sit wholly on the back of each guard.
      h = P.boxCut "gold" (s * 416.0) 653.0 107.0 107.0 508.0 597.0 0.08 27.0 h;
      h = P.boxBevel "iron" (s * 416.0) 653.0 89.0 87.0 596.0 607.0 0.0 h;
      h = S.each [-1.0, 0.0, 1.0] (fn i h -> (
          P.boxBevel "steel" (s * 416.0) (653.0 + i * 53.0) 74.0 10.0 603.0 622.0 0.0 h)) h;
      h = P.boxCut "plate" (s * 201.0) 501.0 83.0 104.0 261.0 416.0 0.2 43.0 h;
      h = P.boxBevel "light" (s * 201.0) 596.0 41.0 12.0 317.0 366.0 0.0 h;
      h = S.each [-40.0, 3.0, 49.0] (fn angle h -> (
          arc "gold" s angle (angle + 3.0) 846.0 912.0 549.0 580.0 2.0 h)) h;
      h)) h;
  t = P.disc "iron" 501.0 410.0 651.0 t;
  t = P.disc "stripe" 483.0 573.0 734.0 t;
  t = P.disc "gold" 465.0 718.0 791.0 t;
  t = P.discBevel "stripe" 406.0 780.0 903.0 0.17 t;
  t = P.discBevel "gold" 329.0 902.0 913.0 0.02 t;
  t = P.discBevel "stripe" 307.0 911.0 923.0 0.02 t;
  t = badge 924.0 False t;
  t = gun 0.0 1230.0 False t;
  t = S.each sides (fn s t -> (
      P.boxBevel "light" (s * 236.0) (-390.0) 63.0 36.0 679.0 753.0 0.1 t)) t;
  (h, t).

citadel : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
citadel h t =
  h = P.disc "iron" 706.0 157.0 400.0 h;
  h = P.disc "steel" 646.0 394.0 562.0 h;
  h = S.each sides (fn s h -> (
      h = S.each sides (fn end_ h -> (
          (x, z) = (s * 717.0, end_ * 660.0);
          h = tread x z 195.0 348.0 h;
          h = P.boxCut "steel" (s * 482.0) (end_ * 465.0) 203.0 121.0 190.0 381.0 0.1 66.0 h;
          h = P.boxCut "plate" x z 212.0 295.0 261.0 476.0 0.18 95.0 h;
          h = P.boxBevel "stripe" x z 61.0 227.0 475.0 495.0 0.0 h;
          h = P.boxBevel "gold" x (z + end_ * 174.0) 146.0 23.0 495.0 513.0 0.0 h;
          h = P.boxBevel "light" x (z + end_ * 277.0) 87.0 17.0 334.0 411.0 0.0 h;
          h = P.boxBevel "steel" x (z + end_ * 95.0) 98.0 33.0 494.0 522.0 0.08 h;
          P.boxBevel "light" x (z + end_ * 95.0) 51.0 17.0 522.0 530.0 0.0 h)) h;
      h = P.boxCut "iron" (s * 673.0) 0.0 140.0 285.0 190.0 459.0 0.1 58.0 h;
      h = S.each (S.span (-1.0) 2.0) (fn i h -> (
          P.boxBevel "gold" (s * 758.0) (i * 114.0) 51.0 33.0 300.0 493.0 0.15 h)) h;
      h)) h;
  # Eight flared scutes with gold undercuts frame a smaller cupola.
  h = S.each (S.count 8.0) (fn i h -> (
      a = S.pi * i / 4.0;
      r = (if S.mod i 2.0 == 0.0 then 966.0 else 810.0);
      h = S.each [("gold", 1.0, r, 436.0, 542.0), ("plate", 0.92, r - 33.0, 515.0, 651.0), ("stripe", 0.4, r - 86.0, 637.0, 677.0)] (fn (mat, w, d, lo, hi) h -> (
          shape = [(-110.0, 258.0), (-225.0, 535.0), (-195.0, 707.0), (0.0, d), (195.0, 707.0), (225.0, 535.0), (110.0, 258.0)];
          P.plateBevel mat (List.map (fn (u, v) -> (v * Num.sin a + w * u * Num.cos a, v * Num.cos a - w * u * Num.sin a)) shape) lo hi 0.12 h)) h;
      h)) h;
  t = P.disc "iron" 394.0 501.0 778.0 t;
  t = P.disc "gold" 380.0 731.0 825.0 t;
  t = P.discBevel "stripe" 338.0 812.0 952.0 0.16 t;
  # Narrow radial ribs and a taller bearing distinguish the siege cupola.
  t = S.each (S.count 8.0) (fn j t -> (
      a = S.pi * j / 4.0;
      P.plateBevel "gold" (List.map (fn (r, b) -> (r * Num.cos a - b * Num.sin a, r * Num.sin a + b * Num.cos a)) [(269.0, -15.0), (327.0, -24.0), (327.0, 24.0), (269.0, 15.0)]) 832.0 960.0 0.09 t)) t;
  t = badge 961.0 False t;
  t = gun 0.0 1360.0 True t;
  t = S.each sides (fn s t -> (
      t = P.boxBevel "light" (s * 232.0) (-263.0) 64.0 29.0 770.0 840.0 0.09 t;
      P.boxCut "steel" (s * 400.0) 98.0 53.0 110.0 665.0 812.0 0.11 30.0 t)) t;
  (h, t).

division : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
division h t =
  # A low spear-shaped glacis runs between three independent bogies per side.
  wedge = (fn w tip -> [(0.0, -tip), (-w, -306.0), (-w, 509.0), (-382.0, 782.0), (382.0, 782.0), (w, 509.0), (w, -306.0)]);
  h = S.each sides (fn s h -> (
      h = S.each [-1.0, 0.0, 1.0] (fn i h -> (
          (x, z) = (s * (787.0 - S.abs i * 61.0), i * 586.0);
          h = tread x z 179.0 256.0 h;
          h = P.boxCut "iron" (s * 593.0) z 197.0 161.0 115.0 346.0 0.1 37.0 h;
          h = P.boxCut "steel" x z 211.0 225.0 225.0 405.0 0.21 78.0 h;
          h = P.boxCut "plate" x z 161.0 169.0 398.0 477.0 0.22 60.0 h;
          h = P.boxBevel "stripe" x (z - 55.0) 124.0 48.0 475.0 492.0 0.0 h;
          P.boxBevel "gold" (x + s * 134.0) z 22.0 85.0 421.0 455.0 0.0 h)) h;
      P.boxBevel "light" (s * 720.0) (-810.0) 71.0 30.0 287.0 353.0 0.0 h)) h;
  h = P.plateBevel "iron" (wedge 659.0 1089.0) 89.0 401.0 0.045 h;
  h = P.plateBevel "steel" (wedge 650.0 1068.0) 397.0 455.0 0.04 h;
  h = P.plateBevel "stripe" (wedge 602.0 996.0) 450.0 509.0 0.035 h;
  h = P.plateBevel "plate" (wedge 548.0 756.0) 498.0 552.0 0.05 h;
  h = P.plateBevel "stripe" [(0.0, -1012.0), (-116.0, -852.0), (116.0, -852.0)] 502.0 529.0 0.1 h;
  h = P.plateBevel "gold" [(0.0, -1016.0), (-47.0, -924.0), (47.0, -924.0)] 529.0 544.0 0.06 h;
  h = S.each sides (fn s h -> (
      h = S.each (S.count 3.0) (fn i h -> (
          P.boxBevel "iron" (s * 320.0) (457.0 + i * 83.0) 127.0 24.0 543.0 579.0 0.0 h)) h;
      P.boxBevel "gold" (s * 510.0) 103.0 29.0 154.0 516.0 567.0 0.0 h)) h;
  t = P.boxCut "iron" 0.0 0.0 487.0 497.0 520.0 749.0 0.17 148.0 t;
  t = P.boxCut "plate" 0.0 0.0 451.0 452.0 738.0 876.0 0.14 130.0 t;
  t = P.boxCut "stripe" 0.0 0.0 307.0 314.0 874.0 912.0 0.08 71.0 t;
  t = badge 913.0 True t;
  t = P.boxBevel "light" 0.0 (-415.0) 241.0 38.0 745.0 805.0 0.05 t;
  (t, h) = S.each sides (fn s (t, h) -> (
      t = gun (s * 180.0) 1180.0 False t;
      t = P.boxCut "steel" (s * 341.0) 470.0 64.0 114.0 647.0 965.0 0.19 31.0 t;
      t = P.boxBevel "gold" (s * 341.0) 470.0 45.0 70.0 955.0 991.0 0.08 t;
      t = P.boxBevel "iron" (s * 341.0) 470.0 31.0 44.0 990.0 1001.0 0.0 t;
      t = P.boxBevel "stripe" (s * 421.0) 0.0 38.0 184.0 779.0 839.0 0.14 t;
      t = S.each (S.count 3.0) (fn i t -> (
          P.boxBevel "steel" (s * 130.0) (357.0 + i * 49.0) 106.0 11.0 800.0 886.0 0.0 t)) t;
      h = P.boxBevel "light" (s * 314.0) 750.0 87.0 23.0 369.0 428.0 0.0 h;
      (t, h))) (t, h);
  (h, t).

breaker : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
breaker h t =
  # Keep an open central channel. The long glowing rail and recoil move
  # with the sight while the fins and side armour stay on the chassis.
  h = P.boxCut "iron" 0.0 324.0 755.0 574.0 106.0 470.0 0.1 136.0 h;
  h = S.each sides (fn s h -> (
      x = 605.0 * s;
      h = tread x 0.0 342.0 1050.0 h;
      h = P.boxCut "steel" x 0.0 370.0 983.0 187.0 446.0 0.12 172.0 h;
      shape = [(257.0, -832.0), (378.0, -991.0), (689.0, -991.0), (874.0, -590.0), (874.0, 723.0), (692.0, 914.0), (362.0, 914.0), (238.0, 527.0)];
      h = P.plateBevel "plate" (List.map (fn (u, v) -> (s * u, v)) shape) 413.0 582.0 0.1 h;
      h = P.plateBevel "stripe" (List.map (fn (u, v) -> (s * u, v)) [(339.0, -886.0), (576.0, -918.0), (783.0, -512.0), (783.0, 702.0), (602.0, 829.0), (510.0, 606.0)]) 568.0 615.0 0.06 h;
      h = S.each (S.count 4.0) (fn i h -> (
          z = i * 204.0 - 565.0;
          P.plateBevel "steel" (List.map (fn (u, v) -> (s * u, z + v)) [(294.0, 0.0), (388.0, -86.0), (660.0, 55.0), (610.0, 151.0), (374.0, 35.0), (287.0, 84.0)]) 614.0 691.0 0.17 h)) h;
      h = P.boxBevel "light" (s * 497.0) (-964.0) 109.0 30.0 446.0 513.0 0.0 h;
      h = P.boxBevel "gold" (s * 770.0) (-340.0) 21.0 215.0 588.0 630.0 0.0 h;
      # Outward-swept cooling towers with tall red inserts.
      h = S.each [("iron", 124.0, 190.0, 984.0), ("stripe", 81.0, 200.0, 933.0)] (fn (mat, w, d, y) h -> (
          P.plateShift mat (List.map (fn (u, v) -> (s * 483.0 + u * w, 686.0 + v * d)) [(-1.0, -1.0), (-1.0, 1.0), (1.0, 1.0), (1.0, -1.0)]) 531.0 y 0.08 (s * 153.0, 150.0) h)) h;
      h = P.boxBevel "gold" (s * 636.0) 836.0 103.0 41.0 977.0 1008.0 0.08 h;
      h = P.boxBevel "stripe" (s * 636.0) 740.0 92.0 50.0 974.0 997.0 0.0 h;
      h = P.boxBevel "iron" (s * 456.0) (-831.0) 87.0 43.0 610.0 635.0 0.15 h;
      h = P.boxBevel "gold" (s * 453.0) (-833.0) 37.0 26.0 635.0 649.0 0.0 h;
      h = S.each (S.count 4.0) (fn i h -> (
          P.boxBevel "steel" (s * 824.0) (182.0 * i - 391.0) 36.0 53.0 505.0 577.0 0.19 h)) h;
      # A row of hot exhausts breaks up the broad rear deck.
      h = S.each (S.count 3.0) (fn i h -> (
          h = P.boxBevel "steel" (s * (73.0 + 98.0 * i)) 658.0 38.0 155.0 451.0 510.0 0.12 h;
          P.boxBevel "light" (s * (73.0 + 98.0 * i)) 770.0 26.0 36.0 505.0 519.0 0.0 h)) h;
      h)) h;
  t = P.disc "iron" 414.0 451.0 757.0 t;
  t = P.boxCut "plate" 0.0 0.0 356.0 420.0 736.0 908.0 0.14 118.0 t;
  t = P.boxCut "stripe" 0.0 0.0 265.0 287.0 897.0 932.0 0.08 80.0 t;
  t = badge 934.0 True t;
  t = gun 0.0 1310.0 True t;
  t = S.each sides (fn s t -> (
      t = P.boxBevel "light" (s * 241.0) (-311.0) 77.0 43.0 764.0 845.0 0.1 t;
      t = P.boxCut "steel" (s * 154.0) (-874.0) 39.0 373.0 717.0 847.0 0.11 27.0 t;
      P.boxBevel "gold" (s * 153.0) (-1114.0) 44.0 39.0 802.0 868.0 0.0 t)) t;
  (h, t).

wheels : List F64 -> F64 -> F64 -> Bool -> S.Sculpt -> S.Sculpt .
wheels zs x radius empire h =
  # The hub sits proud of the tyre so the axle count reads from above.
  h = S.each sides (fn s h -> (
      h = S.each zs (fn z h -> (
          h = S.each [("iron", -152.0, 90.0, 1.0), ("steel", 89.0, 106.0, 0.71), ("plate", 105.0, 120.0, 0.57), ("stripe", 119.0, 135.0, 0.33), ("gold", 134.0, 146.0, 0.17)] (fn (ink, lo, hi, r) h -> (
              (a, b) = S.ordered (s * (x + lo), s * (x + hi));
              y = radius + 28.0;
              S.limbRibs ink 12.0 [(a - 1.0, y, z, 0.0), (a, y, z, r * radius), (b, y, z, r * radius), (b + 1.0, y, z, 0.0)] h)) h;
          h = P.boxCut (if not empire then "plate" else "steel") (s * x) z 111.0 (radius - 18.0) (radius * 2.0 - 36.0) (radius * 2.0 + 69.0) 0.2 64.0 h;
          P.boxBevel "stripe" (s * x) z 74.0 39.0 (radius * 2.0 + 65.0) (radius * 2.0 + 84.0) 0.0 h)) h;
      h)) h;
  h.

convoy : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
convoy h t =
  # Separate the cab from the canvas bed. Only the load rocks on its springs.
  h = wheels [-649.0, 237.0, 731.0] 519.0 221.0 False h;
  h = P.boxCut "iron" 0.0 0.0 433.0 984.0 164.0 386.0 0.07 92.0 h;
  h = P.boxCut "stripe" 0.0 (-531.0) 497.0 378.0 340.0 630.0 0.1 76.0 h;
  h = P.boxCut "plate" 0.0 (-800.0) 305.0 223.0 519.0 698.0 0.13 51.0 h;
  h = P.boxCut "gold" 0.0 (-1017.0) 229.0 24.0 350.0 643.0 0.08 22.0 h;
  h = P.boxBevel "iron" 0.0 (-1043.0) 190.0 12.0 379.0 612.0 0.0 h;
  h = S.each (S.spanBy (-144.0) 145.0 72.0) (fn x h -> (
      P.boxBevel "steel" x (-1056.0) 12.0 10.0 391.0 601.0 0.0 h)) h;
  h = P.boxBevel "steel" 0.0 (-1041.0) 469.0 55.0 233.0 334.0 0.15 h;
  h = P.boxCut "iron" 0.0 (-379.0) 448.0 223.0 600.0 869.0 0.1 53.0 h;
  h = P.boxCut "plate" 0.0 (-370.0) 495.0 264.0 852.0 936.0 0.14 56.0 h;
  h = P.boxBevel "stripe" 0.0 (-370.0) 198.0 246.0 934.0 948.0 0.0 h;
  h = S.each sides (fn s h -> (
      h = P.boxBevel "light" (s * 200.0) (-601.0) 163.0 13.0 676.0 789.0 0.0 h;
      h = P.boxBevel "gold" (s * 435.0) (-420.0) 32.0 181.0 604.0 886.0 0.08 h;
      h = P.boxBevel "light" (s * 482.0) (-448.0) 32.0 75.0 922.0 967.0 0.19 h;
      h = P.boxCut "gold" (s * 384.0) (-936.0) 83.0 42.0 427.0 567.0 0.16 32.0 h;
      h = P.boxBevel "light" (s * 384.0) (-974.0) 58.0 20.0 455.0 546.0 0.15 h;
      P.boxBevel "plate" (s * 497.0) 445.0 65.0 504.0 430.0 547.0 0.09 h)) h;
  t = P.boxCut "steel" 0.0 464.0 523.0 525.0 360.0 532.0 0.08 50.0 t;
  t = P.boxCut "stripe" 0.0 464.0 551.0 520.0 515.0 704.0 0.1 44.0 t;
  # Soft ridge, brass tie-downs, roll-up rear flap and signal lamps.
  t = P.boxCut "plate" 0.0 468.0 535.0 514.0 665.0 983.0 0.25 67.0 t;
  t = S.each [54.0, 330.0, 606.0, 882.0] (fn z t -> (
      P.boxBevel "gold" 0.0 z 551.0 21.0 592.0 997.0 0.25 t)) t;
  t = P.boxBevel "iron" 0.0 989.0 346.0 18.0 583.0 845.0 0.0 t;
  t = P.boxBevel "plate" 0.0 1009.0 321.0 21.0 741.0 866.0 0.19 t;
  t = S.each sides (fn s t -> (
      t = P.boxBevel "light" (s * 434.0) 991.0 54.0 17.0 548.0 632.0 0.0 t;
      t = P.boxBevel "stripe" (s * 286.0) 466.0 54.0 387.0 983.0 994.0 0.0 t;
      P.boxBevel "iron" (s * 551.0) 464.0 21.0 461.0 545.0 582.0 0.0 t)) t;
  (h, t).

carrier : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
carrier h t =
  # A ramp and recessed door replace the tank's engine deck.
  h = wheels [-666.0, -222.0, 222.0, 666.0] 618.0 204.0 False h;
  h = P.boxCut "iron" 0.0 0.0 574.0 941.0 120.0 399.0 0.09 130.0 h;
  h = P.boxCut "stripe" 0.0 0.0 599.0 953.0 347.0 493.0 0.1 147.0 h;
  h = P.boxCut "plate" 0.0 0.0 561.0 923.0 476.0 607.0 0.15 134.0 h;
  h = P.boxCut "iron" 0.0 (-692.0) 384.0 111.0 585.0 634.0 0.16 78.0 h;
  h = S.each sides (fn s h -> (
      h = P.boxBevel "light" (s * 189.0) (-715.0) 147.0 48.0 632.0 644.0 0.06 h;
      h = P.boxBevel "gold" (s * 436.0) (-350.0) 31.0 392.0 595.0 620.0 0.0 h;
      h = P.boxBevel "steel" (s * 350.0) 660.0 64.0 174.0 568.0 656.0 0.13 h;
      h = S.each (S.count 3.0) (fn i h -> (
          P.boxBevel "iron" (s * 350.0) (552.0 + 102.0 * i) 56.0 25.0 653.0 665.0 0.0 h)) h;
      h = P.boxBevel "light" (s * 438.0) (-844.0) 70.0 31.0 444.0 513.0 0.0 h;
      P.boxBevel "light" (s * 384.0) 892.0 55.0 19.0 358.0 456.0 0.0 h)) h;
  h = P.boxCut "iron" 0.0 909.0 290.0 67.0 188.0 566.0 0.08 48.0 h;
  h = P.boxBevel "steel" 0.0 967.0 227.0 26.0 218.0 522.0 0.09 h;
  h = P.boxCut "stripe" 0.0 714.0 219.0 158.0 601.0 624.0 0.07 49.0 h;
  h = S.each (S.count 3.0) (fn i h -> (
      P.boxBevel "gold" 0.0 (631.0 + i * 85.0) 160.0 19.0 624.0 638.0 0.0 h)) h;
  t = P.disc "iron" 368.0 555.0 716.0 t;
  t = P.disc "gold" 363.0 705.0 769.0 t;
  t = P.disc "stripe" 339.0 753.0 862.0 t;
  t = badge 863.0 False t;
  t = P.boxCut "plate" 0.0 (-360.0) 152.0 157.0 689.0 840.0 0.2 49.0 t;
  t = P.boxBevel "steel" 0.0 (-716.0) 57.0 264.0 706.0 814.0 0.08 t;
  t = P.boxBevel "iron" 0.0 (-941.0) 81.0 109.0 680.0 840.0 0.21 t;
  t = P.boxBevel "light" 0.0 (-1050.0) 46.0 10.0 731.0 789.0 0.0 t;
  t = S.each sides (fn s t -> (
      P.boxBevel "light" (s * 198.0) (-260.0) 52.0 53.0 788.0 849.0 0.12 t)) t;
  (h, t).

radial : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
radial mat s e x z w d lo hi dx dz m =
  # Feet splay out from the shoulder. Keep each mirrored pair lit alike.
  P.plateShift mat (List.map (fn (a, b) -> (s * (x + a * w), e * (z + b * d))) sides_2d) lo hi 0.14 (s * dx, e * dz) m.

sides_2d = [(-1.0, -1.0), (-1.0, 1.0), (1.0, 1.0), (1.0, -1.0)].

coilgun : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
coilgun h t =
  h = S.each sides (fn s h -> (
      h = S.each sides (fn e h -> (
          h = P.boxCut "iron" (s * 602.0) (e * 583.0) 179.0 182.0 24.0 158.0 0.14 51.0 h;
          h = radial "plate" s e 602.0 583.0 141.0 158.0 125.0 514.0 (-232.0) (-225.0) h;
          h = radial "stripe" s e 602.0 583.0 59.0 166.0 155.0 507.0 (-232.0) (-225.0) h;
          P.boxCut "gold" (s * 588.0) (e * 571.0) 161.0 164.0 150.0 212.0 0.12 32.0 h)) h;
      h = arc "steel" s (-90.0) 90.0 402.0 642.0 391.0 515.0 14.0 h;
      h = arc "gold" s (-90.0) 90.0 491.0 641.0 507.0 562.0 14.0 h;
      h = S.each [-76.0, -32.0, 12.0, 56.0] (fn a h -> (
          arc "light" s a (a + 21.0) 519.0 584.0 560.0 577.0 4.0 h)) h;
      h)) h;
  h = P.disc "iron" 465.0 360.0 545.0 h;
  t = P.disc "iron" 387.0 481.0 787.0 t;
  t = P.disc "gold" 381.0 766.0 835.0 t;
  t = P.disc "stripe" 349.0 811.0 955.0 t;
  t = badge 956.0 False t;
  t = S.each sides (fn s t -> (
      # Elevated induction ring. Four gaps in the illuminated band make
      # the small tracking movement visible in the overhead view.
      t = S.each sides (fn e t -> (
          radial "steel" s e 209.0 204.0 46.0 46.0 821.0 1122.0 190.0 215.0 t)) t;
      t = arc "gold" s (-90.0) 90.0 534.0 652.0 1082.0 1160.0 18.0 t;
      t = S.each [-85.0, 5.0] (fn a t -> (
          arc "light" s a (a + 80.0) 570.0 616.0 1158.0 1171.0 8.0 t)) t;
      t)) t;
  t = P.boxBevel "steel" 0.0 (-787.0) 101.0 483.0 682.0 838.0 0.11 t;
  t = P.boxBevel "light" 0.0 (-860.0) 43.0 387.0 836.0 859.0 0.0 t;
  t = S.each [-438.0, -604.0, -770.0, -1135.0, -1256.0] (fn z t -> (
      t = P.boxCut "plate" 0.0 z 144.0 47.0 637.0 883.0 0.12 24.0 t;
      P.boxBevel "gold" 0.0 z 151.0 18.0 632.0 892.0 0.12 t)) t;
  t = P.boxBevel "iron" 0.0 (-1303.0) 106.0 15.0 666.0 854.0 0.0 t;
  t = P.boxBevel "light" 0.0 (-1320.0) 69.0 10.0 704.0 816.0 0.0 t;
  (h, t).

walker : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
walker h t =
  # Bare floor between the four legs distinguishes the walker from tracks.
  h = S.each sides (fn s h -> (
      h = S.each sides (fn e h -> (
          h = P.boxCut "iron" (s * 726.0) (e * 664.0) 152.0 172.0 26.0 162.0 0.21 55.0 h;
          h = radial "steel" s e 724.0 660.0 113.0 131.0 110.0 395.0 (-121.0) (-110.0) h;
          h = radial "plate" s e 616.0 567.0 152.0 147.0 368.0 625.0 (-302.0) (-300.0) h;
          h = radial "stripe" s e 621.0 571.0 87.0 152.0 381.0 635.0 (-302.0) (-300.0) h;
          h = P.boxCut "iron" (s * 596.0) (e * 534.0) 146.0 143.0 306.0 427.0 0.13 65.0 h;
          h = P.boxCut "gold" (s * 596.0) (e * 534.0) 87.0 76.0 424.0 455.0 0.08 48.0 h;
          P.boxBevel "light" (s * 727.0) (e * 752.0) 73.0 31.0 133.0 189.0 0.09 h)) h;
      h)) h;
  h = P.disc "iron" 432.0 354.0 552.0 h;
  h = P.disc "stripe" 448.0 522.0 600.0 h;
  t = P.disc "iron" 462.0 512.0 668.0 t;
  t = S.each sides (fn s t -> (
      t = S.each [("stripe", 602.0, 588.0, 719.0), ("plate", 570.0, 710.0, 814.0)] (fn (mat, w, lo, hi) t -> (
          P.plateBevel mat (List.map (fn (x, z) -> (s * x, z)) [(0.0, -595.0), (w, -35.0), (391.0, 352.0), (0.0, 491.0)]) lo hi 0.1 t)) t;
      t = P.boxBevel "light" (s * 276.0) (-270.0) 91.0 45.0 700.0 764.0 0.0 t;
      t = P.boxBevel "steel" (s * 246.0) 257.0 55.0 73.0 769.0 1028.0 0.14 t;
      P.boxBevel "gold" (s * 246.0) 257.0 59.0 74.0 949.0 987.0 0.1 t)) t;
  t = P.disc "steel" 308.0 799.0 881.0 t;
  t = P.disc "plate" 283.0 867.0 911.0 t;
  t = badge 913.0 True t;
  t = gun 0.0 1220.0 False t;
  t = P.boxBevel "stripe" 0.0 (-1099.0) 121.0 27.0 660.0 865.0 0.05 t;
  (h, t).

column : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
column h t =
  # An armoured ram and split standards frame the pair of stub guns.
  h = P.boxCut "iron" 0.0 140.0 660.0 714.0 97.0 402.0 0.1 151.0 h;
  h = S.each sides (fn s h -> (
      h = tread (s * 613.0) 0.0 226.0 928.0 h;
      h = P.boxCut "steel" (s * 613.0) 0.0 248.0 888.0 238.0 416.0 0.09 113.0 h;
      h = S.each [-596.0, 0.0, 596.0] (fn z h -> (
          h = P.boxCut "plate" (s * 673.0) z 191.0 272.0 367.0 538.0 0.14 54.0 h;
          h = P.boxBevel "stripe" (s * 672.0) z 80.0 249.0 535.0 557.0 0.0 h;
          h = S.each (S.count 2.0) (fn i h -> (
              P.boxBevel "steel" (s * 662.0) (z + 61.0 + 72.0 * i) 118.0 19.0 554.0 578.0 0.0 h)) h;
          h)) h;
      h = P.boxBevel "gold" (s * 669.0) (-773.0) 119.0 23.0 544.0 573.0 0.0 h;
      h = P.boxBevel "light" (s * 628.0) (-865.0) 126.0 41.0 334.0 401.0 0.09 h;
      h = S.each (S.count 4.0) (fn i h -> (
          P.boxBevel "steel" (s * 215.0) (501.0 + i * 86.0) 163.0 24.0 470.0 532.0 0.09 h)) h;
      h)) h;
  h = S.each [("steel", 1081.0, 592.0, 331.0, 456.0), ("stripe", 1054.0, 564.0, 449.0, 510.0), ("plate", 839.0, 472.0, 506.0, 553.0)] (fn (mat, tip, w, lo, hi) h -> (
      P.plateBevel mat [(0.0, -tip), (-w, (-tip) + 451.0), (-w, 390.0), (w, 390.0), (w, (-tip) + 451.0)] lo hi 0.06 h)) h;
  h = P.plateBevel "gold" [(0.0, -1014.0), (-81.0, -873.0), (81.0, -873.0)] 511.0 534.0 0.0 h;
  t = P.boxCut "iron" 0.0 0.0 462.0 417.0 505.0 772.0 0.18 134.0 t;
  t = P.boxCut "steel" 0.0 0.0 437.0 401.0 735.0 880.0 0.14 119.0 t;
  t = P.boxCut "stripe" 0.0 0.0 328.0 322.0 868.0 942.0 0.12 89.0 t;
  t = badge 943.0 True t;
  t = S.each sides (fn s t -> (
      t = gun (s * 180.0) 1160.0 False t;
      t = P.boxBevel "light" (s * 343.0) (-245.0) 57.0 44.0 796.0 863.0 0.12 t;
      t = P.boxBevel "iron" (s * 368.0) 363.0 33.0 38.0 588.0 1170.0 0.1 t;
      t = P.boxCut "gold" (s * 368.0) 363.0 51.0 49.0 1132.0 1220.0 0.16 26.0 t;
      t = P.plateShift "stripe" [(s * 368.0, 312.0), (s * 368.0, 402.0), (s * 550.0, 594.0), (s * 550.0, 498.0)] 815.0 1124.0 0.02 (0.0, -49.0) t;
      P.boxBevel "gold" (s * 458.0) 430.0 33.0 41.0 934.0 1047.0 0.1 t)) t;
  (h, t).

railgun : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
railgun h t =
  h = wheels [-608.0, 0.0, 608.0] 570.0 265.0 True h;
  h = P.boxCut "iron" 0.0 0.0 483.0 914.0 198.0 478.0 0.09 118.0 h;
  h = P.boxCut "plate" 0.0 0.0 467.0 902.0 421.0 580.0 0.1 115.0 h;
  h = S.each sides (fn s h -> (
      h = P.boxBevel "light" (s * 292.0) (-880.0) 91.0 23.0 398.0 471.0 0.09 h;
      h = P.boxBevel "stripe" (s * 298.0) 0.0 59.0 841.0 574.0 595.0 0.05 h;
      h = S.each (S.count 3.0) (fn i h -> (
          P.boxBevel "gold" (s * 274.0) (596.0 + 85.0 * i) 127.0 23.0 589.0 613.0 0.0 h)) h;
      h)) h;
  t = P.boxCut "iron" 0.0 26.0 409.0 420.0 551.0 802.0 0.13 102.0 t;
  t = P.boxCut "plate" 0.0 64.0 382.0 363.0 781.0 923.0 0.11 108.0 t;
  t = P.boxCut "stripe" 0.0 37.0 293.0 305.0 917.0 951.0 0.08 58.0 t;
  t = badge 952.0 True t;
  t = S.each sides (fn s t -> (
      x = s * 151.0;
      # The projectile travels down the open channel between the rails.
      t = P.boxCut "steel" x (-773.0) 87.0 602.0 649.0 871.0 0.08 34.0 t;
      t = P.boxBevel "iron" x (-798.0) 63.0 423.0 867.0 895.0 0.0 t;
      t = S.each (S.count 6.0) (fn i t -> (
          P.boxBevel "light" x (-451.0 - 131.0 * i) 33.0 41.0 894.0 910.0 0.09 t)) t;
      t = P.boxCut "stripe" x (-1283.0) 101.0 92.0 644.0 883.0 0.08 25.0 t;
      t = P.boxBevel "gold" x (-1374.0) 88.0 15.0 666.0 854.0 0.1 t;
      t = P.boxBevel "light" (s * 76.0) (-1336.0) 24.0 49.0 706.0 814.0 0.0 t;
      t = P.boxCut "iron" (s * 296.0) 361.0 51.0 78.0 728.0 1128.0 0.17 32.0 t;
      t = P.boxBevel "gold" (s * 296.0) 361.0 52.0 76.0 1030.0 1061.0 0.1 t;
      P.boxBevel "steel" (s * 296.0) 361.0 18.0 18.0 1116.0 1327.0 0.16 t)) t;
  (h, t).

out = "models/units/armour.fpr".

# The hull and turret of each vehicle, the turret lowered to its mount.
bodies = L.concatMap (fn (card, build) -> case build S.empty S.empty of (hull, turret) ->
    List.map (fn (body, model, mount) ->
        _ = S.check (S.hasExactly paint model) "arm{S.int card}{body} uses exactly the six paints";
        (card, body, model, mount))
      [("h", hull, 0.0), ("t", turret, 520.0)])
  [(11.0, battalion), (16.0, citadel), (33.0, division), (37.0, breaker), (0.0, convoy), (10.0, carrier), (12.0, coilgun),
   (30.0, walker), (32.0, column), (31.0, railgun)].

meshes = L.concatMap (fn (card, body, model, mount) ->
    List.map (fn ink -> ("arm{S.int card}{body}_{ink}", S.lowered mount (S.facesOf ink model))) paint) bodies.

> _ = List.map (fn (card, body, model, _) -> print "{S.int card} {body} {S.triangles model} triangles") bodies;
  writePath out (S.model "# Generated by scripts/bake-armour.sol. Local forward is -Z." meshes).
