# Intent: bake the human line infantry into models/units/line.fpr. Pivots are in the local
# space of each miniature: arms turn at 1010 and capes at 1150, and those heights are taken
# off the parts that turn there. Run from the repository root:
#
#   sol scripts/bake-line.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

sides = [-1.0, 1.0].

# Horizontal rings let the breastplate and helmet taper at different rates. A level is
# (height, half width, half depth, shift along z).
shell : String -> F64 -> F64 -> List (F64, F64, F64, F64) -> F64 -> S.Sculpt -> S.Sculpt .
shell colour x z levels n m =
  ring = (fn y w d shift -> List.map (fn i -> (x + w * Num.cos (i * 2.0 * S.pi / n), y, z + shift - d * Num.sin (i * 2.0 * S.pi / n))) (S.count n));
  flat = (fn (y, _, _, _) -> ring y 0.0 0.0 0.0);
  S.rings colour (List.concat [List.map flat (List.take 1 levels), List.map (fn (y, w, d, shift) -> ring y w d shift) levels, List.map flat (List.take 1 (L.reverse levels))]) m.

boots : Bool -> Bool -> S.Sculpt -> S.Sculpt .
boots heavy scout m =
  m = S.each sides (fn side m -> (
      (x, z) = (side * (if heavy then 225.0 else 194.0), side * (if scout then 143.0 else 94.0));
      m = P.boxCut "iron" x (z - 38.0) 126.0 185.0 8.0 139.0 0.16 47.0 m;
      m = P.boxCut "steel" x (z - 127.0) 119.0 92.0 72.0 167.0 0.23 33.0 m;
      m = S.limb "iron" [(x, 81.0, z, 93.0), (x, 421.0, z - 45.0, 112.0), (x * 0.6, 728.0, 0.0, 125.0)] m;
      m = shell "plate" x z [(143.0, 105.0, 100.0, 0.0), (301.0, 127.0, 132.0, -28.0), (344.0, 109.0, 110.0, -33.0)] 8.0 m;
      m = P.boxCut "plate" x (z - 137.0) 113.0 65.0 310.0 492.0 0.28 29.0 m;
      m = P.box "gold" x (z - 197.0) 63.0 10.0 394.0 414.0 m;
      m = shell "plate" (x * 0.85) (z * 0.6) [(470.0, 115.0, 118.0, 0.0), (675.0, 144.0, 161.0, 0.0)] 8.0 m;
      # Twin ammunition pouches sit proud of the side plates.
      m = S.each [-63.0, 63.0] (fn dz m -> (
          m = P.box "iron" (side * 323.0) dz 63.0 59.0 524.0 713.0 m;
          P.box "steel" (side * 334.0) dz 68.0 61.0 651.0 709.0 m)) m;
      m)) m;
  m = P.boxCut "iron" 0.0 0.0 268.0 202.0 617.0 791.0 0.12 66.0 m;
  P.box "gold" 0.0 (-201.0) 91.0 27.0 675.0 755.0 m.

helmet : F64 -> S.Sculpt -> S.Sculpt .
helmet card m =
  # The crown has a broad flat landing for the game's real faction relief.
  rep = card < 20.0;
  m = if rep then (
      m = shell "plate" 0.0 (-48.0) [(1220.0, 166.0, 165.0, 0.0), (1350.0, 243.0, 244.0, 0.0), (1480.0, 237.0, 239.0, 0.0), (1580.0, 161.0, 167.0, 0.0)] 16.0 m;
      m = P.boxCut "gold" 0.0 (-52.0) 114.0 159.0 1547.0 1586.0 0.05 30.0 m;
      m = P.boxCut "stripe" 0.0 (-52.0) 99.0 158.0 1555.0 1594.0 0.08 24.0 m;
      # Carry the enamel over the brow instead of stopping at the badge.
      m = P.plateShift "stripe" [(-86.0, -279.0), (86.0, -279.0), (92.0, -172.0), (-92.0, -172.0)] 1448.0 1581.0 0.08 (0.0, 66.0) m;
      m = S.each sides (fn s m -> (
          P.boxCut "plate" (s * 142.0) (-242.0) 45.0 63.0 1211.0 1345.0 0.25 18.0 m)) m;
      m = P.boxCut "iron" 0.0 (-253.0) 170.0 60.0 1254.0 1448.0 0.17 40.0 m;
      m = if card == 9.0 then (
          m = S.each sides (fn s m -> (
              m = S.limbRibs "gold" 10.0 [(91.0 * s, 1361.0, -264.0, 87.0), (91.0 * s, 1361.0, -336.0, 85.0), (91.0 * s, 1361.0, -350.0, 61.0)] m;
              S.pod "light" (91.0 * s) 1361.0 (-351.0) 57.0 49.0 23.0 m)) m;
          m)
        else (
          slit = (if card == 8.0 then 83.0 else 158.0);
          m = P.boxCut "steel" 0.0 (-301.0) (slit + 18.0) 24.0 1320.0 1427.0 0.15 13.0 m;
          P.box "light" 0.0 (-327.0) slit 10.0 1342.0 1408.0 m);
      m = P.boxCut "steel" 0.0 (-270.0) 88.0 57.0 1195.0 1301.0 0.3 22.0 m;
      m = S.each [-39.0, 0.0, 39.0] (fn x m -> (
          P.box "iron" x (-324.0) 9.0 8.0 1210.0 1255.0 m)) m;
      m)
    else (
      wedge = (fn mat w depth lo hi m -> P.plateBevel mat [(-w, 88.0), (-w, -167.0), (0.0, -depth), (w, -167.0), (w, 88.0), (w * 0.57, 166.0), ((-w) * 0.57, 166.0)] lo hi 0.14 m);
      m = wedge "iron" 213.0 289.0 1190.0 1398.0 m;
      m = if card == 26.0 then (
          m = P.box "light" 0.0 (-291.0) 181.0 29.0 1339.0 1395.0 m;
          P.box "steel" 0.0 (-291.0) 197.0 37.0 1394.0 1433.0 m)
        else (
          m = S.each sides (fn s m -> (
              S.limb "light" [(0.0, 1337.0, -301.0, 34.0), (s * 197.0, 1406.0, -183.0, 29.0)] m)) m;
          m);
      m = wedge "steel" 250.0 311.0 1414.0 1474.0 m;
      m = wedge "plate" 238.0 309.0 1450.0 1579.0 m;
      # Ironclad's armoured brow and side rails frame a low sensor strip.
      m = if card == 25.0 then (
          m = S.each sides (fn s m -> (
              P.boxCut "steel" (s * 182.0) (-15.0) 44.0 185.0 1518.0 1594.0 0.19 28.0 m)) m;
          P.boxCut "stripe" 0.0 (-198.0) 168.0 63.0 1414.0 1493.0 0.2 32.0 m)
        else m;
      m = if card == 28.0 then (
          P.plateShift "stripe" [(-94.0, -226.0), (0.0, -317.0), (94.0, -226.0), (0.0, -133.0)] 1452.0 1561.0 0.06 (0.0, 40.0) m)
        else m;
      m = P.plateBevel "stripe" [(-106.0, 117.0), (-105.0, -176.0), (0.0, -268.0), (105.0, -176.0), (106.0, 117.0)] 1557.0 1594.0 0.12 m;
      m = S.each sides (fn s m -> (
          P.boxCut "iron" (s * 158.0) (-179.0) 37.0 63.0 1229.0 1324.0 0.16 13.0 m)) m;
      m);
  m = S.each sides (fn s m -> (
      x = s * 229.0;
      m = P.boxCut "iron" x (-29.0) 45.0 102.0 1276.0 1427.0 0.17 29.0 m;
      m = P.box "gold" x (-55.0) 51.0 27.0 1320.0 1390.0 m;
      m = if card == 7.0 then (
          S.limb "steel" [(x, 1341.0, 21.0, 23.0), (s * 277.0, 1484.0, 132.0, 12.0)] m)
        else m;
      m)) m;
  m.

