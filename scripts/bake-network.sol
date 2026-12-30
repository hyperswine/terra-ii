# Intent: bake the Network walkers into models/units/walkers.fpr. One mesh per rigid
# material group, local forward -Z; arms pivot at shoulder height. Run from the repository
# root:
#
#   sol scripts/bake-network.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

out = "models/units/walkers.fpr".

# The base, chest and head of a walker, then its left and right arms.
walker : F64 -> (S.Sculpt, S.Sculpt, S.Sculpt, List S.Sculpt) .
walker card =
  (slim, claw, siege) = (card == 51.0, card == 55.0, card == 56.0);
  (base, chest, head) = (S.empty, S.empty, S.empty);
  width = S.pick card [(50.0, 365.0), (51.0, 245.0), (55.0, 403.0), (56.0, 503.0)];
  # Heavy knees bend in opposite directions. The siege chassis has four
  # load paths to the ground and a wide, low bearing instead of hips.
  base = P.boxCut "iron" 0.0 0.0 (width - 35.0) 196.0 551.0 903.0 0.14 64.0 base;
  (base, arms) = S.each [-1.0, 1.0] (fn s (base, arms) -> (
      arm = S.empty;
      base = S.each (if siege then [-1.0, 1.0] else [1.0]) (fn end_ base -> (
          x = s * (if siege then 710.0 else if claw then 405.0 else if slim then 197.0 else 310.0);
          z = (if siege then end_ * 555.0 else if claw then s * 151.0 else s * 71.0);
          r = (if slim then 95.0 else 167.0);
          base = P.boxCut "iron" x (z - 58.0) (r + 25.0) 217.0 16.0 108.0 0.1 51.0 base;
          base = P.boxCut "white" x (z - 113.0) r 170.0 95.0 189.0 0.21 45.0 base;
          knee = (x, 471.0, z - 90.0);
          base = S.limbRibs "iron" 8.0 [(x, 120.0, z, 83.0), S.node knee (r - 8.0), (s * (width - 116.0), 757.0, 0.0, r - 19.0)] base;
          base = S.limbRibs "steel" 8.0 [(x, 178.0, z, r), S.node knee (r + 9.0)] base;
          base = P.boxCut "white" x (z - 146.0) (r - 20.0) 89.0 233.0 555.0 0.21 35.0 base;
          base = P.box "cyan" x (z - 236.0) 22.0 10.0 275.0 471.0 base;
          base = S.pod "iron" (x + s * (r - 8.0)) 464.0 (z - 96.0) 51.0 92.0 92.0 base;
          base = S.pod "cyan" (x + s * (r + 28.0)) 464.0 (z - 96.0) 19.0 47.0 47.0 base;
          base = if siege then (
              base = S.limbRibs "white" 8.0 [(s * 340.0, 680.0, end_ * 185.0, 122.0), (x, 495.0, z, 151.0)] base;
              P.box "gold" x (z - 266.0) 90.0 15.0 115.0 152.0 base)
            else base;
          base)) base;
      # Asymmetry makes the grappling arm identifiable from either seat.
      reach = (if claw and s == 1.0 then 847.0 else width + 164.0);
      shoulder = width + 52.0;
      arm = if siege then (
          # Recoiling dorsal rails above the central firing aperture.
          x = s * 372.0;
          arm = P.boxCut "iron" x 10.0 157.0 865.0 1089.0 1360.0 0.09 70.0 arm;
          arm = P.boxCut "white" x 287.0 187.0 548.0 1240.0 1510.0 0.16 89.0 arm;
          arm = P.boxCut "steel" x (-690.0) 139.0 256.0 1170.0 1411.0 0.13 54.0 arm;
          arm = P.box "cyan" x (-957.0) 89.0 15.0 1220.0 1333.0 arm;
          arm = S.each (S.count 5.0) (fn j arm -> (
              P.box "iron" x (156.0 + j * 103.0) 121.0 27.0 1501.0 1519.0 arm)) arm;
          P.box "gold" x (-293.0) 142.0 51.0 1397.0 1464.0 arm)
        else (
          hand_y = (if slim and s == 1.0 then 1220.0 else if claw then 624.0 else 512.0);
          hand_z = (if slim or claw then -599.0 else -351.0);
          elbow = (s * reach, 824.0, (if not claw then 10.0 else -154.0));
          hand = (s * reach, hand_y, hand_z);
          radius = (if slim then 81.0 else 117.0);
          arm = S.limbRibs "iron" 8.0 [(s * shoulder, 1140.0, 0.0, radius), S.node elbow (radius - 15.0), S.node hand (radius - 25.0)] arm;
          arm = S.podAt "steel" elbow (radius + 16.0) (radius + 16.0) (radius + 16.0) arm;
          arm = S.limbRibs "white" 8.0 [S.node elbow (radius + 30.0), S.node hand radius] arm;
          arm = S.podAt "iron" hand (radius + 3.0) 76.0 102.0 arm;
          arm = S.each [-1.0, 0.0, 1.0] (fn j arm -> (
              u = s * reach + 72.0 * j;
              f = (if claw and s == 1.0 then 226.0 else 116.0);
              S.limb "steel" [(u, hand_y, hand_z, 34.0), (u + j * 50.0, hand_y + 40.0, hand_z - f, 38.0), (u + j * 35.0, hand_y - 71.0, hand_z - f - 66.0, 12.0)] arm)) arm;
          arm = if slim and s == 1.0 then (
              S.pod "cyan" (s * reach) (hand_y + 108.0) (hand_z - 61.0) 66.0 66.0 66.0 arm)
            else arm;
          S.pod "gold" (s * reach + s * radius) 824.0 (S.zOf elbow) 28.0 57.0 57.0 arm);
      (base, List.concat [arms, [arm]]))) (base, []);
  chest = P.boxCut "iron" 0.0 0.0 width 244.0 773.0 1266.0 0.12 78.0 chest;
  chest = P.boxCut "steel" 0.0 44.0 (width + 12.0) 224.0 845.0 1002.0 0.12 71.0 chest;
  chest = S.each [-1.0, 1.0] (fn s chest -> (
      # Split ceramic breastplate framing the common central laser socket.
      chest = P.plateShift "white" (List.map (fn (x, z) -> (s * x, z)) [(89.0, -308.0), (width, -244.0), (width + 31.0, 89.0), (111.0, 161.0)]) 966.0 1300.0 0.13 (0.0, -57.0) chest;
      x = s * (width + 77.0);
      chest = P.boxCut "steel" x 4.0 128.0 204.0 1004.0 1244.0 0.15 50.0 chest;
      chest = if claw then (
          chest = P.plateBevel "white" (List.map (fn (a, z) -> (s * a, z)) [(267.0, -264.0), (611.0, -154.0), (800.0, 432.0), (381.0, 290.0)]) 1150.0 1444.0 0.14 chest;
          P.box "cyan" (s * 536.0) 141.0 28.0 119.0 1441.0 1451.0 chest)
        else if not siege then (
          chest = P.boxCut "white" x 0.0 (if slim then 121.0 else 178.0) 233.0 1132.0 1339.0 0.19 67.0 chest;
          P.box "gold" x (-223.0) 81.0 21.0 1166.0 1225.0 chest)
        else chest;
      chest = P.boxCut "iron" (s * (width - 96.0)) 322.0 106.0 118.0 831.0 1328.0 0.1 42.0 chest;
      chest = S.each (S.count 3.0) (fn j chest -> (
          P.box "cyan" (s * (width - 96.0)) (261.0 + j * 57.0) 75.0 11.0 1323.0 1337.0 chest)) chest;
      chest)) chest;
  chest = P.boxCut "iron" 0.0 (-309.0) 123.0 88.0 920.0 1188.0 0.15 39.0 chest;
  chest = S.pod "cyan" 0.0 1060.0 (-397.0) 90.0 90.0 39.0 chest;
  # The sensor bar on 51 extends past both sides of the narrow torso.
  w = (if slim then 342.0 else if siege then 213.0 else 154.0);
  z = (if claw then -301.0 else -122.0);
  h = (if slim then 1500.0 else 1376.0);
  head = P.box "iron" 0.0 (z + 107.0) 91.0 88.0 1184.0 (h + 55.0) head;
  head = P.boxCut "steel" 0.0 z w 204.0 (h - 75.0) (h + 96.0) 0.17 56.0 head;
  head = P.boxCut "white" 0.0 (z + 30.0) (w + 16.0) 208.0 (h + 44.0) (h + 151.0) 0.17 48.0 head;
  head = P.boxCut "iron" 0.0 (z - 191.0) (w - 15.0) 46.0 (h - 54.0) (h + 61.0) 0.1 20.0 head;
  head = S.pod "gold" 0.0 h (z - 238.0) (if slim then 103.0 else 75.0) 53.0 34.0 head;
  head = if siege then (
      head = S.each [-1.0, 1.0] (fn s head -> (
          P.box "cyan" (s * 133.0) (z - 235.0) 28.0 15.0 (h - 24.0) (h + 28.0) head)) head;
      head)
    else if not slim then (
      P.box "iron" 0.0 (z + 129.0) 89.0 75.0 (h + 150.0) (h + 167.0) head)
    else head;
  (base, chest, head, arms).

meshes = L.concatMap (fn card -> case walker card of (base, chest, head, arms) ->
    L.concatMap (fn ((key, part), pivot) ->
        List.map (fn (paint, faces) ->
            _ = S.check (S.within 1200.0 faces) "walker{S.int card}_{key}_{paint} stays within 1200 of its axis";
            ("walker{S.int card}_{key}_{paint}", S.lowered pivot faces))
          (S.groups part))
      (L.zip (L.zip ["base", "body", "head", "left", "right"] (List.concat [[base, chest, head], arms])) [0.0, 0.0, 0.0, 1140.0, 1140.0]))
  [50.0, 51.0, 55.0, 56.0].

> writePath out (S.model "# Generated by scripts/bake-network.sol. Arms pivot at shoulder height." meshes).
