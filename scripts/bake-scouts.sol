# Intent: bake the NER field kit and outpost into models/units/scouts.fpr. Retain the
# original crew and radio rigs; crew additions use the existing belt pivots, so crew and
# kit share their waist pivot, and the aircraft banks as one unit. Run from the repository
# root:
#
#   sol scripts/bake-scouts.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

sides = [-1.0, 1.0].

bar : String -> (F64, F64, F64) -> (F64, F64, F64) -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
bar mat a b w tip m =
  S.limbRibs mat 8.0 [S.node a w, S.node b tip] m.

compass : F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
compass x y z k m =
  # A bisected diamond on upper faces, legible from either seat.
  m = S.each sides (fn s m -> (
      S.limb "trim" [(x, y, z - 222.0 * k, 19.0 * k), (x + s * 154.0 * k, y, z + 43.0 * k, 27.0 * k), (x, y, z + 161.0 * k, 14.0 * k)] m)) m;
  bar "light" (x, y + 12.0 * k, z - 86.0 * k) (x, y + 12.0 * k, z + 210.0 * k) (43.0 * k) (6.0 * k) m.

coat : Bool -> S.Sculpt -> S.Sculpt .
coat snow m =
  # Stagger the split cape so that the two sides don't read as a cylinder.
  m = S.each (S.span (-3.0) 4.0) (fn i m -> (
      x = i * 148.0;
      S.limb (if S.mod i 3.0 != 0.0 then "stripe" else "trim") [(x * 0.43, 483.0, 54.0, 86.0), (x * 0.83, 375.0, 254.0, 122.0), (x * 1.1, 116.0, 526.0, 103.0), (x * 1.25, (if snow then -189.0 else -72.0), 794.0 - 35.0 * S.abs i, 8.0)] m)) m;
  m.

spotters : S.Sculpt .
spotters =
  team = S.empty;
  team = S.each [True, False] (fn lead team -> (
      m = S.empty;
      hip = (if lead then 415.0 else 665.0);
      m = if lead then (
          m = coat False m;
          m = P.loft "stripe" [(0.0, 492.0, -49.0, 259.0, 233.0), (0.0, 762.0, -58.0, 296.0, 297.0), (0.0, 935.0, 9.0, 111.0, 144.0), (0.0, 971.0, 112.0, 11.0, 47.0)] m;
          m = S.each sides (fn s m -> (
              x = s * 137.0;
              m = bar "metal" (s * 95.0, 689.0, -354.0) (x, 694.0, -678.0) 95.0 138.0 m;
              m = bar "trim" (x, 694.0, -627.0) (x, 694.0, -679.0) 142.0 142.0 m;
              m = S.pod "light" x 694.0 (-689.0) 112.0 112.0 52.0 m;
              m = S.pod "metal" (x + 28.0) 681.0 (-733.0) 48.0 52.0 15.0 m;
              bar "trim" (s * 234.0, 760.0, -175.0) (s * 254.0, 532.0, -181.0) 25.0 10.0 m)) m;
          m)
        else (
          m = P.block "metal" 0.0 341.0 252.0 228.0 178.0 112.0 m;
          m = S.each sides (fn s m -> (
              m = bar "metal" (s * 172.0, 416.0, 298.0) (s * 243.0, 1012.0, 333.0) 27.0 12.0 m;
              m = bar "light" (s * 233.0, 944.0, 328.0) (s * 243.0, 1012.0, 333.0) 20.0 20.0 m;
              S.pod "stripe" (s * 191.0) 679.0 (-56.0) 79.0 118.0 105.0 m)) m;
          m = P.block "stripe" 0.0 798.0 (-203.0) 214.0 37.0 198.0 m;
          m = P.block "light" 0.0 731.0 (-288.0) 159.0 26.0 21.0 m;
          m = bar "trim" (454.0, 524.0, -647.0) (527.0, 592.0, -912.0) 49.0 11.0 m;
          compass 0.0 885.0 (-82.0) 0.65 m);
      m = if lead then (
          compass 0.0 951.0 28.0 0.59 m)
        else m;
      m = S.lifted hip m;
      S.place m (if lead then -356.0 else 332.0) (if lead then -235.0 else 129.0) 0.82 (if lead then 0.24 else -0.21) team)) team;
  team.

ghost : S.Sculpt .
ghost =
  m = S.empty;
  m = coat True m;
  # The snow hood falls into long jagged strips across the shoulder line.
  m = P.loft "stripe" [(0.0, 507.0, -27.0, 311.0, 253.0), (0.0, 761.0, -59.0, 285.0, 328.0), (0.0, 926.0, 23.0, 149.0, 162.0), (0.0, 951.0, 147.0, 15.0, 20.0)] m;
  m = S.each sides (fn s m -> (
      m = S.each (S.count 3.0) (fn j m -> (
          S.limb (if j == 1.0 then "trim" else "stripe") [(s * 139.0, 684.0, 38.0, 62.0), (s * (289.0 + j * 47.0), 497.0, 114.0 * j - 144.0, 109.0), (s * (447.0 + j * 58.0), 212.0 - j * 60.0, 218.0 * j - 179.0, 5.0)] m)) m;
      m = bar "metal" (66.0, 459.0, -974.0) (66.0 + s * 223.0, -281.0, -1159.0) 26.0 16.0 m;
      bar "trim" (66.0 + s * 182.0, -169.0, -1124.0) (66.0 + s * 228.0, -312.0, -1163.0) 26.0 26.0 m)) m;
  m = bar "metal" (66.0, 616.0, -388.0) (66.0, 616.0, -816.0) 80.0 115.0 m;
  m = S.pod "light" 66.0 616.0 (-818.0) 91.0 87.0 21.0 m;
  m = S.each [-815.0, -1080.0, -1211.0, -1374.0] (fn z m -> (
      P.block "stripe" 66.0 488.0 z 79.0 59.0 24.0 m)) m;
  m = bar "metal" (66.0, 478.0, -1422.0) (66.0, 478.0, -1664.0) 79.0 61.0 m;
  compass 0.0 934.0 36.0 0.52 m.

