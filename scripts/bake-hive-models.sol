# Intent: bake the articulated Hiveform meshes into models/units/hiveform.fpr, as
# independently animated material groups. Coordinates are millitiles, nose toward -Z. The
# original roster is kept for comparisons and older previews. Run from the repository root:
#
#   sol scripts/bake-hive-models.sol
S = use "bake/sculpt".
L = use "std/list".

hunter : F64 -> S.Sculpt .
hunter card =
  m = S.empty;
  # Each body has its own pose. Only the pack formation is instanced.
  # Only the ravager, card 89, carries the extra plates; the flag is read in the leg loop.
  ravager = card == 89.0;
  (m, ravager) = if card == 85.0 then (
      m = S.pod "shell" 0.0 236.0 40.0 370.0 165.0 409.0 m;
      m = S.each (S.count 3.0) (fn n m -> (
          m = S.shield "bone" 0.0 (272.0 + n * 8.0) (-228.0 + 205.0 * n) (390.0 - 22.0 * n) 169.0 235.0 m;
          S.shield "shell" 0.0 (287.0 + n * 8.0) (-222.0 + 205.0 * n) (365.0 - 22.0 * n) 169.0 219.0 m)) m;
      m = S.shield "bone" 0.0 175.0 (-342.0) 210.0 155.0 199.0 m;
      (m, ravager))
    else if card == 86.0 then (
      m = S.pod "shell" 0.0 363.0 136.0 154.0 147.0 337.0 m;
      m = S.limb "shell" [(0.0, 370.0, -15.0, 136.0), (0.0, 525.0, -161.0, 116.0), (0.0, 826.0, -244.0, 85.0), (0.0, 985.0, -377.0, 80.0)] m;
      m = S.sail "bone" (0.0, 333.0, -110.0) (0.0, 949.0, -389.0) (0.0, 790.0, -526.0) (42.0, 649.0, -345.0) m;
      m = S.shield "shell" 0.0 971.0 (-413.0) 146.0 99.0 239.0 m;
      (m, ravager))
    else (
      ravager = card == 89.0;
      m = S.pod "bone" 0.0 460.0 25.0 165.0 144.0 335.0 m;
      m = S.each (S.count 3.0) (fn n m -> (
          m = S.shield "shell" 0.0 (490.0 + 40.0 * (2.0 - n)) (-166.0 + 178.0 * n) (222.0 - n * 19.0) 149.0 253.0 m;
          S.limb "bone" [(0.0, 594.0 - n * 23.0, -80.0 + 175.0 * n, 60.0), (0.0, 691.0 - n * 22.0, 73.0 + 175.0 * n, 36.0), (0.0, 713.0 - n * 21.0, 146.0 + 175.0 * n, 0.0)] m)) m;
      m = S.shield "shell" 0.0 438.0 (-355.0) 172.0 160.0 228.0 m;
      (m, ravager));
  m = S.each [(-1.0, "left"), (1.0, "right")] (fn (side, leg) m -> (
      pt = (fn x y z r -> (side * x, y, z, r));
      m = if not (card == 85.0) and card == 86.0 then (
          m = S.pod "light" (side * 117.0) 959.0 (-429.0) 91.0 73.0 112.0 m;
          m = S.limb "bone" [pt 67.0 1003.0 (-405.0) 30.0, pt 112.0 1100.0 (-240.0) 16.0, pt 150.0 1118.0 (-127.0) 0.0] m;
          m = S.limb "bone" [pt 75.0 928.0 (-470.0) 38.0, pt 82.0 895.0 (-593.0) 22.0, pt 71.0 850.0 (-612.0) 0.0] m;
          m = S.each (S.count 2.0) (fn n m -> (
              z = -142.0 + n * 367.0;
              S.limb leg [pt 97.0 392.0 z 55.0, pt 271.0 471.0 (z - 140.0) 42.0, pt 398.0 24.0 (z - 215.0) 16.0, pt 425.0 8.0 (z - 243.0) 0.0] m)) m;
          m)
        else (
          (m, eye) = if card == 85.0 then (
              m = S.limb "bone" [pt 128.0 280.0 (-396.0) 15.0, pt 217.0 501.0 (-514.0) 10.0, pt 336.0 591.0 (-650.0) 6.0, pt 444.0 566.0 (-735.0) 0.0] m;
              m = S.each (S.count 3.0) (fn n m -> (
                  z = -240.0 + 211.0 * n;
                  S.limb leg [pt 195.0 178.0 z 68.0, pt 357.0 207.0 z 56.0, pt 427.0 31.0 (z - 60.0) 29.0, pt 453.0 10.0 (z - 101.0) 0.0] m)) m;
              eye = (151.0, 252.0, -440.0);
              (m, eye))
            else (
              m = if ravager then (
                  # Paired back-swept cheek fins carry the skull silhouette into the shoulders.
                  m = S.sail "bone" (side * 52.0, 403.0, -532.0) (side * 281.0, 769.0, -130.0) (side * 139.0, 540.0, -173.0) (side * 178.0, 593.0, -322.0) m;
                  S.sail "shell" (side * 64.0, 439.0, -504.0) (side * 273.0, 749.0, -126.0) (side * 161.0, 565.0, -164.0) (side * 184.0, 599.0, -294.0) m)
                else m;
              m = S.each (S.count 3.0) (fn n m -> (
                  z = -227.0 + 195.0 * n;
                  m = if ravager and n == 0.0 then (
                      S.limb leg [pt 144.0 472.0 z 84.0, pt 334.0 635.0 (-416.0) 78.0, pt 464.0 423.0 (-572.0) 81.0, pt 459.0 211.0 (-645.0) 47.0, pt 333.0 64.0 (-680.0) 0.0] m)
                    else (
                      S.limb leg [pt 136.0 450.0 z 46.0, pt 307.0 558.0 (z + 93.0) 44.0, pt 483.0 125.0 (z - 60.0) 25.0, pt 532.0 12.0 (z - 106.0) 13.0, pt 551.0 35.0 (z - 148.0) 0.0] m);
                  m)) m;
              m = S.limb "bone" [pt 80.0 466.0 (-431.0) 38.0, pt 107.0 375.0 (-547.0) 29.0, pt 54.0 344.0 (-603.0) 0.0] m;
              eye = (103.0, 509.0, -460.0);
              (m, eye));
          S.pod "light" (side * S.xOf eye) (S.yOf eye) (S.zOf eye) 32.0 21.0 39.0 m);
      m)) m;
  m.

burrowers : S.Sculpt -> S.Sculpt .
burrowers m =
  # A foremost open spiral of cutters; two trailing worms break the bank at other angles.
  m = S.each [(35.0, -230.0, 535.0, 295.0, -0.5), (-460.0, 190.0, 490.0, 150.0, 0.52), (449.0, 320.0, 736.0, 168.0, 0.37)] (fn (x, z, h, r, lean) m -> (
      outer = S.empty;
      outer = S.each (S.count 6.0) (fn i outer -> (
          y = h * i / 6.0;
          outer = S.pod "shell" 0.0 y (60.0 - y * 0.37) (r * (0.7 + 0.05 * i)) (h * 0.21) r outer;
          outer = if S.mod i 2.0 == 0.0 then (
              S.shield "bone" 0.0 (y + 42.0) (110.0 - y * 0.37) (r * 0.82) 68.0 (r * 0.91) outer)
            else outer;
          outer)) outer;
      # The crown faces forward and up, its swept teeth surrounding a hollow mouth.
      outer = S.each (S.count 9.0) (fn j outer -> (
          a = 2.0 * S.pi * j / 9.0;
          tooth = (fn angle rad forward -> (
              (u, v) = (rad * Num.cos angle, rad * Num.sin angle);
              (u, h + 0.58 * v + 0.8 * forward, (-h) * 0.37 + 0.8 * v - 0.58 * forward)));
          S.sail "bone" (tooth a (r * 0.94) (-60.0)) (tooth (a + 0.55) (r * 0.35) 75.0) (tooth (a + 0.65) r (-55.0)) (tooth (a + 0.24) (r * 0.72) 72.0) outer)) outer;
      outer = S.pod "light" 0.0 (h + 18.0) ((-h) * 0.37 - 45.0) 38.0 23.0 29.0 outer;
      S.place outer x z 1.0 lean m)) m;
  m.

relay : S.Sculpt -> S.Sculpt .
relay m =
  # The illustration has one tall neural flower and two satellites on stilt roots.
  m = S.each [(0.0, -72.0, 880.0, 1.0), (-503.0, 215.0, 525.0, 0.55), (488.0, 260.0, 603.0, 0.6)] (fn (x, z, h, r) m -> (
      m = S.each (S.count 4.0) (fn j m -> (
          a = 2.0 * S.pi * j / 4.0 + 0.32;
          stalk = (fn rad y depth -> (x + rad * Num.cos a, y, z + rad * Num.sin a, depth));
          S.limb "shell" [stalk (272.0 * r) 9.0 14.0, stalk (178.0 * r) (h * 0.35) (67.0 * r), stalk (45.0 * r) (h * 0.67) (68.0 * r), stalk 9.0 h (34.0 * r)] m)) m;
      m = S.pod "light" x h z (101.0 * r) (150.0 * r) (93.0 * r) m;
      m = S.each (S.count 6.0) (fn j m -> (
          a = j * S.pi / 3.0;
          petal = (fn rad y offset -> (x + r * (rad * Num.cos a - offset * Num.sin a), h + y * r, z + r * (rad * Num.sin a + offset * Num.cos a)));
          m = S.sail "bone" (petal 29.0 (-132.0) 0.0) (petal 336.0 204.0 0.0) (petal 206.0 4.0 (-78.0)) (petal 157.0 31.0 71.0) m;
          m = S.sail "shell" (petal 48.0 (-108.0) 0.0) (petal 300.0 162.0 0.0) (petal 188.0 6.0 (-54.0)) (petal 153.0 45.0 55.0) m;
          m = S.limb "bone" [S.node (petal 92.0 41.0 0.0) (12.0 * r), S.node (petal 146.0 257.0 0.0) (9.0 * r), S.node (petal 111.0 344.0 0.0) (4.0 * r)] m;
          S.podAt "light" (petal 111.0 344.0 0.0) (14.0 * r) (15.0 * r) (14.0 * r) m)) m;
      m)) m;
  m.

