# Intent: bake the HCP armour, its attendants and the sanctuary district into
# models/units/hcp.fpr, with shared pivots for the armour and the sanctuary. Run from the
# repository root:
#
#   sol scripts/bake-hcp.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

sides = [-1.0, 1.0].

rod : String -> (F64, F64, F64) -> (F64, F64, F64) -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
rod mat p q a b m =
  S.limbRibs mat 7.0 [S.node p a, S.node q b] m.

blade : String -> (F64, F64, F64) -> (F64, F64, F64) -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
blade mat start end_ width depth m =
  # Closed, faceted lozenge with a raised spine and a tapered tip.
  (x, y, z) = start;
  (dx, dy, dz) = S.both (fn a b -> b - a) start end_;
  ring = (fn k w d -> List.map (fn (u, v) -> (x + k * dx, y + k * dy + u * w, z + k * dz + v * d)) [(1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)]);
  rings = [ring 0.0 0.0 0.0, ring 0.18 width depth, ring 0.76 (width * 0.61) (depth * 0.74), ring 1.0 0.0 0.0];
  S.rings mat (if dx > 0.0 then rings else L.reverse rings) m.

armour : F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
armour x y z w h d m =
  m = S.pod "ivory" x y z w h d m;
  m = S.pod "gold" x y (z - S.floorDiv (d * 3.0) 4.0) (w * 0.54) (h * 0.55) (d * 0.37) m;
  S.pod "light" x y (z - d) (w * 0.29) (h * 0.34) (d * 0.24) m.

seraph : S.Sculpt .
seraph =
  m = S.empty;
  # A prone pilot, swept greaves and an outstretched palm at the nose.
  m = S.limb "shade" [(0.0, 450.0, 370.0, 131.0), (0.0, 593.0, 15.0, 210.0), (0.0, 632.0, -274.0, 149.0)] m;
  m = armour 0.0 653.0 (-94.0) 261.0 194.0 277.0 m;
  m = S.pod "shade" 0.0 792.0 (-367.0) 201.0 202.0 211.0 m;
  m = S.pod "gold" 0.0 784.0 (-491.0) 163.0 150.0 110.0 m;
  m = S.pod "light" 0.0 803.0 (-547.0) 133.0 47.0 68.0 m;
  m = S.each sides (fn s m -> (
      m = rod "ivory" (s * 107.0, 481.0, 286.0) (s * 235.0, 343.0, 678.0) 107.0 73.0 m;
      m = rod "gold" (s * 235.0, 344.0, 661.0) (s * 308.0, 402.0, 865.0) 72.0 9.0 m;
      m = armour (s * 245.0) 647.0 (-184.0) 138.0 131.0 157.0 m;
      hand = (if s == 1.0 then (s * 237.0, 527.0, -813.0) else (-548.0, 471.0, 177.0));
      elbow = (s * 370.0, 514.0, (if s == 1.0 then -437.0 else -28.0));
      m = rod "shade" (s * 248.0, 655.0, -177.0) elbow 95.0 68.0 m;
      m = rod "ivory" elbow hand 98.0 42.0 m;
      m = S.podAt "gold" hand 73.0 49.0 81.0 m;
      m = S.each [-1.0, 0.0, 1.0] (fn i m -> (
          rod "ivory" (S.xOf hand + i * 33.0, S.yOf hand, S.zOf hand) (S.xOf hand + i * 56.0, S.yOf hand + 34.0, S.zOf hand - s * 121.0) 18.0 8.0 m)) m;
      blade "ivory" (s * 65.0, 550.0, 171.0) (s * 463.0, 406.0, 708.0) 118.0 68.0 m)) m;
  m.

wing : F64 -> Bool -> S.Sculpt .
wing s flying =
  m = S.empty;
  # The Seraph fans backwards. The Archangel's narrower vanes radiate outward.
  m = S.each (S.count 3.0) (fn i m -> (
      start = (s * 105.0, 34.0 - i * 40.0, 61.0 + i * 52.0);
      tip = (if flying then (s * (966.0 - i * 114.0), 315.0 - i * 98.0, 225.0 + i * 287.0) else (s * (1002.0 - 61.0 * i), 322.0 - i * 328.0, 171.0 + i * 135.0));
      m = blade "shade" start tip (if flying then 119.0 else 89.0) (if flying then 115.0 else 76.0) m;
      m = blade "ivory" (S.xOf start, S.yOf start + 33.0, S.zOf start - 26.0) (S.xOf tip, S.yOf tip + 35.0, S.zOf tip - 26.0) (if flying then 93.0 else 69.0) (if flying then 102.0 else 63.0) m;
      m = rod "gold" (s * 234.0, S.yOf start + 15.0, S.zOf start - 86.0) (S.xOf tip, S.yOf tip + 25.0, S.zOf tip - 28.0) 19.0 6.0 m;
      rod "light" (s * 183.0, S.yOf start - 30.0, S.zOf start - 40.0) (s * 501.0, S.floorDiv (S.yOf start + S.yOf tip) 2.0 - 32.0, S.floorDiv (S.zOf start + S.zOf tip) 2.0 - 69.0) 24.0 10.0 m)) m;
  m.

archangel : S.Sculpt .
archangel =
  m = S.empty;
  m = S.limb "shade" [(0.0, 116.0, 0.0, 331.0), (0.0, 850.0, 0.0, 181.0), (0.0, 1082.0, 0.0, 290.0)] m;
  m = S.each (S.count 10.0) (fn i m -> (
      a = i * S.pi / 5.0;
      p = (fn r y -> (r * Num.cos a, y, r * Num.sin a));
      m = rod (if S.mod i 2.0 == 0.0 then "ivory" else "gold") (p 147.0 910.0) (p 398.0 325.0) 88.0 114.0 m;
      rod "ivory" (p 398.0 327.0) (p 511.0 (67.0 + 51.0 * S.mod i 2.0)) 117.0 4.0 m)) m;
  m = armour 0.0 1000.0 (-81.0) 286.0 271.0 195.0 m;
  m = S.pod "shade" 0.0 1367.0 0.0 151.0 191.0 154.0 m;
  m = S.pod "light" 0.0 1365.0 (-139.0) 91.0 35.0 31.0 m;
  m = S.each sides (fn s m -> (
      m = rod "ivory" (s * 91.0, 1257.0, -71.0) (s * 136.0, 1644.0, -27.0) 69.0 8.0 m;
      m = armour (s * 286.0) 1106.0 0.0 169.0 155.0 185.0 m;
      m = rod "shade" (s * 296.0, 1036.0, 0.0) (s * 398.0, 837.0, -171.0) 100.0 66.0 m;
      m = rod "ivory" (s * 398.0, 837.0, -171.0) (s * 518.0, 929.0, -460.0) 106.0 49.0 m;
      m = S.pod "gold" (s * 522.0) 942.0 (-459.0) 91.0 43.0 86.0 m;
      S.pod "light" (s * 520.0) 1004.0 (-463.0) 46.0 65.0 49.0 m)) m;
  m.

