# Intent: bake the Network automaton infantry into models/units/networkline.fpr. Y up, -Z
# forward; each limb turns at its own joint, so hip and shoulder pivots are subtracted from
# the parts that turn about them. Run from the repository root:
#
#   sol scripts/bake-network-line.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

out = "models/units/networkline.fpr".

# The parts of one automaton with their pivot heights, in drawing order.
chassis : F64 -> List (String, S.Sculpt, F64) .
chassis card =
  (advance, guard) = (card == 49.0, card == 47.0);
  (body, eye) = (S.empty, S.empty);
  # A waist gap and taper separate the chest from the hip bearing.
  body = P.boxCut "steel" 0.0 0.0 182.0 112.0 621.0 783.0 0.22 46.0 body;
  body = P.boxCut "iron" 0.0 0.0 107.0 86.0 740.0 912.0 0.1 28.0 body;
  body = P.box "cyan" 0.0 (-91.0) 85.0 12.0 784.0 806.0 body;
  w = (if advance then 256.0 else if guard then 203.0 else 226.0);
  body = P.boxCut "iron" 0.0 0.0 w 134.0 859.0 1136.0 0.15 56.0 body;
  body = P.plateShift "ivory" [(-w, -98.0), ((-w) + 65.0, -178.0), (w - 65.0, -178.0), (w, -98.0), (w - 43.0, 141.0), ((-w) + 43.0, 141.0)] 897.0 1148.0 0.06 (0.0, -32.0) body;
  # Inset kite badge on the forward chest.
  body = S.sail "steel" (-74.0, 1089.0, -214.0) (74.0, 1089.0, -214.0) (0.0, 932.0, -200.0) (0.0, 1051.0, -226.0) body;
  body = P.box "cyan" 0.0 (-226.0) 12.0 6.0 1000.0 1080.0 body;
  body = P.boxCut "iron" 0.0 0.0 71.0 76.0 1112.0 1269.0 0.13 22.0 body;
  length = (if advance then 422.0 else if guard then 333.0 else 291.0);
  width = (if advance then 140.0 else 113.0);
  eye = P.boxCut "iron" 0.0 (-59.0) width length 1210.0 1380.0 0.12 42.0 eye;
  eye = P.boxCut "ivory" 0.0 (-47.0) (width + 8.0) length 1324.0 1438.0 0.16 45.0 eye;
  eye = P.boxCut "steel" 0.0 89.0 (width - 26.0) 129.0 1431.0 1444.0 0.12 23.0 eye;
  eye = S.each [35.0, 86.0, 137.0] (fn z eye -> (
      P.box "cyan" 0.0 z (width - 52.0) 10.0 1443.0 1450.0 eye)) eye;
  eye = S.pod "amber" 0.0 1300.0 ((-length) - 58.0) 83.0 78.0 44.0 eye;
  eye = S.pod "hot" 0.0 1300.0 ((-length) - 92.0) 42.0 41.0 17.0 eye;
  (eye, body, limbs) = S.each [(-1.0, "l"), (1.0, "r")] (fn (s, key) (eye, body, limbs) -> (
      eye = S.each (S.count 3.0) (fn j eye -> (
          P.box "cyan" (s * width) (21.0 + j * 55.0) 9.0 13.0 1240.0 1316.0 eye)) eye;
      body = P.boxCut "steel" (s * (w + 28.0)) (-7.0) 91.0 114.0 977.0 1116.0 0.2 38.0 body;
      body = P.boxCut "ivory" (s * (w + 39.0)) (-19.0) 97.0 138.0 1043.0 1156.0 0.18 33.0 body;
      body = P.box "cyan" (s * (w + 135.0)) (-34.0) 9.0 57.0 1061.0 1088.0 body;
      # Advance is a dedicated strider with a broad, asymmetric stance.
      leg = S.empty;
      x = s * (if advance then 389.0 else 157.0);
      z = s * (if advance then 261.0 else 109.0);
      knee = (s * (if advance then 268.0 else 139.0), 412.0, S.floorDiv z 2.0 - 64.0);
      leg = S.limbRibs "iron" 8.0 [(s * 119.0, 684.0, 0.0, 82.0), S.node knee 69.0, (x, 90.0, z, 54.0)] leg;
      leg = S.limbRibs "ivory" 6.0 [(s * 144.0, 648.0, 0.0, 102.0), S.node knee 81.0] leg;
      leg = S.podAt "iron" knee 103.0 96.0 96.0 leg;
      leg = S.limbRibs "ivory" 6.0 [(S.xOf knee, 373.0, S.zOf knee, 112.0), (x, 129.0, z, 77.0)] leg;
      leg = S.limb "cyan" [(S.xOf knee, 353.0, S.zOf knee - 104.0, 19.0), (x, 163.0, z - 76.0, 15.0)] leg;
      leg = P.boxCut "iron" x (z - 47.0) 108.0 156.0 17.0 80.0 0.08 36.0 leg;
      leg = P.boxCut "ivory" x (z - 66.0) 99.0 139.0 77.0 142.0 0.28 33.0 leg;
      (body, limbs) = if advance then (
          body = P.boxCut "iron" (s * 322.0) 0.0 78.0 147.0 984.0 1094.0 0.15 28.0 body;
          body = P.box "cyan" (s * 325.0) (-149.0) 37.0 12.0 1004.0 1050.0 body;
          (body, List.concat [limbs, [("{key}Leg", leg, 700.0)]]))
        else (
          arm = S.empty;
          x = s * (if guard then 334.0 else 357.0);
          hand = (if guard then -127.0 else s * 107.0);
          arm = S.limb "iron" [(s * (w + 41.0), 1062.0, 0.0, 68.0), (x, 807.0, 37.0, 52.0), (x, 543.0, hand, 42.0)] arm;
          arm = S.pod "iron" x 803.0 37.0 73.0 70.0 70.0 arm;
          arm = S.limbRibs "ivory" 6.0 [(x, 778.0, 25.0, 88.0), (x, 561.0, hand, 76.0)] arm;
          arm = P.boxCut "iron" x hand 65.0 68.0 456.0 571.0 0.2 22.0 arm;
          arm = if guard and s == 1.0 then (
              arm = S.limb "iron" [(x, 582.0, -65.0, 53.0), (x, 439.0, -204.0, 53.0), (x, 140.0, -503.0, 44.0)] arm;
              arm = S.limbRibs "amber" 8.0 [(x, 399.0, -243.0, 59.0), (x, 158.0, -484.0, 51.0)] arm;
              S.limb "hot" [(x + 42.0, 395.0, -264.0, 20.0), (x + 36.0, 166.0, -495.0, 14.0)] arm)
            else if not guard then (
              arm = S.each [-35.0, 0.0, 35.0] (fn a arm -> (
                  P.box "steel" (x + a) (hand - 47.0) 14.0 37.0 414.0 492.0 arm)) arm;
              arm)
            else arm;
          (body, List.concat [limbs, [("{key}Leg", leg, 700.0), ("{key}Arm", arm, 1058.0)]]));
      (eye, body, limbs))) (eye, body, []);
  trail = if advance then (
      # The tile shadow reaches Y=75. Clear it even at the lower edge of the ring.
      marks = S.empty;
      marks = S.each [-1.0, 1.0] (fn s marks -> (
          S.limbRibs "amber" 4.0 (List.map (fn i -> (s * 389.0 + 204.0 * Num.cos (i * S.pi / 12.0), 96.0, s * 261.0 - 55.0 + 204.0 * Num.sin (i * S.pi / 12.0), 13.0)) (S.count 25.0)) marks)) marks;
      marks = S.limb "amber" [(-248.0, 96.0, -220.0, 10.0), (248.0, 96.0, 112.0, 10.0)] marks;
      _ = S.check (S.lowest (S.facesOf "amber" marks) > 75.0) "the advance trail clears the tile shadow";
      [("trail", marks, 0.0)])
    else [];
  List.concat [[("body", body, 0.0), ("eye", eye, 0.0)], limbs, trail].

meshes = L.concatMap (fn card -> S.partMeshes "rank{S.int card}" (chassis card)) [46.0, 47.0, 49.0].

> writePath out (S.model "# Generated by scripts/bake-network-line.sol. Hip and shoulder pivots in millitiles." meshes).