shoulder : F64 -> F64 -> S.Sculpt -> S.Sculpt .
shoulder card side m =
  # Rounded guards vs. raked overlapping chevrons, visible from either seat.
  m = if card < 20.0 then (
      radius = S.pick card [(7.0, 173.0), (8.0, 259.0), (9.0, 202.0)];
      radius = if card == 9.0 and side < 0.0 then (
          128.0)
        else radius;
      x = side * (305.0 + radius * 0.43);
      m = shell "gold" x 0.0 [(963.0, radius, 227.0, 0.0), (1022.0, radius + 11.0, 236.0, 0.0)] 12.0 m;
      m = shell "plate" x 0.0 [(1022.0, radius + 12.0, 236.0, 0.0), (1173.0, radius * 0.86, 207.0, 0.0), (1244.0, radius * 0.59, 153.0, 0.0)] 12.0 m;
      m = shell "stripe" x 0.0 [(1136.0, radius * 0.86, 202.0, 0.0), (1252.0, radius * 0.57, 130.0, 0.0)] 10.0 m;
      # A high contrast double band still reads from above on the round caps.
      m = S.each [-67.0, 67.0] (fn dz m -> (
          P.box "gold" x dz (radius * 0.43) 12.0 1249.0 1264.0 m)) m;
      m = if card == 8.0 then (
          P.box "gold" x 0.0 19.0 89.0 1242.0 1267.0 m)
        else m;
      m)
    else (
      steps = S.pick card [(25.0, 2.0), (28.0, 3.0), (26.0, 1.0)];
      m = S.each (S.count steps) (fn i m -> (
          x = 313.0 + (steps - i - 1.0) * 71.0;
          w = S.pick card [(25.0, 269.0), (28.0, 361.0), (26.0, 215.0)];
          outline = List.map (fn (a, b) -> (side * (x + a), b)) [(-60.0, -158.0), (w * 0.45, -247.0), (w, -114.0), (w + 12.0, (if card == 28.0 then 318.0 else 203.0)), (49.0, 149.0), (-60.0, 79.0)];
          y = 969.0 + i * 89.0 + (3.0 - steps) * 63.0;
          m = P.plateBevel (if i == 0.0 then "gold" else "iron") outline y (y + 40.0) 0.045 m;
          P.plateShift (if card != 25.0 then "stripe" else "plate") outline (y + 39.0) (y + 139.0) 0.17 ((-side) * 44.0, -16.0) m)) m;
      # The height of the last step, which the trim below sits on.
      y = 969.0 + (steps - 1.0) * 89.0 + (3.0 - steps) * 63.0;
      m = if card == 25.0 then (
          P.boxCut "stripe" (side * 427.0) 0.0 63.0 124.0 (y + 105.0) (y + 144.0) 0.08 26.0 m)
        else m;
      # Matching dagger chevrons on the outer plates.
      m = S.each [-48.0, 15.0] (fn z m -> (
          S.limb "gold" [(side * 365.0, y + 145.0, z, 12.0), (side * 457.0, y + 145.0, z - 55.0, 12.0), (side * 522.0, y + 145.0, z - 12.0, 10.0)] m)) m;
      m);
  m.