window : F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
window x y z w h m =
  m = P.box "shade" x z (w + 16.0) 19.0 y (y + h) m;
  m = P.box "light" x z w 26.0 (y + 20.0) (y + h - 12.0) m;
  rod "gold" (x, y + h, z) (x, y + h + 92.0, z) (w + 12.0) 3.0 m.

dominion : S.Sculpt .
dominion =
  m = S.empty;
  m = P.boxCut "shade" 0.0 0.0 541.0 548.0 547.0 761.0 0.15 130.0 m;
  m = S.each sides (fn s m -> (
      m = S.each sides (fn t m -> (
          knee = (s * 675.0, 457.0, t * 497.0);
          foot = (s * 778.0, 124.0, t * 675.0);
          m = rod "shade" (s * 325.0, 714.0, t * 324.0) knee 155.0 97.0 m;
          m = rod "ivory" knee foot 107.0 158.0 m;
          m = armour (S.xOf knee) (S.yOf knee) (S.zOf knee) 137.0 124.0 142.0 m;
          P.boxCut "gold" (S.xOf foot) (S.zOf foot) 198.0 201.0 42.0 143.0 0.17 60.0 m)) m;
      m)) m;
  S.pod "light" 0.0 528.0 0.0 194.0 196.0 194.0 m.

cathedral : S.Sculpt .
cathedral =
  m = S.empty;
  m = P.boxCut "gold" 0.0 0.0 634.0 674.0 (-52.0) 63.0 0.07 99.0 m;
  m = P.boxCut "ivory" 0.0 0.0 586.0 626.0 43.0 379.0 0.16 94.0 m;
  m = P.boxCut "shade" 0.0 0.0 379.0 552.0 355.0 474.0 0.15 105.0 m;
  m = S.each sides (fn s m -> (
      m = S.each [-1.0, 0.0, 1.0] (fn i m -> (
          m = window (i * 234.0) 62.0 (s * 629.0) 63.0 217.0 m;
          P.box "light" (s * 584.0) (i * 300.0) 17.0 67.0 92.0 263.0 m)) m;
      m = S.each [-397.0, 0.0, 397.0] (fn z m -> (
          m = rod "ivory" (s * 441.0, 329.0, z) (s * 441.0, 689.0, z) 98.0 16.0 m;
          rod "gold" (s * 441.0, 650.0, z) (s * 441.0, 796.0, z) 29.0 3.0 m)) m;
      m)) m;
  m = S.pod "gold" 0.0 432.0 0.0 311.0 241.0 388.0 m;
  S.pod "ivory" 0.0 451.0 0.0 287.0 242.0 363.0 m.

throne : S.Sculpt .
throne =
  m = S.empty;
  # A floating, many-sided dais encloses a luminous seat and twin sceptres.
  m = S.each [("shade", 407.0, 75.0, 153.0), ("gold", 565.0, 217.0, 78.0), ("ivory", 679.0, 279.0, 135.0), ("shade", 561.0, 399.0, 91.0), ("gold", 367.0, 470.0, 92.0)] (fn (mat, r, y, h) m -> (
      P.disc mat r y (y + h) m)) m;
  m = P.boxCut "ivory" 0.0 222.0 285.0 138.0 487.0 1199.0 0.23 64.0 m;
  m = P.box "shade" 0.0 70.0 217.0 66.0 546.0 1112.0 m;
  m = armour 0.0 864.0 (-66.0) 167.0 226.0 131.0 m;
  m = S.pod "light" 0.0 1145.0 (-59.0) 107.0 139.0 105.0 m;
  m = S.each sides (fn s m -> (
      m = P.boxCut "ivory" (s * 353.0) (-104.0) 110.0 317.0 439.0 715.0 0.15 56.0 m;
      m = rod "gold" (s * 426.0, 560.0, -364.0) (s * 426.0, 1258.0, -364.0) 42.0 18.0 m;
      m = armour (s * 426.0) 1236.0 (-364.0) 74.0 134.0 74.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          x = s * (210.0 + i * 202.0);
          m = rod "shade" (x, 413.0, 221.0) (x, 1531.0 - i * 163.0, 420.0) 99.0 67.0 m;
          rod "ivory" (x, 471.0, 163.0) (x, 1730.0 - i * 166.0, 370.0) 80.0 5.0 m)) m;
      m)) m;
  m.

wheel : S.Sculpt .
wheel =
  m = S.empty;
  m = S.each (S.count 12.0) (fn i m -> (
      a = i * S.pi / 6.0;
      at = (fn r t -> (Num.cos (a + t) * r, Num.sin (a + t) * r, 0.0));
      m = S.limb "gold" (List.map (fn j -> S.node (at 841.0 (j * S.pi / 48.0)) 41.0) (S.count 9.0)) m;
      m = S.limb "light" (List.map (fn j -> S.node (at 777.0 (j * S.pi / 48.0)) 19.0) (S.count 7.0)) m;
      m = rod "ivory" (at 812.0 0.0) (at 1013.0 0.0) 75.0 2.0 m;
      S.podAt "shade" (at 841.0 0.0) 64.0 64.0 71.0 m)) m;
  m.

