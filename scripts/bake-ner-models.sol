# Intent: bake the NER miniatures into models/units/ner.fpr, in millitiles, forward -Z.
# Crew pivot at the waist: each card's pivot height is taken off every group except the
# fixed ones, which stay planted. Run from the repository root:
#
#   sol scripts/bake-ner-models.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

# Raised corners leave a bevel highlight even at the battlefield camera scale.
specialist_head : String -> S.Sculpt -> S.Sculpt .
specialist_head role m =
  # Shared face, distinct hair silhouettes and field equipment.
  m = S.pod "hair" 0.0 739.0 (-66.0) 183.0 142.0 193.0 m;
  m = S.pod "skin" 0.0 634.0 (-265.0) 30.0 44.0 35.0 m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.pod "skin" (s * 150.0) 632.0 (-82.0) 27.0 48.0 27.0 m;
      m = S.limb "boots" [(s * 22.0, 721.0, -268.0, 12.0), (s * 116.0, 741.0, -220.0, 15.0)] m;
      m = S.pod "boots" (s * 66.0) 678.0 (-262.0) 30.0 14.0 15.0 m;
      S.pod "amber" (s * 66.0) 682.0 (-275.0) 11.0 9.0 7.0 m)) m;
  m = S.limb "boots" [(-46.0, 581.0, -248.0, 8.0), (0.0, 579.0, -261.0, 9.0), (46.0, 581.0, -248.0, 8.0)] m;
  m = if role == "lancer" then (
      # Gathered braids spill out of a raised, open cowl.
      m = P.loft "violet" [(0.0, 420.0, 78.0, 271.0, 188.0), (0.0, 679.0, 100.0, 235.0, 142.0), (0.0, 831.0, 64.0, 175.0, 122.0)] m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.limb "violet" [(s * 198.0, 487.0, -164.0, 72.0), (s * 215.0, 710.0, -142.0, 65.0), (s * 134.0, 834.0, 40.0, 57.0)] m;
          S.pod "cyan" (s * 168.0) 617.0 (-131.0) 21.0 32.0 23.0 m)) m;
      m = S.each (S.span (-3.0) 4.0) (fn i m -> (
          x = i * 46.0;
          S.limb "hair" [(x, 790.0 - S.abs i * 8.0, -214.0, 27.0), (x - 38.0, 874.0 - S.abs i * 12.0, -99.0, 44.0), (x * 0.65, 879.0, 82.0, 36.0), (x * 0.74, 817.0 + S.mod i 2.0 * 34.0, 219.0, 30.0)] m)) m;
      m = S.pod "hair" (-30.0) 843.0 186.0 132.0 103.0 134.0 m;
      S.limb "team" [(-114.0, 848.0, 262.0, 14.0), (45.0, 849.0, 295.0, 18.0)] m)
    else if role == "sapper" then (
      # Swept copper spikes, high cloth mask and scarf tails.
      m = S.each (S.span (-3.0) 4.0) (fn i m -> (
          x = i * 46.0;
          m = S.limb "hair" [(x + 50.0, 776.0, -138.0, 69.0), (x, 868.0 - S.abs i * 14.0, -132.0, 64.0), (x - 124.0, 848.0 + i * 20.0, -221.0, 3.0)] m;
          S.limb "hair" [(x, 758.0, 40.0, 64.0), (x - 70.0, 846.0, 63.0, 55.0), (x - 139.0, 775.0 + i * 30.0, 174.0, 3.0)] m)) m;
      m = P.loft "violet" [(0.0, 441.0, -99.0, 219.0, 194.0), (0.0, 577.0, -114.0, 205.0, 217.0), (0.0, 645.0, -117.0, 169.0, 185.0)] m;
      m = S.each (S.count 2.0) (fn i m -> (
          m = S.limb "ink" [(-161.0, 569.0 - i * 51.0, -217.0, 14.0), (12.0, 583.0 - i * 55.0, -325.0, 17.0), (166.0, 595.0 - i * 54.0, -219.0, 11.0)] m;
          S.limb "violet" [(-131.0, 511.0, 101.0, 65.0), (-305.0, 446.0, 277.0, 60.0), (-510.0, 350.0 - i * 99.0, 421.0, 48.0), (-698.0 + i * 107.0, 394.0 - i * 132.0, 512.0, 4.0)] m)) m;
      m)
    else (
      m = S.each (S.count 6.0) (fn i m -> (
          S.limb "hair" [(133.0, 756.0, -158.0 + i * 46.0, 47.0), (38.0, 865.0, -178.0 + i * 41.0, 60.0), (-137.0, 806.0, -141.0 + i * 38.0, 54.0), (-197.0, 715.0, -135.0 + i * 37.0, 6.0)] m)) m;
      m = P.block "boots" 0.0 683.0 (-254.0) 173.0 61.0 58.0 m;
      m = P.block "violet" 0.0 688.0 (-288.0) 156.0 43.0 36.0 m;
      m = P.block "cyan" 0.0 696.0 (-326.0) 115.0 11.0 6.0 m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.pod "boots" (s * 180.0) 669.0 (-57.0) 81.0 119.0 122.0 m;
          m = S.pod "pads" (s * 233.0) 669.0 (-57.0) 48.0 82.0 87.0 m;
          S.pod "violet" (s * 274.0) 669.0 (-57.0) 23.0 56.0 58.0 m)) m;
      m);
  m.

specialist_kit : String -> S.Sculpt -> S.Sculpt .
specialist_kit role m =
  m = if role == "lancer" then (
      # Broad induction gauntlet. The open palm is the origin of the pulse.
      m = S.limbRibs "ink" 10.0 [(375.0, 392.0, -322.0, 119.0), (423.0, 492.0, -704.0, 101.0)] m;
      m = S.each (S.count 4.0) (fn i m -> (
          S.limbRibs "cyan" 10.0 [(386.0 + i * 9.0, 411.0 + i * 19.0, -399.0 - i * 70.0, 128.0 - i * 4.0), (388.0 + i * 9.0, 418.0 + i * 19.0, -426.0 - i * 70.0, 128.0 - i * 4.0)] m)) m;
      m = S.pod "boots" 426.0 515.0 (-793.0) 123.0 126.0 64.0 m;
      m = S.pod "cyan" 426.0 518.0 (-852.0) 53.0 52.0 19.0 m;
      m = S.each (S.count 4.0) (fn i m -> (
          x = 338.0 + i * 58.0;
          S.limb "boots" [(x, 555.0, -793.0, 34.0), (x + i * 21.0 - 31.0, 666.0, -812.0, 28.0), (x + i * 34.0 - 52.0, 720.0 - S.abs (1.0 - i) * 24.0, -842.0, 21.0)] m)) m;
      m = S.limb "boots" [(350.0, 502.0, -787.0, 44.0), (256.0, 552.0, -832.0, 27.0)] m;
      m = S.each [-1.0, 1.0] (fn i m -> (
          m = S.limb "pads" [(i * 176.0, 230.0, 245.0, 65.0), (i * 206.0, 517.0, 216.0, 69.0)] m;
          S.limb "cyan" [(i * 194.0, 452.0, 238.0, 74.0), (i * 200.0, 491.0, 232.0, 72.0)] m)) m;
      m)
    else if role == "sapper" then (
      # Open instrument case at the feet, braced lid with two bright latches.
      m = P.block "case" 0.0 120.0 (-623.0) 413.0 115.0 205.0 m;
      m = P.block "lining" 0.0 235.0 (-619.0) 369.0 13.0 168.0 m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = P.block "clamp" (s * 299.0) 167.0 (-823.0) 51.0 49.0 22.0 m;
          m = P.block "clamp" (s * 379.0) 139.0 (-627.0) 24.0 109.0 186.0 m;
          P.block "lining" (s * 179.0) 273.0 (-584.0) 98.0 40.0 84.0 m)) m;
      m = P.block "case" 0.0 360.0 (-419.0) 392.0 146.0 32.0 m;
      m = P.block "lining" 0.0 372.0 (-450.0) 352.0 117.0 11.0 m;
      m = P.block "cyan" 178.0 313.0 (-596.0) 99.0 14.0 90.0 m;
      m = S.limbRibs "cyan" 6.0 [(164.0, 335.0, -566.0, 74.0), (164.0, 375.0, -566.0, 74.0)] m;
      P.block "amber" (-228.0) 284.0 246.0 32.0 37.0 29.0 m)
    else (
      # Five splayed vanes and a handheld signal display.
      m = P.block "ink" 0.0 420.0 296.0 246.0 142.0 94.0 m;
      m = S.each (S.span (-2.0) 3.0) (fn i m -> (
          h = 1070.0 - S.abs i * 72.0;
          x = i * 248.0;
          m = S.limb "boots" [(i * 73.0, 415.0, 321.0, 46.0), (x, h, 425.0, 33.0)] m;
          m = S.limb "violet" [(x * 0.77, h - 121.0, 402.0, 39.0), (x, h, 425.0, 36.0)] m;
          S.pod "signal" x h 425.0 35.0 43.0 35.0 m)) m;
      m = P.block "pads" 0.0 394.0 395.0 168.0 94.0 21.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          P.block "signal" 0.0 (345.0 + i * 46.0) 418.0 (43.0 + 42.0 * i) 11.0 8.0 m)) m;
      m = P.block "boots" 0.0 267.0 (-479.0) 248.0 28.0 145.0 m;
      m = P.block "cyan" 0.0 299.0 (-482.0) 210.0 10.0 119.0 m;
      m = S.each (S.count 5.0) (fn i m -> (
          P.block "signal" (i * 65.0 - 130.0) 314.0 (-457.0) 17.0 16.0 (25.0 + i * 13.0) m)) m;
      m);
  m.