torso : F64 -> S.Sculpt -> S.Sculpt .
torso card m =
  m = shell "iron" 0.0 0.0 [(703.0, 237.0, 176.0, 0.0), (996.0, 339.0, 230.0, 0.0), (1200.0, 267.0, 202.0, 0.0)] 10.0 m;
  m = shell "plate" 0.0 (-18.0) [(782.0, 269.0, 203.0, 0.0), (1039.0, 378.0, 261.0, 0.0), (1146.0, 327.0, 232.0, 0.0)] 10.0 m;
  m = shell "gold" 0.0 0.0 [(1118.0, 324.0, 246.0, 0.0), (1168.0, 294.0, 233.0, 0.0)] 10.0 m;
  m = shell "iron" 0.0 0.0 [(1166.0, 298.0, 248.0, 0.0), (1226.0, 251.0, 206.0, 0.0)] 10.0 m;
  m = P.boxCut "stripe" 0.0 (-254.0) 88.0 39.0 939.0 1085.0 0.15 28.0 m;
  m = P.box "gold" 0.0 (-295.0) 24.0 12.0 964.0 1060.0 m;
  m = P.boxCut "iron" 0.0 268.0 225.0 89.0 733.0 1183.0 0.11 39.0 m;
  m = P.boxCut "stripe" 0.0 332.0 157.0 57.0 862.0 1151.0 0.14 19.0 m;
  m = S.each sides (fn s m -> (
      m = shoulder card s m;
      m = P.boxCut "steel" (s * 171.0) 295.0 45.0 87.0 740.0 1170.0 0.14 27.0 m;
      m = P.box "light" (s * 150.0) 368.0 31.0 9.0 1028.0 1118.0 m;
      S.limb "iron" [(s * 353.0, 1086.0, 0.0, 124.0), (s * 415.0, 842.0, -112.0, 113.0)] m)) m;
  m = helmet card m;
  m = if card == 9.0 then (
      # A raised monocular and a long radio aerial on the loaded side.
      m = S.limb "iron" [(392.0, 1092.0, 179.0, 84.0), (407.0, 1322.0, 181.0, 72.0)] m;
      m = S.limbRibs "plate" 10.0 [(402.0, 1315.0, 308.0, 0.0), (402.0, 1315.0, 307.0, 94.0), (402.0, 1315.0, 12.0, 119.0), (402.0, 1315.0, -60.0, 100.0)] m;
      m = S.pod "light" 402.0 1315.0 (-63.0) 73.0 73.0 38.0 m;
      S.limb "iron" [(156.0, 1090.0, 303.0, 23.0), (186.0, 1621.0, 359.0, 10.0)] m)
    else if card == 7.0 then (
      m = P.boxCut "plate" 0.0 330.0 170.0 85.0 778.0 1113.0 0.16 29.0 m;
      P.box "light" 0.0 414.0 95.0 11.0 949.0 996.0 m)
    else if card == 25.0 then (
      m = S.each sides (fn s m -> (
          m = shell "steel" (s * 246.0) 288.0 [(777.0, 84.0, 84.0, 0.0), (1243.0, 91.0, 91.0, 0.0), (1271.0, 77.0, 77.0, 0.0)] 8.0 m;
          shell "iron" (s * 246.0) 288.0 [(1272.0, 50.0, 50.0, 0.0), (1288.0, 50.0, 50.0, 0.0)] 8.0 m)) m;
      m)
    else m;
  m.

weapon : F64 -> S.Sculpt -> S.Sculpt .
weapon card m =
  # Arms and sights pivot about the firing line at y=1010.
  scout = S.oneOf card [9.0, 26.0];
  tip = (if scout then 1160.0 else if card == 29.0 then 758.0 else 865.0);
  m = S.each sides (fn s m -> (
      m = if s == -1.0 and S.oneOf card [8.0, 29.0] then (
          m)
        else (
          wrist = (if s == 1.0 then -376.0 else -576.0);
          m = S.limb "iron" [(s * 383.0, 864.0, -103.0, 103.0), (s * 248.0, 839.0, wrist + 58.0, 89.0), (s * 63.0, 920.0, wrist, 79.0)] m;
          m = S.limbRibs "plate" 8.0 [(s * 379.0, 857.0, -170.0, 110.0), (s * 224.0, 868.0, wrist + 37.0, 97.0), (s * 173.0, 890.0, wrist + 12.0, 91.0)] m;
          m = S.limb "gold" [(s * 207.0, 876.0, wrist + 29.0, 101.0), (s * 177.0, 884.0, wrist + 18.0, 96.0)] m;
          m = S.pod "iron" (s * 78.0) 922.0 wrist 81.0 85.0 70.0 m;
          m = if s == -1.0 and card == 7.0 then (
              P.box "light" (-247.0) (wrist + 85.0) 73.0 61.0 951.0 979.0 m)
            else m;
          m);
      m)) m;
  m = P.boxCut "iron" 0.0 (-421.0) 94.0 207.0 903.0 1092.0 0.16 38.0 m;
  m = P.boxCut "steel" 0.0 (-448.0) 103.0 162.0 981.0 1096.0 0.16 26.0 m;
  m = S.each sides (fn s m -> (
      P.box "light" (100.0 * s) (-451.0) 6.0 107.0 1007.0 1037.0 m)) m;
  m = P.box "iron" 0.0 (-396.0) 50.0 69.0 780.0 931.0 m;
  m = if scout then (
      m = S.limbRibs "steel" 10.0 [(0.0, 1158.0, -298.0, 0.0), (0.0, 1158.0, -300.0, 60.0), (0.0, 1158.0, -601.0, 65.0), (0.0, 1158.0, -693.0, 90.0), (0.0, 1158.0, -694.0, 0.0)] m;
      m = P.box "steel" 0.0 (-416.0) 32.0 61.0 1073.0 1159.0 m;
      S.pod "light" 0.0 1158.0 (-695.0) 64.0 65.0 16.0 m)
    else (
      P.box "iron" 0.0 (-419.0) 45.0 90.0 1096.0 1141.0 m);
  m = S.limbRibs "iron" 8.0 [(0.0, 1010.0, -526.0, 74.0), (0.0, 1010.0, (-tip) + 70.0, 46.0)] m;
  m = if card == 25.0 then (
      # Ironclad carries a broad, ribbed automatic cannon.
      m = S.each [-579.0, -647.0, -715.0] (fn z m -> (
          P.boxCut "plate" 0.0 z 144.0 30.0 898.0 1122.0 0.18 12.0 m)) m;
      m)
    else (
      P.boxCut "plate" 0.0 (-626.0) 81.0 94.0 951.0 1072.0 0.24 25.0 m);
  m = P.boxCut "steel" 0.0 ((-tip) + 69.0) 79.0 68.0 933.0 1087.0 0.11 18.0 m;
  P.box "iron" 0.0 (-tip) 48.0 5.0 966.0 1054.0 m.