analyst : S.Sculpt .
analyst =
  m = S.empty;
  m = S.each sides (fn s m -> (
      # Wide lapels, a high collar and a double-breasted coat.
      m = S.limb "stripe" [(s * 54.0, 134.0, -229.0, 22.0), (s * 223.0, 476.0, -199.0, 81.0), (s * 235.0, 613.0, 59.0, 38.0)] m;
      m = S.limb "metal" [(s * 159.0, 345.0, 78.0, 127.0), (s * 325.0, 32.0, 276.0, 157.0), (s * 487.0, -546.0, 558.0, 86.0)] m;
      m = bar "trim" (s * 289.0, 96.0, 377.0) (s * 466.0, -523.0, 622.0) 23.0 23.0 m;
      m = S.pod "trim" (s * 72.0) 682.0 (-289.0) 72.0 39.0 14.0 m;
      m = P.block "metal" (s * 388.0) 170.0 (-570.0) 49.0 66.0 263.0 m;
      P.block "light" (s * 388.0) 244.0 (-577.0) 29.0 12.0 177.0 m)) m;
  m = P.block "metal" 0.0 151.0 (-607.0) 418.0 39.0 235.0 m;
  m = P.block "stripe" 0.0 190.0 (-607.0) 346.0 20.0 207.0 m;
  m = S.each (S.count 7.0) (fn i m -> (
      P.block "trim" (i * 85.0 - 255.0) 200.0 (-827.0) 31.0 13.0 16.0 m)) m;
  m.

relief : S.Sculpt .
relief =
  # Floating contour lines, separated from the console for independent scaling.
  m = S.empty;
  m = S.each (S.count 4.0) (fn j m -> (
      z = -805.0 + j * 96.0;
      S.limb "light" (List.map (fn i -> (i * 79.0, 33.0 + S.mod (i + 2.0 * j) 4.0 * 24.0 + (if i == 1.0 - j then 128.0 else 0.0), z, 15.0)) (S.span (-4.0) 5.0)) m)) m;
  m.

kite : S.Sculpt .
kite =
  m = S.empty;
  m = S.limbRibs "metal" 10.0 [(0.0, 22.0, -717.0, 92.0), (0.0, 70.0, -457.0, 241.0), (0.0, 109.0, -67.0, 189.0), (0.0, 111.0, 558.0, 33.0)] m;
  m = S.pod "stripe" 0.0 186.0 (-240.0) 203.0 132.0 378.0 m;
  m = S.pod "metal" 0.0 2.0 (-645.0) 207.0 196.0 182.0 m;
  m = S.pod "light" 0.0 (-4.0) (-765.0) 149.0 141.0 103.0 m;
  m = S.pod "metal" 0.0 (-5.0) (-844.0) 88.0 82.0 31.0 m;
  m = S.pod "light" (-35.0) 36.0 (-871.0) 34.0 35.0 14.0 m;
  m = compass 0.0 322.0 (-203.0) 0.88 m;
  m = S.each sides (fn s m -> (
      wing = (fn mat points lo hi m -> P.plate mat (List.map (fn (x, z) -> (s * x, z)) points) lo hi m);
      m = wing "metal" [(67.0, -394.0), (1154.0, -34.0), (1098.0, 211.0), (87.0, 231.0)] 59.0 151.0 m;
      m = wing "stripe" [(177.0, -327.0), (958.0, -61.0), (869.0, 129.0), (298.0, 104.0)] 145.0 180.0 m;
      m = wing "trim" [(922.0, -90.0), (1017.0, -56.0), (962.0, 203.0), (890.0, 209.0)] 151.0 175.0 m;
      m = bar "light" (s * 1133.0, 121.0, -7.0) (s * 1102.0, 131.0, 182.0) 28.0 28.0 m;
      m = bar "metal" (s * 352.0, 100.0, 12.0) (s * 452.0, 112.0, 801.0) 105.0 47.0 m;
      m = P.loft "stripe" [(s * 430.0, 109.0, 608.0, 85.0, 222.0), (s * 542.0, 434.0, 707.0, 51.0, 108.0)] m;
      m = bar "trim" (s * 542.0, 431.0, 618.0) (s * 542.0, 431.0, 794.0) 38.0 38.0 m;
      bar "light" (s * 352.0, 168.0, 148.0) (s * 383.0, 174.0, 299.0) 33.0 33.0 m)) m;
  P.block "metal" 0.0 133.0 716.0 482.0 34.0 86.0 m.

