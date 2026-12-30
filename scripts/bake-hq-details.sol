# Intent: bake the headquarters district details into models/hq/details.fpr, by material.
# Local -Z faces the battlefield; dimensions in millitiles. Keep the moving mechanisms in
# headquarters.fpr and the old districts intact. Run from the repository root:
#
#   sol scripts/bake-hq-details.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

sides = [-1.0, 1.0].

senate : S.Sculpt -> S.Sculpt .
senate m =
  # Brass ribs follow the ellipsoid of the glass rotunda.
  # The near camera looks at the rear gallery and its three banks of glass.
  m = S.each [-1400.0, 0.0, 1400.0] (fn x m -> (
      z = (if x == 0.0 then 790.0 else 805.0);
      m = S.each (S.span (-2.0) 3.0) (fn i m -> (
          P.box "light" (x + i * 161.0) z 59.0 29.0 409.0 621.0 m)) m;
      m = S.each [365.0, 682.0] (fn y m -> (
          P.box "trim" x z 432.0 46.0 y (y + 31.0) m)) m;
      m)) m;
  m = S.each [-648.0, 648.0] (fn x m -> (
      P.box "trim" x 794.0 55.0 38.0 150.0 1024.0 m)) m;
  m = S.each (S.count 12.0) (fn i m -> (
      a = i * S.pi / 6.0;
      S.limbRibs "trim" 4.0 (List.map (fn b -> (637.0 * Num.cos a * Num.cos b, 1130.0 + 372.0 * Num.sin b, 175.0 + 482.0 * Num.sin a * Num.cos b, 24.0)) [0.0, 0.35, 0.7, 1.04, 1.39]) m)) m;
  m = P.discAt "trim" 166.0 1480.0 1545.0 0.08 175.0 m;
  m = P.discAt "light" 96.0 1541.0 1595.0 0.08 175.0 m;
  m = P.box "stripe" 0.0 (-634.0) 934.0 37.0 1030.0 1092.0 m;
  m = P.box "trim" 0.0 (-675.0) 892.0 19.0 1093.0 1126.0 m;
  m = S.each sides (fn s m -> (
      x = s * 1400.0;
      m = P.boxCut "stripe" x 365.0 461.0 412.0 825.0 919.0 0.09 65.0 m;
      m = P.boxCut "metal" x 365.0 362.0 315.0 912.0 961.0 0.12 43.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          m = P.box "stripe" x (160.0 + i * 202.0) 328.0 81.0 960.0 984.0 m;
          P.boxBevel "light" x (160.0 + i * 202.0) 276.0 13.0 984.0 993.0 0.0 m)) m;
      m = P.box "trim" x (-114.0) 488.0 23.0 665.0 717.0 m;
      m = P.box "stripe" x (-114.0) 471.0 22.0 220.0 339.0 m;
      m = S.each [47.0, 365.0, 683.0] (fn z m -> (
          P.box "light" (s * 1874.0) z 14.0 118.0 390.0 578.0 m)) m;
      m = S.each [510.0, 1930.0] (fn px m -> (
          P.box "trim" (s * px) (-960.0) 73.0 73.0 442.0 514.0 m)) m;
      m)) m;
  m = S.each (S.count 3.0) (fn i m -> (
      m = P.box "stripe" 0.0 (-1026.0 + i * 130.0) 442.0 63.0 126.0 (164.0 + 40.0 * i) m;
      P.box "trim" 0.0 (-1088.0 + i * 130.0) 439.0 10.0 (147.0 + 40.0 * i) (167.0 + 40.0 * i) m)) m;
  m.

command : S.Sculpt -> S.Sculpt .
command m =
  # A stepped observation tower overlooks the motor pool. Crimson bands
  # on the sloping barracks roofs remain readable from behind the wire.
  m = S.each [-1330.0, -300.0] (fn x m -> (
      m = S.each sides (fn s m -> (
          m = S.each [-93.0, 783.0] (fn z m -> (
              S.limbRibs "stripe" 5.0 [(x, 814.0, z, 59.0), (x + s * 430.0, 679.0, z, 53.0)] m)) m;
          m)) m;
      m = P.box "trim" x 370.0 27.0 609.0 834.0 853.0 m;
      m = S.each [-1.0, 0.0, 1.0] (fn i m -> (
          P.box "light" (x + i * 233.0) 950.0 78.0 22.0 360.0 475.0 m)) m;
      m = P.box "stripe" x 967.0 412.0 29.0 507.0 591.0 m;
      m = P.box "stripe" x (-240.0) 371.0 26.0 554.0 642.0 m;
      P.box "light" x (-270.0) 181.0 15.0 565.0 590.0 m)) m;
  (x, z) = (460.0, 650.0);
  m = P.boxCut "metal" x z 263.0 288.0 58.0 1123.0 0.1 65.0 m;
  m = P.boxCut "stripe" x z 293.0 318.0 708.0 884.0 0.07 60.0 m;
  m = P.boxCut "trim" x z 371.0 365.0 1100.0 1156.0 0.04 75.0 m;
  m = P.boxCut "light" x z 320.0 321.0 1156.0 1352.0 0.03 76.0 m;
  m = S.each sides (fn s m -> (
      m = S.each sides (fn t m -> (
          P.box "metal" (x + s * 261.0) (z + t * 261.0) 52.0 52.0 1140.0 1360.0 m)) m;
      m)) m;
  m = P.boxCut "metal" x z 411.0 393.0 1350.0 1487.0 0.18 98.0 m;
  m = P.boxCut "stripe" x z 301.0 294.0 1485.0 1535.0 0.12 75.0 m;
  m = S.each sides (fn s m -> (
      S.limb "trim" [(x + s * 170.0, 1530.0, z, 25.0), (x + s * 170.0, 1890.0 + s * 89.0, z, 12.0)] m)) m;
  m = S.each [-1920.0, 1910.0] (fn x m -> (
      m = P.box "metal" x (-888.0) 103.0 124.0 97.0 538.0 m;
      P.box "light" x (-888.0) 90.0 103.0 540.0 616.0 m)) m;
  m.