mantle : F64 -> S.Sculpt -> S.Sculpt .
mantle card m =
  # Pleated cloth and angular vanes, double-sided to read from both seats.
  m = if card == 9.0 then (
      shell "cloth" 0.0 0.0 [(1060.0, 321.0, 287.0, 0.0), (1153.0, 375.0, 296.0, 0.0), (1244.0, 287.0, 270.0, 0.0)] 10.0 m)
    else m;
  m = if card == 8.0 then (
      P.plateBevel "cloth" [(-95.0, -274.0), (96.0, -274.0), (137.0, -196.0), (-102.0, -196.0)] 293.0 710.0 0.07 m)
    else (
      panels = [(7.0, [(1.0, 220.0, 431.0, 560.0, 200.0)]), (9.0, [(-1.0, 210.0, 728.0, 673.0, 231.0)]), (25.0, [(1.0, 116.0, 261.0, 470.0, 495.0)]), (26.0, [(-1.0, 201.0, 807.0, 649.0, 342.0), (1.0, 201.0, 807.0, 649.0, 342.0)]), (28.0, [(-1.0, 271.0, 749.0, 410.0, 564.0)])];
      m = S.each (S.pick card panels) (fn (side, start, end_, depth, width) m -> (
          seam = (fn i j -> (
              (t, u) = (i / 4.0, j / 6.0);
              flare = Num.pow t 1.45;
              pleat = S.mod j 2.0 * (0.25 + t) * 42.0;
              x = side * (start + (end_ - start) * flare + (u - 0.5) * width * (0.65 + t * 0.35));
              y = 1153.0 - t * (if card == 9.0 then 603.0 else if card == 28.0 then 719.0 else 841.0) - t * (if card == 26.0 then 208.0 * u else 74.0 * Num.cos (u * 6.0));
              z = 200.0 + (depth - 200.0) * t + pleat + Num.sin (t * S.pi) * 90.0;
              (x, y, z)));
          m = S.each (S.count 4.0) (fn i m -> (
              m = S.each (S.count 6.0) (fn j m -> (
                  (a, b, c, d) = (seam i j, seam i (j + 1.0), seam (i + 1.0) (j + 1.0), seam (i + 1.0) j);
                  S.add "cloth" [(a, b, c), (a, c, d), (a, c, b), (a, d, c)] m)) m;
              m = if card != 9.0 then (
                  S.limbRibs "edge" 4.0 [S.node (seam i 6.0) 15.0, S.node (seam (i + 1.0) 6.0) 15.0] m)
                else m;
              m)) m;
          m)) m;
      m);
  m.

barrier : S.Sculpt -> S.Sculpt .
barrier m =
  # A bowed translucent panel, brass rails and separately pulsed filaments.
  point = (fn t y -> (
      a = t * 1.77;
      (-76.0 - 682.0 * Num.sin a, y, 28.0 - 682.0 * Num.cos a)));
  last = point 0.0 534.0;
  (m, last) = S.each (S.count 12.0) (fn i (m, last) -> (
      strip = (fn j -> (
          t = j / 12.0;
          h = Num.sin (t * S.pi);
          (point t (178.0 - 66.0 * h), point t (1180.0 + 169.0 * h))));
      (a, b) = strip i;
      (c, d) = strip (i + 1.0);
      m = S.add "glass" [(a, b, c), (b, d, c), (a, c, b), (b, c, d)] m;
      m = S.each [(a, c), (b, d)] (fn (p, q) m -> (
          S.limb "gold" [S.node p 35.0, S.node q 35.0] m)) m;
      m = if S.oneOf i [0.0, 11.0] then (
          (p, q) = (if i == 0.0 then (a, b) else (c, d));
          S.limb "gold" [S.node p 32.0, S.node q 32.0] m)
        else m;
      m = if S.oneOf i [3.0, 6.0, 9.0] then (
          S.limbRibs "arc" 4.0 [S.node a 10.0, S.node b 10.0] m)
        else m;
      nxt = point ((i + 1.0) / 12.0) (482.0 + Num.pow (-1.0) i * 59.0 + Num.sin (i * 2.0) * 51.0);
      m = S.limbRibs "arc" 4.0 [S.node last 11.0, S.node nxt 11.0] m;
      m = if S.oneOf i [2.0, 7.0, 10.0] then (
          fork = point ((i + 0.37) / 12.0) 341.0;
          S.limbRibs "arc" 4.0 [S.node nxt 9.0, S.node fork 8.0, S.node (point (i / 12.0) 203.0) 2.0] m)
        else m;
      last = nxt;
      (m, last))) (m, last);
  S.limb "iron" [(-390.0, 896.0, -90.0, 105.0), (-463.0, 832.0, -443.0, 78.0)] m.

# Second formation. Keep one silhouette cue visible from the back of each
# miniature, where the player sees the unit for most of a match.
corps = [4.0, 5.0, 6.0, 24.0, 27.0, 29.0].