sanctuary : S.Sculpt .
sanctuary =
  m = S.empty;
  # The crescent is centred at Y=1212 on the original gate. Pick out its
  # outer rim on both faces, leaving the broken edge open to the sky.
  m = S.each [-248.0, -37.0] (fn z m -> (
      S.limb "trim" (List.map (fn a -> (855.0 * Num.cos a, 1212.0 + 938.0 * Num.sin a, z, 29.0)) (List.map (fn i -> 1.65 + i * 0.154) (S.count 31.0))) m)) m;
  m = S.each sides (fn s m -> (
      x = s * 1463.0;
      m = S.each [209.0, -285.0] (fn z m -> (
          scale = (if z > 0.0 then 1.0 else 0.74);
          px = (if z > 0.0 then x else s * 1012.0);
          m = S.each [(254.0, 218.0), (995.0, 128.0)] (fn (y, r) m -> (
              rod "trim" (px, y * scale, z) (px, (y + 71.0) * scale, z) (r * scale) (r * scale) m)) m;
          m = rod "stripe" (px, 1031.0 * scale, z) (px, 1820.0 * scale, z) (165.0 * scale) 5.0 m;
          m = rod "trim" (px, 1468.0 * scale, z) (px, 1905.0 * scale, z) (90.0 * scale) 4.0 m;
          m = S.each sides (fn t m -> (
              rod "light" (px, 392.0 * scale, z + t * 116.0 * scale) (px, 929.0 * scale, z + t * 93.0 * scale) (45.0 * scale) (27.0 * scale) m)) m;
          m)) m;
      m = S.each (S.count 4.0) (fn i m -> (
          x = s * (261.0 + i * 384.0);
          m = P.boxCut "metal" x 762.0 158.0 80.0 120.0 552.0 0.13 43.0 m;
          window x 213.0 854.0 67.0 240.0 m)) m;
      m = P.box "stripe" (s * 1196.0) (-796.0) 630.0 44.0 108.0 186.0 m;
      P.box "trim" (s * 1196.0) (-796.0) 605.0 30.0 186.0 217.0 m)) m;
  m = S.each (S.count 3.0) (fn j m -> (
      P.box "trim" 0.0 (-897.0 + j * 110.0) 426.0 25.0 (145.0 + j * 38.0) (176.0 + j * 38.0) m)) m;
  m = S.each [("gold", "trim"), ("shade", "metal")] (fn (a, b) m -> (
      S.merged a b m)) m;
  m.

reckoning : S.Sculpt .
reckoning =
  m = S.empty;
  # A stepped battery with a luminous axial bore and four buttresses.
  m = S.each [("shade", 776.0, 24.0, 132.0), ("gold", 706.0, 155.0, 48.0), ("ivory", 642.0, 202.0, 115.0), ("shade", 527.0, 313.0, 120.0), ("light", 430.0, 426.0, 41.0), ("gold", 303.0, 469.0, 45.0)] (fn (mat, r, y, h) m -> (
      P.disc mat r y (y + h) m)) m;
  m = S.each [S.pi / 4.0, 3.0 * S.pi / 4.0, 5.0 * S.pi / 4.0, 7.0 * S.pi / 4.0] (fn a m -> (
      (x, z) = (510.0 * Num.cos a, 510.0 * Num.sin a);
      m = rod "ivory" (x, 254.0, z) (x, 696.0, z) 131.0 66.0 m;
      m = rod "gold" (x, 691.0, z) (x, 816.0, z) 75.0 4.0 m;
      rod "light" (x * 1.21, 352.0, z * 1.21) (x * 1.12, 667.0, z * 1.12) 32.0 18.0 m)) m;
  m.

sight : S.Sculpt .
sight =
  m = S.empty;
  m = S.each sides (fn s m -> (
      m = P.box "gold" (s * 501.0) 0.0 37.0 531.0 (-22.0) 23.0 m;
      m = P.box "ivory" 0.0 (s * 501.0) 480.0 39.0 (-24.0) 27.0 m;
      P.box "light" 0.0 (s * 501.0) 353.0 26.0 26.0 42.0 m)) m;
  m = rod "shade" (0.0, -337.0, 0.0) (0.0, 659.0, 0.0) 151.0 72.0 m;
  m = rod "ivory" (0.0, 63.0, 0.0) (0.0, 696.0, 0.0) 132.0 71.0 m;
  m = rod "gold" (0.0, 681.0, 0.0) (0.0, 736.0, 0.0) 90.0 91.0 m;
  m = rod "light" (0.0, 732.0, 0.0) (0.0, 975.0, 0.0) 73.0 3.0 m;
  m = S.each (S.count 8.0) (fn i m -> (
      a = i * S.pi / 4.0;
      S.limb "light" (List.map (fn t -> (465.0 * Num.cos (a + t), 625.0, 465.0 * Num.sin (a + t), 16.0)) [0.0, 0.21, 0.42, 0.63]) m)) m;
  m.

interceptor : S.Sculpt .
interceptor =
  m = S.empty;
  m = S.limbRibs "ivory" 10.0 [(0.0, 0.0, -878.0, 5.0), (0.0, 47.0, -281.0, 206.0), (0.0, 0.0, 223.0, 222.0), (0.0, 0.0, 587.0, 78.0)] m;
  m = S.pod "shade" 0.0 183.0 (-227.0) 128.0 87.0 312.0 m;
  m = rod "gold" (0.0, 263.0, -321.0) (0.0, 219.0, 184.0) 17.0 11.0 m;
  m = S.each sides (fn s m -> (
      x = s * 209.0;
      m = S.limbRibs "shade" 10.0 [(x, 0.0, -335.0, 35.0), (x, 34.0, 114.0, 163.0), (x, 7.0, 623.0, 121.0)] m;
      m = rod "gold" (x, 8.0, 510.0) (x, 8.0, 589.0) 138.0 139.0 m;
      rod "light" (x, 8.0, 586.0) (x, 8.0, 783.0) 108.0 8.0 m)) m;
  m.