structures : F64 -> S.Sculpt -> S.Sculpt .
structures card m =
  m = if card == 81.0 then (
      m = S.pod "light" 0.0 411.0 0.0 570.0 361.0 465.0 m;
      m = S.each (S.count 4.0) (fn i m -> (
          a = S.pi / 4.0 + i * S.pi / 2.0;
          node = (fn r y w -> (r * Num.cos a, y, r * Num.sin a, w));
          m = S.limb "shell" [node 795.0 16.0 46.0, node 556.0 129.0 145.0, node 523.0 463.0 117.0, node 346.0 668.0 86.0, node 68.0 745.0 32.0] m;
          m = S.limb "bone" [node 692.0 33.0 33.0, node 573.0 235.0 45.0, node 505.0 517.0 46.0, node 295.0 731.0 25.0, node 50.0 746.0 0.0] m;
          m = S.each [-0.26, 0.26] (fn bend m -> (
              S.limb "shell" [node 530.0 90.0 56.0, (675.0 * Num.cos (a + bend), 44.0, 675.0 * Num.sin (a + bend), 37.0), (875.0 * Num.cos (a + 2.0 * bend), 18.0, 875.0 * Num.sin (a + 2.0 * bend), 3.0)] m)) m;
          m)) m;
      S.shield "shell" 0.0 668.0 0.0 245.0 96.0 236.0 m)
    else if card == 82.0 then (
      m = S.each [-1.0, 1.0] (fn side m -> (
          m = S.limb "shell" [(side * 720.0, 10.0, 180.0, 98.0), (side * 382.0, 295.0, 120.0, 162.0), (side * 164.0, 660.0, 50.0, 146.0), (side * 120.0, 1020.0, 40.0, 85.0), (side * (if side < 0.0 then 80.0 else 228.0), 1460.0 + side * 100.0, 92.0, 0.0)] m;
          m = S.limb "bone" [(side * 628.0, 16.0, -190.0, 64.0), (side * 305.0, 331.0, -112.0, 77.0), (side * 110.0, 805.0, -72.0, 45.0), (side * 81.0, 1200.0, 6.0, 0.0)] m;
          m = S.each (S.count 3.0) (fn n m -> (
              y = 480.0 + n * 247.0;
              reach = 795.0 - 92.0 * n;
              root = (side * 95.0, y, 10.0);
              tip = (side * reach, y + 215.0, 260.0);
              m = S.sail "light" root tip (side * (reach - 55.0), y + 12.0, 65.0) (side * 390.0, y + 112.0, -97.0) m;
              S.limb "shell" [S.node root 38.0, (side * 389.0, y + 119.0, -95.0, 30.0), S.node tip 2.0] m)) m;
          m)) m;
      m)
    else if card == 83.0 then (
      m = S.pod "light" 0.0 258.0 0.0 292.0 242.0 310.0 m;
      m = S.each (S.count 4.0) (fn j m -> (
          a = S.pi / 4.0 + j * S.pi / 2.0;
          h = 626.0 + 147.0 * S.mod j 2.0;
          arm = (fn r y w -> (r * Num.cos a, y, r * Num.sin a, w));
          m = S.limb "shell" [arm 706.0 14.0 88.0, arm 515.0 162.0 141.0, arm 516.0 (h * 0.69) 103.0, arm 414.0 h 83.0] m;
          m = S.limb "bone" [arm 504.0 (h * 0.68) 88.0, arm 415.0 h 92.0, arm 267.0 (h + 72.0) 61.0, arm 175.0 (h - 50.0) 2.0] m;
          m = S.limb "bone" [arm 416.0 h 56.0, arm 376.0 (h + 160.0) 31.0, arm 323.0 (h + 200.0) 0.0] m;
          S.limb "light" [arm 178.0 (h - 45.0) 10.0, (32.0 * Num.cos (a + 0.8), 450.0, 32.0 * Num.sin (a + 0.8), 10.0), (190.0 * Num.cos (a + 2.8), 324.0, 190.0 * Num.sin (a + 2.8), 7.0)] m)) m;
      m)
    else (
      # Siphons, with fluted open mouths inclined toward the target.
      m = S.each [(0.0, -150.0, 1.0), (-431.0, 214.0, 0.6), (439.0, 266.0, 0.72)] (fn (x, z, k) m -> (
          organ = S.empty;
          organ = S.pod "bone" 0.0 175.0 105.0 301.0 171.0 365.0 organ;
          organ = S.limb "shell" [(0.0, 103.0, 193.0, 188.0), (0.0, 249.0, 36.0, 179.0), (0.0, 453.0, -95.0, 128.0), (0.0, 665.0, -174.0, 122.0)] organ;
          rings = [];
          rings = S.each [(108.0, 517.0), (131.0, 674.0), (215.0, 820.0), (230.0, 839.0), (145.0, 748.0), (71.0, 649.0)] (fn (radius, y) rings -> (
              S.push (List.map (fn a -> (radius * Num.cos (a * S.pi / 8.0), y + (if S.mod a 2.0 == 0.0 then 24.0 else -12.0) * radius / 230.0 - 0.54 * radius * Num.sin (a * S.pi / 8.0), (-y) * 0.4 + 85.0 - radius * Num.sin (a * S.pi / 8.0))) (S.count 16.0)) rings)) rings;
          organ = S.rings "bone" rings organ;
          organ = S.pod "light" 0.0 758.0 (-219.0) 137.0 35.0 116.0 organ;
          organ = S.each (S.count 8.0) (fn j organ -> (
              a = j * S.pi / 4.0;
              S.limb "shell" [(115.0 * Num.cos a, 534.0, -129.0 - 115.0 * Num.sin a, 19.0), (141.0 * Num.cos a, 689.0 - 40.0 * Num.sin a, -187.0 - 141.0 * Num.sin a, 14.0), (215.0 * Num.cos a, 859.0 - 118.0 * Num.sin a, -250.0 - 215.0 * Num.sin a, 4.0)] organ)) organ;
          organ = S.each [-1.0, 1.0] (fn side organ -> (
              S.limb "shell" [(side * 292.0, 18.0, 320.0, 33.0), (side * 239.0, 157.0, 235.0, 68.0), (side * 201.0, 270.0, 40.0, 36.0), (side * 113.0, 585.0, -129.0, 8.0)] organ)) organ;
          S.place organ x z k (x / 1600.0) m)) m;
      m);
  m.

flier : Bool -> S.Sculpt .
flier apex =
  m = S.empty;
  m = S.limb "shell" [(0.0, 334.0, -530.0, 32.0), (0.0, 401.0, -370.0, 127.0), (0.0, 405.0, -135.0, 166.0), (0.0, 362.0, 152.0, 100.0), (0.0, 354.0, 434.0, 63.0), (0.0, 400.0, 718.0, 33.0), (0.0, 481.0, (if apex then 981.0 else 768.0), 0.0)] m;
  m = S.shield "shell" 0.0 431.0 (-316.0) 157.0 119.0 238.0 m;
  m = S.each [(-1.0, "left"), (1.0, "right")] (fn (side, wing) m -> (
      m = S.pod "light" (side * 92.0) 415.0 (-431.0) 48.0 35.0 65.0 m;
      m = S.limb "bone" [(side * 88.0, 384.0, -423.0, 36.0), (side * 74.0, 296.0, -541.0, 19.0), (side * 42.0, 265.0, -556.0, 0.0)] m;
      m = S.limb "shell" [(side * 84.0, 340.0, 125.0, 65.0), (side * 243.0, 298.0, 317.0, 61.0), (side * 168.0, 167.0, -101.0, 26.0), (side * 97.0, 155.0, -222.0, 0.0)] m;
      m = S.each (S.count (if apex then 2.0 else 1.0)) (fn rear m -> (
          length = (if apex then 1121.0 else 889.0) - rear * 145.0;
          z = -155.0 + rear * 298.0;
          # Lens-shaped wing with a leading spar, a cambered membrane and cross veins.
          bands = [];
          bands = S.each [(0.0, 9.0), (0.24, 89.0), (0.56, 122.0), (0.79, 98.0), (1.0, 3.0)] (fn (t, width) bands -> (
              center = (side * (83.0 + length * t), 430.0 + 197.0 * t + 54.0 * Num.sin (S.pi * t), z + (-321.0 + rear * 816.0) * t);
              (x, y, cz) = center;
              S.push [(x, y, cz - width), (x, y + 26.0 * Num.sin (S.pi * t), cz), (x, y - 9.0, cz + width)] bands)) bands;
          m = S.each (L.zip bands (S.from 1.0 bands)) (fn (a, b) m -> (
              m = S.each (S.count 2.0) (fn j m -> (
                  S.sail wing (S.item a j) (S.item b j) (S.item b (j + 1.0)) (S.item a (j + 1.0)) m)) m;
              m)) m;
          m = S.each [0.0, 2.0] (fn j m -> (
              S.limb (wing + "Veins") (List.map (fn (i, b) -> S.node (S.item b j) (17.0 - i * 3.0)) (S.indexed bands)) m)) m;
          m = S.each (L.zip (S.slice 1.0 (-1.0) bands) (S.from 2.0 bands)) (fn (a, b) m -> (
              S.limb (wing + "Veins") [S.node (S.item a 0.0) 13.0, S.node (S.item b 1.0) 11.0, S.node (S.item a 2.0) 10.0] m)) m;
          m)) m;
      m)) m;
  m = S.each (S.count 3.0) (fn n m -> (
      S.shield "bone" 0.0 (462.0 - n * 24.0) (-95.0 + n * 128.0) (100.0 - n * 15.0) 68.0 126.0 m)) m;
  m.

