# Intent: bake the Network specialists into models/units/specialists.fpr. Each machine is
# a list of rigid parts; keep material groups rigid. Run from the repository root:
#
#   sol scripts/bake-specialists.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

halo : String -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
halo ink radius y thickness m =
  arc = List.map (fn i -> (S.whole (radius * Num.cos (i * S.pi / 16.0)), y, S.whole (radius * Num.sin (i * S.pi / 16.0)), thickness)) (S.count 33.0);
  S.limbRibs ink 5.0 arc m.

# The two leg groups of a walking chassis; diagonal legs move together.
chassis : Bool -> List (String, S.Sculpt) .
chassis gun =
  # Alternate diagonals move in pairs. Taper the lower shells towards
  # small contact pads so that daylight remains visible under the body.
  (a, b) = S.each [-1.0, 1.0] (fn s (a, b) -> (
      S.each [-1.0, 1.0] (fn d (a, b) -> (
          leg = (fn m -> (
              (x, z) = (s * (if gun then 743.0 else 571.0), d * (if gun then 635.0 else 465.0));
              knee = (S.floorDiv (x * 4.0) 5.0, (if gun then 698.0 else 528.0), S.floorDiv (z * 4.0) 5.0);
              m = S.limbRibs "iron" 8.0 [(s * 151.0, (if gun then 684.0 else 629.0), d * 139.0, 118.0), S.node knee 95.0, (x, 57.0, z, 65.0)] m;
              m = S.limbRibs "steel" 8.0 [(s * 274.0, 652.0, d * 263.0, 124.0), S.node knee 119.0] m;
              m = S.podAt "iron" knee 142.0 144.0 142.0 m;
              m = S.limbRibs "white" 8.0 [S.node knee 137.0, (x, 198.0, z, 85.0)] m;
              m = S.limb "cyan" [(S.xOf knee + s * 56.0, S.yOf knee - 95.0, S.zOf knee + d * 96.0, 24.0), (x + s * 53.0, 240.0, z + d * 66.0, 15.0)] m;
              P.boxCut "iron" x z 127.0 137.0 10.0 126.0 0.22 42.0 m));
          if s == d then (a, leg b) else (leg a, b))) (a, b))) (S.empty, S.empty);
  [("a", a), ("b", b)].

platform : List (String, S.Sculpt) .
platform =
  parts = chassis True;
  (base, cap) = (S.empty, S.empty);
  base = P.disc "iron" 376.0 560.0 821.0 base;
  base = P.disc "cyan" 378.0 780.0 818.0 base;
  cap = P.disc "iron" 465.0 821.0 1070.0 cap;
  cap = P.discBevel "white" 489.0 986.0 1172.0 0.24 cap;
  cap = P.disc "steel" 301.0 1160.0 1198.0 cap;
  cap = S.each [-1.0, 1.0] (fn s cap -> (
      x = s * 197.0;
      cap = P.boxCut "iron" x 122.0 72.0 79.0 1168.0 1511.0 0.13 22.0 cap;
      cap = P.box "white" x 130.0 65.0 55.0 1290.0 1554.0 cap;
      cap = P.box "cyan" x 47.0 23.0 14.0 1312.0 1461.0 cap;
      cap = S.each (S.count 3.0) (fn j cap -> (
          P.box "iron" (s * 313.0) (-186.0 + j * 78.0) 55.0 21.0 1163.0 1186.0 cap)) cap;
      cap)) cap;
  cap = S.each [("iron", -484.0, 213.0), ("steel", -558.0, 177.0), ("gold", -609.0, 139.0), ("iron", -645.0, 99.0)] (fn (mat, z, r) cap -> (
      S.limbRibs mat 12.0 [(0.0, 967.0, z + 135.0, r), (0.0, 967.0, z, r), (0.0, 967.0, z - 14.0, 2.0)] cap)) cap;
  cap = S.pod "gold" 0.0 967.0 (-666.0) 82.0 82.0 58.0 cap;
  cap = halo "cyan" 465.0 907.0 17.0 cap;
  List.concat [parts, [("base", base), ("cap", cap)]].