crescent : F64 -> S.Sculpt .
crescent s =
  # The leading edge curves towards the nose. The tips rise off the chord.
  m = S.empty;
  sections = [(108.0, -605.0, 471.0, 41.0), (417.0, -377.0, 477.0, 77.0), (732.0, -276.0, 364.0, 91.0), (975.0, -410.0, 109.0, 114.0), (1043.0, -640.0, -296.0, 216.0), (984.0, -755.0, -748.0, 320.0)];
  skin = (fn mat start end_ dy m -> (
      levels = [];
      levels = S.each sections (fn (x, a, b, y) levels -> (
          z = a + (b - a) * start;
          far = a + (b - a) * end_;
          S.push [(s * x, y + dy, z), (s * x, y + dy + 44.0, (z + far) / 2.0), (s * x, y + dy, far), (s * x, y + dy - 48.0, (z + far) / 2.0)] levels)) levels;
      S.rings mat (if s > 0.0 then levels else L.reverse levels) m));
  m = skin "ivory" 0.0 1.0 0.0 m;
  m = skin "gold" 0.0 0.11 15.0 m;
  m = skin "shade" 0.64 0.89 39.0 m;
  skin "light" 0.71 0.77 76.0 m.

revelator : S.Sculpt .
revelator =
  m = S.empty;
  # Offset pleats cascade behind the mirrored visor.
  m = S.each (S.count 12.0) (fn i m -> (
      a = i * S.pi / 6.0;
      at = (fn r y -> (r * Num.cos a, y, 108.0 + r * Num.sin a));
      S.limb (if S.mod i 4.0 == 0.0 then "gold" else "ivory") [S.node (at 175.0 1117.0) 107.0, S.node (at 227.0 613.0) 99.0, S.node (at 402.0 (95.0 + 75.0 * S.mod i 3.0)) 122.0, S.node (at 484.0 60.0) 9.0] m)) m;
  m = S.pod "shade" 0.0 991.0 (-73.0) 332.0 298.0 232.0 m;
  m = S.pod "ivory" 0.0 1034.0 (-171.0) 239.0 277.0 109.0 m;
  m = S.pod "gold" 0.0 1310.0 0.0 226.0 76.0 223.0 m;
  m = S.pod "shade" 0.0 1491.0 (-43.0) 215.0 237.0 226.0 m;
  m = S.pod "light" 0.0 1518.0 (-191.0) 173.0 55.0 97.0 m;
  m = S.each sides (fn s m -> (
      m = armour (s * 310.0) 1130.0 0.0 173.0 145.0 166.0 m;
      m = rod "shade" (s * 317.0, 1060.0, 0.0) (s * 411.0, 740.0, -125.0) 107.0 71.0 m;
      m = rod "ivory" (s * 408.0, 745.0, -130.0) (s * 392.0, 920.0, -458.0) 103.0 51.0 m;
      m = S.pod "gold" (s * 392.0) 936.0 (-463.0) 86.0 38.0 87.0 m;
      m = S.each (S.span (-1.0) 2.0) (fn j m -> (
          rod "ivory" (s * 390.0 + j * 42.0, 928.0, -485.0) (s * 391.0 + j * 56.0, 984.0, -602.0) 19.0 8.0 m)) m;
      m)) m;
  m.

oracle : S.Sculpt .
oracle =
  m = S.empty;
  m = S.each sides (fn s m -> (
      m = rod "gold" (s * 392.0, -301.0, -464.0) (s * 392.0, -148.0, -464.0) 37.0 6.0 m;
      m = S.pod "light" (s * 392.0) (-152.0) (-464.0) 76.0 88.0 76.0 m;
      m = blade "ivory" (s * 255.0, 107.0, 143.0) (s * 566.0, 524.0, 231.0) 88.0 68.0 m;
      blade "shade" (s * 269.0, 106.0, 88.0) (s * 562.0, 526.0, 186.0) 45.0 37.0 m)) m;
  m = S.each (S.count 6.0) (fn i m -> (
      a = i * S.pi / 3.0;
      S.limb "light" (List.map (fn t -> (596.0 * Num.cos (a + t), 28.0, 596.0 * Num.sin (a + t), 18.0)) [0.0, 0.24, 0.48, 0.72, 0.96]) m)) m;
  m.

pylon : S.Sculpt .
pylon =
  m = S.empty;
  m = S.each [("shade", 724.0, 22.0, 126.0), ("ivory", 635.0, 137.0, 126.0), ("gold", 529.0, 260.0, 62.0), ("light", 357.0, 320.0, 49.0)] (fn (mat, r, y, h) m -> (
      P.disc mat r y (y + h) m)) m;
  m = S.each (S.count 3.0) (fn i m -> (
      a = i * 2.0 * S.pi / 3.0 + S.pi / 2.0;
      p = (fn r y -> (r * Num.cos a, y, r * Num.sin a));
      m = S.limb "ivory" [S.node (p 493.0 176.0) 159.0, S.node (p 635.0 694.0) 91.0, S.node (p 494.0 1220.0) 32.0] m;
      m = rod "gold" (p 543.0 1061.0) (p 421.0 1432.0) 58.0 3.0 m;
      rod "shade" (p 605.0 271.0) (p 729.0 727.0) 49.0 28.0 m)) m;
  m.

prism : S.Sculpt .
prism =
  m = S.empty;
  m = S.each [("gold", 0.0, 305.0), ("ivory", 57.0, 246.0), ("shade", -48.0, 244.0)] (fn (mat, y, r) m -> (
      P.disc mat r (y - 18.0) (y + 18.0) m)) m;
  m = S.limb "light" [(0.0, -399.0, 0.0, 2.0), (0.0, -68.0, 0.0, 214.0), (0.0, 91.0, 0.0, 189.0), (0.0, 474.0, 0.0, 1.0)] m;
  m = S.each (S.count 6.0) (fn i m -> (
      a = i * S.pi / 3.0;
      rod "gold" (263.0 * Num.cos a, 0.0, 263.0 * Num.sin a) (0.0, 489.0, 0.0) 17.0 6.0 m)) m;
  m.