field_head : F64 -> S.Sculpt -> S.Sculpt .
field_head card m =
  m = if card == 27.0 then (
      m = helmet 25.0 m;
      m = S.each sides (fn s m -> (
          m = S.limbRibs "steel" 8.0 [(s * 117.0, 1260.0, -256.0, 67.0), (s * 127.0, 1260.0, -326.0, 68.0), (s * 127.0, 1260.0, -333.0, 0.0)] m;
          S.pod "iron" (s * 127.0) 1260.0 (-331.0) 46.0 46.0 13.0 m)) m;
      m)
    else (
      # Dark liner, cheeks and ear defenders below the overhanging brim.
      m = shell "iron" 0.0 (-46.0) [(1164.0, 113.0, 105.0, 0.0), (1240.0, 171.0, 163.0, 0.0), (1429.0, 202.0, 184.0, 0.0)] 10.0 m;
      m = shell "detail" 0.0 (-135.0) [(1168.0, 81.0, 87.0, 0.0), (1246.0, 144.0, 128.0, 0.0), (1413.0, 156.0, 134.0, 0.0)] 10.0 m;
      m = P.boxCut "iron" 0.0 (-252.0) 148.0 33.0 1326.0 1404.0 0.12 25.0 m;
      m = S.each sides (fn s m -> (
          m = P.boxCut "light" (s * 78.0) (-283.0) 55.0 10.0 1347.0 1375.0 0.15 6.0 m;
          m = P.boxCut "steel" (s * 197.0) (-19.0) 47.0 93.0 1248.0 1419.0 0.17 33.0 m;
          P.box "gold" (s * 235.0) (-22.0) 25.0 36.0 1302.0 1370.0 m)) m;
      m = if card == 29.0 then (
          # The high scarlet service cap projects past the visor like the
          # illustration. Its gold cord catches light above the black peak.
          m = shell "iron" 0.0 (-34.0) [(1385.0, 231.0, 208.0, 0.0), (1407.0, 282.0, 297.0, -79.0), (1439.0, 207.0, 188.0, 0.0)] 16.0 m;
          m = shell "stripe" 0.0 (-37.0) [(1427.0, 202.0, 192.0, 0.0), (1526.0, 238.0, 240.0, 0.0)] 16.0 m;
          m = shell "gold" 0.0 (-37.0) [(1447.0, 224.0, 209.0, 0.0), (1473.0, 228.0, 219.0, 0.0)] 16.0 m;
          m = shell "plate" 0.0 (-35.0) [(1503.0, 225.0, 215.0, 0.0), (1571.0, 317.0, 301.0, -32.0), (1594.0, 277.0, 273.0, -32.0)] 16.0 m;
          m = shell "gold" 0.0 (-67.0) [(1564.0, 316.0, 298.0, 0.0), (1574.0, 318.0, 303.0, 0.0)] 16.0 m;
          m = S.pod "gold" 0.0 1496.0 (-276.0) 61.0 72.0 25.0 m;
          S.pod "light" 0.0 1498.0 (-303.0) 29.0 42.0 11.0 m)
        else if card == 24.0 then (
          # Recruits have an exposed red cap band and a short armoured hood.
          m = shell "stripe" 0.0 (-19.0) [(1367.0, 214.0, 229.0, 0.0), (1451.0, 239.0, 254.0, 0.0)] 8.0 m;
          m = P.plateBevel "plate" [(-250.0, -112.0), (0.0, -316.0), (250.0, -112.0), (217.0, 169.0), (0.0, 235.0), (-217.0, 169.0)] 1427.0 1582.0 0.28 m;
          m = P.boxCut "stripe" 0.0 (-52.0) 99.0 127.0 1559.0 1594.0 0.12 15.0 m;
          m = S.each sides (fn s m -> (
              S.limb "gold" [(s * 181.0, 1451.0, -177.0, 16.0), (0.0, 1451.0, -311.0, 16.0)] m)) m;
          m)
        else (
          br = (if card == 5.0 then 324.0 else 275.0);
          m = shell "gold" 0.0 (-40.0) [(1382.0, br, br + 20.0, 0.0), (1403.0, br, br + 20.0, 0.0)] 16.0 m;
          m = shell "plate" 0.0 (-40.0) [(1403.0, br, br + 20.0, 0.0), (1455.0, 237.0, 239.0, 0.0), (1554.0, 191.0, 185.0, 0.0), (1594.0, 155.0, 154.0, 0.0)] 16.0 m;
          m = if card == 6.0 then (
              # Large medical star on the crown and matching back panel.
              m = S.each [0.0, S.pi / 3.0, (-S.pi) / 3.0] (fn a m -> (
                  S.limbRibs "mark" 6.0 [(-133.0 * Num.cos a, 1600.0, -39.0 - 133.0 * Num.sin a, 26.0), (133.0 * Num.cos a, 1600.0, -39.0 + 133.0 * Num.sin a, 26.0)] m)) m;
              m)
            else (
              P.boxCut "stripe" 0.0 (-52.0) 99.0 132.0 1574.0 1596.0 0.08 21.0 m);
          # Glasses pushed onto the helmet, with copper housings.
          m = S.each sides (fn s m -> (
              m = S.limbRibs "iron" 10.0 [(s * 89.0, 1496.0, -201.0, 84.0), (s * 89.0, 1496.0, -275.0, 78.0)] m;
              m = S.pod "gold" (s * 89.0) 1496.0 (-278.0) 68.0 66.0 29.0 m;
              S.pod (if card == 5.0 then "light" else "amber") (s * 89.0) 1496.0 (-303.0) 53.0 48.0 15.0 m)) m;
          m);
      m);
  m.