mask : Bool -> S.Sculpt -> S.Sculpt .
mask shade m =
  # A narrow amber slit under the hood, or the marksmen's studded black visor.
  m = if shade then (
      m = P.loft "violet" [(0.0, 437.0, 0.0, 270.0, 216.0), (0.0, 693.0, -44.0, 255.0, 240.0), (0.0, 843.0, -91.0, 203.0, 239.0), (0.0, 917.0, -60.0, 104.0, 102.0)] m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.limb "ink" [(s * 191.0, 461.0, -161.0, 88.0), (s * 169.0, 726.0, -219.0, 84.0), (0.0, 844.0, -317.0, 65.0)] m;
          S.limb "violet" [(s * 230.0, 498.0, -171.0, 30.0), (s * 202.0, 750.0, -253.0, 32.0), (0.0, 870.0, -331.0, 26.0)] m)) m;
      m = P.loft "boots" [(0.0, 474.0, -262.0, 47.0, 77.0), (0.0, 667.0, -224.0, 181.0, 136.0), (0.0, 812.0, -192.0, 122.0, 118.0)] m;
      m = S.limb "amber" [(-136.0, 686.0, -298.0, 9.0), (0.0, 667.0, -361.0, 18.0), (136.0, 686.0, -298.0, 9.0)] m;
      m = S.each (S.count 4.0) (fn i m -> (
          P.block "cyan" (i * 42.0 - 63.0) 309.0 (-240.0) 10.0 22.0 7.0 m)) m;
      m)
    else (
      m = P.loft "pads" [(0.0, 527.0, -81.0, 170.0, 169.0), (0.0, 695.0, -92.0, 213.0, 218.0), (0.0, 817.0, -87.0, 176.0, 179.0), (0.0, 862.0, -66.0, 81.0, 101.0)] m;
      m = S.pod "boots" 0.0 680.0 (-232.0) 182.0 160.0 131.0 m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.pod "ink" (s * 182.0) 660.0 (-86.0) 45.0 87.0 94.0 m;
          m = S.pod "cyan" (s * 221.0) 669.0 (-86.0) 12.0 18.0 23.0 m;
          m = S.each (S.count 3.0) (fn i m -> (
              S.pod "cyan" (s * (48.0 + i * 20.0)) (622.0 + i * 51.0) (-358.0 + i * 7.0) 13.0 15.0 17.0 m)) m;
          m)) m;
      m);
  # Ragged layers drape across the back, longer on the outside shoulder.
  m = P.loft "ink" [(-42.0, -79.0, 401.0, 444.0, 69.0), (0.0, 178.0, 335.0, 452.0, 114.0), (0.0, 407.0, 163.0, 363.0, 146.0)] m;
  m = S.each (S.span (-3.0) 4.0) (fn i m -> (
      x = i * 119.0;
      bottom = 64.0 - S.abs i * 63.0 - S.mod i 2.0 * 91.0;
      m = S.limb "ink" [(x * 0.54, 499.0, 31.0, 101.0), (x * 0.93, 308.0, 301.0, 111.0), (x * 1.18, bottom, 458.0, 49.0)] m;
      S.limb "violet" [(x * 0.75, 441.0, 232.0, 51.0), (x, 277.0, 397.0, 39.0), (x * 1.18, bottom + 35.0, 504.0, 12.0)] m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      S.limb "violet" [(s * 318.0, 442.0, 90.0, 55.0), (s * 245.0, 508.0, -146.0, 59.0), (0.0, 420.0, -295.0, 51.0)] m)) m;
  m.

squad : Bool -> S.Sculpt .
squad shade =
  m = S.empty;
  poses = if shade then (
      [("shade", -260.0, -225.0, 0.88, 0.17), ("shadow", 363.0, 269.0, 0.7, -0.32)])
    else (
      [("low", -348.0, -148.0, 0.79, 0.06), ("high", 309.0, 262.0, 0.86, -0.06)]);
  m = S.each poses (fn (role, x, z, k, yaw) m -> (
      S.place (scout role) x z k yaw m)) m;
  m.

dummy : S.Sculpt .
dummy =
  m = S.empty;
  m = S.limb "boots" [(0.0, 130.0, 0.0, 43.0), (0.0, 878.0, 0.0, 65.0)] m;
  m = S.each (S.count 3.0) (fn i m -> (
      a = i * 2.0 * S.pi / 3.0;
      (x, z) = (553.0 * Num.sin a, 553.0 * Num.cos a);
      m = S.limb "pads" [(0.0, 626.0, 0.0, 57.0), (x, 58.0, z, 40.0)] m;
      m = S.limb "ink" [(0.0, 205.0, 0.0, 31.0), (x * 0.66, 232.0, z * 0.66, 24.0)] m;
      m = P.block "boots" x 41.0 z 88.0 40.0 86.0 m;
      S.limb "amber" [(x * 0.84, 144.0, z * 0.84, 44.0), (x * 0.9, 112.0, z * 0.9, 42.0)] m)) m;
  m = P.loft "pads" [(0.0, 614.0, 0.0, 127.0, 131.0), (0.0, 870.0, 0.0, 161.0, 150.0)] m;
  m = P.loft "ink" [(0.0, 1120.0, 0.0, 231.0, 230.0), (0.0, 1324.0, 0.0, 275.0, 264.0), (0.0, 1462.0, 0.0, 193.0, 207.0), (0.0, 1502.0, 0.0, 96.0, 116.0)] m;
  m = S.pod "boots" 0.0 1248.0 (-179.0) 230.0 151.0 131.0 m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.limb "amber" [(s * 219.0, 1341.0, -188.0, 14.0), (s * 120.0, 1312.0, -284.0, 34.0), (0.0, 1281.0, -315.0, 42.0), (0.0, 1196.0, -307.0, 7.0)] m;
      m = S.pod "team" (s * 233.0) 1258.0 (-16.0) 41.0 55.0 76.0 m;
      m = S.each (S.count 2.0) (fn j m -> (
          S.limb "holo" [(s * 181.0, 1120.0 - j * 73.0, 0.0, 91.0), (s * 362.0, 1056.0 - j * 73.0, 0.0, 94.0), (s * 497.0, 931.0 - j * 73.0, 0.0, 19.0)] m)) m;
      m = S.each (S.count 6.0) (fn j m -> (
          P.block "bits" (s * (451.0 + j * 31.0)) (887.0 + S.mod (j * 97.0) 292.0) (Num.pow (-1.0) j * 94.0) 19.0 20.0 18.0 m)) m;
      m)) m;
  m = P.loft "ink" [(-82.0, 606.0, 0.0, 475.0, 326.0), (0.0, 902.0, 0.0, 334.0, 249.0)] m;
  m = S.each (S.count 14.0) (fn i m -> (
      a = i * S.pi / 7.0;
      (x, z) = (Num.sin a, Num.cos a);
      S.limb (if S.mod i 3.0 == 1.0 then "ink" else "violet") [(x * 176.0, 1110.0, z * 149.0, 103.0), (x * 303.0, 893.0, z * 214.0, 104.0), (x * 534.0 - 119.0, 561.0 - S.mod (i * 59.0) 243.0, z * 350.0, 9.0)] m)) m;
  m = P.loft "violet" [(0.0, 877.0, 0.0, 343.0, 265.0), (0.0, 1058.0, 0.0, 327.0, 275.0), (0.0, 1135.0, 0.0, 237.0, 231.0)] m;
  m = P.block "boots" (-138.0) 957.0 (-264.0) 83.0 93.0 39.0 m;
  P.block "holo" (-138.0) 941.0 (-306.0) 54.0 17.0 6.0 m.