station : S.Sculpt .
station =
  m = S.empty;
  # Raised shoulders sit outside the five moving dish envelopes.
  m = S.each sides (fn s m -> (
      m = P.plate "metal" (List.map (fn (x, z) -> (s * x, z)) [(1420.0, -966.0), (1950.0, -956.0), (2190.0, -582.0), (2182.0, 756.0), (1830.0, 1052.0), (1460.0, 918.0)]) 81.0 823.0 m;
      m = P.plate "stripe" (List.map (fn (x, z) -> (s * x, z)) [(1618.0, -861.0), (1930.0, -822.0), (2157.0, -524.0), (2157.0, 692.0), (1866.0, 934.0), (1611.0, 788.0)]) 813.0 1026.0 m;
      m = S.each (S.count 5.0) (fn j m -> (
          m = P.block "metal" (s * 1907.0) 1034.0 (237.0 + j * 109.0) 158.0 33.0 31.0 m;
          P.block "light" (s * 2184.0) 543.0 (133.0 + j * 134.0) 21.0 46.0 44.0 m)) m;
      m = S.each [-693.0, -543.0] (fn z m -> (
          bar "trim" (s * 1744.0, 1047.0, z) (s * 2083.0, 1047.0, z + 191.0) 43.0 43.0 m)) m;
      m = bar "light" (s * 2014.0, 1027.0, -258.0) (s * 2014.0, 1027.0, 106.0) 25.0 25.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          x = s * (924.0 + j * 223.0);
          m = bar "metal" (x, 86.0, -1112.0) (x, 847.0, -823.0) 79.0 61.0 m;
          bar "trim" (x, 366.0, -1007.0) (x, 561.0, -941.0) 85.0 78.0 m)) m;
      m = S.each [-582.0, 775.0] (fn z m -> (
          m = P.block "metal" (s * 2198.0) 244.0 z 66.0 166.0 118.0 m;
          P.block "light" (s * 2198.0) 421.0 z 58.0 18.0 106.0 m)) m;
      bar "stripe" (s * 394.0, 114.0, 1099.0) (s * 1045.0, 832.0, 955.0) 98.0 98.0 m)) m;
  # North arrow above the reinforced entrance, with matching roof ID.
  m = P.block "metal" 292.0 896.0 (-956.0) 497.0 59.0 216.0 m;
  m = P.block "stripe" 292.0 963.0 (-950.0) 421.0 27.0 189.0 m;
  m = compass 292.0 1006.0 (-946.0) 0.84 m;
  m = S.each (S.count 8.0) (fn j m -> (
      P.block "light" (j * 303.0 - 1111.0) 565.0 1020.0 104.0 55.0 24.0 m)) m;
  m = S.each sides (fn s m -> (
      m = bar "trim" (1110.0 + s * 533.0, 1651.0, -332.0) (1110.0 + s * 533.0, 1651.0, 761.0) 31.0 31.0 m;
      bar "light" (1110.0 + s * 462.0, 1672.0, -317.0) (1110.0, 1672.0, -317.0) 23.0 23.0 m)) m;
  m.

lancer : S.Sculpt .
lancer =
  m = S.empty;
  # Split windblown cowl and a bright induction coil around the raised palm.
  m = S.each sides (fn s m -> (
      m = S.limb "stripe" [(s * 217.0, 428.0, -114.0, 127.0), (s * 232.0, 715.0, -85.0, 78.0), (s * 142.0, 851.0, 54.0, 67.0), (s * 61.0, 874.0, 234.0, 12.0)] m;
      m = S.limb "metal" [(s * 201.0, 467.0, 9.0, 142.0), (s * 274.0, 221.0, 278.0, 118.0), (s * 361.0 - 177.0, 16.0, 518.0, 75.0), (s * 452.0 - 290.0, 73.0, 783.0, 5.0)] m;
      m = bar "trim" (s * 236.0, 534.0, -184.0) (s * 182.0, 763.0, -149.0) 20.0 10.0 m;
      m = bar "light" (s * 168.0, 535.0, 239.0) (s * 184.0, 373.0, 324.0) 39.0 39.0 m;
      m = S.each (S.count 2.0) (fn j m -> (
          x = s * (194.0 + j * 88.0);
          S.limb "stripe" [(x, 417.0, 78.0, 84.0), (x - 51.0, 235.0, 418.0, 83.0), (x - 204.0, 152.0 - j * 93.0, 687.0, 55.0), (x - 417.0, 222.0 - j * 147.0, 845.0 - j * 117.0, 3.0)] m)) m;
      m)) m;
  m = S.each (S.count 3.0) (fn i m -> (
      z = -426.0 - 117.0 * i;
      m = bar "metal" (389.0 + 13.0 * i, 428.0 + i * 31.0, z) (395.0 + 13.0 * i, 443.0 + i * 31.0, z - 64.0) 159.0 155.0 m;
      bar "light" (395.0 + 13.0 * i, 443.0 + i * 31.0, z - 64.0) (396.0 + 13.0 * i, 445.0 + i * 31.0, z - 95.0) 164.0 158.0 m)) m;
  m = S.each (S.count 5.0) (fn j m -> (
      a = S.pi * (0.08 + 0.21 * j);
      p = (426.0 + 178.0 * Num.cos a, 516.0 + 178.0 * Num.sin a, -826.0);
      q = (426.0 + 242.0 * Num.cos a, 516.0 + 242.0 * Num.sin a, -866.0);
      m = bar "stripe" p q 36.0 23.0 m;
      S.podAt "light" q 26.0 28.0 19.0 m)) m;
  m = S.pod "light" 426.0 517.0 (-863.0) 85.0 82.0 32.0 m;
  compass (-268.0) 566.0 (-27.0) 0.58 m.