processional : F64 -> S.Sculpt .
processional n =
  # The mantle, hair and boots stay on the body. Both hands and anything
  # they hold move together around the shoulder line at y=983.
  m = S.empty;
  hood = S.oneOf n [64.0, 67.0];
  m = S.each sides (fn s m -> (
      (x, z) = (s * 143.0, s * 117.0);
      m = rod "shade" (s * 90.0, 680.0, 0.0) (x, 105.0, z) 118.0 79.0 m;
      m = rod "ivory" (x, 395.0, z) (x, 94.0, z) 111.0 78.0 m;
      S.pod "gold" x 75.0 (z - 58.0) 106.0 78.0 165.0 m)) m;
  m = S.limbRibs "ivory" 10.0 [(0.0, 540.0, 0.0, 230.0), (0.0, 738.0, 0.0, 166.0), (0.0, 956.0, 0.0, 257.0), (0.0, 1085.0, 0.0, 131.0)] m;
  m = P.disc "gold" 204.0 655.0 719.0 m;
  m = armour 0.0 928.0 (-148.0) 189.0 126.0 115.0 m;
  # Alternate pleats, leaving the leading boot and the back of the cape split.
  m = S.each (S.span (-3.0) 4.0) (fn j m -> (
      a = j * 0.56;
      (x, z) = (Num.sin a, Num.cos a);
      r = (if hood then 477.0 else 321.0);
      S.limb (if j == 0.0 then "gold" else "ivory") [(147.0 * x, 687.0, 147.0 * z, 57.0), (r * x, (if hood then 184.0 else 348.0), r * z + 95.0, 142.0), ((r + 45.0) * x, (if hood then 80.0 else 211.0), r * z + 141.0, 10.0)] m)) m;
  m = S.each sides (fn s m -> (
      m = armour (s * 248.0) 994.0 0.0 158.0 117.0 161.0 m;
      m = if n == 66.0 or n == 64.0 then (
          m = S.each (S.count 3.0) (fn i m -> (
              x = s * (230.0 + i * 191.0);
              S.limb (if i == 2.0 then "light" else if n == 66.0 then "shade" else "ivory") [(s * 167.0, 1043.0, 89.0, 101.0), (x, 697.0, 442.0, 136.0), (x + s * 103.0, 384.0 + i * 96.0, 739.0 - i * 56.0, 7.0)] m)) m;
          m)
        else m;
      m = if n == 65.0 then (
          m = S.each (S.count 3.0) (fn i m -> (
              blade "ivory" (s * 170.0, 930.0 - i * 74.0, 0.0) (s * (533.0 - i * 59.0), 1138.0 - i * 93.0, 171.0) 112.0 109.0 m)) m;
          m)
        else m;
      m)) m;
  m = if hood then (
      m = S.pod "ivory" 0.0 1252.0 48.0 262.0 272.0 262.0 m;
      m = rod "ivory" (0.0, 1333.0, 102.0) (0.0, 1216.0, 482.0) 208.0 15.0 m;
      S.pod "gold" 0.0 1258.0 (-102.0) 228.0 233.0 149.0 m)
    else (
      m = S.each (S.span (-2.0) 3.0) (fn j m -> (
          x = j * 72.0;
          S.limb "shade" [(x, 1333.0, 2.0, 92.0), (x, 1220.0, 241.0, 93.0), (x * 2.0, 929.0, (if n == 66.0 then 427.0 else 314.0), 38.0)] m)) m;
      m = if n == 65.0 then (
          m = S.pod "gold" 0.0 1428.0 119.0 118.0 87.0 110.0 m;
          S.pod "shade" 0.0 1511.0 150.0 134.0 95.0 128.0 m)
        else m;
      m);
  m = S.pod "shade" 0.0 1251.0 (-94.0) 201.0 215.0 187.0 m;
  m = S.pod "light" 0.0 1264.0 (-237.0) 158.0 46.0 61.0 m;
  m = S.each sides (fn s m -> (
      rod "gold" (0.0, 1322.0, -278.0) (s * 194.0, 1398.0, -118.0) 28.0 16.0 m)) m;
  m.