battery : S.Sculpt .
battery =
  m = S.empty;
  m = P.loftSides "ink" 8.0 [(0.0, 45.0, 0.0, 872.0, 772.0), (0.0, 342.0, 0.0, 785.0, 722.0), (0.0, 527.0, 0.0, 584.0, 515.0)] m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.each [-1.0, 1.0] (fn j m -> (
          m = S.limb "pads" [(s * 477.0, 377.0, j * 379.0, 142.0), (s * 749.0, 86.0, j * 630.0, 123.0)] m;
          m = P.block "boots" (s * 746.0) 64.0 (j * 635.0) 193.0 61.0 173.0 m;
          m = P.block "amber" (s * 745.0) 139.0 (j * 711.0) 81.0 20.0 34.0 m;
          P.block "violet" (s * 358.0) 301.0 (j * 637.0) 62.0 153.0 48.0 m)) m;
      m = P.block "pads" (s * 738.0) 264.0 0.0 76.0 151.0 287.0 m;
      m = P.block "pads" 0.0 278.0 (s * 709.0) 237.0 171.0 59.0 m;
      m = S.each [-1.0, 1.0] (fn j m -> (
          m = S.limb "violet" [(j * 140.0, 181.0, s * 774.0, 21.0), (0.0, 396.0, s * 774.0, 29.0)] m;
          S.limb "team" [(j * 104.0, 392.0, s * 774.0, 13.0), (0.0, 187.0, s * 774.0, 18.0)] m)) m;
      m = S.each (S.count 4.0) (fn i m -> (
          P.block "team" (s * 817.0) 258.0 (i * 103.0 - 158.0) 8.0 67.0 20.0 m)) m;
      m)) m;
  m = P.loft "boots" [(0.0, 502.0, 0.0, 507.0, 476.0), (0.0, 671.0, 0.0, 435.0, 406.0)] m;
  m = P.loft "charge" [(0.0, 552.0, 0.0, 491.0, 453.0), (0.0, 590.0, 0.0, 482.0, 447.0)] m;
  m = P.loft "turret" [(0.0, 635.0, 0.0, 403.0, 382.0), (0.0, 822.0, 45.0, 478.0, 433.0), (0.0, 1012.0, 81.0, 306.0, 318.0)] m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.limb "rail" [(s * 317.0, 866.0, 311.0, 185.0), (s * 370.0, 1015.0, -132.0, 146.0), (s * 362.0, 1458.0, -877.0, 23.0)] m;
      m = S.limb "trim" [(s * 458.0, 880.0, 279.0, 61.0), (s * 479.0, 1067.0, -151.0, 57.0), (s * 375.0, 1469.0, -885.0, 14.0)] m;
      m = S.limb "arc" [(s * 228.0, 1008.0, -208.0, 33.0), (s * 266.0, 1127.0, -418.0, 34.0), (s * 329.0, 1414.0, -833.0, 11.0)] m;
      m = P.block "indicator" (s * 497.0) 924.0 0.0 21.0 16.0 85.0 m;
      m = S.each (S.count 4.0) (fn i m -> (
          P.block "rail" (s * 174.0) (828.0 + i * 43.0) (455.0 - i * 27.0) 100.0 15.0 35.0 m)) m;
      m)) m;
  m = S.limbRibs "rail" 12.0 [(0.0, 842.0, -157.0, 211.0), (0.0, 1048.0, -430.0, 178.0)] m;
  S.limbRibs "arc" 12.0 [(0.0, 1049.0, -430.0, 151.0), (0.0, 1082.0, -485.0, 133.0)] m.