siege : F64 -> S.Sculpt -> S.Sculpt .
siege card m =
  master = card == 94.0;
  height = (if master then 579.0 else 493.0);
  m = S.pod "shell" 0.0 height 54.0 (if master then 518.0 else 434.0) 306.0 650.0 m;
  m = S.each (S.count 3.0) (fn n m -> (
      z = -277.0 + n * 269.0;
      width = (if master then 590.0 else 489.0) - n * 43.0;
      m = S.shield "bone" 0.0 (height + 51.0 - n * 11.0) z width 264.0 304.0 m;
      m = S.shield "shell" 0.0 (height + 73.0 - n * 11.0) (z + 10.0) (width - 20.0) 259.0 288.0 m;
      # Pale trailing margins trace each overlapping plate above the dark dome.
      m = S.each [-1.0, 1.0] (fn side m -> (
          S.limb "bone" [(0.0, height + 328.0 - n * 11.0, z + 34.0, 11.0), (side * width * 0.45, height + 260.0 - n * 11.0, z + 72.0, 15.0), (side * width * 0.71, height + 161.0 - n * 11.0, z + 101.0, 18.0), (side * width * 0.92, height + 111.0 - n * 11.0, z + 125.0, 9.0)] m)) m;
      m)) m;
  m = S.shield "shell" 0.0 (height - 74.0) (-510.0) 272.0 202.0 265.0 m;
  m = S.each [(-1.0, "left"), (1.0, "right")] (fn (s, leg) m -> (
      m = S.pod "light" (s * 160.0) (height - 8.0) (-645.0) 47.0 29.0 50.0 m;
      m = S.each (S.count 3.0) (fn n m -> (
          z = -354.0 + n * 333.0;
          m = S.limb leg [(s * 278.0, height - 15.0, z, 103.0), (s * 493.0, height + 15.0, z - 61.0, 121.0), (s * 603.0, 172.0, z - 150.0, 91.0), (s * 632.0, 33.0, z - 216.0, 58.0)] m;
          m = S.shield leg (s * 501.0) height (z - 59.0) 142.0 126.0 168.0 m;
          # Inset rows run with the forearm; both animate on this side of the animal.
          m = S.each (S.count 2.0) (fn band m -> (
              S.limb leg [(s * 574.0, 305.0 - band * 89.0, z - 145.0, 81.0), (s * 610.0, 276.0 - band * 89.0, z - 159.0, 96.0), (s * 622.0, 259.0 - band * 89.0, z - 166.0, 84.0)] m)) m;
          m)) m;
      m = if master then (
          S.limb "bone" [(s * 165.0, 495.0, -574.0, 95.0), (s * 244.0, 357.0, -715.0, 81.0), (s * 203.0, 237.0, -822.0, 55.0), (s * 101.0, 199.0, -834.0, 22.0), (s * 65.0, 233.0, -793.0, 0.0)] m)
        else (
          m = S.limb leg [(s * 297.0, 475.0, -327.0, 141.0), (s * 492.0, 383.0, -518.0, 175.0), (s * 521.0, 185.0, -646.0, 188.0)] m;
          m = S.each (S.count 2.0) (fn i m -> (
              S.shield leg (s * 517.0) (223.0 + i * 127.0) (-598.0 + i * 84.0) 204.0 134.0 234.0 m)) m;
          m = S.each [-1.0, 0.0, 1.0] (fn j m -> (
              S.limb leg [(s * 514.0 + j * 93.0, 155.0, -661.0, 61.0), (s * 532.0 + j * 93.0, 63.0, -785.0, 44.0), (s * 529.0 + j * 93.0, 30.0, -860.0, 0.0)] m)) m;
          m);
      m)) m;
  m = if master then (
      m = S.each [-1.0, 1.0] (fn s m -> (
          S.limb "bone" [(s * 141.0, 580.0, -511.0, 23.0), (s * 308.0, 681.0, -625.0, 17.0), (s * 458.0, 644.0, -836.0, 6.0), (s * 502.0, 576.0, -897.0, 0.0)] m)) m;
      m)
    else (
      S.limb "bone" [(0.0, 491.0, -545.0, 116.0), (0.0, 615.0, -694.0, 89.0), (0.0, 902.0, -777.0, 42.0), (0.0, 1080.0, -730.0, 0.0)] m);
  m.

queen : S.Sculpt -> S.Sculpt .
queen m =
  m = S.pod "shell" 0.0 453.0 192.0 432.0 306.0 482.0 m;
  m = S.limb "shell" [(0.0, 397.0, 15.0, 185.0), (0.0, 657.0, -58.0, 128.0), (0.0, 903.0, -167.0, 94.0)] m;
  m = S.shield "bone" 0.0 914.0 (-210.0) 151.0 111.0 188.0 m;
  m = S.each [(-1.0, "left"), (1.0, "right")] (fn (s, leg) m -> (
      m = S.pod "light" (s * 93.0) 954.0 (-316.0) 26.0 19.0 28.0 m;
      m = S.each (S.count 3.0) (fn n m -> (
          z = -180.0 + n * 278.0;
          m = S.limb leg [(s * 264.0, 479.0, z, 88.0), (s * 456.0, 567.0, z + 52.0, 82.0), (s * 582.0, 207.0, z - 69.0, 40.0), (s * 661.0, 14.0, z - 111.0, 0.0)] m;
          m = S.pod "bone" (s * (248.0 + 24.0 * S.mod n 2.0)) (618.0 - n * 25.0) (z + 142.0) 128.0 145.0 154.0 m;
          m = S.pod "bone" (s * (365.0 + 12.0 * S.mod n 2.0)) (552.0 - n * 22.0) (z + 168.0) 90.0 101.0 99.0 m;
          S.shield "shell" (s * 218.0) (619.0 - n * 25.0) (z + 63.0) 108.0 99.0 138.0 m)) m;
      m = S.each (S.count 3.0) (fn j m -> (
          h = 1320.0 - j * 105.0;
          reach = 170.0 + j * 144.0;
          root = (s * 50.0, 906.0, -77.0);
          tip = (s * reach, h, -6.0 + j * 73.0);
          m = S.sail "shell" root tip (s * (reach + 113.0), h - 206.0, 30.0 + j * 73.0) (s * reach * 0.64, 1074.0, -144.0 + j * 40.0) m;
          S.limb "bone" [S.node root 20.0, (s * reach * 0.63, 1111.0, -116.0 + j * 40.0, 20.0), S.node tip 0.0] m)) m;
      m)) m;
  m = S.each [(-568.0, -337.0, 0.19), (467.0, -456.0, 0.16)] (fn (x, z, k) m -> (
      S.place (hunter 84.0) x z k (x / 720.0) m)) m;
  m.

sculpt : F64 -> S.Sculpt .
sculpt card =
  m = S.empty;
  m = if card == 80.0 then (
      # Asymmetric mud skirt and a continuous membrane drawn up around the mantle.
      m = S.each [("mud", [(1.0, 12.0), (0.95, 48.0), (0.55, 63.0), (0.0, 64.0)]), ("pool", [(0.94, 43.0), (0.83, 76.0), (0.72, 62.0), (0.56, 95.0), (0.38, 110.0), (0.0, 125.0)])] (fn (mat, profile) m -> (
          rings = [];
          rings = S.each profile (fn (radius, height) rings -> (
              ring = [];
              ring = S.each (S.count 32.0) (fn n ring -> (
                  a = 2.0 * S.pi * n / 32.0;
                  ripple = radius * (1.0 + 0.075 * Num.sin (3.0 * a) + 0.055 * Num.cos (5.0 * a));
                  S.push (910.0 * ripple * Num.cos a, height + 10.0 * radius * Num.sin (3.0 * a), -760.0 * ripple * Num.sin a) ring)) ring;
              S.push ring rings)) rings;
          S.rings mat rings m)) m;
      # Cross sections run from the broad salamander muzzle to a trailing ribbon.
      rings = [];
      rings = S.each [(-618.0, -54.0, 0.0, 12.0), (-570.0, -48.0, 218.0, 73.0), (-465.0, -40.0, 325.0, 130.0), (-270.0, -26.0, 320.0, 215.0), (-30.0, 5.0, 397.0, 356.0), (175.0, 59.0, 367.0, 320.0), (330.0, 112.0, 268.0, 220.0), (440.0, 170.0, 174.0, 112.0), (545.0, 222.0, 84.0, 53.0), (620.0, 253.0, 0.0, 10.0)] (fn (z, x, width, height) rings -> (
          S.push (List.concat [List.map (fn a -> (x + width * Num.cos (a * S.pi / 8.0), 85.0 + height * S.max 0.0 (Num.sin (a * S.pi / 8.0)), z)) (S.count 9.0), [(x - width, 50.0, z), (x + width, 50.0, z)]]) rings)) rings;
      m = S.rings "mantle" rings m;
      m = S.each [-1.0, 1.0] (fn side m -> (
          m = S.pod "eyes" (-40.0 + side * 226.0) 176.0 (-478.0) 59.0 32.0 43.0 m;
          m = S.pod "mark" (-40.0 + side * 226.0) 185.0 (-513.0) 31.0 8.0 9.0 m;
          m = S.each (S.count 3.0) (fn n m -> (
              z = 10.0 + 86.0 * n;
              S.limb "gills" [(29.0 + side * 145.0, 420.0 - n * 11.0, z, 6.0), (29.0 + side * 286.0, 339.0 - n * 9.0, z - 43.0, 26.0), (29.0 + side * 376.0, 230.0 - n * 6.0, z - 90.0, 24.0), (29.0 + side * 405.0, 107.0, z - 125.0, 3.0)] m)) m;
          m)) m;
      m = S.each [(-610.0, 50.0, -1.0, 365.0), (545.0, 320.0, 1.0, 285.0)] (fn (x, z, lean, h) m -> (
          m = S.limb "wood" [(x, 34.0, z, 78.0), (x + lean * 34.0, 148.0, z + 16.0, 53.0), (x + lean * 86.0, h, z + 44.0, 9.0)] m;
          S.limb "wood" [(x + lean * 38.0, 170.0, z + 18.0, 37.0), (x - lean * 38.0, 223.0, z - 31.0, 20.0), (x - lean * 61.0, h - 13.0, z - 48.0, 2.0)] m)) m;
      m)
    else if S.oneOf card [81.0, 82.0, 83.0, 91.0] then (
      structures card m)
    else if S.oneOf card [84.0, 85.0, 86.0, 89.0] then (
      poses = [(84.0, [(0.0, -260.0, 0.84, 0.05), (-445.0, 265.0, 0.42, -0.28), (415.0, 160.0, 0.52, 0.34), (-95.0, 520.0, 0.31, -0.15)]), (85.0, [(0.0, -200.0, 0.86, 0.0), (-550.0, 155.0, 0.65, -0.18), (545.0, 208.0, 0.63, 0.21)]), (86.0, [(120.0, -185.0, 0.95, 0.1), (-540.0, 220.0, 0.7, -0.34)]), (89.0, [(0.0, -220.0, 0.91, -0.05), (-432.0, 325.0, 0.55, -0.38), (428.0, 256.0, 0.58, 0.31)])];
      body = hunter card;
      m = S.each (S.pick card poses) (fn (x, z, size, yaw) m -> (
          S.place body x z size yaw m)) m;
      m)
    else if card == 87.0 then (
      burrowers m)
    else if card == 88.0 then (
      relay m)
    else if S.oneOf card [92.0, 95.0] then (
      m = if card == 95.0 then (
          flier True)
        else (
          flight = flier False;
          m = S.each [(20.0, -200.0, 0.71, 0.08), (-456.0, 202.0, 0.38, -0.2), (433.0, 290.0, 0.38, 0.24)] (fn (x, z, k, yaw) m -> (
              S.place flight x z k yaw m)) m;
          m);
      m)
    else if card == 93.0 then (
      queen m)
    else (
      siege card m);
  m.