field_pack : F64 -> S.Sculpt -> S.Sculpt .
field_pack card m =
  m = P.boxCut "iron" 0.0 252.0 211.0 98.0 745.0 1156.0 0.1 39.0 m;
  m = if card == 6.0 then (
      m = P.boxCut "plate" 0.0 325.0 242.0 139.0 733.0 1195.0 0.11 50.0 m;
      m = S.each sides (fn s m -> (
          x = s * 296.0;
          m = shell "steel" x 304.0 [(747.0, 73.0, 73.0, 0.0), (800.0, 89.0, 89.0, 0.0), (1190.0, 89.0, 89.0, 0.0), (1223.0, 58.0, 58.0, 0.0)] 10.0 m;
          m = shell "light" x 304.0 [(840.0, 92.0, 92.0, 0.0), (1125.0, 92.0, 92.0, 0.0)] 10.0 m;
          shell "gold" x 304.0 [(1181.0, 90.0, 90.0, 0.0), (1205.0, 86.0, 86.0, 0.0)] 10.0 m)) m;
      m = S.each [0.0, S.pi / 3.0, (-S.pi) / 3.0] (fn a m -> (
          S.limb "mark" [(-161.0 * Num.cos a, 954.0 - 161.0 * Num.sin a, 467.0, 37.0), (161.0 * Num.cos a, 954.0 + 161.0 * Num.sin a, 467.0, 37.0)] m)) m;
      m)
    else if card == 5.0 then (
      # Coiled hose between the twin pump cylinders.
      m = S.each sides (fn s m -> (
          m = shell "gold" (s * 176.0) 332.0 [(634.0, 88.0, 88.0, 0.0), (710.0, 119.0, 119.0, 0.0), (1208.0, 119.0, 119.0, 0.0), (1246.0, 74.0, 74.0, 0.0)] 10.0 m;
          m = shell "stripe" (s * 176.0) 332.0 [(799.0, 122.0, 122.0, 0.0), (1134.0, 122.0, 122.0, 0.0)] 10.0 m;
          P.box "light" (s * 176.0) 451.0 25.0 9.0 853.0 1067.0 m)) m;
      m = S.each (S.count 3.0) (fn i m -> (
          S.limb "iron" [(-138.0, 778.0 + i * 75.0, 451.0, 34.0), (0.0, 778.0 + i * 75.0, 551.0, 36.0), (137.0, 778.0 + i * 75.0, 454.0, 34.0)] m)) m;
      m)
    else if S.oneOf card [4.0, 24.0] then (
      m = P.boxCut "kit" 0.0 351.0 246.0 121.0 759.0 1131.0 0.13 37.0 m;
      m = P.boxCut "stripe" 0.0 461.0 227.0 25.0 951.0 1089.0 0.1 18.0 m;
      # A crosswise bedroll and leather straps make the levy recognisable
      # even with the service cap hidden by a health label.
      m = if card == 24.0 then (
          m = S.limbRibs "kit" 10.0 [(-358.0, 1174.0, 341.0, 0.0), (-355.0, 1174.0, 341.0, 123.0), (355.0, 1174.0, 341.0, 123.0), (358.0, 1174.0, 341.0, 0.0)] m;
          m = S.each sides (fn s m -> (
              S.limbRibs "gold" 10.0 [(s * 238.0, 1174.0, 341.0, 129.0), (s * 277.0, 1174.0, 341.0, 129.0)] m)) m;
          m)
        else (
          m = S.limb "steel" [(186.0, 930.0, 345.0, 22.0), (263.0, 1651.0, 401.0, 11.0)] m;
          m = S.pod "light" 263.0 1651.0 401.0 22.0 29.0 22.0 m;
          P.box "light" 0.0 487.0 89.0 11.0 984.0 1023.0 m);
      m = S.each sides (fn s m -> (
          m = P.box "iron" (s * 147.0) 475.0 33.0 21.0 762.0 1110.0 m;
          P.box "gold" (s * 147.0) 492.0 38.0 12.0 905.0 957.0 m)) m;
      m)
    else if card == 27.0 then (
      m = S.each [-1.0, 0.0, 1.0] (fn i m -> (
          x = i * 214.0;
          m = shell "iron" x 353.0 [(727.0, 78.0, 78.0, 0.0), (806.0, 106.0, 106.0, 0.0), (1200.0, 106.0, 106.0, 0.0)] 10.0 m;
          m = shell "gold" x 353.0 [(1132.0, 110.0, 110.0, 0.0), (1257.0, 110.0, 110.0, 0.0), (1316.0, 64.0, 64.0, 0.0)] 10.0 m;
          m = shell "stripe" x 353.0 [(960.0, 108.0, 108.0, 0.0), (1037.0, 108.0, 108.0, 0.0)] 10.0 m;
          shell "light" x 353.0 [(1316.0, 39.0, 39.0, 0.0), (1330.0, 36.0, 36.0, 0.0)] 8.0 m)) m;
      m)
    else (
      # Standard pole is fixed to the officer, only the cloth follows wind.
      m = S.limbRibs "gold" 8.0 [(341.0, 650.0, 321.0, 27.0), (341.0, 1836.0, 321.0, 27.0), (341.0, 1950.0, 321.0, 0.0)] m;
      m = S.limbRibs "gold" 6.0 [(304.0, 1778.0, 321.0, 26.0), (874.0, 1778.0, 321.0, 26.0)] m;
      P.box "steel" 273.0 300.0 104.0 47.0 865.0 1108.0 m);
  m.

field_torso : F64 -> S.Sculpt -> S.Sculpt .
field_torso card m =
  rep = card < 20.0;
  tunic = (if rep then "kit" else "stripe");
  m = shell tunic 0.0 0.0 [(704.0, 271.0, 167.0, 0.0), (985.0, 330.0, 246.0, 0.0), (1156.0, 251.0, 175.0, 0.0)] 10.0 m;
  m = shell "plate" 0.0 (-57.0) [(777.0, 224.0, 147.0, 0.0), (1050.0, 316.0, 202.0, 0.0), (1113.0, 238.0, 156.0, 0.0)] 10.0 m;
  m = shell "gold" 0.0 (-52.0) [(1087.0, 291.0, 211.0, 0.0), (1121.0, 291.0, 211.0, 0.0)] 10.0 m;
  m = shell "stripe" 0.0 5.0 [(1114.0, 263.0, 211.0, 0.0), (1215.0, 293.0, 205.0, 0.0)] 10.0 m;
  m = S.each sides (fn s m -> (
      m = if card != 29.0 or s > 0.0 then (
          S.limb tunic [(s * 331.0, 1068.0, 0.0, 116.0), (s * 395.0, 827.0, -103.0, 118.0)] m)
        else m;
      m = S.limb "gold" [(s * 230.0, 1120.0, -111.0, 27.0), (s * 152.0, 911.0, -233.0, 21.0), (s * 156.0, 797.0, -146.0, 20.0)] m;
      m = if rep then (
          x = s * 369.0;
          m = shell "gold" x 0.0 [(965.0, 171.0, 199.0, 0.0), (1002.0, 181.0, 205.0, 0.0)] 10.0 m;
          m = shell "plate" x 0.0 [(1001.0, 181.0, 205.0, 0.0), (1147.0, 165.0, 188.0, 0.0), (1201.0, 93.0, 120.0, 0.0)] 10.0 m;
          m = if card == 6.0 then (
              m = P.box "mark" x 0.0 37.0 98.0 1193.0 1215.0 m;
              P.box "mark" x 0.0 88.0 31.0 1195.0 1218.0 m)
            else (
              m = shell "stripe" x 0.0 [(1174.0, 101.0, 131.0, 0.0), (1215.0, 81.0, 101.0, 0.0)] 10.0 m;
              P.box "gold" x 0.0 22.0 75.0 1205.0 1228.0 m);
          m)
        else if card == 24.0 then (
          m = shell "stripe" (s * 361.0) 0.0 [(944.0, 172.0, 185.0, 0.0), (1106.0, 159.0, 150.0, 0.0), (1170.0, 89.0, 117.0, 0.0)] 8.0 m;
          P.boxCut "gold" (s * 361.0) (-7.0) 56.0 104.0 1151.0 1184.0 0.12 18.0 m)
        else (
          shoulder 26.0 s m);
      m)) m;
  m = if card == 27.0 then (
      # Oversize brass rounds wrap over the shoulder, visible from above.
      m = S.each (S.count 6.0) (fn i m -> (
          x = -427.0 + i * 131.0;
          y = 1250.0 - i * 83.0;
          z = (if i == 0.0 then -146.0 else -303.0);
          m = S.pod "gold" x y z 82.0 86.0 91.0 m;
          shell "steel" x z [(y + 54.0, 51.0, 51.0, 0.0), (y + 101.0, 38.0, 38.0, 0.0)] 8.0 m)) m;
      m)
    else if card == 29.0 then (
      # White-gloved signal arm stays free of the sidearm when it kicks.
      m = S.limbRibs "plate" 8.0 [(-342.0, 1103.0, -41.0, 105.0), (-585.0, 1091.0, -190.0, 100.0), (-737.0, 1309.0, -290.0, 78.0)] m;
      m = S.limb "gold" [(-694.0, 1230.0, -257.0, 97.0), (-740.0, 1300.0, -288.0, 97.0)] m;
      m = S.limbRibs "glove" 8.0 [(-736.0, 1306.0, -284.0, 76.0), (-820.0, 1439.0, -349.0, 88.0), (-878.0, 1547.0, -372.0, 46.0), (-887.0, 1558.0, -382.0, 0.0)] m;
      S.limb "glove" [(-809.0, 1419.0, -341.0, 42.0), (-750.0, 1481.0, -382.0, 23.0)] m)
    else (
      m = P.box "stripe" 0.0 (-232.0) 80.0 27.0 916.0 1061.0 m;
      P.box "gold" 0.0 (-257.0) 24.0 12.0 944.0 1064.0 m);
  m = field_head card m;
  field_pack card m.