scout : String -> S.Sculpt .
scout role =
  m = S.empty;
  (sniper, jack, caller) = (role == "ghost", role == "jack", role == "guide");
  specialist = S.among role ["lancer", "sapper", "jammer"];
  shade = S.among role ["shade", "shadow"];
  marksman = S.among role ["low", "high"];
  kneel = sniper or S.among role ["eyes", "sapper", "low", "shade"];
  hip = (if kneel then 415.0 else 665.0);
  cloth = (if sniper then "snow" else if jack or shade or marksman then "ink" else "violet");
  m = S.each [-1.0, 1.0] (fn s m -> (
      back = kneel and s == 1.0;
      foot = (if back then 460.0 else if kneel then -322.0 else s * 134.0);
      knee = (if back then 65.0 else if kneel then -350.0 else foot - 38.0);
      x = 206.0 * s;
      m = S.limbRibs "boots" 8.0 [(x, 100.0, foot, 89.0), (x, (if back then 119.0 else 331.0), knee, 97.0), (s * 145.0, hip, 0.0, 129.0)] m;
      m = P.block "boots" x 48.0 (foot - 59.0) 106.0 46.0 167.0 m;
      m = P.loft "boots" [(x, 81.0, foot - 55.0, 113.0, 152.0), (x, 130.0, foot - 40.0, 105.0, 124.0), (x, 173.0, foot, 87.0, 83.0)] m;
      m = P.block "pads" x 105.0 (foot - 159.0) 93.0 30.0 69.0 m;
      m = if not back then (
          m = S.limb "pads" [(x, 178.0, foot, 94.0), (x, 208.0, foot, 98.0)] m;
          S.limb "boots" [(x, 347.0, knee, 109.0), (s * 161.0, hip - 46.0, 0.0, 124.0)] m)
        else m;
      m = P.block "pads" x (if back then 110.0 else 328.0) (knee - 63.0) 97.0 92.0 67.0 m;
      P.block "pads" (s * 231.0) (hip - 38.0) 0.0 71.0 93.0 96.0 m)) m;
  m = S.renamed "boots" "legs" m;
  m = S.renamed "pads" "shins" m;
  # Upper body local origin is the belt. Legs stay planted during a scan.
  m = P.loft "ink" [(0.0, -80.0, 0.0, 222.0, 147.0), (0.0, 100.0, 12.0, 188.0, 126.0), (0.0, 390.0, -48.0, 289.0, 190.0), (0.0, 498.0, -61.0, 222.0, 126.0)] m;
  m = P.block "pads" 0.0 290.0 (-190.0) 187.0 136.0 47.0 m;
  m = P.block "boots" 0.0 316.0 152.0 209.0 181.0 102.0 m;
  m = P.block "pads" 0.0 352.0 234.0 171.0 99.0 42.0 m;
  m = P.block "ink" 0.0 344.0 277.0 136.0 75.0 12.0 m;
  m = S.each (S.span (-1.0) 2.0) (fn i m -> (
      m = P.block "ink" (i * 115.0) 144.0 (-180.0) 52.0 72.0 53.0 m;
      P.block "pads" (i * 115.0) 185.0 (-223.0) 52.0 23.0 21.0 m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.limb "pads" [(s * 156.0, 213.0, -226.0, 23.0), (s * 186.0, 448.0, -158.0, 41.0), (s * 140.0, 472.0, 134.0, 32.0)] m;
      P.block "team" (s * 240.0) 43.0 0.0 47.0 39.0 93.0 m)) m;
  # The split compass is deliberately broad enough to show from behind.
  m = S.each [-1.0, 1.0] (fn side m -> (
      m = S.limb "violet" [(side * 119.0, 284.0, 288.0, 19.0), (0.0, 391.0, 288.0, 26.0)] m;
      S.limb "team" [(side * 86.0, 403.0, 286.0, 13.0), (0.0, 300.0, 288.0, 17.0)] m)) m;
  m = S.limb "team" [(0.0, 273.0, 293.0, 4.0), (0.0, 353.0, 294.0, 33.0), (0.0, 437.0, 293.0, 3.0)] m;
  m = if jack or sniper then (
      # Split storm coat / wind-blown, uneven snow mantle.
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = P.loft cloth [(s * 223.0, (-hip) + 92.0, 382.0, 238.0, 148.0), (s * 153.0, 24.0, 216.0, 171.0, 140.0), (s * 132.0, 405.0, 92.0, 181.0, 176.0), (s * 97.0, 489.0, 17.0, 128.0, 94.0)] m;
          S.limb "violet" [(s * 337.0, (-hip) + 135.0, 446.0, 29.0), (s * 249.0, 36.0, 312.0, 24.0), (s * 212.0, 332.0, 208.0, 17.0)] m)) m;
      m)
    else m;
  m = if sniper then (
      m = S.each (S.count 9.0) (fn i m -> (
          x = (i - 4.0) * 89.0;
          S.limb (if S.mod i 3.0 == 0.0 then "silver" else "snow") [(x * 0.6, 428.0, 135.0, 77.0), (x * 0.91, 137.0, 325.0, 87.0), (x * 1.23, -175.0 - S.mod (i * 71.0) 200.0, 605.0, 6.0)] m)) m;
      m)
    else m;
  m = if caller then (
      m = S.limb "ink" [(-143.0, 427.0, 229.0, 31.0), (-226.0, 849.0, 278.0, 18.0)] m;
      S.pod "amber" (-226.0) 850.0 278.0 28.0 34.0 28.0 m)
    else m;
  # Faces sit in shadow within the hood. Jack has swept silver hair and spectacles.
  m = P.loft cloth [(0.0, 388.0, -42.0, 237.0, 212.0), (0.0, 521.0, -66.0, 261.0, 228.0), (0.0, 559.0, -71.0, 198.0, 174.0)] m;
  m = if not (shade or marksman) then (
      S.pod "skin" 0.0 649.0 (-116.0) 162.0 184.0 164.0 m)
    else m;
  m = if jack or caller then (
      m = S.pod "skin" 0.0 631.0 (-267.0) 32.0 42.0 35.0 m;
      m = S.limb "boots" [(-54.0, 581.0, -248.0, 8.0), (0.0, 580.0, -263.0, 10.0), (54.0, 583.0, -249.0, 7.0)] m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.pod "skin" (s * 151.0) 637.0 (-90.0) 23.0 44.0 29.0 m;
          m = S.limb "boots" [(s * 29.0, 725.0, -267.0, 12.0), (s * 121.0, 745.0, -217.0, 15.0)] m;
          m = if caller then (
              m = S.pod "boots" (s * 72.0) 686.0 (-265.0) 40.0 24.0 19.0 m;
              S.pod "amber" (s * 72.0) 692.0 (-281.0) 22.0 10.0 9.0 m)
            else m;
          m)) m;
      m)
    else m;
  m = if shade or marksman then (
      mask shade m)
    else if specialist then (
      specialist_head role m)
    else if jack then (
      m = S.limb "boots" [(-117.0, 691.0, -270.0, 13.0), (116.0, 691.0, -270.0, 13.0)] m;
      m = S.pod "silver" 0.0 725.0 (-67.0) 186.0 151.0 173.0 m;
      m = S.each (S.span (-2.0) 3.0) (fn i m -> (
          S.limb (if S.oneOf i [-2.0, 1.0] then "snow" else "silver") [(i * 65.0, 776.0, -235.0, 38.0), (i * 66.0 - 32.0, 847.0, -118.0, 57.0), (i * 59.0 - 53.0, 764.0, 120.0, 12.0)] m)) m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.pod "amber" (s * 73.0) 679.0 (-265.0) 69.0 44.0 18.0 m;
          m = S.limb "ink" [(s * 132.0, 675.0, -254.0, 15.0), (s * 161.0, 668.0, -59.0, 14.0)] m;
          S.limb "violet" [(s * 44.0, 198.0, -243.0, 25.0), (s * 209.0, 484.0, -181.0, 65.0), (s * 208.0, 567.0, -48.0, 38.0)] m)) m;
      m = S.pod "pads" 0.0 536.0 (-211.0) 112.0 38.0 43.0 m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.limb "pads" [(s * 133.0, 631.0, -170.0, 18.0), (s * 81.0, 553.0, -233.0, 31.0), (0.0, 534.0, -230.0, 27.0)] m;
          m = S.limb "violet" [(s * 199.0, 379.0, 254.0, 16.0), (s * 196.0, 94.0, 331.0, 26.0), (s * 288.0, -523.0, 500.0, 32.0)] m;
          P.block "amber" (s * 133.0) 396.0 (-223.0) 16.0 16.0 12.0 m)) m;
      S.limb "skin" [(116.0, 364.0, -590.0, 26.0), (42.0, 315.0, -620.0, 16.0)] m)
    else if caller then (
      m = S.pod "ink" 0.0 758.0 (-89.0) 185.0 128.0 193.0 m;
      m = P.block "violet" 0.0 770.0 (-246.0) 202.0 27.0 151.0 m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.pod "pads" (s * 161.0) 647.0 (-76.0) 52.0 96.0 90.0 m;
          S.pod "team" (s * 201.0) 658.0 (-72.0) 25.0 42.0 51.0 m)) m;
      m)
    else (
      m = P.loft cloth [(0.0, 432.0, 21.0, 225.0, 205.0), (0.0, 649.0, -10.0, 236.0, 230.0), (0.0, 838.0, -86.0, 201.0, 239.0), (0.0, 910.0, -92.0, 108.0, 107.0)] m;
      m = S.each [-1.0, 1.0] (fn s m -> (
          S.limb cloth [(s * 171.0, 485.0, -180.0, 78.0), (s * 172.0, 738.0, -212.0, 75.0), (0.0, 848.0, -308.0, 67.0)] m)) m;
      m = S.pod "ink" 0.0 621.0 (-246.0) 161.0 121.0 70.0 m;
      m = if sniper then (
          m = S.pod "cyan" 86.0 704.0 (-295.0) 64.0 53.0 37.0 m;
          S.limb "violet" [(-169.0, 568.0, -165.0, 42.0), (-214.0, 743.0, -180.0, 26.0), (-94.0, 871.0, -160.0, 26.0)] m)
        else m;
      m);
  # Different silhouettes and hand positions for each assignment.
  m = S.each [-1.0, 1.0] (fn s m -> (
      (elbow, hand) = if shade then (
          (if s == -1.0 then ((-438.0, 157.0, -112.0), (-482.0, 20.0, -484.0)) else ((399.0, 212.0, 175.0), (466.0, 74.0, 318.0))))
        else if marksman then (
          (if s == -1.0 then ((-373.0, 258.0, -186.0), (-41.0, 419.0, -740.0)) else ((361.0, 368.0, -78.0), (137.0, 401.0, -383.0))))
        else if role == "lancer" then (
          (if s == 1.0 then ((375.0, 392.0, -322.0), (426.0, 515.0, -775.0)) else ((-449.0, 180.0, 51.0), (-548.0, 49.0, -146.0))))
        else if role == "sapper" then (
          (if s == 1.0 then ((388.0, 234.0, -228.0), (201.0, 355.0, -525.0)) else ((-384.0, 138.0, -106.0), (-272.0, 91.0, -393.0))))
        else if role == "jammer" then (
          ((s * 366.0, 173.0, -97.0), (s * 214.0, 265.0, -477.0)))
        else if caller then (
          (if s == 1.0 then ((383.0, 460.0, -361.0), (484.0, 529.0, -678.0)) else ((-340.0, 203.0, -146.0), (-206.0, 355.0, -303.0))))
        else if jack then (
          (if s == 1.0 then ((373.0, 213.0, -149.0), (129.0, 398.0, -542.0)) else ((-352.0, 170.0, -109.0), (-224.0, 160.0, -472.0))))
        else if sniper then (
          (if s == -1.0 then ((-368.0, 265.0, -190.0), (-151.0, 411.0, -758.0)) else ((353.0, 365.0, -35.0), (166.0, 385.0, -398.0))))
        else (
          ((s * 328.0, 411.0, -314.0), (s * 172.0, 648.0, -434.0)));
      m = S.limbRibs (if jack then "ink" else "pads") 8.0 [(s * 242.0, 421.0, -19.0, 119.0), S.node elbow 94.0, S.node hand 65.0] m;
      m = S.pod cloth (s * 271.0) 431.0 (-67.0) 137.0 140.0 162.0 m;
      m = S.pod "team" (s * 382.0) 444.0 (-71.0) 39.0 67.0 85.0 m;
      m = S.pod "ink" (s * 409.0) 444.0 (-71.0) 26.0 42.0 51.0 m;
      m = S.limb "violet" [(s * 242.0, 424.0, -140.0, 15.0), (s * 288.0, 481.0, -128.0, 22.0), (s * 363.0, 462.0, -118.0, 14.0)] m;
      # Gauntlet cuffs between the elbow and glove.
      m = S.limb "violet" (List.map (fn f -> S.node (S.both (fn a b -> a + (b - a) * f) elbow hand) 83.0) [0.6, 0.77]) m;
      S.podAt "boots" hand 77.0 79.0 94.0 m)) m;
  m = if shade then (
      m = S.each (S.count 3.0) (fn i m -> (
          S.limb "amber" [(-514.0 + i * 35.0, 29.0, -540.0, 9.0), (-534.0 + i * 35.0, -26.0, -609.0, 5.0)] m)) m;
      m)
    else if marksman then (
      m = P.block "ink" 53.0 485.0 (-577.0) 86.0 78.0 418.0 m;
      m = P.block "pads" 53.0 526.0 (-660.0) 91.0 34.0 327.0 m;
      m = S.limb "boots" [(53.0, 504.0, -970.0, 48.0), (53.0, 504.0, -1544.0, 28.0)] m;
      m = S.limb "pads" [(53.0, 504.0, -1460.0, 38.0), (53.0, 504.0, -1579.0, 38.0)] m;
      m = P.block "violet" 53.0 574.0 (-557.0) 32.0 37.0 46.0 m;
      m = S.limb "boots" [(53.0, 624.0, -393.0, 61.0), (53.0, 624.0, -758.0, 68.0)] m;
      S.pod "cyan" 53.0 624.0 (-761.0) 46.0 46.0 13.0 m)
    else if specialist then (
      specialist_kit role m)
    else if caller then (
      m = S.limb "team" [(-193.0, 440.0, 225.0, 39.0), (-193.0, 520.0, 225.0, 34.0)] m;
      S.limb "boots" [(484.0, 539.0, -684.0, 36.0), (514.0, 570.0, -849.0, 22.0)] m)
    else if jack then (
      m = P.block "pads" 0.0 186.0 (-488.0) 272.0 25.0 159.0 m;
      m = P.block "cyan" 0.0 217.0 (-490.0) 246.0 10.0 143.0 m;
      m = S.each (S.count 7.0) (fn i m -> (
          P.block "map" ((i - 3.0) * 61.0) 243.0 (-501.0 + (S.mod i 3.0 - 1.0) * 62.0) 33.0 (26.0 + S.mod (i * 43.0) 91.0) 38.0 m)) m;
      m = S.limb "amber" [(-81.0, 249.0, -524.0, 12.0), (-81.0, 471.0, -524.0, 12.0)] m;
      S.pod "amber" (-81.0) 478.0 (-524.0) 32.0 32.0 32.0 m)
    else if sniper then (
      m = P.block "ink" 66.0 481.0 (-592.0) 87.0 88.0 440.0 m;
      m = P.block "pads" 66.0 479.0 (-1160.0) 45.0 46.0 238.0 m;
      m = P.block "ink" 66.0 479.0 (-1397.0) 68.0 68.0 102.0 m;
      m = P.block "violet" 66.0 481.0 (-810.0) 101.0 69.0 129.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          P.block "silver" 66.0 481.0 (-775.0 - j * 47.0) 104.0 73.0 9.0 m)) m;
      m = P.block "cyan" 66.0 544.0 (-1384.0) 45.0 14.0 27.0 m;
      m = S.limbRibs "pads" 10.0 [(66.0, 615.0, -368.0, 65.0), (66.0, 615.0, -698.0, 82.0)] m;
      S.pod "cyan" 66.0 615.0 (-704.0) 69.0 68.0 17.0 m)
    else (
      m = S.each [-1.0, 1.0] (fn s m -> (
          m = S.limbRibs "ink" 10.0 [(s * 91.0, 694.0, -319.0, 71.0), (s * 106.0, 694.0, -573.0, 104.0)] m;
          S.pod "cyan" (s * 106.0) 694.0 (-579.0) 78.0 78.0 24.0 m)) m;
      m);
  m = S.liftedExcept fixed hip m;
  m.