regalia : F64 -> S.Sculpt .
regalia n =
  m = S.empty;
  hands = [(64.0, [(-506.0, -269.0, 66.0), (435.0, 74.0, -626.0)]), (65.0, [(93.0, -204.0, -414.0), (158.0, -58.0, -436.0)]), (66.0, [(-687.0, -101.0, -303.0), (363.0, -109.0, -370.0)]), (67.0, [(0.0, -221.0, -461.0), (0.0, 184.0, -461.0)])];
  m = S.each (L.zip sides (S.pick n hands)) (fn (s, p) m -> (
      elbow = (s * 391.0, (if s < 0.0 then -222.0 else -129.0), -139.0);
      m = rod "shade" (s * 237.0, 0.0, 0.0) elbow 110.0 82.0 m;
      m = rod "ivory" elbow p 112.0 69.0 m;
      cuff = S.both (fn a b -> (a + b * 4.0) / 5.0) elbow p;
      m = S.podAt "gold" cuff 98.0 93.0 98.0 m;
      S.podAt "ivory" p 81.0 85.0 94.0 m)) m;
  m = if n == 64.0 then (
      m = S.each (S.span (-2.0) 3.0) (fn i m -> (
          rod "gold" (435.0 + i * 23.0, 80.0, -667.0) (435.0 + i * 44.0, 155.0 - S.abs i * 16.0, -795.0) 24.0 12.0 m)) m;
      m = S.pod "light" 432.0 208.0 (-878.0) 121.0 121.0 121.0 m;
      m = S.each sides (fn s m -> (
          S.limb "light" [(435.0 + s * 59.0, 221.0, -876.0, 10.0), (435.0 + s * 217.0, 206.0, -731.0, 33.0), (435.0 + s * 148.0, 93.0, -486.0, 12.0)] m)) m;
      m)
    else if n == 65.0 then (
      m = rod "gold" (51.0, -309.0, -405.0) (245.0, 117.0, -466.0) 44.0 47.0 m;
      m = rod "gold" (-21.0, 139.0, -462.0) (460.0, -49.0, -462.0) 17.0 47.0 m;
      m = S.each sides (fn s m -> (
          S.limb "light" [(220.0, 48.0, -461.0, 37.0), (371.0 + s * 104.0, 377.0, -514.0, 69.0), (528.0 + s * 63.0, 647.0, -595.0, 47.0), (623.0, 830.0, -635.0, 2.0)] m)) m;
      S.pod "ivory" 226.0 51.0 (-477.0) 101.0 104.0 75.0 m)
    else if n == 66.0 then (
      # A shallow folded kite leaves the hand visible from the rear.
      # Tile-scale highlights run down the ridge and both swept shoulders.
      rim = [(0.0, 501.0), (-365.0, 312.0), (-297.0, -242.0), (0.0, -764.0), (297.0, -242.0), (365.0, 312.0)];
      panel = (fn mat r z m -> (
          face = (fn scale depth -> List.map (fn (x, y) -> (443.0 + x * scale, y * scale, z + depth + S.abs x * scale * 0.37)) rim);
          S.rings mat [face 0.0 (-11.0), face r 0.0, face r 44.0, face 0.0 52.0] m));
      m = panel "gold" 1.0 (-658.0) m;
      m = panel "ivory" 0.88 (-682.0) m;
      m = panel "shade" 0.65 (-705.0) m;
      m = rod "gold" (443.0, -670.0, -717.0) (443.0, 421.0, -717.0) 8.0 30.0 m;
      m = S.each sides (fn s m -> (
          m = rod "gold" (443.0, 39.0, -739.0) (443.0 + s * 304.0, 281.0, -588.0) 39.0 9.0 m;
          rod "ivory" (443.0, -128.0, -735.0) (443.0 + s * 176.0, 36.0, -659.0) 24.0 8.0 m)) m;
      m = S.pod "light" 443.0 33.0 (-763.0) 76.0 134.0 56.0 m;
      m = rod "gold" (363.0, -109.0, -370.0) (443.0, -86.0, -630.0) 47.0 71.0 m;
      S.pod "light" (-699.0) (-52.0) (-391.0) 84.0 78.0 87.0 m)
    else (
      m = S.each [-170.0, 150.0] (fn y m -> (
          P.discAt "gold" 204.0 (y - 32.0) (y + 32.0) 0.08 (-484.0) m)) m;
      m = S.each (S.count 4.0) (fn i m -> (
          a = i * S.pi / 2.0;
          (x, z) = (161.0 * Num.cos a, -484.0 + 161.0 * Num.sin a);
          rod "gold" (x, -164.0, z) (x, 145.0, z) 19.0 19.0 m)) m;
      m = S.pod "light" 0.0 (-10.0) (-484.0) 144.0 174.0 145.0 m;
      m = S.each sides (fn s m -> (
          rod "light" (0.0, -87.0, -517.0) (s * 114.0, 74.0, -585.0) 38.0 9.0 m)) m;
      m);
  m.

cohort : S.Sculpt .
cohort =
  # The Cohort glides with both arms trailing, unlike the striking Seraph.
  m = S.empty;
  m = S.limb "shade" [(0.0, 40.0, 490.0, 86.0), (0.0, 203.0, 120.0, 153.0), (0.0, 296.0, -165.0, 205.0)] m;
  m = armour 0.0 281.0 (-128.0) 244.0 217.0 237.0 m;
  m = S.pod "gold" 0.0 427.0 (-307.0) 167.0 156.0 134.0 m;
  m = S.pod "ivory" 0.0 517.0 (-411.0) 178.0 202.0 180.0 m;
  m = S.pod "shade" 0.0 550.0 (-547.0) 140.0 72.0 61.0 m;
  m = S.pod "light" 0.0 568.0 (-575.0) 116.0 26.0 34.0 m;
  m = S.each sides (fn s m -> (
      m = rod "ivory" (s * 71.0, 175.0, 105.0) (s * 104.0, -68.0, 622.0) 103.0 58.0 m;
      m = rod "gold" (s * 104.0, -68.0, 612.0) (s * 117.0, -106.0, 802.0) 61.0 4.0 m;
      m = armour (s * 230.0) 324.0 (-133.0) 108.0 133.0 143.0 m;
      m = rod "ivory" (s * 230.0, 322.0, -135.0) (s * 365.0, 88.0, 343.0) 79.0 52.0 m;
      rod "gold" (s * 365.0, 88.0, 343.0) (s * 403.0, 70.0, 475.0) 53.0 12.0 m)) m;
  m.

plumage : F64 -> S.Sculpt .
plumage s =
  m = S.empty;
  m = S.each (S.count 5.0) (fn j m -> (
      start = (s * 99.0, 12.0 - j * 18.0, -86.0 + j * 45.0);
      end_ = (s * (1008.0 - j * 104.0), 488.0 - j * 90.0, 96.0 + j * 154.0);
      m = blade "ivory" start end_ 104.0 125.0 m;
      m = if j == 0.0 then (
          m = blade "shade" (s * 107.0, 65.0, -139.0) (s * 956.0, 509.0, 14.0) 58.0 73.0 m;
          rod "gold" (s * 168.0, 123.0, -177.0) (s * 971.0, 528.0, 17.0) 37.0 6.0 m)
        else (
          blade "light" (s * 212.0, 97.0 - j * 22.0, -95.0 + 44.0 * j) (s * (774.0 - j * 89.0), 389.0 - j * 72.0, 65.0 + j * 129.0) 35.0 55.0 m);
      m)) m;
  m.