field_equipment : F64 -> S.Sculpt -> S.Sculpt .
field_equipment card m =
  m = if card == 6.0 then (
      # Scanner with a raised ECG trace. One hand carries the console,
      # the other holds the probe. Triage tilts the whole assembly.
      m = S.each sides (fn s m -> (
          m = S.limb "iron" [(s * 381.0, 859.0, -105.0, 94.0), (s * 316.0, 892.0, -374.0, 108.0), (s * 202.0, 969.0, -490.0, 78.0)] m;
          m = S.limb "plate" [(s * 380.0, 866.0, -149.0, 111.0), (s * 311.0, 900.0, -364.0, 99.0)] m;
          S.limb "gold" [(s * 313.0, 918.0, -347.0, 98.0), (s * 286.0, 930.0, -391.0, 88.0)] m)) m;
      m = P.boxCut "steel" 0.0 (-511.0) 300.0 173.0 874.0 970.0 0.09 45.0 m;
      m = P.boxCut "plate" 0.0 (-514.0) 316.0 182.0 944.0 1018.0 0.06 31.0 m;
      m = P.boxCut "iron" 0.0 (-512.0) 265.0 145.0 1010.0 1037.0 0.09 19.0 m;
      trace = [(-211.0, 0.0), (-117.0, 0.0), (-60.0, 80.0), (0.0, -90.0), (54.0, 52.0), (92.0, 0.0), (213.0, 0.0)];
      m = S.each (L.zip trace (S.from 1.0 trace)) (fn ((a, b), (c, d)) m -> (
          S.limb "light" [(a, 1045.0, -512.0 + b, 15.0), (c, 1045.0, -512.0 + d, 15.0)] m)) m;
      m = P.box "light" 0.0 (-692.0) 159.0 12.0 962.0 995.0 m;
      m = S.limb "steel" [(313.0, 959.0, -412.0, 50.0), (318.0, 1121.0, -518.0, 48.0)] m;
      S.pod "light" 318.0 1123.0 (-520.0) 36.0 44.0 38.0 m)
    else (
      m = weapon card m;
      m = if card == 4.0 then (
          # Paired curved ivory ribs around the standard issue carbine.
          m = S.each sides (fn s m -> (
              m = S.limb "plate" [(s * 71.0, 1058.0, -294.0, 30.0), (s * 132.0, 1052.0, -478.0, 32.0), (s * 75.0, 1040.0, -718.0, 24.0)] m;
              S.limb "light" [(s * 112.0, 1030.0, -474.0, 19.0), (s * 81.0, 1030.0, -683.0, 17.0)] m)) m;
          m)
        else if card == 27.0 then (
          # Reinforced launcher collar, feed drum and glowing fuse.
          m = P.boxCut "steel" 161.0 (-501.0) 109.0 122.0 850.0 1116.0 0.14 48.0 m;
          m = S.each [-597.0, -699.0, -801.0] (fn z m -> (
              m = S.limbRibs "iron" 12.0 [(0.0, 1010.0, z + 55.0, 148.0), (0.0, 1010.0, z - 40.0, 148.0)] m;
              S.limbRibs "gold" 12.0 [(0.0, 1010.0, z - 17.0, 151.0), (0.0, 1010.0, z - 39.0, 151.0)] m)) m;
          m = S.limbRibs "steel" 12.0 [(0.0, 1010.0, -838.0, 147.0), (0.0, 1010.0, -860.0, 120.0), (0.0, 1010.0, -861.0, 0.0)] m;
          S.pod "light" 0.0 1010.0 (-862.0) 67.0 67.0 9.0 m)
        else if card == 29.0 then (
          m = P.boxCut "gold" 253.0 (-365.0) 123.0 70.0 920.0 998.0 0.14 22.0 m;
          P.box "light" 253.0 (-364.0) 96.0 49.0 994.0 1015.0 m)
        else m;
      m);
  m.

floodgate : S.Sculpt -> S.Sculpt .
floodgate m =
  # A grounded half-width flood barrier leaves the centreline clear
  # for the defender's rifle. Piston heads are visible from the rear.
  m = P.boxCut "stripe" (-524.0) (-521.0) 404.0 75.0 119.0 866.0 0.05 45.0 m;
  m = P.boxCut "plate" (-524.0) (-532.0) 387.0 73.0 268.0 789.0 0.05 41.0 m;
  m = S.each [-856.0, -196.0] (fn x m -> (
      m = P.boxCut "iron" x (-501.0) 100.0 193.0 38.0 143.0 0.1 33.0 m;
      m = shell "gold" x (-525.0) [(86.0, 94.0, 94.0, 0.0), (813.0, 83.0, 83.0, 0.0), (902.0, 68.0, 68.0, 0.0)] 8.0 m;
      m = shell "light" x (-525.0) [(705.0, 89.0, 89.0, 0.0), (759.0, 89.0, 89.0, 0.0)] 8.0 m;
      S.limb "steel" [(x, 109.0, -201.0, 54.0), (x, 677.0, -512.0, 48.0)] m)) m;
  m = S.each (S.count 4.0) (fn i m -> (
      x = -778.0 + i * 129.0;
      S.limbRibs "gold" 4.0 [(x, 199.0, -601.0, 35.0), (x + 92.0, 302.0, -606.0, 34.0)] m)) m;
  m = P.box "stripe" (-524.0) (-605.0) 199.0 14.0 429.0 664.0 m;
  P.box "light" (-524.0) (-621.0) 132.0 11.0 526.0 566.0 m.