saboteur : S.Sculpt .
saboteur =
  m = S.empty;
  # The scarf forks over the radio pack. Its two tails clear the case lid.
  m = S.each (S.count 2.0) (fn j m -> (
      S.limb "stripe" [(-171.0, 545.0, 66.0, 103.0), (-336.0, 453.0, 333.0, 92.0), (-626.0, 491.0 - j * 161.0, 499.0, 71.0), (-877.0 + j * 109.0, 367.0 - j * 184.0, 655.0, 6.0)] m)) m;
  m = S.each sides (fn s m -> (
      m = P.block "metal" (s * 263.0) 401.0 (-99.0) 142.0 88.0 171.0 m;
      m = P.block "stripe" (s * 275.0) 471.0 (-92.0) 128.0 44.0 147.0 m;
      m = bar "trim" (s * 395.0, 412.0, -186.0) (s * 395.0, 412.0, -13.0) 20.0 20.0 m;
      m = bar "metal" (s * 185.0, 215.0, 254.0) (s * 190.0, 498.0, 183.0) 63.0 63.0 m;
      bar "light" (s * 192.0, 303.0, 296.0) (s * 193.0, 429.0, 267.0) 17.0 17.0 m)) m;
  m = compass (-279.0) 517.0 (-74.0) 0.61 m;
  # Bright rim of the handheld bypass key, oriented into the palm.
  m = S.each (S.count 6.0) (fn i m -> (
      rim = (fn j -> (
          a = j * S.pi / 3.0;
          (174.0 + 119.0 * Num.cos a, 357.0 + 119.0 * Num.sin a, -627.0)));
      bar "light" (rim i) (rim (i + 1.0)) 16.0 16.0 m)) m;
  m.

toolkit : S.Sculpt .
toolkit =
  # These sockets stay with the case, not the moving torso.
  m = S.empty;
  m = S.each sides (fn s m -> (
      m = P.block "stripe" (s * 414.0) 165.0 (-634.0) 44.0 105.0 239.0 m;
      m = P.block "metal" (s * 404.0) 155.0 (-816.0) 62.0 103.0 76.0 m;
      m = P.block "trim" (s * 405.0) 189.0 (-881.0) 39.0 58.0 17.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          P.block "light" (s * (152.0 + 63.0 * i)) 226.0 (-837.0) 21.0 28.0 15.0 m)) m;
      bar "metal" (s * 369.0, 270.0, -736.0) (s * 369.0, 503.0, -426.0) 18.0 18.0 m)) m;
  m = P.block "metal" 0.0 173.0 (-851.0) 129.0 56.0 31.0 m;
  P.block "light" 0.0 186.0 (-888.0) 77.0 13.0 12.0 m.

jammer : S.Sculpt .
jammer =
  m = S.empty;
  # Tapered blade aerials surround the five existing emitter tips.
  m = S.each (S.span (-2.0) 3.0) (fn i m -> (
      h = 1070.0 - S.abs i * 72.0;
      x = i * 248.0;
      m = S.limb "metal" [(i * 83.0, 476.0, 329.0, 55.0), (x * 0.86, h - 105.0, 398.0, 77.0), (x, h, 425.0, 54.0), (x * 1.16, h + 139.0, 479.0, 3.0)] m;
      m = bar "stripe" (x * 0.85, h - 105.0, 333.0) (x, h, 373.0) 46.0 36.0 m;
      m = bar "light" (x, h, 372.0) (x * 1.09, h + 89.0, 430.0) 30.0 8.0 m;
      bar "trim" (x * 0.71, h - 188.0, 421.0) (x * 0.76, h - 161.0, 426.0) 64.0 60.0 m)) m;
  m = S.each sides (fn s m -> (
      m = S.pod "metal" (s * 238.0) 671.0 (-72.0) 63.0 141.0 133.0 m;
      m = S.pod "stripe" (s * 287.0) 671.0 (-72.0) 42.0 97.0 94.0 m;
      m = S.pod "light" (s * 319.0) 671.0 (-72.0) 17.0 51.0 51.0 m;
      m = P.block "metal" (s * 254.0) 288.0 (-484.0) 38.0 53.0 185.0 m;
      m = P.block "trim" (s * 254.0) 341.0 (-616.0) 31.0 11.0 42.0 m;
      bar "stripe" (s * 204.0, 580.0, -119.0) (s * 278.0, 430.0, 181.0) 64.0 64.0 m)) m;
  m = P.block "stripe" 0.0 693.0 (-319.0) 173.0 55.0 24.0 m;
  m = P.block "light" 0.0 707.0 (-345.0) 136.0 15.0 6.0 m;
  m = P.block "metal" 0.0 399.0 377.0 261.0 159.0 68.0 m;
  compass 0.0 571.0 339.0 0.65 m.

signal : S.Sculpt .
signal =
  # Local origin at the surface of the tablet. Scaling Y raises the trace.
  m = S.empty;
  S.limb "light" (List.map (fn (i, h) -> (i * 48.0, h, -518.0, 14.0)) (S.indexedFrom (-4.0) [24.0, 37.0, 126.0, 27.0, 63.0, 194.0, 45.0, 81.0, 29.0])) m.

array : S.Sculpt .
array =
  m = S.empty;
  # Open a cyan-lit slot down the middle of the segmented roof.
  m = S.each sides (fn s m -> (
      m = S.each (S.count 3.0) (fn j m -> (
          x = 156.0 + j * 182.0;
          z = 467.0 - j * 73.0;
          m = P.plate (if j == 1.0 then "stripe" else "metal") [(s * (x - 88.0), -z), (s * (x + 86.0), (-z) + 100.0), (s * (x + 86.0), z - 100.0), (s * (x - 88.0), z)] 606.0 (989.0 - 95.0 * j) m;
          m = S.each [-1.0, 0.0, 1.0] (fn k m -> (
              P.block "stripe" (s * x) (992.0 - 95.0 * j) (k * (z - 140.0)) 74.0 16.0 36.0 m)) m;
          m)) m;
      m = bar "light" (s * 69.0, 996.0, -396.0) (s * 69.0, 996.0, 396.0) 22.0 22.0 m;
      m = S.each sides (fn t m -> (
          m = bar "trim" (s * 714.0, 782.0, t * 357.0) (s * 1109.0, 966.0, t * 357.0) 23.0 23.0 m;
          m = bar "metal" (s * 699.0, 118.0, t * 288.0) (s * 644.0, 554.0, t * 246.0) 77.0 59.0 m;
          m = bar "stripe" (s * 707.0, 113.0, t * 303.0) (s * 688.0, 301.0, t * 284.0) 71.0 66.0 m;
          m = S.each (S.count 3.0) (fn j m -> (
              P.block "trim" (s * (233.0 + j * 107.0)) 449.0 (t * (609.0 - j * 57.0)) 33.0 48.0 36.0 m)) m;
          m)) m;
      m = P.block "metal" (s * 1087.0) 939.0 0.0 29.0 27.0 368.0 m;
      m = P.block "light" (s * 1089.0) 963.0 0.0 22.0 17.0 146.0 m;
      P.block "stripe" (s * 198.0) 236.0 (-755.0) 52.0 218.0 59.0 m)) m;
  m = P.block "metal" 0.0 476.0 (-732.0) 271.0 54.0 117.0 m;
  m = compass 0.0 556.0 (-729.0) 0.55 m;
  m = bar "metal" (-494.0, 758.0, 198.0) (-494.0, 1341.0, 198.0) 44.0 15.0 m;
  S.pod "trim" (-494.0) 1342.0 198.0 46.0 64.0 46.0 m.