wing : List (String, S.Sculpt) .
wing =
  m = S.empty;
  # Sweep the ivory leading edge back to needle tips and leave a dark
  # channel around the central lens, readable from the board camera.
  m = S.each [-1.0, 1.0] (fn s m -> (
      skin = (fn ink points lo hi m -> P.plateBevel ink (List.map (fn (x, z) -> (s * x, z)) points) lo hi 0.09 m);
      m = skin "iron" [(0.0, -423.0), (1170.0, 387.0), (254.0, 258.0), (0.0, 345.0)] (-52.0) 53.0 m;
      m = skin "white" [(86.0, -400.0), (1170.0, 387.0), (278.0, 88.0)] 39.0 118.0 m;
      m = skin "steel" [(226.0, 91.0), (1090.0, 373.0), (252.0, 226.0)] 43.0 84.0 m;
      m = skin "cyan" [(350.0, 175.0), (925.0, 346.0), (352.0, 207.0)] 85.0 98.0 m;
      m = skin "steel" [(0.0, -476.0), (297.0, 114.0), (167.0, 346.0), (0.0, 275.0)] 86.0 217.0 m;
      m = skin "white" [(0.0, -486.0), (146.0, -161.0), (0.0, 23.0)] 208.0 250.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          P.box "cyan" (s * 132.0) (95.0 + j * 56.0) 52.0 13.0 210.0 228.0 m)) m;
      m = P.boxCut "iron" (s * 121.0) 319.0 86.0 59.0 (-31.0) 97.0 0.15 21.0 m;
      P.box "cyan" (s * 121.0) 382.0 66.0 12.0 7.0 63.0 m)) m;
  m = S.pod "iron" 0.0 12.0 (-304.0) 243.0 180.0 235.0 m;
  m = S.pod "gold" 0.0 3.0 (-423.0) 167.0 141.0 152.0 m;
  m = S.pod "sun" 0.0 7.0 (-537.0) 93.0 85.0 61.0 m;
  [("hull", m)].

node : List (String, S.Sculpt) .
node =
  (base, links, crystal) = (S.empty, S.empty, S.empty);
  # The links scale vertically with the bob of the crystal. Leave the
  # outer ends inside the tall forked conductors throughout that motion.
  (base, links) = S.each [-1.0, 1.0] (fn s (base, links) -> (
      (base, links) = S.each [-1.0, 1.0] (fn d (base, links) -> (
          (x, z) = (s * 686.0, d * 565.0);
          base = P.boxCut "iron" x z 166.0 166.0 0.0 122.0 0.09 44.0 base;
          base = P.boxCut "white" x z 151.0 151.0 110.0 334.0 0.47 38.0 base;
          base = P.boxBevel "steel" x z 78.0 78.0 320.0 1035.0 0.21 base;
          base = S.each [-56.0, 56.0] (fn off base -> (
              P.box "white" (x + off) z 25.0 61.0 465.0 1142.0 base)) base;
          base = P.box "cyan" x z 26.0 67.0 739.0 1071.0 base;
          links = S.limbRibs "cyan" 4.0 (List.map (fn i -> (x * i / 8.0, 954.0 - 171.0 * Num.sin (S.pi * i / 8.0), z * i / 8.0, 13.0)) (S.count 9.0)) links;
          (base, links))) (base, links);
      (base, links))) (base, links);
  base = halo "cyan" 335.0 62.0 13.0 base;
  crystal = S.each (S.count 4.0) (fn i crystal -> (
      a = i * S.pi / 2.0;
      pt = (fn t h r -> (S.whole (r * Num.cos (a + t)), h, S.whole (r * Num.sin (a + t))));
      crystal = S.sail (if S.mod i 2.0 != 0.0 then "white" else "steel") (pt 0.08 36.0 384.0) (pt 0.0 774.0 0.0) (pt 1.49 36.0 384.0) (pt 0.78 162.0 272.0) crystal;
      crystal = S.limb "cyan" [S.node (pt 0.0 12.0 362.0) 19.0, (0.0, 754.0, 0.0, 6.0)] crystal;
      S.limb "cyan" [S.node (pt 0.0 15.0 370.0) 19.0, S.node (pt (S.pi / 2.0) 15.0 370.0) 19.0] crystal)) crystal;
  [("base", base), ("links", links), ("gem", crystal)].