heavy : F64 -> S.Sculpt .
heavy card =
  # Keep feet planted while the thorax breathes and the two weapons strike.
  # Mobile groups share the body origin so wear and animation stay in register.
  m = S.empty;
  (crusher, master) = (card == 90.0, card == 94.0);
  h = S.pick card [(90.0, 561.0), (94.0, 481.0), (96.0, 648.0)];
  sides = [(-1.0, "left"), (1.0, "right")];
  scute = (fn x y z w rise length shell rim m -> (
      # Expose a broad trailing edge even at the normal play camera.
      m = S.shield rim x y z w rise length m;
      S.shield shell x (y + 33.0) (z - 15.0) (w * 0.93) rise (length * 0.92) m));
  # Weight-bearing hindquarters with spurred toes. The low Roach Master
  # walks on six legs. The other two need space in front for their fists.
  m = S.each sides (fn (s, side) m -> (
      m = S.each (S.indexed (if master then [463.0, 40.0, -394.0] else [487.0, 116.0])) (fn (i, z) m -> (
          x = (if master then 699.0 else 545.0) - (if i == 0.0 then 64.0 else 0.0);
          m = S.limb "feet" [(s * 259.0, h, z, 145.0), (s * x, h - 50.0, z + 38.0, 157.0), (s * (x + 111.0), 157.0, z - 9.0, 93.0), (s * (x + 125.0), 27.0, z - 81.0, 49.0)] m;
          m = S.shield "feet" (s * x) (h - 61.0) z 168.0 223.0 246.0 m;
          m = S.each [-1.0, 1.0] (fn d m -> (
              S.limb "toes" [(s * (x + 110.0) + d * 46.0, 143.0, z - 56.0, 44.0), (s * (x + 136.0) + d * 56.0, 25.0, z - 182.0, 3.0)] m)) m;
          m)) m;
      m)) m;
  m = S.pod "hide" 0.0 h 62.0 (if master then 532.0 else 468.0) 324.0 669.0 m;
  m = S.pod "hide" 0.0 (h - 31.0) (-533.0) 267.0 212.0 267.0 m;
  m = S.each sides (fn (s, side) m -> (
      m = S.pod "glow" (s * 161.0) (h + 4.0) (-741.0) 65.0 41.0 44.0 m;
      S.limb "ivory" [(s * 94.0, h - 67.0, -711.0, 45.0), (s * 79.0, h - 195.0, -819.0, 5.0)] m)) m;
  m = scute 0.0 (h + 74.0) (-545.0) 313.0 145.0 314.0 "plate" "rim" m;
  m = if crusher then (
      # High forward horn, paired shoulders and heavy flat-ended gauntlets.
      m = S.each (S.count 3.0) (fn i m -> (
          scute 0.0 (h + 166.0 - i * 48.0) (44.0 + i * 237.0) (439.0 - i * 49.0) 177.0 344.0 "plate" "rim" m)) m;
      m = S.limbRibs "ivory" 8.0 [(0.0, 638.0, -521.0, 143.0), (0.0, 848.0, -702.0, 98.0), (0.0, 1140.0, -822.0, 2.0)] m;
      m = S.each sides (fn (s, side) m -> (
          m = scute (s * 407.0) (h + 89.0) (-99.0) 266.0 231.0 381.0 "plate" "rim" m;
          m = S.each (S.count 3.0) (fn i m -> (
              S.pod "glow" (s * (453.0 - i * 29.0)) (h + 97.0) (123.0 + i * 126.0) 54.0 53.0 81.0 m)) m;
          m = S.limbRibs side 8.0 [(s * 423.0, 642.0, -178.0, 181.0), (s * 687.0, 493.0, -321.0, 217.0), (s * 774.0, 278.0, -566.0, 218.0), (s * 779.0, 120.0, -635.0, 155.0)] m;
          m = S.each (S.count 2.0) (fn i m -> (
              m = S.shield (side + "Edge") (s * (688.0 + i * 66.0)) (443.0 - i * 142.0) (-369.0 - i * 158.0) 247.0 214.0 280.0 m;
              S.shield side (s * (688.0 + i * 66.0)) (481.0 - i * 142.0) (-354.0 - i * 158.0) 227.0 210.0 251.0 m)) m;
          m = S.each [-1.0, 0.0, 1.0] (fn d m -> (
              S.limb (side + "Edge") [(s * 775.0 + d * 114.0, 241.0, -704.0, 74.0), (s * 780.0 + d * 108.0, 92.0, -852.0 + S.abs d * 50.0, 29.0)] m)) m;
          m)) m;
      m)
    else if master then (
      # A broad scalloped mantle with acidic gills under the rim.
      m = scute 0.0 (h + 76.0) 63.0 860.0 265.0 795.0 "plate" "rim" m;
      m = S.each (S.count 3.0) (fn i m -> (
          scute 0.0 (h + 244.0 - i * 46.0) (-101.0 + i * 277.0) (559.0 - i * 60.0) 147.0 362.0 "plate" "rim" m)) m;
      m = S.each sides (fn (s, side) m -> (
          m = S.each (S.count 3.0) (fn i m -> (
              z = -236.0 + i * 305.0;
              m = scute (s * (501.0 - i * 28.0)) (h + 98.0) z 337.0 166.0 333.0 "plate" "rim" m;
              m = S.pod "glow" (s * (468.0 - i * 34.0)) (h + 207.0) (z - 104.0) 78.0 65.0 97.0 m;
              S.shield "chitin" (s * (646.0 - i * 28.0)) (h + 163.0) z 251.0 168.0 265.0 m)) m;
          m = S.limb "rim" [(s * 142.0, h + 101.0, -605.0, 34.0), (s * 271.0, h + 199.0, -798.0, 23.0), (s * 576.0, h + 239.0, -951.0, 16.0), (s * 763.0, h + 161.0, -963.0, 2.0)] m;
          m = S.pod side (s * 239.0) (h - 32.0) (-670.0) 128.0 126.0 127.0 m;
          S.limbRibs (side + "Edge") 9.0 [(s * 222.0, h - 21.0, -678.0, 93.0), (s * 327.0, h - 75.0, -807.0, 83.0), (s * 276.0, h - 135.0, -981.0, 60.0), (s * 81.0, h - 158.0, -1106.0, 2.0)] m)) m;
      m)
    else (
      # A broken obsidian ridge. Split rock faces expose luminous seams.
      m = S.each (S.count 3.0) (fn i m -> (
          scute 0.0 (h + 195.0 - i * 48.0) (10.0 + i * 246.0) (531.0 - i * 40.0) 201.0 381.0 "plate" "glow" m)) m;
      m = S.each sides (fn (s, side) m -> (
          m = S.each (S.count 3.0) (fn i m -> (
              (x, z) = (s * (308.0 + 58.0 * i), -105.0 + 245.0 * i);
              top = (if s < 0.0 then 1450.0 else 1208.0) - i * 152.0;
              m = S.limbRibs "rim" 5.0 [(x, 657.0, z, 164.0), (x + s * 110.0, 971.0 - i * 98.0, z + 70.0, 145.0), (x + s * 217.0, top, z + 188.0, 5.0)] m;
              m = S.limbRibs "plate" 5.0 [(x, 709.0, z - 66.0, 136.0), (x + s * 128.0, 993.0 - i * 92.0, z + 6.0, 118.0), (x + s * 217.0, top + 23.0, z + 188.0, 1.0)] m;
              S.limbRibs "glow" 5.0 [(x, 766.0, z - 193.0, 36.0), (x + s * 126.0, 1001.0 - i * 99.0, z - 114.0, 27.0), (x + s * 199.0, top - 25.0, z + 141.0, 2.0)] m)) m;
          m = S.limb "ivory" [(s * 221.0, 644.0, -581.0, 105.0), (s * 364.0, 812.0, -726.0, 85.0), (s * 433.0, 1050.0, -679.0, 4.0)] m;
          m = S.limbRibs side 8.0 [(s * 402.0, 684.0, -121.0, 201.0), (s * 744.0, 507.0, -294.0, 249.0), (s * 727.0, 263.0, -582.0, 189.0)] m;
          m = S.shield side (s * 679.0) 534.0 (-296.0) 315.0 301.0 408.0 m;
          m = S.each [-1.0, 0.0, 1.0] (fn i m -> (
              x = s * 725.0 + i * 134.0;
              S.limbRibs (side + "Edge") 7.0 [(x, 341.0, -560.0, 81.0), (x + i * 20.0, 245.0, -786.0, 75.0), (x + i * 37.0, 54.0, -932.0 + S.abs i * 81.0, 3.0)] m)) m;
          m)) m;
      m);
  # One tile is 2400 wide. Check the rest pose before any animation.
  _ = S.check (S.allWithin 1200.0 m) "the rest pose stays inside the 2400-wide tile";
  m.