decoy : S.Sculpt .
decoy =
  m = S.empty;
  # A real tripod and a hollow helmet under the projected shoulder line.
  m = S.each (S.count 3.0) (fn i m -> (
      a = i * 2.0 * S.pi / 3.0;
      (x, z) = (Num.sin a, Num.cos a);
      m = bar "metal" (x * 287.0, 335.0, z * 287.0) (x * 568.0, 54.0, z * 568.0) 66.0 45.0 m;
      m = bar "trim" (x * 465.0, 141.0, z * 465.0) (x * 509.0, 97.0, z * 509.0) 62.0 57.0 m;
      P.block "stripe" (x * 566.0) 78.0 (z * 566.0) 93.0 39.0 99.0 m)) m;
  m = S.each sides (fn s m -> (
      m = S.limb "metal" [(s * 268.0, 928.0, 115.0, 84.0), (s * 258.0, 1231.0, 24.0, 72.0), (s * 118.0, 1469.0, 11.0, 78.0)] m;
      m = S.limb "trim" [(s * 236.0, 1353.0, -179.0, 21.0), (s * 126.0, 1319.0, -299.0, 43.0), (0.0, 1266.0, -334.0, 35.0), (0.0, 1189.0, -327.0, 5.0)] m;
      m = bar "stripe" (s * 186.0, 1415.0, -109.0) (0.0, 1507.0, 82.0) 47.0 21.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          # Stagger the hem, leaving the centre open above the tripod.
          x = s * (195.0 + 85.0 * j);
          S.limb (if j != 1.0 then "stripe" else "metal") [(s * 155.0, 1082.0, 52.0 * j, 123.0), (x, 849.0, 98.0 * j, 117.0), (x - 153.0, 637.0 - 72.0 * j, 143.0 * j, 84.0), (x - 285.0, 423.0 - 92.0 * j, 171.0 * j + 97.0, 5.0)] m)) m;
      m)) m;
  m = P.block "metal" (-145.0) 956.0 (-307.0) 111.0 127.0 42.0 m;
  m = S.each (S.count 3.0) (fn j m -> (
      P.block "light" (-145.0) (913.0 + j * 41.0) (-352.0) (69.0 - j * 16.0) 9.0 11.0 m)) m;
  m.

phantom : S.Sculpt .
phantom =
  m = S.empty;
  # Separate translucent arcs, so a glitch never moves the physical helmet.
  m = S.each sides (fn s m -> (
      m = S.each (S.count 3.0) (fn j m -> (
          S.limb "light" [(s * 210.0, 1171.0 - j * 74.0, -82.0, 26.0), (s * 404.0, 1167.0 - j * 74.0, -113.0, 36.0), (s * 586.0, 1001.0 - j * 74.0, -93.0, 14.0)] m)) m;
      m = S.each (S.count 7.0) (fn j m -> (
          P.block "light" (s * (539.0 + 67.0 * S.mod j 3.0)) (758.0 + j * 69.0) (128.0 * S.mod j 2.0 - 62.0) 24.0 26.0 21.0 m)) m;
      m)) m;
  m.