retention : List (String, S.Sculpt) .
retention =
  parts = chassis False;
  (core, crane, ring) = (S.empty, S.empty, S.empty);
  core = P.boxCut "iron" 0.0 0.0 427.0 392.0 566.0 928.0 0.16 138.0 core;
  core = P.boxCut "white" 0.0 0.0 454.0 385.0 824.0 1054.0 0.25 139.0 core;
  core = P.boxCut "steel" 0.0 0.0 286.0 230.0 1044.0 1102.0 0.14 54.0 core;
  core = S.each [-1.0, 1.0] (fn s core -> (
      core = P.box "gold" (s * 295.0) (-346.0) 63.0 28.0 761.0 832.0 core;
      core = S.each (S.count 4.0) (fn j core -> (
          P.box "iron" (s * 183.0) (-115.0 + j * 72.0) 65.0 16.0 1096.0 1119.0 core)) core;
      core)) core;
  core = S.pod "iron" 0.0 816.0 (-358.0) 198.0 173.0 131.0 core;
  core = S.pod "cyan" 0.0 816.0 (-457.0) 124.0 117.0 72.0 core;
  core = S.pod "iron" 0.0 816.0 (-508.0) 72.0 72.0 33.0 core;
  core = S.pod "cyan" 0.0 816.0 (-536.0) 34.0 34.0 13.0 core;
  core = P.box "iron" 0.0 0.0 47.0 47.0 1082.0 1436.0 core;
  ring = halo "gold" 355.0 0.0 21.0 ring;
  ring = P.box "cyan" 351.0 0.0 46.0 45.0 (-35.0) 35.0 ring;
  crane = S.limb "iron" [(293.0, 818.0, -160.0, 99.0), (584.0, 687.0, -476.0, 86.0), (656.0, 483.0, -831.0, 64.0)] crane;
  crane = S.limb "white" [(330.0, 816.0, -198.0, 117.0), (586.0, 698.0, -475.0, 105.0)] crane;
  crane = S.pod "steel" 582.0 685.0 (-483.0) 112.0 109.0 113.0 crane;
  crane = S.each [-1.0, 1.0] (fn s crane -> (
      S.limb "iron" [(656.0, 485.0, -831.0, 49.0), (656.0 + s * 177.0, 406.0, -831.0, 42.0), (656.0 + s * 162.0, 257.0, -831.0, 29.0)] crane)) crane;
  crane = P.boxCut "steel" 656.0 (-831.0) 144.0 146.0 66.0 368.0 0.08 27.0 crane;
  crane = P.box "gold" 656.0 (-831.0) 151.0 153.0 122.0 164.0 crane;
  crane = P.box "cyan" 656.0 (-979.0) 28.0 9.0 184.0 324.0 crane;
  List.concat [parts, [("core", core), ("claw", crane), ("ring", ring)]].

out = "models/units/specialists.fpr".

meshes = L.concatMap (fn (card, parts) ->
    L.concatMap (fn (part, mesh) -> List.map (fn (paint, faces) ->
        _ = S.check (S.within 1200.0 faces) "spec{S.int card}_{part}_{paint} stays within 1200 of its axis";
        ("spec{S.int card}_{part}_{paint}", faces)) (S.groups mesh)) parts)
  [(48.0, retention), (52.0, platform), (53.0, wing), (54.0, node)].

> writePath out (S.model "# Generated by scripts/bake-specialists.sol. Keep material groups rigid." meshes).