drone : S.Sculpt .
drone =
  m = S.empty;
  m = S.limbRibs "ink" 10.0 [(0.0, 35.0, -565.0, 103.0), (0.0, 60.0, -277.0, 188.0), (0.0, 77.0, 143.0, 111.0), (0.0, 84.0, 455.0, 57.0)] m;
  m = P.block "violet" 0.0 177.0 (-127.0) 138.0 44.0 214.0 m;
  m = P.block "team" 0.0 220.0 (-102.0) 98.0 15.0 87.0 m;
  m = S.pod "pads" 0.0 12.0 (-530.0) 165.0 153.0 134.0 m;
  m = S.pod "cyan" 0.0 (-5.0) (-626.0) 109.0 109.0 63.0 m;
  m = S.pod "map" (-26.0) 23.0 (-683.0) 45.0 46.0 17.0 m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      # Cambered tapered wing, wingtip lights, paired tail booms and twin fins.
      profiles = [];
      profiles = S.each [(0.0, 103.0, -91.0, 227.0, 70.0), (425.0, 106.0, -68.0, 194.0, 52.0), (906.0, 155.0, -26.0, 117.0, 34.0), (1070.0, 229.0, 25.0, 83.0, 23.0)] (fn (x, y, z, w, h) profiles -> (
          S.push (S.stride s (List.map (fn (i, j) -> (s * x, y + j * h, z + i * w)) [(-1.0, 0.0), (-0.5, 1.0), (0.86, 0.28), (1.0, 0.0), (-0.52, -0.65)])) profiles)) profiles;
      m = S.rings "pads" profiles m;
      m = S.limb "violet" [(s * 180.0, 156.0, -201.0, 26.0), (s * 439.0, 156.0, -163.0, 26.0), (s * 878.0, 188.0, -89.0, 18.0)] m;
      m = S.limb "team" [(s * 372.0, 121.0, 211.0, 25.0), (s * 397.0, 121.0, 408.0, 24.0)] m;
      m = S.limb "violet" [(s * 376.0, 92.0, -184.0, 89.0), (s * 393.0, 79.0, 425.0, 56.0), (s * 415.0, 114.0, 758.0, 39.0)] m;
      m = P.loft "ink" [(s * 415.0, 99.0, 602.0, 62.0, 186.0), (s * 438.0, 295.0, 633.0, 37.0, 132.0), (s * 470.0, 440.0, 694.0, 24.0, 85.0)] m;
      m = P.block "violet" (s * 465.0) 412.0 680.0 37.0 39.0 94.0 m;
      m = P.block "team" (s * 797.0) 161.0 (-36.0) 73.0 25.0 119.0 m;
      m = P.block "amber" (s * 1053.0) 231.0 22.0 32.0 24.0 86.0 m;
      m = S.limb "ink" [(s * 101.0, 10.0, -245.0, 27.0), (s * 169.0, -201.0, -271.0, 22.0)] m;
      S.pod "boots" (s * 169.0) (-197.0) (-264.0) 36.0 54.0 58.0 m)) m;
  m = P.block "pads" 0.0 134.0 674.0 429.0 34.0 95.0 m;
  m = S.limb "ink" [(-155.0, 163.0, 685.0, 32.0), (155.0, 163.0, 685.0, 32.0)] m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = P.block "amber" (s * 334.0) 165.0 668.0 43.0 14.0 63.0 m;
      m = S.limb "pads" [(s * 144.0, 44.0, -232.0, 42.0), (s * 198.0, -46.0, -451.0, 58.0), (s * 117.0, -3.0, -572.0, 33.0)] m;
      S.limb "cyan" [(s * 97.0, 162.0, -356.0, 16.0), (s * 42.0, 199.0, -248.0, 16.0)] m)) m;
  m = S.limb "ink" [(0.0, 97.0, 300.0, 64.0), (0.0, 99.0, 492.0, 88.0)] m;
  S.pod "cyan" 0.0 107.0 488.0 67.0 66.0 24.0 m.