pair_kit : Bool -> S.Sculpt .
pair_kit shade =
  # Match the two independent crew placements from bake-ner-models.sol.
  # Each upper kit starts at its own waist, then shares the squad pivot.
  pair = S.empty;
  poses = (if shade then [(-260.0, -225.0, 0.88, 0.17), (363.0, 269.0, 0.7, -0.32)] else [(-348.0, -148.0, 0.79, 0.06), (309.0, 262.0, 0.86, -0.06)]);
  pair = S.each (S.indexed poses) (fn (n, (x, z, k, yaw)) pair -> (
      m = S.empty;
      m = S.each sides (fn s m -> (
          m = S.pod "metal" (s * 282.0) 434.0 (-76.0) 159.0 132.0 171.0 m;
          m = bar "stripe" (s * 198.0, 524.0, -197.0) (s * 398.0, 468.0, -101.0) 43.0 29.0 m;
          m = S.each (S.count 3.0) (fn i m -> (
              dx = s * (188.0 + 86.0 * i);
              S.limb (if i == 1.0 then "metal" else "stripe") [(s * 153.0, 478.0, 48.0, 87.0), (dx, 329.0, 276.0, 109.0), (dx + s * 66.0, 209.0 - i * 93.0, 509.0, 83.0), (dx + s * 133.0, 63.0 - i * 123.0, 741.0 - 45.0 * i, 4.0)] m)) m;
          m)) m;
      m = if shade then (
          # Swept hood, recessed black mask and one continuous amber slit.
          m = P.loft "stripe" [(0.0, 458.0, 80.0, 286.0, 228.0), (0.0, 737.0, -22.0, 303.0, 282.0), (0.0, 908.0, -48.0, 203.0, 296.0), (0.0, 1049.0, 142.0, 54.0, 68.0)] m;
          m = S.each sides (fn s m -> (
              m = S.limb "metal" [(s * 194.0, 474.0, -221.0, 82.0), (s * 211.0, 759.0, -253.0, 74.0), (0.0, 884.0, -371.0, 48.0)] m;
              bar "trim" (s * 161.0, 704.0, -334.0) (0.0, 679.0, -381.0) 19.0 26.0 m)) m;
          m = P.block "metal" 0.0 307.0 (-244.0) 148.0 66.0 32.0 m;
          m = S.each (S.count 4.0) (fn j m -> (
              P.block "light" (j * 57.0 - 87.0) 318.0 (-280.0) 14.0 28.0 13.0 m)) m;
          m)
        else (
          # Sealed faceted helmets and long optics distinguish the precision pair.
          m = P.loftSides "metal" 8.0 [(0.0, 547.0, -96.0, 221.0, 205.0), (0.0, 758.0, -109.0, 239.0, 253.0), (0.0, 891.0, -35.0, 159.0, 174.0), (0.0, 913.0, -23.0, 79.0, 107.0)] m;
          m = S.each sides (fn s m -> (
              m = bar "stripe" (s * 221.0, 686.0, -102.0) (s * 132.0, 851.0, 34.0) 36.0 36.0 m;
              m = S.each (S.count 3.0) (fn j m -> (
                  S.pod "light" (s * (51.0 + j * 36.0)) (632.0 + j * 46.0) (-368.0 + 13.0 * j) 23.0 23.0 21.0 m)) m;
              m)) m;
          m = bar "metal" (53.0, 622.0, -390.0) (53.0, 622.0, -819.0) 75.0 96.0 m;
          m = S.pod "light" 53.0 622.0 (-818.0) 69.0 69.0 26.0 m;
          m = S.each (S.count 3.0) (fn j m -> (
              P.block "stripe" 53.0 498.0 (-747.0 - j * 74.0) 97.0 85.0 19.0 m)) m;
          m = bar "metal" (53.0, 504.0, -1338.0) (53.0, 504.0, -1643.0) 71.0 60.0 m;
          m = bar "trim" (53.0, 504.0, -1526.0) (53.0, 504.0, -1560.0) 72.0 72.0 m;
          compass 0.0 916.0 (-33.0) 0.52 m);
      hip = (if n == 0.0 then 415.0 else 665.0);
      m = S.lifted hip m;
      S.place m x z k yaw pair)) pair;
  pair.

veil : S.Sculpt .
veil =
  m = S.empty;
  m = S.each (S.count 6.0) (fn j m -> (
      x = 436.0 + 62.0 * j;
      m = S.limb "light" [(x, 814.0 - j * 38.0, 193.0, 12.0), (x + 97.0, 632.0 - j * 51.0, 387.0, 29.0), (x + 182.0, 415.0 - j * 44.0, 593.0, 5.0)] m;
      P.block "light" (x + 122.0) (742.0 - j * 79.0) (223.0 + 38.0 * j) 17.0 19.0 18.0 m)) m;
  m.

stabilizers : S.Sculpt .
stabilizers =
  m = S.empty;
  m = S.each sides (fn s m -> (
      m = S.each sides (fn t m -> (
          m = S.limb "metal" [(s * 513.0, 418.0, t * 413.0, 144.0), (s * 776.0, 149.0, t * 636.0, 113.0), (s * 793.0, 99.0, t * 669.0, 104.0)] m;
          m = P.block "stripe" (s * 771.0) 156.0 (t * 652.0) 143.0 42.0 121.0 m;
          m = P.block "trim" (s * 789.0) 179.0 (t * 741.0) 86.0 16.0 39.0 m;
          bar "light" (s * 494.0, 442.0, t * 438.0) (s * 709.0, 232.0, t * 609.0) 28.0 28.0 m)) m;
      m = S.each (S.count 3.0) (fn j m -> (
          m = P.block "metal" (s * 676.0) 349.0 (j * 175.0 - 175.0) 158.0 146.0 63.0 m;
          P.block "stripe" (s * 676.0) 495.0 (j * 175.0 - 175.0) 113.0 23.0 44.0 m)) m;
      bar "stripe" (s * 273.0, 409.0, -662.0) (s * 444.0, 197.0, -702.0) 66.0 66.0 m)) m;
  m.

pulse_fork : S.Sculpt .
pulse_fork =
  m = S.empty;
  m = S.each sides (fn s m -> (
      # Blade edges converge on the same axis as the original charge cell.
      m = S.limb "metal" [(s * 351.0, 893.0, 295.0, 154.0), (s * 435.0, 1093.0, -194.0, 142.0), (s * 416.0, 1435.0, -856.0, 90.0), (s * 358.0, 1633.0, -1152.0, 5.0)] m;
      m = S.limb "stripe" [(s * 442.0, 971.0, 195.0, 68.0), (s * 526.0, 1119.0, -214.0, 58.0), (s * 462.0, 1498.0, -973.0, 28.0), (s * 369.0, 1628.0, -1150.0, 3.0)] m;
      m = bar "light" (s * 235.0, 1075.0, -242.0) (s * 324.0, 1520.0, -1037.0) 36.0 14.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          bar "trim" (s * 473.0, 1005.0 + 44.0 * j, -58.0 - 98.0 * j) (s * 508.0, 1135.0 + 44.0 * j, -43.0 - 98.0 * j) 16.0 16.0 m)) m;
      m = P.block "metal" (s * 253.0) 956.0 405.0 121.0 93.0 132.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          P.block "light" (s * 254.0) 1050.0 (318.0 + j * 75.0) 84.0 13.0 15.0 m)) m;
      m)) m;
  compass 0.0 1031.0 107.0 0.87 m.

