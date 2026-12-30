# Intent: bake the NER outpost and its satellites into models/hq/ner.fpr. Local front is
# -Z. Run from the repository root:
#
#   sol scripts/bake-ner-outpost.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

bunker : S.Sculpt .
bunker =
  m = S.empty;
  box = (fn (ink, x, y, z, w, h, d) m -> P.block ink x y z w h d m);
  m = box ("dark", 0.0, 95.0, 60.0, 2120.0, 95.0, 1110.0) m;
  m = box ("stone", 0.0, 350.0, 80.0, 1990.0, 250.0, 935.0) m;
  m = box ("dark", 0.0, 630.0, 80.0, 1870.0, 100.0, 850.0) m;
  m = box ("steel", 0.0, 795.0, 80.0, 1990.0, 95.0, 920.0) m;
  m = box ("roof", 0.0, 892.0, 80.0, 1760.0, 18.0, 740.0) m;
  # Reinforced hatch and wing gun ports.
  m = S.each [-1.0, 1.0] (fn sign m -> (
      m = S.each (S.count 4.0) (fn i m -> (
          m = box ("light", sign * (985.0 + i * 190.0), 640.0, -775.0, 77.0, 40.0, 16.0) m;
          box ("light", sign * 1870.0, 640.0, i * 212.0 - 300.0, 16.0, 40.0, 84.0) m)) m;
      m = S.each [830.0, 1580.0] (fn x m -> (
          box ("paint", sign * x, 470.0, -774.0, 97.0, 368.0, 174.0) m)) m;
      m = S.each [1130.0, 1400.0] (fn x m -> (
          box ("steel", sign * x, 365.0, -858.0, 108.0, 99.0, 18.0) m)) m;
      m = S.each (S.count 3.0) (fn i m -> (
          box ("dark", sign * 1960.0, 348.0, 340.0 * i - 270.0, 35.0, 100.0, 123.0) m)) m;
      m)) m;
  m = box ("paint", -450.0, 555.0, -758.0, 346.0, 435.0, 113.0) m;
  m = box ("dark", -450.0, 555.0, -906.0, 325.0, 331.0, 53.0) m;
  m = S.each [-1.0, 1.0] (fn sign m -> (
      m = S.each (S.count 3.0) (fn i m -> (
          box ("amber", sign * 830.0, 294.0 + 101.0 * i, -954.0, 74.0, 21.0, 11.0) m)) m;
      m = S.each (S.count 4.0) (fn i m -> (
          box ("roof", sign * 1890.0, 848.0, 245.0 * i - 305.0, 42.0, 78.0, 88.0) m)) m;
      m)) m;
  m = box ("steel", 295.0, 446.0, -841.0, 385.0, 348.0, 99.0) m;
  m = box ("dark", 295.0, 426.0, -937.0, 300.0, 287.0, 21.0) m;
  m = S.each [155.0, 435.0] (fn x m -> (
      m = box ("roof", x, 395.0, -969.0, 129.0, 239.0, 19.0) m;
      m = S.each (S.count 4.0) (fn i m -> (
          box ("steel", x, 250.0 + i * 94.0, -990.0, 106.0, 15.0, 7.0) m)) m;
      m)) m;
  m = box ("amber", 295.0, 730.0, -949.0, 190.0, 24.0, 19.0) m;
  m = S.each (S.count 3.0) (fn i m -> (
      box ("stone", 295.0, 30.0 + i * 52.0, -1190.0 + i * 83.0, 428.0, 32.0, 77.0) m)) m;
  m = S.each (S.count 7.0) (fn i m -> (
      box ("steel", -350.0, 933.0, 225.0 + i * 54.0, 281.0, 29.0, 15.0) m)) m;
  # Cross-braced lookout with a projecting walkway, railing and glazed cabin.
  (x, z) = (1110.0, 215.0);
  m = S.each [-1.0, 1.0] (fn a m -> (
      m = S.each [-1.0, 1.0] (fn b m -> (
          m = S.limb "steel" [(x + a * 391.0, 870.0, z + b * 391.0, 69.0), (x + a * 265.0, 1720.0, z + b * 265.0, 56.0)] m;
          m = S.limb "roof" [(x + a * 360.0, 967.0, z + b * 360.0, 28.0), (x - a * 277.0, 1600.0, z + b * 277.0, 28.0)] m;
          m = S.limb "roof" [(x + a * 360.0, 967.0, z + b * 360.0, 28.0), (x + a * 277.0, 1600.0, z - b * 277.0, 28.0)] m;
          m = S.limb "steel" [(x + a * 522.0, 1690.0, z + b * 522.0, 16.0), (x + a * 522.0, 1910.0, z + b * 522.0, 16.0)] m;
          m = S.limb "steel" [(x + a * 522.0, 1900.0, z + b * 522.0, 15.0), (x + a * 522.0, 1900.0, z, 15.0)] m;
          S.limb "steel" [(x + a * 522.0, 1900.0, z + b * 522.0, 15.0), (x, 1900.0, z + b * 522.0, 15.0)] m)) m;
      m)) m;
  m = box ("roof", x, 1320.0, z, 175.0, 420.0, 175.0) m;
  m = box ("steel", x, 1650.0, z, 619.0, 72.0, 619.0) m;
  m = box ("paint", x, 1775.0, z, 418.0, 103.0, 418.0) m;
  m = box ("light", x, 1990.0, z, 412.0, 121.0, 412.0) m;
  m = S.each [-1.0, 1.0] (fn side m -> (
      m = S.each [-263.0, 0.0, 263.0] (fn i m -> (
          m = box ("dark", x + i, 1990.0, z + side * 412.0, 19.0, 127.0, 17.0) m;
          box ("dark", x + side * 412.0, 1990.0, z + i, 17.0, 127.0, 19.0) m)) m;
      m)) m;
  m = box ("dark", x, 2150.0, z, 501.0, 63.0, 501.0) m;
  m = box ("roof", x, 2210.0, z, 432.0, 44.0, 432.0) m;
  m = S.each (S.indexed [2540.0, 2810.0, 2460.0]) (fn (i, h) m -> (
      box ("steel", x + 200.0, h - 300.0, z + 100.0 * i, 19.0, 300.0, 19.0) m)) m;
  m.