relay : S.Sculpt .
relay =
  m = S.empty;
  m = P.loftSides "stone" 16.0 [(0.0, 0.0, 0.0, 822.0, 716.0), (0.0, 136.0, 0.0, 751.0, 658.0), (0.0, 562.0, 0.0, 626.0, 565.0)] m;
  m = P.loftSides "ink" 16.0 [(0.0, 346.0, 0.0, 723.0, 651.0), (0.0, 554.0, 0.0, 698.0, 622.0)] m;
  m = P.loftSides "pads" 16.0 [(0.0, 528.0, 0.0, 811.0, 715.0), (0.0, 618.0, 0.0, 807.0, 712.0), (0.0, 899.0, 0.0, 343.0, 321.0)] m;
  m = S.each (S.count 16.0) (fn i m -> (
      a = i * S.pi / 8.0;
      (x, z) = (Num.cos a, Num.sin a);
      m = S.limb "stone" [(x * 728.0, 87.0, z * 644.0, 57.0), (x * 672.0, 548.0, z * 601.0, 44.0)] m;
      m = S.limb (if S.mod i 4.0 == 0.0 then "violet" else "ink") [(x * 786.0, 612.0, z * 686.0, 18.0), (x * 333.0, 894.0, z * 310.0, 24.0)] m;
      a = a + S.pi / 16.0;
      S.limb "amber" [(Num.cos (a - 0.126) * 700.0, 446.0, Num.sin (a - 0.126) * 629.0, 44.0), (Num.cos (a + 0.126) * 700.0, 446.0, Num.sin (a + 0.126) * 629.0, 44.0)] m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      # Faceted paired solar arrays tilted outwards.
      m = S.limb "ink" [(s * 571.0, 550.0, 0.0, 51.0), (s * 958.0, 833.0, 0.0, 42.0)] m;
      m = S.each (S.count 4.0) (fn j m -> (
          m = P.block "ink" (s * (780.0 + 95.0 * j)) (763.0 + j * 49.0) 0.0 58.0 28.0 354.0 m;
          m = S.each [-1.0, 1.0] (fn n m -> (
              P.block "glass" (s * (780.0 + 95.0 * j)) (794.0 + j * 49.0) (n * 163.0) 44.0 10.0 154.0 m)) m;
          m)) m;
      m = P.block "team" (s * 1063.0) 925.0 0.0 22.0 19.0 351.0 m;
      m = P.block "ink" 0.0 197.0 (s * 681.0) 183.0 188.0 66.0 m;
      m = P.block "glass" 0.0 160.0 (s * 741.0) 136.0 144.0 18.0 m;
      m = P.block "amber" 0.0 325.0 (s * 756.0) 124.0 23.0 17.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          P.block "pads" 0.0 (29.0 + j * 29.0) (s * (902.0 - j * 64.0)) (197.0 - j * 8.0) 27.0 54.0 m)) m;
      P.block "team" 0.0 611.0 (s * 713.0) 180.0 25.0 19.0 m)) m;
  m = P.loft "ink" [(0.0, 817.0, 0.0, 353.0, 319.0), (0.0, 921.0, 0.0, 312.0, 281.0)] m;
  m = P.loft "cyan" [(0.0, 905.0, 0.0, 266.0, 243.0), (0.0, 1054.0, 0.0, 189.0, 176.0)] m;
  m = P.loft "violet" [(0.0, 1048.0, 0.0, 236.0, 227.0), (0.0, 1107.0, 0.0, 212.0, 192.0)] m;
  # Roof dish revolves around the vertical axis through the beacon.
  m = S.limb "dish" [(0.0, 1090.0, 0.0, 59.0), (0.0, 1240.0, 0.0, 38.0)] m;
  # Each rim point is joined to the one before it.
  (m, _) = S.each (S.count 13.0) (fn i (m, last) -> (
      a = 2.0 * S.pi * i / 12.0;
      rim = (Num.cos a * 294.0, 1320.0 + Num.sin a * 214.0, -89.0 + Num.sin a * 194.0);
      m = if i != 0.0 then (
          center = (0.0, 1248.0, 50.0);
          m = S.add "dish" [(center, last, rim), (center, rim, last)] m;
          S.limb "rim" [S.node last 17.0, S.node rim 17.0] m)
        else m;
      (m, rim))) (m, (0.0, 0.0, 0.0));
  m = S.limb "rim" [(0.0, 1248.0, 50.0, 18.0), (0.0, 1460.0, -234.0, 16.0)] m;
  m = S.pod "lamp" 0.0 1460.0 (-234.0) 43.0 46.0 46.0 m;
  m = S.each (S.count 5.0) (fn i m -> (
      m = P.block "moss" (-464.0 + 91.0 * i) 73.0 (612.0 + 39.0 * i) 103.0 (61.0 + S.mod i 3.0 * 32.0) 106.0 m;
      P.block "moss" (475.0 - 61.0 * i) 63.0 (-601.0 - 42.0 * i) 85.0 (103.0 - S.mod i 2.0 * 28.0) 94.0 m)) m;
  m.