matriarch : S.Sculpt .
matriarch =
  # A pale mask framed by a radial leaf ruff, with a brood on each flank.
  m = S.empty;
  m = S.pod "hide" 0.0 447.0 102.0 570.0 350.0 623.0 m;
  m = S.each (S.count 3.0) (fn i m -> (
      z = 308.0 - i * 247.0;
      m = S.shield "gold" 0.0 584.0 z (486.0 - i * 56.0) 237.0 395.0 m;
      S.shield "shell" 0.0 615.0 (z + 21.0) (450.0 - i * 56.0) 246.0 368.0 m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.each (S.indexed [-384.0, 84.0, 495.0]) (fn (i, z) m -> (
          x = (if i != 1.0 then 713.0 else 838.0);
          m = S.limb "legs" [(s * 274.0, 528.0, z, 106.0), (s * x, 621.0, z - 90.0, 116.0), (s * (x + 104.0), 285.0, z - 183.0, 65.0), (s * (x + 139.0), 22.0, z - 349.0, 4.0)] m;
          m = S.shield "gold" (s * x) 562.0 (z - 91.0) 156.0 154.0 229.0 m;
          m = S.shield "legs" (s * x) 589.0 (z - 85.0) 128.0 155.0 211.0 m;
          S.limb "gold" [(s * x, 688.0, z - 21.0, 51.0), (s * (x + 129.0), 829.0, z + 128.0, 1.0)] m)) m;
      m = S.each (S.count 5.0) (fn i m -> (
          z = -159.0 + 161.0 * i;
          x = 423.0 + S.trunc (75.0 * Num.sin (i * S.pi / 4.0));
          m = S.pod "pearl" (s * x) 680.0 z 110.0 133.0 113.0 m;
          S.pod "glow" (s * x) 796.0 z 44.0 28.0 49.0 m)) m;
      m = S.limb "gold" [(s * 160.0, 936.0, -363.0, 54.0), (s * 329.0, 1070.0, -438.0, 32.0), (s * 445.0, 1093.0, -598.0, 3.0)] m;
      S.limb "shell" [(s * 256.0, 508.0, -356.0, 85.0), (s * 411.0, 426.0, -604.0, 91.0), (s * 374.0, 283.0, -786.0, 55.0), (s * 298.0, 239.0, -945.0, 3.0)] m)) m;
  m = S.limb "hide" [(0.0, 469.0, -129.0, 232.0), (0.0, 787.0, -362.0, 172.0), (0.0, 1050.0, -460.0, 142.0)] m;
  m = S.pod "mask" 0.0 1000.0 (-502.0) 195.0 178.0 176.0 m;
  m = S.shield "mask" 0.0 967.0 (-586.0) 172.0 154.0 202.0 m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.pod "eyes" (s * 86.0) 1031.0 (-658.0) 44.0 27.0 36.0 m;
      S.limb "mask" [(s * 111.0, 1096.0, -492.0, 67.0), (s * 202.0, 1216.0, -428.0, 39.0), (s * 245.0, 1356.0, -339.0, 1.0)] m)) m;
  # The tilted fan exposes its inner surface to both battlefield cameras.
  m = S.each (S.span (-4.0) 5.0) (fn i m -> (
      a = i * 0.41;
      leaf = (fn r w -> (
          d = r * Num.cos a - w * Num.sin a;
          (r * Num.sin a + w * Num.cos a, 959.0 + d * 0.63, -318.0 + d * 0.74 + S.abs i * 26.0)));
      (base, tip) = (leaf 86.0 0.0, leaf (753.0 - S.abs i * 14.0) 0.0);
      edge = leaf 474.0 153.0;
      m = S.sail "fan" base (leaf 474.0 (-153.0)) tip (leaf 481.0 0.0) m;
      m = S.sail "fan" base edge tip (leaf 481.0 0.0) m;
      m = S.limb "ribs" [S.node base 26.0, S.node (leaf 487.0 0.0) 20.0, S.node tip 4.0] m;
      S.limb "ribs" [S.node edge 17.0, S.node tip 6.0] m)) m;
  m.

dragon : S.Sculpt .
dragon =
  # Wing roots and tail pivot about local zero at the thorax.
  m = S.empty;
  m = S.limb "hide" [(0.0, -35.0, -663.0, 3.0), (0.0, 0.0, -462.0, 144.0), (0.0, 5.0, -175.0, 189.0), (0.0, 0.0, 54.0, 114.0), (0.0, -24.0, 199.0, 72.0)] m;
  m = S.each (S.count 3.0) (fn i m -> (
      m = S.shield "gold" 0.0 58.0 (-393.0 + i * 159.0) 183.0 129.0 221.0 m;
      S.shield "shell" 0.0 77.0 (-372.0 + i * 159.0) 164.0 130.0 207.0 m)) m;
  m = S.each (S.count 6.0) (fn i m -> (
      (x, y, z) = (13.0 * i * i, -25.0 - i * 34.0, 90.0 + i * 141.0);
      m = S.limb "tail" [(x, y, z, 102.0 - 12.0 * i), (13.0 * S.sq (i + 1.0), y - 34.0, z + 148.0, 86.0 - 12.0 * i)] m;
      S.limb "rings" [(x, y, z, 104.0 - 12.0 * i), (x + 6.0 + i * 5.0, y - 8.0, z + 30.0, 105.0 - 12.0 * i)] m)) m;
  m = S.limb "rings" [(460.0, -225.0, 920.0, 34.0), (534.0, -155.0, 1027.0, 3.0)] m;
  m = S.each [(-1.0, "l"), (1.0, "r")] (fn (s, side) m -> (
      m = S.pod "glow" (s * 111.0) 32.0 (-494.0) 75.0 72.0 98.0 m;
      m = S.limb "gold" [(s * 103.0, 74.0, -358.0, 55.0), (s * 221.0, 221.0, -159.0, 28.0), (s * 268.0, 318.0, 18.0, 2.0)] m;
      m = S.limb "ivory" [(s * 85.0, -28.0, -523.0, 49.0), (s * 117.0, -119.0, -642.0, 28.0), (s * 60.0, -169.0, -701.0, 1.0)] m;
      m = S.each (S.count 3.0) (fn i m -> (
          z = -310.0 + i * 158.0;
          S.limb "hide" [(s * 88.0, 0.0, z, 49.0), (s * 255.0, -119.0, z + 88.0, 38.0), (s * 149.0, -277.0, z - 101.0, 22.0), (s * 164.0, -309.0, z - 148.0, 2.0)] m)) m;
      m = S.each [False, True] (fn rear m -> (
          wing = side + (if rear then "Back" else "Front");
          # Paired cambered surfaces, amber branching veins and an eyespot.
          point = (fn t w -> (s * (60.0 + (if rear then 993.0 else 1120.0) * t), 50.0 * t + 101.0 * Num.sin (t * S.pi) + w * 14.0, (if rear then 71.0 + 476.0 * t else -142.0 - 395.0 * t) + w * 208.0 * Num.pow (Num.sin (t * S.pi)) 0.68));
          levels = [0.0, 0.19, 0.38, 0.58, 0.77, 0.91, 1.0];
          m = S.each (L.zip levels (S.from 1.0 levels)) (fn (a, b) m -> (
              m = S.each [-1.0, 1.0] (fn w m -> (
                  mat = (if w < 0.0 then wing else wing + "Silk");
                  (p, q, r, t) = (point a w, point b w, point b 0.0, point a 0.0);
                  # Both faces remain visible at the top of a wing beat.
                  m = S.each [(p, q, r), (p, r, t)] (fn (c1, c2, c3) m -> (
                      if S.distinct c1 c2 c3 then S.add mat [(c1, c2, c3), (c3, c2, c1)] m else m)) m;
                  m)) m;
              m = if a > 0.0 then (
                  S.limb (wing + "Vein") [S.node (point a (-1.0)) 11.0, S.node (point b 0.0) 10.0, S.node (point a 1.0) 8.0] m)
                else m;
              m)) m;
          m = S.each [-1.0, 0.0, 1.0] (fn w m -> (
              S.limb (wing + "Vein") (List.map (fn t -> S.node (point t w) (21.0 - 14.0 * t)) levels) m)) m;
          (x, y, z) = point 0.74 0.21;
          m = S.pod (wing + "Vein") x y z 77.0 19.0 77.0 m;
          S.pod (wing + "Silk") x (y + 14.0) z 48.0 15.0 46.0 m)) m;
      m)) m;
  m.