attendant : Bool -> S.Sculpt .
attendant guard =
  m = S.empty;
  # Flared cloth panels frame a polished closed helm or a deep cowl.
  m = S.each (S.count 10.0) (fn j m -> (
      a = j * S.pi / 5.0;
      (x, z) = (Num.cos a, Num.sin a);
      S.limb (if guard and z > 0.0 then "shade" else "ivory") [(x * 163.0, 984.0, z * 163.0, 104.0), (x * 230.0, 535.0, z * 218.0, 99.0), (x * 354.0, 124.0, z * 351.0 + 131.0, 133.0), (x * 427.0, 55.0, z * 414.0 + 146.0, 6.0)] m)) m;
  m = S.pod "shade" 0.0 947.0 0.0 294.0 337.0 252.0 m;
  m = armour 0.0 984.0 (-128.0) 237.0 238.0 125.0 m;
  m = S.each sides (fn s m -> (
      m = S.each (S.count 2.0) (fn j m -> (
          armour (s * (261.0 + 57.0 * j)) (1092.0 - 93.0 * j) 0.0 171.0 116.0 180.0 m)) m;
      m = rod "gold" (0.0, 654.0, -257.0) (s * 236.0, 708.0, -115.0) 23.0 18.0 m;
      m = if guard then (
          m = blade "shade" (s * 81.0, 1136.0, 16.0) (s * 568.0, 503.0, 537.0) 233.0 232.0 m;
          rod "gold" (s * 275.0, 1062.0, 24.0) (s * 543.0, 418.0, 504.0) 23.0 12.0 m)
        else m;
      m)) m;
  m = if guard then (
      m = S.pod "shade" 0.0 1290.0 0.0 193.0 209.0 190.0 m;
      m = S.pod "ivory" 0.0 1399.0 0.0 225.0 141.0 239.0 m;
      m = S.pod "gold" 0.0 1358.0 (-82.0) 217.0 48.0 202.0 m;
      m = S.pod "light" 0.0 1294.0 (-180.0) 142.0 24.0 38.0 m;
      rod "ivory" (0.0, 1504.0, 78.0) (0.0, 1379.0, -276.0) 46.0 16.0 m)
    else (
      m = S.pod "ivory" 0.0 1311.0 32.0 273.0 276.0 281.0 m;
      m = rod "ivory" (0.0, 1372.0, 88.0) (0.0, 1121.0, 483.0) 227.0 31.0 m;
      m = S.pod "gold" 0.0 1329.0 (-94.0) 228.0 239.0 174.0 m;
      m = S.pod "shade" 0.0 1304.0 (-149.0) 208.0 223.0 174.0 m;
      rod "light" (-96.0, 1351.0, -312.0) (74.0, 1416.0, -293.0) 24.0 6.0 m);
  m.

offering : Bool -> S.Sculpt .
offering guard =
  m = S.empty;
  m = S.each sides (fn s m -> (
      p = (if not guard then (s * 156.0, -62.0, -532.0) else if s == 1.0 then (508.0, 15.0, -244.0) else (-484.0, 130.0, -417.0));
      elbow = (s * 379.0, -171.0, -122.0);
      m = rod "shade" (s * 275.0, 0.0, 0.0) elbow 109.0 86.0 m;
      m = rod "ivory" elbow p 98.0 61.0 m;
      S.podAt "gold" p 83.0 71.0 78.0 m)) m;
  m = if guard then (
      m = rod "gold" (508.0, -956.0, -244.0) (508.0, 623.0, -244.0) 31.0 35.0 m;
      m = S.limb "gold" [(508.0, 528.0, -244.0, 17.0), (508.0, 694.0, -244.0, 126.0), (508.0, 972.0, -244.0, 2.0)] m;
      m = rod "light" (508.0, 616.0, -340.0) (508.0, 895.0, -284.0) 53.0 3.0 m;
      S.pod "light" (-512.0) 198.0 (-466.0) 82.0 84.0 81.0 m)
    else (
      m = P.discAt "gold" 239.0 (-54.0) (-13.0) 0.08 (-540.0) m;
      m = S.pod "light" 0.0 60.0 (-539.0) 181.0 111.0 154.0 m;
      m = S.each sides (fn s m -> (
          rod "gold" (s * 195.0, -15.0, -520.0) (0.0, 171.0, -521.0) 24.0 9.0 m)) m;
      m);
  m.

font : S.Sculpt .
font =
  m = S.empty;
  m = S.each [("shade", 677.0, 0.0, 129.0), ("gold", 606.0, 129.0, 57.0), ("ivory", 538.0, 186.0, 134.0), ("light", 441.0, 320.0, 49.0), ("shade", 363.0, 369.0, 146.0)] (fn (mat, r, y, h) m -> (
      P.disc mat r y (y + h) m)) m;
  m = S.each sides (fn s m -> (
      m = rod "ivory" (s * 506.0, 210.0, 144.0) (s * 506.0, 1430.0, 144.0) 86.0 65.0 m;
      rod "gold" (s * 506.0, 332.0, 66.0) (s * 506.0, 1421.0, 89.0) 27.0 23.0 m)) m;
  m = rod "gold" (-512.0, 1426.0, 143.0) (512.0, 1426.0, 143.0) 67.0 67.0 m;
  m = rod "ivory" (0.0, 1430.0, 173.0) (0.0, 1430.0, -304.0) 93.0 76.0 m;
  P.discAt "gold" 164.0 1325.0 1441.0 0.08 (-293.0) m.

effigy : S.Sculpt .
effigy =
  m = S.empty;
  m = S.pod "shade" 0.0 0.0 17.0 333.0 365.0 331.0 m;
  m = S.pod "ivory" 0.0 (-51.0) (-96.0) 294.0 307.0 286.0 m;
  m = S.each sides (fn s m -> (
      m = S.pod "gold" (s * 303.0) 9.0 (-42.0) 62.0 126.0 129.0 m;
      m = S.pod "light" (s * 342.0) 12.0 (-42.0) 33.0 76.0 81.0 m;
      m = rod "shade" (s * 36.0, -79.0, -372.0) (s * 218.0, -31.0, -292.0) 31.0 12.0 m;
      rod "gold" (0.0, 37.0, -387.0) (s * 184.0, 209.0, -236.0) 24.0 14.0 m)) m;
  m = rod "ivory" (0.0, -63.0, -382.0) (0.0, -160.0, -415.0) 38.0 17.0 m;
  rod "light" (0.0, 110.0, -359.0) (0.0, 467.0, -293.0) 22.0 12.0 m.