wing_panels : S.Sculpt .
wing_panels =
  m = S.empty;
  # The intake rings must leave the rotating blades visible at every bank.
  m = S.each sides (fn s m -> (
      m = S.each (S.count 16.0) (fn i m -> (
          lip = (fn j -> (
              a = S.pi * j / 8.0;
              (s * (572.0 + 263.0 * Num.cos a), 176.0, 47.0 + 263.0 * Num.sin a)));
          bar (if S.mod i 4.0 == 0.0 then "light" else "stripe") (lip i) (lip (i + 1.0)) 19.0 19.0 m)) m;
      m = P.plate "stripe" (List.map (fn (x, z) -> (s * x, z)) [(232.0, 235.0), (485.0, 353.0), (818.0, 279.0), (1139.0, 333.0), (714.0, 510.0), (290.0, 492.0)]) 122.0 158.0 m;
      m = bar "metal" (s * 172.0, 139.0, -535.0) (s * 385.0, 182.0, -187.0) 51.0 70.0 m;
      m = bar "trim" (s * 170.0, 174.0, -526.0) (s * 380.0, 236.0, -185.0) 15.0 15.0 m;
      m = S.limb "stripe" [(s * 882.0, 147.0, 107.0, 61.0), (s * 1142.0, 178.0, 303.0, 76.0), (s * 1222.0, 475.0, 478.0, 9.0)] m;
      m = bar "light" (s * 1181.0, 278.0, 356.0) (s * 1219.0, 454.0, 461.0) 18.0 6.0 m;
      m = bar "metal" (s * 152.0, 282.0, 150.0) (s * 213.0, 487.0, 664.0) 72.0 21.0 m;
      m = bar "trim" (s * 151.0, 346.0, 183.0) (s * 211.0, 505.0, 662.0) 16.0 6.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          P.block "light" (s * (411.0 + 60.0 * j)) 163.0 394.0 17.0 8.0 48.0 m)) m;
      m)) m;
  compass 0.0 390.0 191.0 0.73 m.

receiver : S.Sculpt .
receiver =
  m = S.empty;
  # Use the original dish's tilted basis for both the rim and the feed.
  p = (fn i r h -> (
      a = S.pi * i / 12.0;
      (r * Num.cos a, 646.0 + 0.83 * h + 0.56 * r * Num.sin a, 0.83 * r * Num.sin a - 0.56 * h)));
  m = S.each (S.count 24.0) (fn i m -> (
      m = bar (if S.mod i 6.0 != 0.0 then "stripe" else "trim") (p i 852.0 361.0) (p (i + 1.0) 852.0 361.0) 32.0 32.0 m;
      m = bar "light" (p i 486.0 139.0) (p (i + 1.0) 486.0 139.0) 11.0 11.0 m;
      m = if S.mod i 3.0 == 0.0 then (
          S.limb "metal" [S.node (p i 210.0 (-69.0)) 42.0, S.node (p i 490.0 19.0) 43.0, S.node (p i 855.0 308.0) 23.0] m)
        else m;
      m = if S.mod i 8.0 == 6.0 then (
          m = bar "stripe" (p i 779.0 325.0) (p 0.0 0.0 855.0) 37.0 20.0 m;
          bar "trim" (p i 779.0 325.0) (p i 626.0 431.0) 44.0 36.0 m)
        else m;
      m)) m;
  m = S.each [(602.0, "light", 119.0), (689.0, "metal", 136.0), (787.0, "trim", 100.0), (852.0, "stripe", 87.0)] (fn (h, paint, r) m -> (
      bar paint (p 0.0 0.0 (h - 30.0)) (p 0.0 0.0 (h + 30.0)) r r m)) m;
  m.

vault : S.Sculpt .
vault =
  m = S.empty;
  # Trace the raised lid on its inside face. The light strips float separately.
  lid = (fn x z -> (x, 678.0 - 0.84 * z, 149.0 + 0.54 * z));
  m = S.each sides (fn s m -> (
      m = bar "stripe" (lid (s * 598.0) (-398.0)) (lid (s * 598.0) 384.0) 53.0 53.0 m;
      m = bar "metal" (lid (s * 547.0) 211.0) (s * 545.0, 330.0, -316.0) 33.0 33.0 m;
      m = bar "trim" (lid (s * 561.0) (-323.0)) (lid (s * 561.0) (-146.0)) 56.0 56.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          P.block "light" (s * 420.0) 388.0 (-209.0 + j * 111.0) 29.0 14.0 36.0 m)) m;
      m = P.block "stripe" (s * 478.0) 231.0 (-501.0) 124.0 148.0 45.0 m;
      m = P.block "trim" (s * 478.0) 237.0 (-553.0) 55.0 42.0 13.0 m;
      m = bar "metal" (s * 657.0, 346.0, -496.0) (s * 649.0, 346.0, 369.0) 51.0 51.0 m;
      S.limb "light" [S.node (lid 0.0 (-245.0)) 18.0, S.node (lid (s * 210.0) 0.0) 23.0, S.node (lid 0.0 226.0) 14.0] m)) m;
  m = P.block "metal" 0.0 195.0 (-558.0) 141.0 151.0 39.0 m;
  P.block "light" 0.0 239.0 (-600.0) 82.0 18.0 8.0 m.