battery : S.Sculpt .
battery =
  # Three trumpet mouths with a luminous throat and toothed lips.
  m = S.empty;
  m = S.pod "hide" 0.0 226.0 58.0 692.0 221.0 530.0 m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.each (S.indexed [-306.0, 47.0, 376.0]) (fn (i, z) m -> (
          x = (if i != 1.0 then 501.0 else 673.0);
          m = S.limb "hide" [(s * 247.0, 250.0, z, 142.0), (s * x, 365.0, z, 108.0), (s * (x + 229.0), 25.0, z - 138.0, 4.0)] m;
          m = S.shield "rim" (s * x) 322.0 z 164.0 135.0 237.0 m;
          S.shield "shell" (s * x) 351.0 (z + 24.0) 150.0 135.0 217.0 m)) m;
      m = S.pod "sac" (s * 248.0) 325.0 (-287.0) 247.0 259.0 304.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          S.limb "glow" [(s * (113.0 + i * 104.0), 382.0, -503.0, 28.0), (s * (129.0 + i * 106.0), 539.0, -322.0, 22.0), (s * (139.0 + i * 104.0), 409.0, -129.0, 4.0)] m)) m;
      m)) m;
  m = S.each [0.0, -1.0, 1.0] (fn s m -> (
      (x, y, z, k) = (if s != 0.0 then (s * 576.0, 876.0, 32.0, 0.66) else (0.0, 1100.0, -311.0, 1.0));
      m = S.limbRibs "shell" 10.0 [(s * 300.0, 228.0, 221.0, 225.0 * k), (x, 580.0, 193.0, 184.0 * k), (x, y - 116.0 * k, z + 138.0 * k, 182.0 * k), (x, y, z, 221.0 * k)] m;
      circle = (fn r h -> List.map (fn a -> (x + k * r * Num.cos a, y + k * (h * 0.79 - r * 0.61 * Num.sin a), z - k * (h * 0.61 + r * 0.79 * Num.sin a))) (List.map (fn i -> i * S.pi / 8.0) (S.count 16.0)));
      m = S.rings "rim" [circle 165.0 (-121.0), circle 314.0 29.0, circle 287.0 69.0] m;
      m = S.rings "shell" [circle 287.0 69.0, circle 182.0 12.0] m;
      m = S.rings "acid" [circle 182.0 12.0, circle 0.0 33.0] m;
      m = S.each (S.spanBy 0.0 16.0 2.0) (fn i m -> (
          S.limb "rim" [S.node (S.item (circle 166.0 (-140.0)) i) (36.0 * k), S.node (S.item (circle 293.0 44.0) i) (43.0 * k), S.node (S.item (circle 356.0 141.0) i) 2.0] m)) m;
      m)) m;
  m.

roots : F64 -> F64 -> S.Sculpt -> S.Sculpt .
roots count radius m =
  # A dark foot and tapering tendrils keep each structure on its tile.
  m = S.pod "soil" 0.0 60.0 0.0 radius 59.0 (radius * 0.85) m;
  m = S.each (S.count count) (fn i m -> (
      angle = 2.0 * S.pi * i / count;
      node = (fn r twist y w -> (r * Num.cos (angle + twist), y, r * Num.sin (angle + twist), w));
      m = S.limb "root" [node 164.0 0.0 314.0 116.0, node 461.0 0.14 178.0 104.0, node 708.0 0.0 105.0 63.0, node 928.0 (-0.18) 54.0 26.0, node 1024.0 (-0.27) 26.0 2.0] m;
      S.limb "vein" [node 305.0 0.085 366.0 20.0, node 471.0 0.14 276.0 26.0, node 701.0 0.0 167.0 16.0, node 923.0 (-0.18) 79.0 1.0] m)) m;
  m.

mire : S.Sculpt .
mire =
  # Retain the salamander's low unbroken back. Ripples and timber stay
  # independent of the body as it sinks into the bog after impact.
  m = S.empty;
  previous = sculpt 80.0;
  m = S.each ["mud", "pool", "mantle", "gills", "eyes", "mark"] (fn name m -> (
      S.add name (S.facesOf name previous) m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      (x, z) = (s * 628.0, 125.0 + s * 161.0);
      h = 612.0 - s * 99.0;
      m = S.limb "bark" [(x, 47.0, z, 119.0), (x + s * 42.0, 244.0, z, 83.0), (x + s * 136.0, 408.0, z + 49.0, 47.0), (x + s * 101.0, h, z + 74.0, 5.0)] m;
      m = S.limb "bark" [(x + s * 69.0, 281.0, z, 56.0), (x - s * 67.0, 420.0, z - 20.0, 28.0), (x - s * 153.0, h - 95.0, z - 84.0, 2.0)] m;
      m = S.limb "bark" [(x + s * 124.0, 389.0, z + 46.0, 34.0), (x + s * 237.0, h - 78.0, z + 84.0, 5.0)] m;
      m = S.each [-1.0, 1.0] (fn n m -> (
          S.limb "bark" [(x + s * 14.0, 216.0, z, 49.0), (x - s * 98.0, 92.0, z + 146.0 * n, 39.0), (x - s * 141.0, 58.0, z + 271.0 * n, 2.0)] m)) m;
      m = S.limb "moss" [(x - s * 108.0, h - 160.0, z - 49.0, 14.0), (x - s * 127.0, 269.0, z - 60.0, 9.0), (x - s * 151.0, 147.0, z - 52.0, 1.0)] m;
      # Crests follow the arch of the mantle, leaving the brow dark.
      m = S.limb "crest" [(s * 121.0 - 29.0, 269.0, -267.0, 3.0), (s * 141.0, 420.0, -10.0, 24.0), (s * 156.0 + 62.0, 383.0, 165.0, 21.0), (s * 97.0 + 114.0, 282.0, 324.0, 12.0), (154.0 + s * 80.0, 154.0, 450.0, 1.0)] m;
      m = S.limb "brow" [(-40.0 + s * 125.0, 181.0, -495.0, 8.0), (-41.0 + s * 238.0, 219.0, -463.0, 39.0), (s * 287.0, 189.0, -352.0, 6.0)] m;
      m = S.pod "eyes" (-40.0 + s * 227.0) 171.0 (-502.0) 70.0 30.0 30.0 m;
      m = S.pod "mark" (-40.0 + s * 224.0) 174.0 (-531.0) 10.0 23.0 6.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          r = 562.0 + 105.0 * j;
          S.limbRibs "wave" 5.0 (L.concatMap (fn i -> List.map (fn a -> S.node (s * r * Num.cos a, 99.0 - j * 7.0 + 8.0 * Num.sin (3.0 * a), r * 0.85 * Num.sin a) (if S.oneOf i (S.span 1.0 7.0) then 13.0 else 2.0)) [-2.08 + 0.36 * i + 0.42 * j]) (S.count 8.0)) m)) m;
      m)) m;
  m.

vat : S.Sculpt .
vat =
  m = S.empty;
  m = roots 10.0 711.0 m;
  m = S.pod "amber" 0.0 536.0 0.0 574.0 429.0 574.0 m;
  m = S.pod "heart" 0.0 562.0 0.0 548.0 361.0 546.0 m;
  # Arches pass over the reservoir, exposing windows on every side.
  m = S.each (S.count 6.0) (fn i m -> (
      a = (i + 0.5) * S.pi / 3.0;
      node = (fn r y w t -> (Num.cos (a + t) * r, y, Num.sin (a + t) * r, w));
      m = S.limbRibs "shell" 8.0 [node 794.0 51.0 108.0 0.0, node 670.0 425.0 153.0 0.0, node 517.0 772.0 150.0 0.0, node 244.0 944.0 110.0 0.0, node 32.0 983.0 62.0 0.0] m;
      m = S.limb "rim" [node 846.0 70.0 9.0 0.0, node 796.0 434.0 41.0 0.0, node 621.0 862.0 49.0 0.0, node 264.0 1032.0 37.0 0.0, node 71.0 1017.0 17.0 0.0] m;
      m = S.limb "rim" [node 546.0 775.0 62.0 0.0, node 697.0 908.0 4.0 0.0] m;
      S.limb "sap" [node 335.0 218.0 20.0 0.49, node 568.0 487.0 29.0 0.59, node 529.0 717.0 16.0 0.45, node 365.0 849.0 3.0 0.49] m)) m;
  m = S.shield "shell" 0.0 928.0 0.0 244.0 151.0 268.0 m;
  m = S.pod "sap" 0.0 1058.0 0.0 90.0 68.0 90.0 m;
  m.

mutator : S.Sculpt .
mutator =
  m = S.empty;
  m = roots 7.0 562.0 m;
  # Two unequal spires cradle a luminous cleft. Swept leaf blades unfurl
  # separately on either side, each with a continuous raised midrib.
  m = S.each [(-1.0, "west"), (1.0, "east")] (fn (s, wing) m -> (
      h = 1270.0 - s * 122.0;
      m = S.limbRibs "shell" 8.0 [(s * 389.0, 87.0, -121.0, 175.0), (s * 190.0, 571.0, -83.0, 154.0), (s * 125.0, h - 283.0, 19.0, 111.0), (s * 185.0, h, 186.0, 2.0)] m;
      m = S.limb "rim" [(s * 586.0, 86.0, -470.0, 9.0), (s * 311.0, 372.0, -329.0, 53.0), (s * 160.0, 674.0, -204.0, 37.0), (s * 170.0, h - 68.0, 105.0, 4.0)] m;
      m = S.each (S.count 3.0) (fn n m -> (
          length = 1046.0 - 151.0 * n;
          y = 374.0 + n * 228.0 - s * 48.0;
          z = -102.0 + n * 69.0;
          a = (s * 148.0, y, z);
          b = (s * length, y + 277.0, z + 296.0);
          mid = (s * length * 0.67, y + 71.0, z + 71.0);
          m = S.sail wing a (s * length * 0.58, y + 39.0, z - 198.0) b mid m;
          m = S.sail (wing + "Tip") a (s * length * 0.65, y + 148.0, z + 301.0) b mid m;
          m = S.limb (wing + "Rib") [S.node a 40.0, S.node mid 26.0, S.node b 4.0] m;
          S.limb (wing + "Rib") [S.node mid 15.0, (s * length * 0.58, y + 39.0, z - 198.0, 6.0)] m)) m;
      S.limb "shell" [(s * 139.0, 704.0, 21.0, 78.0), (s * 544.0, 422.0, 444.0, 86.0), (s * 597.0, 58.0, 623.0, 9.0)] m)) m;
  m = S.limbRibs "core" 9.0 [(0.0, 110.0, -41.0, 121.0), (0.0, 458.0, -194.0, 107.0), (0.0, 811.0, -69.0, 54.0), (0.0, 1078.0, 43.0, 1.0)] m;
  m.