ministry : S.Sculpt .
ministry =
  m = S.empty;
  m = P.boxCut "shade" 0.0 0.0 833.0 689.0 23.0 174.0 0.12 142.0 m;
  m = S.each (S.count 3.0) (fn j m -> (
      P.box "ivory" 0.0 (-704.0 + j * 66.0) 397.0 87.0 17.0 (77.0 + j * 64.0) m)) m;
  # The ribs follow a barrel vault with the opening toward the opponent.
  m = S.each sides (fn s m -> (
      m = P.boxCut "ivory" (s * 559.0) 41.0 201.0 553.0 164.0 818.0 0.12 53.0 m;
      m = S.each [-496.0, -25.0, 471.0] (fn z m -> (
          S.limb "gold" [(s * 739.0, 181.0, z, 62.0), (s * 692.0, 821.0, z, 65.0), (s * 439.0, 1113.0, z, 57.0), (0.0, 1208.0, z, 51.0)] m)) m;
      m = window (s * 570.0) 311.0 (-531.0) 102.0 369.0 m;
      m = rod "gold" (s * 343.0, 704.0, -526.0) (s * 236.0, 939.0, -526.0) 39.0 33.0 m;
      rod "gold" (s * 236.0, 939.0, -526.0) (0.0, 1022.0, -526.0) 33.0 35.0 m)) m;
  m = P.box "shade" 0.0 200.0 376.0 223.0 154.0 893.0 m;
  m = S.pod "ivory" 0.0 764.0 9.0 727.0 444.0 634.0 m;
  m = P.boxCut "shade" 0.0 0.0 146.0 596.0 1109.0 1224.0 0.12 56.0 m;
  P.box "light" 0.0 0.0 59.0 488.0 1223.0 1245.0 m.

gate : S.Sculpt .
gate =
  m = S.empty;
  m = P.box "shade" 0.0 0.0 347.0 72.0 (-318.0) 304.0 m;
  m = S.each sides (fn s m -> (
      m = P.boxCut "ivory" (s * 174.0) 0.0 154.0 85.0 (-296.0) 282.0 0.12 28.0 m;
      rod "gold" (s * 26.0, -311.0, -97.0) (s * 26.0, 292.0, -97.0) 24.0 23.0 m)) m;
  S.pod "light" 0.0 0.0 (-95.0) 104.0 143.0 44.0 m.

conservatory : S.Sculpt .
conservatory =
  m = S.empty;
  m = S.each [("shade", 697.0, 0.0, 143.0), ("gold", 628.0, 143.0, 75.0), ("ivory", 548.0, 218.0, 86.0), ("shade", 477.0, 304.0, 146.0), ("ivory", 490.0, 699.0, 64.0), ("gold", 508.0, 1125.0, 73.0), ("light", 391.0, 1198.0, 33.0)] (fn (mat, r, y, h) m -> (
      P.disc mat r y (y + h) m)) m;
  m = S.each (S.count 6.0) (fn j m -> (
      a = (j + 0.5) * S.pi / 3.0;
      pt = (fn r y -> (r * Num.cos a, y, r * Num.sin a));
      m = S.limb "ivory" [S.node (pt 810.0 63.0) 95.0, S.node (pt 501.0 638.0) 77.0, S.node (pt 425.0 1196.0) 71.0] m;
      m = rod "gold" (pt 836.0 101.0) (pt 541.0 619.0) 28.0 20.0 m;
      m = S.each [395.0, 852.0] (fn y m -> (
          m = S.podAt "light" (pt 341.0 (y + 79.0)) 152.0 158.0 154.0 m;
          rod "gold" (pt 341.0 (y - 94.0)) (pt 341.0 (y + 14.0)) 27.0 27.0 m)) m;
      m)) m;
  m.

skylight : S.Sculpt .
skylight =
  m = S.empty;
  m = S.pod "shade" 0.0 0.0 0.0 418.0 144.0 414.0 m;
  m = P.disc "gold" 283.0 83.0 149.0 m;
  m = S.pod "light" 0.0 151.0 0.0 173.0 113.0 172.0 m;
  m = S.each (S.count 4.0) (fn j m -> (
      a = j * S.pi / 2.0;
      rod "ivory" (409.0 * Num.cos a, 22.0, 409.0 * Num.sin a) (205.0 * Num.cos a, 157.0, 205.0 * Num.sin a) 64.0 19.0 m)) m;
  m.

out = "models/units/hcp.fpr".

# Every model by mesh prefix, in the order the file lists them.
models = List.concat [
  [("hcp70", seraph), ("hcp71", dominion), ("hcp75", archangel), ("hcp77", throne),
   ("hcpNave", cathedral), ("hcpWheel", wheel), ("district3", sanctuary)],
  L.concatMap (fn (s, key) -> List.map (fn n -> ("hcp{S.int n}{key}", wing s (n == 70.0))) [70.0, 75.0]) [(-1.0, "L"), (1.0, "R")],
  [("hcp72", reckoning), ("hcpSight", sight), ("hcp73", interceptor),
   ("hcp73L", crescent (-1.0)), ("hcp73R", crescent 1.0), ("hcp74", revelator),
   ("hcpOracle", oracle), ("hcp76", pylon), ("hcpPrism", prism)],
  L.concatMap (fn n -> [("hcp{S.int n}", processional n), ("hcp{S.int n}Hands", regalia n)]) (S.span 64.0 68.0),
  [("hcp60", font), ("hcpEffigy", effigy), ("hcp61", ministry), ("hcpGate", gate),
   ("hcp62", attendant False), ("hcp62Hands", offering False),
   ("hcp63", conservatory), ("hcpSkylight", skylight),
   ("hcp68", cohort), ("hcp68L", plumage (-1.0)), ("hcp68R", plumage 1.0),
   ("hcp69", attendant True), ("hcp69Hands", offering True)]].

meshes = L.concatMap (fn (prefix, m) ->
    paints = if prefix == "district3" then ["trim", "metal", "light", "stripe"] else ["ivory", "gold", "shade", "light"];
    _ = S.check (S.hasExactly paints m) "{prefix} uses exactly its four paints";
    List.map (fn (paint, faces) -> ("{prefix}_{paint}", faces)) (S.groups m))
  models.

> writePath out (S.model "# Generated by scripts/bake-hcp.sol. Shared pivots for HCP armour and sanctuary." meshes).