packets : S.Sculpt .
packets =
  m = S.empty;
  m = S.each (S.count 3.0) (fn i m -> (
      P.block "light" 0.0 (400.0 + i * 61.0) (-273.0) (249.0 - i * 56.0) 13.0 10.0 m)) m;
  m = S.each (S.count 5.0) (fn i m -> (
      P.block "light" (i * 86.0 - 172.0) 548.0 (-88.0) 23.0 9.0 (109.0 - 15.0 * i) m)) m;
  m.

spire : S.Sculpt .
spire =
  m = S.empty;
  m = S.each sides (fn s m -> (
      m = S.each sides (fn j m -> (
          m = bar "metal" (s * 555.0, 295.0, j * 307.0) (s * 126.0, 795.0, j * 98.0) 85.0 43.0 m;
          m = bar "trim" (s * 497.0, 431.0, j * 306.0) (s * 390.0, 549.0, j * 255.0) 22.0 22.0 m;
          P.block "stripe" (s * 530.0) 302.0 (j * 284.0) 141.0 45.0 156.0 m)) m;
      m = S.limb "stripe" [(s * 502.0, 483.0, 0.0, 10.0), (s * 379.0, 845.0, 0.0, 101.0), (s * 158.0, 1430.0, 0.0, 29.0)] m;
      m = bar "light" (s * 458.0, 641.0, -53.0) (s * 208.0, 1311.0, -65.0) 24.0 8.0 m;
      m = bar "metal" (0.0, 466.0, s * 302.0) (0.0, 1160.0, s * 143.0) 71.0 29.0 m;
      bar "light" (0.0, 540.0, s * 358.0) (0.0, 1098.0, s * 181.0) 25.0 12.0 m)) m;
  m = S.each [(1168.0, 176.0), (1550.0, 116.0), (1822.0, 62.0)] (fn (y, r) m -> (
      P.loft "trim" [(0.0, y, 0.0, r, r), (0.0, y + 46.0, 0.0, r - 7.0, r - 7.0)] m)) m;
  m.

canopy : S.Sculpt .
canopy =
  m = S.empty;
  # Thin meridians keep the tiles beneath the interference field legible.
  m = S.each (S.count 8.0) (fn i m -> (
      a = i * S.pi / 4.0;
      S.limbRibs "light" 4.0 (List.map (fn (r, y, w) -> (r * Num.cos a, y, r * Num.sin a, w)) [(0.0, 1966.0, 8.0), (366.0, 1910.0, 12.0), (711.0, 1710.0, 10.0), (956.0, 1401.0, 4.0)]) m)) m;
  m.

# Fixed flanking radar bastions with swept crowns and forward-facing optical slits.
bastion : S.Sculpt .
bastion = S.each sides (fn side m ->
  x=side*540.0;
  m=P.loft "metal" [(x,40.0,180.0,194.0,370.0),(x,240.0,200.0,169.0,298.0)] m;
  m=P.loft "stripe" [(x,238.0,200.0,172.0,302.0),(x+side*82.0,815.0,284.0,158.0,218.0),
    (x+side*114.0,1010.0,326.0,98.0,133.0)] m;
  m=bar "trim" (x,238.0,-108.0) (x+side*82.0,821.0,60.0) 51.0 28.0 m;
  m=P.block "light" (x+side*82.0) 819.0 60.0 177.0 53.0 34.0 m;
  # Wide optical arrays cant outward at the rear, clear of the moving fork.
  tip=x+side*142.0;
  m=P.loft "metal" [(tip,1001.0,328.0,80.0,86.0),(tip,1175.0,371.0,251.0,126.0)] m;
  P.loft "light" [(tip,1175.0,371.0,222.0,99.0),(tip,1190.0,371.0,206.0,87.0)] m) S.empty.

out = "models/units/scouts.fpr".

# Every model by mesh prefix with its pivot height, in the order the file lists them.
models = [
  ("field103", spotters, 430.0), ("field104", kite, 0.0), ("field105", ghost, 0.0),
  ("field106", analyst, 0.0), ("fieldRelief", relief, 0.0), ("district5", station, 0.0),
  ("field107", lancer, 0.0), ("field108", saboteur, 0.0), ("field109", jammer, 0.0),
  ("field110", array, 0.0), ("fieldCase", toolkit, 0.0), ("fieldTrace", signal, 0.0),
  ("field111", decoy, 0.0), ("fieldProjection", phantom, 0.0),
  ("field112", pair_kit True, 402.0), ("fieldVeil", veil, 0.0),
  ("field113", pulse_fork, 0.0), ("fieldFeet", stabilizers, 0.0),
  ("field114", pair_kit False, 421.0),
  ("field115", wing_panels, 0.0), ("field116", receiver, 0.0),
  ("field117", vault, 0.0), ("fieldPackets", packets, 0.0),
  ("field118", spire, 0.0), ("fieldCanopy", canopy, 0.0), ("field119", bastion, 0.0)].

# The models that are light alone: projections, traces and canopies.
glows = ["fieldRelief", "fieldTrace", "fieldProjection", "fieldVeil", "fieldPackets", "fieldCanopy"].

meshes = L.concatMap (fn (key, m, pivot) ->
    paints = if List.any (fn glow -> glow == key) glows then ["light"] else ["light", "trim", "metal", "stripe"];
    _ = S.check (S.hasExactly paints m) "{key} uses exactly its paints";
    List.map (fn (paint, faces) -> ("{key}_{paint}", S.lowered pivot faces)) (S.groups m))
  models.

> writePath out (S.model "# Generated by scripts/bake-scouts.sol. Crew and kit share their waist pivot." meshes).