splicer : S.Sculpt .
splicer =
  m = S.empty;
  m = roots 6.0 546.0 m;
  m = S.pod "embryo" 0.0 327.0 0.0 408.0 299.0 466.0 m;
  m = S.limb "core" [(0.0, 297.0, -451.0, 32.0), (-64.0, 559.0, -233.0, 46.0), (0.0, 633.0, 37.0, 41.0), (74.0, 546.0, 265.0, 37.0), (0.0, 262.0, 457.0, 5.0)] m;
  # Anchor each strand to a real hook. Move the whole loom together
  # so filament ends cannot detach during a pulse or a hit.
  tips = [];
  (m, tips) = S.each [-1.0, 1.0] (fn s (m, tips) -> (
      (m, tips) = S.each (S.indexed [-465.0, 0.0, 465.0]) (fn (n, z) (m, tips) -> (
          h = 564.0 + n * 186.0;
          x = 640.0 + 98.0 * S.mod n 2.0;
          m = S.limbRibs "claw" 8.0 [(s * 481.0, 62.0, z, 88.0), (s * x, h - 294.0, z + 63.0, 129.0), (s * (x - 71.0), h - 38.0, z + 92.0, 116.0), (s * 414.0, h + 74.0, z, 72.0)] m;
          tip = (s * 327.0, h, z - 64.0);
          m = S.limb "bone" [(s * (x + 74.0), h - 246.0, z + 74.0, 28.0), (s * (x - 65.0), h + 40.0, z + 96.0, 57.0), (s * 419.0, h + 98.0, z, 77.0), S.node tip 4.0] m;
          m = S.limb "bone" [(s * (x - 49.0), h + 24.0, z + 92.0, 48.0), (s * (x + 34.0), h + 163.0, z + 143.0, 3.0)] m;
          (m, S.push ((s, n), tip) tips))) (m, tips);
      (m, tips))) (m, tips);
  m = S.each [(0.0, 1.0), (1.0, 0.0), (0.0, 2.0), (2.0, 0.0), (1.0, 2.0), (2.0, 1.0)] (fn (a, b) m -> (
      (p, q) = (S.pickPair (-1.0, a) tips, S.pickPair (1.0, b) tips);
      S.limbRibs "thread" 5.0 [S.node p 11.0, (0.0, (S.yOf p + S.yOf q) / 2.0 - 42.0, (S.zOf p + S.zOf q) / 2.0, 15.0), S.node q 11.0] m)) m;
  m.

pack_animal : F64 -> S.Sculpt .
pack_animal card =
  # Bake one creature per species. Formation and gait belong to packPose.
  m = S.empty;
  sides = [(-1.0, "left"), (1.0, "right")];
  scale = (fn x y z w h d m -> (
      m = S.shield "trim" x y z w h d m;
      S.shield "plate" x (y + 27.0) (z + 18.0) (w * 0.88) h (d * 0.94) m));
  legs = (fn height rows span m -> (
      m = S.each sides (fn (s, side) m -> (
          m = S.each (S.indexed rows) (fn (i, z) m -> (
              x = span - i * 17.0;
              m = S.limb side [(s * 107.0, height, z, 69.0), (s * x, height + 84.0, z + 54.0, 64.0), (s * (x + 102.0), 117.0, z - 47.0, 39.0), (s * (x + 121.0), 22.0, z - 143.0, 5.0)] m;
              S.shield side (s * x) (height + 47.0) (z + 31.0) 86.0 96.0 144.0 m)) m;
          m)) m;
      m));
  m = if card == 84.0 then (
      # A small running lizard with a narrow beak and swept shoulder spurs.
      m = legs 359.0 [-144.0, 166.0] 306.0 m;
      m = S.pod "hide" 0.0 363.0 0.0 156.0 143.0 294.0 m;
      m = S.limb "hide" [(0.0, 356.0, 151.0, 125.0), (0.0, 288.0, 378.0, 65.0), (121.0, 334.0, 586.0, 4.0)] m;
      m = S.each (S.count 3.0) (fn i m -> (
          scale 0.0 (389.0 - i * 25.0) (-126.0 + 152.0 * i) (218.0 - i * 24.0) 176.0 241.0 m)) m;
      m = scale 0.0 348.0 (-282.0) 184.0 123.0 269.0 m;
      m = S.each sides (fn (s, side) m -> (
          m = S.limb "trim" [(s * 107.0, 469.0, -125.0, 74.0), (s * 227.0, 578.0, -18.0, 34.0), (s * 290.0, 628.0, 81.0, 1.0)] m;
          m = S.limb "glow" [(s * 92.0, 418.0, -420.0, 29.0), (s * 142.0, 431.0, -341.0, 42.0), (s * 173.0, 446.0, -255.0, 3.0)] m;
          m = S.limb "ivory" [(s * 95.0, 357.0, -366.0, 38.0), (s * 72.0, 280.0, -465.0, 26.0), (s * 28.0, 254.0, -510.0, 1.0)] m;
          S.limb "glow" [(s * 165.0, 384.0, 44.0, 39.0), (s * 128.0, 342.0, 221.0, 31.0)] m)) m;
      m)
    else if card == 85.0 then (
      # Broad overlapping copper shields and flexible antennae over a low jaw.
      m = legs 215.0 [-195.0, 47.0, 268.0] 382.0 m;
      m = S.pod "hide" 0.0 287.0 12.0 413.0 232.0 482.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          scale 0.0 (344.0 - i * 27.0) (-198.0 + i * 252.0) (515.0 - i * 42.0) 241.0 347.0 m)) m;
      m = scale 0.0 233.0 (-388.0) 253.0 175.0 231.0 m;
      m = S.each sides (fn (s, side) m -> (
          m = S.each [-140.0, 120.0, 335.0] (fn z m -> (
              m = S.shield "plate" (s * 338.0) 256.0 z 169.0 127.0 204.0 m;
              S.pod "glow" (s * 408.0) 278.0 (z - 88.0) 40.0 37.0 56.0 m)) m;
          m = S.limb "trim" [(s * 131.0, 322.0, -469.0, 32.0), (s * 262.0, 571.0, -595.0, 21.0), (s * 393.0, 607.0, -687.0, 13.0), (s * 477.0, 542.0, -715.0, 3.0)] m;
          m = S.pod "glow" (s * 143.0) 289.0 (-486.0) 58.0 38.0 56.0 m;
          S.limb "ivory" [(s * 147.0, 243.0, -458.0, 57.0), (s * 137.0, 186.0, -565.0, 42.0), (s * 44.0, 147.0, -624.0, 1.0)] m)) m;
      m)
    else if card == 86.0 then (
      # Twin acid sacs frame the mouth. The crest curls back above the spine.
      m = legs 399.0 [-81.0, 251.0] 328.0 m;
      m = S.pod "hide" 0.0 411.0 165.0 193.0 184.0 360.0 m;
      m = S.each (S.count 2.0) (fn i m -> (
          scale 0.0 (479.0 - i * 55.0) (98.0 + i * 223.0) (236.0 - i * 50.0) 165.0 247.0 m)) m;
      m = S.limb "plate" [(0.0, 418.0, 38.0, 164.0), (0.0, 707.0, -151.0, 130.0), (0.0, 1051.0, -276.0, 101.0), (0.0, 1136.0, -461.0, 131.0)] m;
      m = S.limb "ivory" [(0.0, 484.0, -87.0, 92.0), (0.0, 702.0, -286.0, 75.0), (0.0, 999.0, -391.0, 74.0)] m;
      m = scale 0.0 1120.0 (-389.0) 218.0 151.0 311.0 m;
      m = S.limb "hide" [(0.0, 1082.0, -426.0, 131.0), (0.0, 1060.0, -654.0, 84.0)] m;
      m = S.each sides (fn (s, side) m -> (
          m = S.sail "ivory" (s * 60.0, 496.0, -82.0) (s * 95.0, 1067.0, -401.0) (s * 212.0, 853.0, -153.0) (s * 151.0, 687.0, -119.0) m;
          m = S.pod "glow" (s * 163.0) 1038.0 (-419.0) 124.0 134.0 142.0 m;
          m = S.limb "trim" [(s * 82.0, 1212.0, -356.0, 49.0), (s * 176.0, 1324.0, -64.0, 28.0), (s * 232.0, 1360.0, 247.0, 16.0), (s * 266.0, 1288.0, 420.0, 2.0)] m;
          m = S.limb "ivory" [(s * 93.0, 1100.0, -581.0, 34.0), (s * 96.0, 983.0, -706.0, 2.0)] m;
          S.limb "trim" [(s * 116.0, 1128.0, -553.0, 27.0), (s * 207.0, 1144.0, -365.0, 35.0), (s * 273.0, 1197.0, -186.0, 1.0)] m)) m;
      S.pod "glow" 0.0 1060.0 (-654.0) 67.0 55.0 43.0 m)
    else (
      # Raised scythes have separate pivots from the braced hind legs.
      m = legs 429.0 [97.0, 304.0] 343.0 m;
      m = S.pod "hide" 0.0 509.0 46.0 232.0 203.0 367.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          scale 0.0 (555.0 - i * 45.0) (-143.0 + i * 228.0) (331.0 - i * 28.0) 217.0 329.0 m)) m;
      m = scale 0.0 453.0 (-363.0) 214.0 184.0 244.0 m;
      m = S.each sides (fn (s, side) m -> (
          m = S.each (S.count 3.0) (fn n m -> (
              z = n * 178.0 - 137.0;
              m = S.limb "trim" [(s * 172.0, 648.0 - n * 35.0, z, 76.0), (s * 313.0, 787.0 - n * 44.0, z + 98.0, 38.0), (s * 374.0, 814.0 - n * 44.0, z + 221.0, 1.0)] m;
              S.pod "glow" (s * 242.0) (559.0 - n * 33.0) z 43.0 40.0 76.0 m)) m;
          m = S.limb "ivory" [(s * 91.0, 439.0, -484.0, 39.0), (s * 62.0, 327.0, -584.0, 2.0)] m;
          m = S.pod "glow" (s * 117.0) 517.0 (-499.0) 54.0 32.0 55.0 m;
          m = S.limb (side + "Arm") [(s * 173.0, 456.0, -194.0, 119.0), (s * 429.0, 702.0, -271.0, 104.0), (s * 564.0, 584.0, -455.0, 94.0)] m;
          m = S.shield (side + "Arm") (s * 428.0) 603.0 (-304.0) 151.0 187.0 213.0 m;
          S.limbRibs (side + "Fang") 8.0 [(s * 526.0, 641.0, -413.0, 82.0), (s * 615.0, 510.0, -577.0, 98.0), (s * 573.0, 292.0, -737.0, 57.0), (s * 403.0, 91.0, -856.0, 1.0)] m)) m;
      m);
  m.