courier : S.Sculpt .
courier =
  m = S.empty;
  # Tapered nose and stepped spine, with a tinted bubble over the pilot.
  m = S.limbRibs "pads" 10.0 [(0.0, 31.0, -1002.0, 82.0), (0.0, 72.0, -582.0, 214.0), (0.0, 88.0, -62.0, 298.0), (0.0, 108.0, 477.0, 218.0), (0.0, 96.0, 694.0, 142.0)] m;
  m = S.limb "ink" [(0.0, 8.0, -1006.0, 68.0), (0.0, -28.0, -453.0, 182.0), (0.0, -72.0, 244.0, 166.0), (0.0, 30.0, 623.0, 116.0)] m;
  m = S.pod "boots" 0.0 212.0 (-432.0) 202.0 177.0 403.0 m;
  m = S.pod "glass" 0.0 227.0 (-433.0) 189.0 185.0 373.0 m;
  m = S.limb "amber" [(0.0, 309.0, -748.0, 16.0), (0.0, 410.0, -432.0, 18.0), (0.0, 353.0, -181.0, 13.0)] m;
  m = P.block "ink" 0.0 313.0 184.0 124.0 47.0 222.0 m;
  m = S.each (S.count 4.0) (fn i m -> (
      P.block "pads" 0.0 363.0 (39.0 + i * 78.0) 105.0 13.0 21.0 m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.limb "amber" [(s * 99.0, 45.0, -913.0, 19.0), (s * 149.0, 74.0, -741.0, 23.0)] m;
      m = S.limbRibs "boots" 8.0 [(s * 253.0, -39.0, -357.0, 98.0), (s * 295.0, 1.0, 307.0, 113.0), (s * 245.0, 17.0, 659.0, 89.0)] m;
      m = P.block "team" (s * 271.0) 13.0 (-368.0) 68.0 27.0 18.0 m;
      m = S.limb "violet" [(s * 155.0, 232.0, 393.0, 48.0), (s * 192.0, 451.0, 652.0, 12.0)] m;
      # The annular cowling is open all the way through the wing.
      at = (fn a r y -> (s * (572.0 + r * Num.cos a), y, 47.0 + r * Num.sin a));
      loop = (fn r y -> S.stride s (List.map (fn i -> at (i * S.pi / 12.0) r y) (S.count 24.0)));
      m = S.rings "ink" [loop 239.0 171.0, loop 243.0 31.0, loop 295.0 45.0] m;
      m = S.rings "pads" [loop 295.0 45.0, loop 339.0 118.0, loop 286.0 168.0, loop 239.0 171.0] m;
      m = S.rings "cyan" [loop 240.0 133.0, loop 240.0 150.0] m;
      m = S.each [-1.0, 1.0] (fn j m -> (
          S.limb "pads" [(s * 176.0, 104.0, j * 216.0 + 73.0, 116.0), (s * 518.0, 110.0, j * 258.0 + 86.0, 71.0), (s * 916.0, 114.0, j * 89.0 + 205.0, 54.0), (s * 1122.0, 143.0, 302.0, 24.0)] m)) m;
      m = S.limb "violet" [(s * 836.0, 106.0, 64.0, 55.0), (s * 1118.0, 139.0, 306.0, 45.0), (s * 1174.0, 383.0, 426.0, 12.0)] m;
      m = S.pod "team" (s * 1122.0) 149.0 294.0 29.0 32.0 34.0 m;
      m = S.pod "ink" (s * 572.0) 141.0 47.0 78.0 63.0 78.0 m;
      m = S.pod "cyan" (s * 572.0) 199.0 47.0 32.0 12.0 32.0 m;
      # Bake three phases so both rotors stay aligned through pitch and roll.
      m = S.each (S.count 3.0) (fn phase m -> (
          m = S.each (S.count 7.0) (fn i m -> (
              a = (i + phase / 3.0) * 2.0 * S.pi / 7.0;
              S.limbRibs "fan{S.int phase}" 4.0 [S.node (at a 46.0 119.0) 25.0, S.node (at (a + 0.17) 153.0 118.0) 40.0, S.node (at (a + 0.31) 227.0 132.0) 14.0] m)) m;
          m)) m;
      m)) m;
  m.

intercept : S.Sculpt .
intercept =
  m = S.empty;
  m = P.loftSides "ink" 12.0 [(0.0, 0.0, 0.0, 715.0, 616.0), (0.0, 192.0, 0.0, 594.0, 527.0), (0.0, 365.0, 0.0, 383.0, 359.0)] m;
  m = P.loft "pads" [(0.0, 312.0, 0.0, 453.0, 407.0), (0.0, 397.0, 0.0, 481.0, 427.0), (0.0, 452.0, 0.0, 358.0, 354.0)] m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = P.block "boots" (s * 488.0) 143.0 (-297.0) 195.0 142.0 199.0 m;
      m = P.block "violet" (s * 488.0) 292.0 (-297.0) 219.0 32.0 229.0 m;
      m = S.each (S.count 3.0) (fn i m -> (
          P.block "amber" (s * (384.0 + 104.0 * i)) 174.0 (-503.0) 36.0 55.0 12.0 m)) m;
      m = P.block "team" (s * 521.0) 155.0 329.0 82.0 28.0 42.0 m;
      m = S.limb "pads" [(s * 633.0, 233.0, -153.0, 19.0), (s * 635.0, 542.0, -153.0, 8.0)] m;
      S.pod "amber" (s * 635.0) 547.0 (-153.0) 18.0 22.0 18.0 m)) m;
  # Concave collector and three support struts in a single rotating assembly.
  point = (fn a r h -> (Num.cos a * r, 646.0 + 0.83 * h + 0.56 * r * Num.sin a, 0.83 * r * Num.sin a - 0.56 * h));
  ring = (fn r h -> List.map (fn i -> point ((-i) * S.pi / 16.0) r h) (S.count 32.0));
  m = P.loft "pivot" [(0.0, 407.0, 0.0, 260.0, 265.0), (0.0, 653.0, 0.0, 171.0, 201.0)] m;
  m = S.rings "pivot" [ring 0.0 (-80.0), ring 428.0 25.0, ring 841.0 278.0, ring 847.0 328.0] m;
  m = S.rings "bowl" [ring 847.0 328.0, ring 641.0 187.0, ring 385.0 61.0, ring 0.0 0.0] m;
  m = S.rings "rim" [ring 852.0 307.0, ring 852.0 341.0, ring 818.0 341.0] m;
  m = S.each (S.count 16.0) (fn i m -> (
      a = i * S.pi / 8.0;
      m = S.limb "rim" [S.node (point a 193.0 (-32.0)) 16.0, S.node (point a 430.0 26.0) 21.0, S.node (point a 851.0 307.0) 13.0] m;
      S.podAt "lamp" (point a 848.0 348.0) 17.0 17.0 18.0 m)) m;
  m = S.each (S.count 8.0) (fn i m -> (
      a = i * S.pi / 4.0;
      S.limb "rim" [S.node (point a 69.0 19.0) 8.0, S.node (point a 385.0 72.0) 10.0, S.node (point a 641.0 196.0) 11.0, S.node (point a 836.0 332.0) 9.0] m)) m;
  m = S.podAt "lamp" (point 0.0 0.0 562.0) 74.0 69.0 78.0 m;
  m = S.each (S.count 3.0) (fn i m -> (
      S.limb "pivot" [S.node (point (S.pi / 2.0 + i * 2.0 * S.pi / 3.0) 773.0 291.0) 34.0, S.node (point 0.0 0.0 842.0) 22.0] m)) m;
  m = S.limbRibs "pivot" 10.0 [S.node (point 0.0 0.0 604.0) 104.0, S.node (point 0.0 0.0 846.0) 71.0] m;
  S.limbRibs "lamp" 10.0 [S.node (point 0.0 0.0 563.0) 79.0, S.node (point 0.0 0.0 613.0) 94.0] m.