foundry : S.Sculpt -> S.Sculpt .
foundry m =
  # Ceramic chimney collars surround open amber exhaust cores.
  m = S.each sides (fn s m -> (
      x = s * 1450.0;
      m = P.boxCut "metal" x 80.0 467.0 797.0 764.0 856.0 0.07 82.0 m;
      m = S.each [-40.0, 390.0] (fn z m -> (
          m = S.each [("stripe", 849.0, 213.0), ("metal", 1100.0, 191.0), ("light", 1195.0, 163.0)] (fn (mat, y, r) m -> (
              S.limbRibs mat 10.0 [(x, y, z, r), (x, y + 90.0, z, r), (x, y + 94.0, z, 1.0)] m)) m;
          S.limbRibs "trim" 10.0 [(x, 1291.0, z, 117.0), (x, 1304.0, z, 114.0), (x, 1306.0, z, 1.0)] m)) m;
      m = S.each [-575.0, -437.0, -299.0] (fn z m -> (
          m = P.box "stripe" x z 335.0 50.0 855.0 902.0 m;
          P.box "light" x z 269.0 13.0 903.0 914.0 m)) m;
      m = P.box "stripe" x (-708.0) 401.0 42.0 606.0 697.0 m;
      m = P.box "trim" x (-755.0) 349.0 16.0 624.0 661.0 m;
      m = S.each [-460.0, 0.0, 460.0] (fn z m -> (
          m = P.box "metal" (s * 1869.0) z 47.0 111.0 141.0 795.0 m;
          P.box "light" (s * 1918.0) z 10.0 38.0 302.0 696.0 m)) m;
      m)) m;
  m = S.each [-1450.0, 1450.0] (fn x m -> (
      m = S.each [-213.0, 0.0, 213.0] (fn off m -> (
          m = P.box "stripe" (x + off) 849.0 77.0 32.0 269.0 664.0 m;
          P.box "trim" (x + off) 885.0 54.0 16.0 538.0 579.0 m)) m;
      m)) m;
  m = P.boxCut "metal" 0.0 841.0 817.0 52.0 252.0 711.0 0.1 43.0 m;
  m = S.each (S.spanBy (-660.0) 661.0 220.0) (fn x m -> (
      P.box "light" x 900.0 69.0 14.0 414.0 635.0 m)) m;
  m = P.boxBevel "stripe" 0.0 570.0 1049.0 107.0 1295.0 1398.0 0.05 m;
  m = S.each (S.spanBy (-840.0) 841.0 210.0) (fn x m -> (
      P.box "trim" x 454.0 72.0 13.0 1319.0 1370.0 m)) m;
  m.

reef : S.Sculpt -> S.Sculpt .
reef m =
  # Curved shell ribs shelter the living mantle without covering its face.
  m = S.each sides (fn s m -> (
      m = S.each (S.count 4.0) (fn i m -> (
          x = 885.0 + i * 111.0;
          z = -434.0 + i * 359.0;
          h = S.item [970.0, 1320.0, 1480.0, 1170.0] i;
          m = S.limbRibs "stripe" 8.0 [(s * x, 155.0, z, 202.0), (s * (x + 113.0), h * 0.47, z + 45.0, 146.0), (s * (x + 36.0), h * 0.72, z + 90.0, 101.0)] m;
          m = S.limbRibs "trim" 8.0 [(s * (x + 72.0), h * 0.61, z + 70.0, 137.0), (s * (x - 26.0), h * 0.83, z + 81.0, 85.0), (s * (x - 277.0), h, z + 51.0, 3.0)] m;
          S.pod "light" (s * (x + 84.0)) (h * 0.48) (z - 99.0) 54.0 108.0 46.0 m)) m;
      m = S.each (S.count 3.0) (fn i m -> (
          x = s * (1310.0 + i * 232.0);
          z = -433.0 + i * 234.0;
          m = S.pod "metal" x 209.0 z 185.0 177.0 217.0 m;
          S.pod "light" x 317.0 z 100.0 95.0 138.0 m)) m;
      m = S.limb "trim" [(-135.0 + s * 362.0, 210.0, -788.0, 102.0), (-135.0 + s * 461.0, 287.0, -957.0, 64.0), (-135.0 + s * 341.0, 485.0, -1033.0, 5.0)] m;
      m = S.each (S.count 3.0) (fn j m -> (
          S.limb "stripe" [(s * 611.0, 234.0, 171.0, 108.0), (s * (906.0 + j * 175.0), 224.0, 638.0, 78.0), (s * (1287.0 + j * 183.0), 107.0, 716.0 - j * 223.0, 14.0)] m)) m;
      m)) m;
  m.

out = "models/hq/details.fpr".

paints = ["trim", "stripe", "light", "metal"].

meshes = L.concatMap (fn (faction, build) ->
    district = build S.empty;
    _ = S.check (S.hasExactly paints district) "district {S.int faction} uses exactly the four materials";
    List.map (fn (mat, faces) -> ("district{S.int faction}_{mat}", faces)) (S.groups district))
  [(0.0, senate), (1.0, command), (2.0, foundry), (4.0, reef)].

> writePath out (S.model "# Generated by scripts/bake-hq-details.sol. Dimensions in millitiles." meshes).