reflector : S.Sculpt .
reflector =
  m = S.empty;
  # Tilt the reflector and its feed together, then slew around local Y in game.
  tilt = (fn x y z -> (x, 253.0 + 0.69 * y + 0.724 * z, 0.69 * z - 0.724 * y));
  ring = (fn r y -> List.map (fn a -> tilt (r * Num.cos (a * S.pi / 10.0)) y ((-r) * Num.sin (a * S.pi / 10.0))) (S.count 20.0));
  m = S.rings "rim" [ring 0.0 (-53.0), ring 220.0 (-16.0), ring 440.0 107.0, ring 443.0 145.0] m;
  m = S.rings "face" [ring 443.0 145.0, ring 220.0 38.0, ring 0.0 0.0] m;
  m = P.loft "rim" [(0.0, 0.0, 0.0, 125.0, 125.0), (0.0, 250.0, 0.0, 55.0, 55.0)] m;
  m = S.each (S.count 3.0) (fn i m -> (
      angle = i * 2.0 * S.pi / 3.0;
      S.limb "rim" [S.node (tilt (416.0 * Num.cos angle) 135.0 (416.0 * Num.sin angle)) 14.0, S.node (tilt 0.0 426.0 0.0) 14.0] m)) m;
  S.podAt "tip" (tilt 0.0 426.0 0.0) 57.0 57.0 57.0 m.

orbital : S.Sculpt .
orbital =
  m = S.empty;
  m = P.loftSides "foil" 8.0 [(0.0, -185.0, 0.0, 113.0, 113.0), (0.0, -89.0, 0.0, 164.0, 164.0), (0.0, 142.0, 0.0, 164.0, 164.0), (0.0, 203.0, 0.0, 102.0, 102.0)] m;
  m = P.block "spar" 0.0 0.0 0.0 700.0 26.0 26.0 m;
  m = P.block "spar" 0.0 0.0 (-155.0) 98.0 89.0 27.0 m;
  m = S.each [-1.0, 1.0] (fn side m -> (
      m = S.each (S.count 4.0) (fn i m -> (
          x = side * (294.0 + 132.0 * i);
          m = S.each [-1.0, 1.0] (fn j m -> (
              P.block "cell" x (j * 69.0) 0.0 62.0 65.0 23.0 m)) m;
          P.block "spar" x 0.0 0.0 5.0 145.0 27.0 m)) m;
      m)) m;
  m.

patrol : S.Sculpt .
patrol =
  m = S.empty;
  m = P.block "hull" 0.0 0.0 0.0 132.0 68.0 164.0 m;
  m = S.pod "eye" 0.0 (-46.0) (-142.0) 64.0 64.0 57.0 m;
  m = S.each [-201.0, 201.0] (fn x m -> (
      m = S.each [-174.0, 174.0] (fn z m -> (
          m = S.limb "hull" [(0.0, 0.0, 0.0, 38.0), (x, 44.0, z, 24.0)] m;
          m = P.loft "hull" [(x, 28.0, z, 33.0, 33.0), (x, 85.0, z, 52.0, 52.0)] m;
          S.rings "hull" (List.map (fn (r, y) -> List.map (fn a -> (x + r * Num.cos (a * S.pi / 8.0), y, z - r * Num.sin (a * S.pi / 8.0))) (S.count 16.0)) [(127.0, 63.0), (127.0, 101.0), (108.0, 101.0), (108.0, 63.0)]) m)) m;
      m)) m;
  m.

out = "models/hq/ner.fpr".

meshes = L.concatMap (fn (prefix, mesh) -> List.map (fn (ink, faces) -> ("{prefix}_{ink}", faces)) (S.groups mesh))
  [("post", bunker), ("dish", reflector), ("orb", orbital), ("uav", patrol)].

> writePath out (S.model "# Generated by scripts/bake-ner-outpost.sol. Local front is -Z." meshes).