cache : S.Sculpt .
cache =
  m = S.empty;
  m = P.block "boots" 0.0 159.0 0.0 680.0 156.0 475.0 m;
  m = P.block "ink" 0.0 272.0 0.0 712.0 83.0 499.0 m;
  m = P.block "pads" 0.0 328.0 0.0 621.0 31.0 437.0 m;
  m = P.block "boots" 0.0 356.0 0.0 518.0 21.0 347.0 m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = P.block "violet" (s * 491.0) 223.0 (-411.0) 99.0 138.0 99.0 m;
      m = P.block "team" (s * 492.0) 281.0 (-512.0) 64.0 19.0 9.0 m;
      m = P.block "pads" (s * 693.0) 204.0 0.0 36.0 84.0 193.0 m;
      m = S.each (S.count 3.0) (fn j m -> (
          P.block "amber" (s * 735.0) 223.0 (j * 83.0 - 83.0) 9.0 16.0 22.0 m)) m;
      m)) m;
  m = P.block "pads" 0.0 179.0 (-503.0) 109.0 132.0 32.0 m;
  m = S.each (S.count 3.0) (fn i m -> (
      m = P.block "data" 0.0 (397.0 + i * 61.0) (-76.0) 318.0 20.0 192.0 m;
      P.block "edge" 0.0 (412.0 + i * 61.0) (-76.0) 322.0 9.0 197.0 m)) m;
  # Fractured stone cap left propped up on the hinge.
  lid = S.empty;
  lid = P.block "ink" 0.0 0.0 0.0 677.0 89.0 457.0 lid;
  lid = P.block "pads" 0.0 (-78.0) 0.0 586.0 31.0 390.0 lid;
  lid = S.each [-1.0, 1.0] (fn s lid -> (
      lid = S.limb "violet" [(s * 220.0, -124.0, -192.0, 28.0), (0.0, -124.0, 207.0, 34.0)] lid;
      S.limb "violet" [(s * 198.0, -124.0, 167.0, 21.0), (0.0, -124.0, -198.0, 31.0)] lid)) lid;
  lid = S.limb "ink" [(0.0, -128.0, -245.0, 12.0), (0.0, -128.0, 0.0, 60.0), (0.0, -128.0, 248.0, 12.0)] lid;
  lid = S.each (S.count 7.0) (fn i lid -> (
      x = i * 208.0 - 624.0;
      lid = S.pod "rock" x 107.0 0.0 216.0 (113.0 + 34.0 * S.mod i 3.0) (503.0 + 31.0 * S.mod i 2.0) lid;
      lid = S.each (S.count 3.0) (fn j lid -> (
          lid = if S.mod (i + 2.0 * j) 5.0 != 0.0 then (
              S.pod "moss" (x + 44.0 * Num.sin (4.0 * i + j)) (178.0 + S.mod (i * 17.0 + j * 53.0) 66.0) (331.0 - j * 349.0 + 82.0 * Num.cos (i + j)) (101.0 + S.mod (i * 47.0 + j * 26.0) 96.0) (64.0 + S.mod (i * 19.0 + j * 23.0) 43.0) (177.0 + 75.0 * Num.sin (i * 3.0 + j)) lid)
            else lid;
          lid)) lid;
      lid)) lid;
  tip = (fn (x, y, z) -> (x, 762.0 + 0.54 * y - 0.84 * z, 279.0 + 0.84 * y + 0.54 * z));
  m = S.each (S.groups lid) (fn (mat, faces) m -> (
      S.add mat (List.map (fn (a, b, c) -> (tip a, tip b, tip c)) faces) m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.each (S.count 6.0) (fn i m -> (
          (x, z) = (s * (654.0 + i * 32.0), 241.0 - i * 128.0);
          m = S.pod "rock" x 83.0 z 123.0 105.0 122.0 m;
          m = S.pod "moss" x 151.0 z 121.0 71.0 100.0 m;
          m = S.each [-1.0, 1.0] (fn j m -> (
              S.limb "leaf" [(x, 109.0, z, 41.0), (x + j * 84.0, 242.0, z + 47.0, 51.0), (x + j * 158.0, 282.0, z + 141.0, 6.0)] m)) m;
          m)) m;
      m)) m;
  m.

mast : S.Sculpt .
mast =
  m = S.empty;
  m = P.loftSides "pads" 8.0 [(0.0, 0.0, 0.0, 794.0, 617.0), (0.0, 323.0, 0.0, 589.0, 456.0), (0.0, 408.0, 0.0, 512.0, 409.0)] m;
  m = P.loftSides "boots" 8.0 [(0.0, 358.0, 0.0, 552.0, 442.0), (0.0, 417.0, 0.0, 542.0, 423.0)] m;
  m = P.loft "ink" [(0.0, 414.0, 0.0, 254.0, 246.0), (0.0, 793.0, 0.0, 146.0, 143.0), (0.0, 1674.0, 0.0, 79.0, 79.0), (0.0, 1972.0, 0.0, 9.0, 9.0)] m;
  m = S.each (S.count 6.0) (fn i m -> (
      r = 211.0 - i * 25.0;
      y = 626.0 + i * 205.0;
      P.loft "pads" [(0.0, y, 0.0, r, r), (0.0, y + 46.0, 0.0, r - 7.0, r - 7.0)] m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = P.block "boots" 0.0 153.0 (s * 531.0) 197.0 139.0 44.0 m;
      m = P.block "amber" 0.0 196.0 (s * 578.0) 119.0 22.0 9.0 m;
      m = P.block "team" 0.0 519.0 (s * 237.0) 35.0 76.0 12.0 m;
      m = S.each [-1.0, 1.0] (fn j m -> (
          m = P.block "ink" (s * 511.0) 143.0 (j * 287.0) 116.0 141.0 149.0 m;
          P.block "amber" (s * 555.0) 182.0 (j * 436.0) 41.0 19.0 13.0 m)) m;
      # Paired pennant-shaped vanes taper to points above the bunker.
      m = S.rings "violet" (List.map (fn (x, y, w, d) -> List.map (fn (dx, z) -> (s * x + dx, y, z)) [(-w, -d), (-w, d), (w, d), (w, -d)]) [(434.0, 586.0, 1.0, 1.0), (301.0, 881.0, 91.0, 135.0), (162.0, 1289.0, 48.0, 96.0), (93.0, 1511.0, 1.0, 1.0)]) m;
      m = S.limb "ink" [(s * 422.0, 629.0, 14.0, 21.0), (s * 381.0, 920.0, 14.0, 19.0), (s * 97.0, 1480.0, 14.0, 13.0)] m;
      S.limb "cyan" [(s * 174.0, 756.0, 0.0, 24.0), (s * 110.0, 1325.0, 0.0, 16.0)] m)) m;
  m = S.pod "cyan" 0.0 1957.0 0.0 29.0 39.0 29.0 m;
  m = S.each (S.count 36.0) (fn i m -> (
      (a, b) = (i * S.pi / 18.0, (i + 1.0) * S.pi / 18.0);
      S.limbRibs "halo" 4.0 [(500.0 * Num.cos a, 0.0, 500.0 * Num.sin a, 13.0), (500.0 * Num.cos b, 0.0, 500.0 * Num.sin b, 13.0)] m)) m;
  m.

pulse_ring : S.Sculpt .
pulse_ring =
  m = S.empty;
  m = S.each (S.count 24.0) (fn i m -> (
      point = (fn n -> (
          a = n * S.pi / 12.0;
          (Num.cos a * 500.0, Num.sin a * 500.0, 0.0, 21.0)));
      S.limbRibs "wave" 4.0 [point i, point (i + 1.0)] m)) m;
  m.

fixed = ["legs", "shins", "case", "lining", "clamp", "wave"].

pivots = [(103.0, 430.0), (104.0, 0.0), (105.0, 415.0), (106.0, 665.0), (107.0, 665.0), (108.0, 415.0), (109.0, 665.0), (110.0, 0.0), (111.0, 0.0), (112.0, 402.0), (113.0, 0.0), (114.0, 421.0), (115.0, 0.0), (116.0, 0.0), (117.0, 0.0), (118.0, 0.0)].

# The whole model of one card.
build : F64 -> S.Sculpt .
build card =
  if card == 115.0 then courier
  else if card == 116.0 then intercept
  else if card == 117.0 then cache
  else if card == 118.0 then mast
  else if card == 111.0 then dummy
  else if S.oneOf card [112.0, 114.0] then squad (card == 112.0)
  else if card == 113.0 then battery
  else if card == 110.0 then relay
  else if card == 107.0 then S.updated pulse_ring (scout "lancer")
  else if card == 108.0 then scout "sapper"
  else if card == 109.0 then scout "jammer"
  else if card == 104.0 then drone
  else if card == 103.0 then S.each [("eyes", -356.0, -235.0, 0.24), ("guide", 332.0, 129.0, -0.21)] (fn (role, x, z, yaw) pair -> S.place (scout role) x z 0.82 yaw pair) S.empty
  else scout (if card == 105.0 then "ghost" else "jack").

out = "models/units/ner.fpr".

built = List.map (fn (card, pivot) -> (card, pivot, build card)) pivots.

meshes = L.concatMap (fn (card, pivot, m) ->
    List.map (fn (ink, faces) -> ("ner{S.int card}_{ink}", S.lowered (if S.among ink fixed then 0.0 else pivot) faces)) (S.groups m))
  built.

> _ = List.map (fn (card, _, m) -> print "{S.int card} {S.triangles m} [{String.join ", " (List.map (fn name -> "'{name}'") (S.names m))}]") built;
  writePath out (S.model "# Generated by scripts/bake-ner-models.sol. Forward is -Z." meshes).