field_cloth : F64 -> S.Sculpt -> S.Sculpt .
field_cloth card m =
  # The long service coats split at the hips. Leave the arms free to
  # turn towards a target. Short aprons keep the medical pack visible.
  m = if S.oneOf card [4.0, 5.0, 6.0] then (
      width = S.pick card [(4.0, 125.0), (5.0, 226.0), (6.0, 170.0)];
      length = S.pick card [(4.0, 237.0), (5.0, 462.0), (6.0, 332.0)];
      m = S.each sides (fn s m -> (
          x = s * (if card == 4.0 then 318.0 else 250.0);
          outline = [(x - width / 2.0, -200.0), (x + width / 2.0, -200.0), (x + width / 2.0, 66.0), (x - width / 2.0, 66.0)];
          m = P.plateShift "cloth" outline (725.0 - length) 736.0 0.15 ((-s) * 48.0, 40.0) m;
          P.boxCut "edge" x (-78.0) (width / 2.0) 133.0 (722.0 - length) (749.0 - length) 0.12 10.0 m)) m;
      m)
    else (
      m = if card == 29.0 then (
          # Folded command pennant hangs from the crossbar of the fixed pole.
          flag = (fn i j -> (361.0 + i * 79.0, 1771.0 - j * (126.0 + 11.0 * S.abs (i - 3.0)), 321.0 + 28.0 * Num.sin (i * 2.0) + j * j * 3.0));
          m = S.each (S.count 6.0) (fn i m -> (
              m = S.each (S.count 5.0) (fn j m -> (
                  (a, b, c, d) = (flag i j, flag (i + 1.0) j, flag (i + 1.0) (j + 1.0), flag i (j + 1.0));
                  S.add "cloth" [(a, b, c), (a, c, d), (a, c, b), (a, d, c)] m)) m;
              S.limbRibs "edge" 4.0 [S.node (flag i 5.0) 13.0, S.node (flag (i + 1.0) 5.0) 13.0] m)) m;
          m = S.each [0.0, 6.0] (fn i m -> (
              S.limbRibs "edge" 4.0 [S.node (flag i 0.0) 11.0, S.node (flag i 5.0) 11.0] m)) m;
          m)
        else m;
      m = S.each sides (fn side m -> (
          m = if card == 27.0 and side < 0.0 then (
              m)
            else (
              spread = S.pick card [(24.0, 305.0), (27.0, 699.0), (29.0, 477.0)];
              tail = (fn i j -> (
                  t = i / 5.0;
                  u = j / 6.0;
                  x = side * (169.0 + spread * t * 0.63 + (u - 0.5) * (324.0 + 184.0 * t));
                  y = 1095.0 - t * (800.0 + 129.0 * u);
                  z = 231.0 + 393.0 * t + 59.0 * Num.sin (S.pi * t) + 51.0 * S.mod j 2.0;
                  (x, y, z)));
              m = S.each (S.count 5.0) (fn i m -> (
                  m = S.each (S.count 6.0) (fn j m -> (
                      (a, b, c, d) = (tail i j, tail i (j + 1.0), tail (i + 1.0) (j + 1.0), tail (i + 1.0) j);
                      S.add "cloth" [(a, b, c), (a, c, d), (a, d, c), (a, c, b)] m)) m;
                  S.limbRibs "edge" 4.0 [S.node (tail i 6.0) 14.0, S.node (tail (i + 1.0) 6.0) 14.0] m)) m;
              m);
          m)) m;
      m);
  m.

out = "models/units/line.fpr".

# The meshes of one sculpt about its pivot. Even on a diagonal, a rifle or cape must fit
# within half the 2400-wide slot, including the largest idle cloth swing.
emit : String -> F64 -> S.Sculpt -> List (String, List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64))) .
emit name pivot m =
  tilt = if pivot == 1150.0 and name != "line8_cape" and name != "line26_cape" then 0.078 else 0.0;
  List.map (fn (mat, faces) ->
      _ = List.map (fn (a, b, c) -> List.map (fn (x, y, z) ->
          extent = S.abs z + S.abs (y - pivot) * tilt;
          if x * x + extent * extent >= 1437601.0 then error "{name}_{mat} crosses the tile at ({F64.str x}, {F64.str y}, {F64.str z})" else Unit) [a, b, c]) faces;
      ("{name}_{mat}", S.lowered pivot faces))
    (S.groups m).

meshes = List.concat [
  L.concatMap (fn name -> emit "line_{name}" 0.0 (boots (name == "heavy") (name == "scout") S.empty)) ["heavy", "light", "scout"],
  L.concatMap (fn card -> L.concatMap (fn (part, sculpt, pivot) -> emit "line{S.int card}_{part}" pivot (sculpt card S.empty))
    [("body", torso, 0.0), ("arms", weapon, 1010.0), ("cape", mantle, 1150.0)]) [7.0, 8.0, 9.0, 25.0, 26.0, 28.0],
  L.concatMap (fn card -> L.concatMap (fn (part, sculpt, pivot) -> emit "line{S.int card}_{part}" pivot (sculpt card S.empty))
    [("body", field_torso, 0.0), ("arms", field_equipment, 1010.0), ("cape", field_cloth, 1150.0)]) corps,
  emit "line_gate" 0.0 (floodgate S.empty),
  emit "line_guard" 0.0 (barrier S.empty)].

> writePath out (S.model "# Generated by scripts/bake-line.sol. Pivots are in the local space of each miniature." meshes).