auger : S.Sculpt .
auger =
  # Centre the teeth on the roll axis so the throat can spin independently.
  m = S.empty;
  m = S.each (S.count 4.0) (fn j m -> (
      z = j * 218.0;
      r = 421.0 - j * 47.0;
      m = S.pod "hide" 0.0 ((-j) * j * 36.0) z r r 290.0 m;
      m = S.each (S.count 9.0) (fn i m -> (
          a = i * 2.0 * S.pi / 9.0 + j * 0.27;
          edge = (fn t d h -> (S.whole (d * Num.cos (a + t)), S.whole (d * Num.sin (a + t) - j * j * 36.0), z + h));
          m = S.sail "shell" (edge (-0.49) r (-108.0)) (edge 0.0 (r + 78.0) 241.0) (edge 0.49 r (-108.0)) (edge 0.0 (r + 87.0) (-30.0)) m;
          S.limb "lime" [S.node (edge (-0.31) (r + 16.0) (-100.0)) 12.0, S.node (edge 0.0 (r + 62.0) (-52.0)) 27.0, S.node (edge 0.31 (r + 16.0) (-100.0)) 4.0] m)) m;
      m)) m;
  m = S.pod "pit" 0.0 0.0 (-217.0) 332.0 332.0 100.0 m;
  m = S.each (S.count 12.0) (fn i m -> (
      a = i * S.pi / 6.0;
      fang = (fn t d h -> (S.whole (d * Num.cos (a + t)), S.whole (d * Num.sin (a + t)), h));
      m = S.each [("bronze", 490.0, -111.0), ("bone", 446.0, -238.0), ("rust", 252.0, -310.0)] (fn (mat, r, z) m -> (
          S.sail mat (fang (-0.34) r z) (fang 0.42 (S.trunc (r * 0.41)) (z - 177.0)) (fang 0.31 r z) (fang 0.12 (r + 19.0) (z - 90.0)) m)) m;
      m)) m;
  m.

beacon : S.Sculpt .
beacon =
  m = S.empty;
  m = S.each (S.count 8.0) (fn i m -> (
      a = i * S.pi / 4.0;
      pt = (fn t d h -> (S.whole (d * Num.cos (a + t)), h, S.whole (d * Num.sin (a + t))));
      m = S.limb "bark" [S.node (pt 0.0 667.0 14.0) 24.0, S.node (pt 0.2 413.0 305.0) 86.0, S.node (pt 0.61 134.0 534.0) 83.0, S.node (pt 1.0 250.0 907.0) 39.0] m;
      m = S.limb "sap" [S.node (pt 0.25 443.0 274.0) 6.0, S.node (pt 0.56 228.0 530.0) 21.0, S.node (pt 1.0 275.0 871.0) 9.0] m;
      h = (if S.mod i 2.0 != 0.0 then 1320.0 else 1105.0);
      m = S.each [("leaf", 725.0, h), ("silk", 628.0, h + 28.0)] (fn (mat, d, y) m -> (
          S.sail mat (pt (-0.63) 309.0 822.0) (pt 0.26 d y) (pt 0.63 309.0 822.0) (pt 0.05 185.0 (if mat == "leaf" then 840.0 else 996.0)) m)) m;
      m = S.limb "gold" [S.node (pt 0.0 115.0 840.0) 32.0, S.node (pt 0.04 437.0 1010.0) 26.0, S.node (pt 0.26 725.0 h) 2.0] m;
      m = S.limbRibs "thread" 4.0 [S.node (pt 0.1 78.0 1050.0) 11.0, S.node (pt 0.21 265.0 1362.0) 9.0, S.node (pt 0.35 470.0 1432.0) 7.0, S.node (pt 0.51 661.0 1391.0) 4.0] m;
      S.podAt "spark" (pt 0.51 661.0 1391.0) 32.0 33.0 32.0 m)) m;
  m = S.pod "heart" 0.0 1087.0 0.0 162.0 235.0 162.0 m;
  m = S.pod "spark" 0.0 1220.0 0.0 101.0 112.0 101.0 m;
  m.

# The centre of a wing facet in whole millitiles, raised 28 above the facet.
ridge : (F64, F64, F64) -> (F64, F64, F64) -> (F64, F64, F64) -> (F64, F64, F64) .
ridge a b root = case (a, b, root) of ((ax, ay, az), (bx, by, bz), (rx, ry, rz)) ->
  (S.whole ((ax + bx + rx) / 3.0), S.whole ((ay + by + ry) / 3.0) + 28.0, S.whole ((az + bz + rz) / 3.0)).

locust : S.Sculpt .
locust =
  m = S.empty;
  m = S.pod "hide" 0.0 0.0 0.0 206.0 179.0 511.0 m;
  m = S.each (S.count 4.0) (fn j m -> (
      m = S.shield "shell" 0.0 (56.0 - j * 14.0) (-306.0 + j * 215.0) (246.0 - j * 25.0) (198.0 - j * 13.0) (310.0 - j * 13.0) m;
      S.shield "trim" 0.0 (61.0 - j * 14.0) (-273.0 + j * 215.0) (250.0 - j * 25.0) (177.0 - j * 13.0) (300.0 - j * 13.0) m)) m;
  m = S.each [(-1.0, "left"), (1.0, "right")] (fn (s, key) m -> (
      m = S.pod "eye" (s * 141.0) 40.0 (-398.0) 72.0 89.0 119.0 m;
      m = S.limb "bone" [(s * 151.0, 3.0, -366.0, 57.0), (s * 118.0, -98.0, -509.0, 34.0), (s * 42.0, -124.0, -588.0, 2.0)] m;
      m = S.limb "trim" [(s * 83.0, 117.0, -424.0, 18.0), (s * 201.0, 277.0, -606.0, 11.0), (s * 368.0, 231.0, -815.0, 2.0)] m;
      m = S.limb "shell" [(s * 165.0, -12.0, 110.0, 64.0), (s * 303.0, -17.0, 473.0, 84.0), (s * 283.0, -232.0, 349.0, 36.0), (s * 170.0, -277.0, -126.0, 3.0)] m;
      m = S.each (S.count 3.0) (fn j m -> (
          S.limb "trim" [(s * 154.0, -86.0, j * 107.0, 17.0), (s * 219.0, -43.0, j * 107.0 + 111.0, 33.0), (s * 211.0, -119.0, j * 107.0 + 172.0, 2.0)] m)) m;
      # Facets meet along the wing spars. Keep the whole fan on one hinge.
      root = (s * 116.0, 93.0, -120.0);
      fan = List.map (fn (x, y, z) -> (s * x, y, z)) [(508.0, 99.0, -178.0), (970.0, 118.0, -122.0), (1136.0, 163.0, 30.0), (942.0, 122.0, 189.0), (631.0, 97.0, 262.0), (318.0, 84.0, 206.0)];
      m = S.each (S.indexed (L.zip fan (S.from 1.0 fan))) (fn (i, (a, b)) m -> (
          m = S.sail (key + (if S.oneOf i [1.0, 2.0] then "Sun" else "Amber")) root a b (ridge a b root) m;
          S.limbRibs (key + "Rim") 4.0 [S.node root 12.0, S.node a 6.0, S.node b 10.0] m)) m;
      m)) m;
  m.

out = "models/units/hiveform.fpr".

# A model that must rest inside its 2400-wide tile.
inside : String -> S.Sculpt -> (String, S.Sculpt) .
inside prefix m = _ = S.check (S.allWithin 1200.0 m) "{prefix} rests inside its tile"; (prefix, m).

# Every model by mesh prefix, in the order the file lists them. Preserve the original
# roster for comparisons and older previews.
roster = List.concat [
  List.map (fn i -> ("hive{S.int i}", sculpt i)) (S.span 80.0 96.0),
  List.map (fn i -> ("titan{S.int i}", heavy i)) [90.0, 94.0, 96.0],
  [inside "crown93" matriarch, inside "crown95" dragon, inside "crown91" battery],
  [inside "root80" mire, inside "root81" vat, inside "root82" mutator, inside "root83" splicer],
  List.map (fn card -> ("pack{S.int card}", pack_animal card)) [84.0, 85.0, 86.0, 89.0],
  [inside "wild87" auger, inside "wild88" beacon, inside "wild92" locust]].

meshes = L.concatMap (fn (prefix, m) -> List.map (fn (mat, faces) -> ("{prefix}_{mat}", faces)) (S.groups m)) roster.

> writePath out (S.model "# Generated by scripts/bake-hive-models.sol; independently animated material groups." meshes).
