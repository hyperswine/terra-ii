# Run sol scripts/bake-recreators.sol from the game root. Front is -Z.
# Rec HQ and cards 120-139 use the same enamel, iron, brass, glass and teal.
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".
sides = [-1.0,1.0].
box = P.block.

# Capped shaft between any two bearings.
rod ink (x,y,z) (a,b,c) r m =
  # Separate cap rings avoid zero-length tangents at the end centres.
  axis = S.norm (a - x,b - y,c - z);
  side = S.norm (S.cross axis (if x == a and y == b then (1.0,0.0,0.0) else (0.0,0.0,1.0)));
  up = S.cross axis side;
  S.rings ink (List.map (fn (px,py,pz,radius) ->
    List.map (fn i -> case (side,up) of ((sx,sy,sz),(ux,uy,uz)) -> (
      u = radius * Num.cos (i * S.pi / 6.0);
      v = radius * Num.sin (i * S.pi / 6.0);
      (px + u * sx + v * ux,py + u * sy + v * uy,pz + u * sz + v * uz))) (S.count 12.0))
    [(x,y,z,0.0),(x,y,z,r),(a,b,c,r),(a,b,c,0.0)]) m.

stack x z h m =
  m = rod "iron" (x,440.0,z) (x,h,z) 128.0 m;
  m = rod "coat" (x,500.0,z) (x,h - 258.0,z) 149.0 m;
  S.each [0.0,205.0] (fn i m -> rod "gold" (x,h - i - 54.0,z) (x,h - i,z) 163.0 m) m.

# Toothed circular portal with a recessed hub.
gate y z r m =
  m = rod "gold" (0.0,y,z) (0.0,y,z - 85.0) r m;
  m = rod "iron" (0.0,y,z - 85.0) (0.0,y,z - 103.0) (r * 0.79) m;
  S.each (S.count 16.0) (fn i m -> (
    a = S.pi * i / 8.0;
    box "gold" (r * Num.cos a) (y + r * Num.sin a) (z - 32.0) (r * 0.13) (r * 0.13) 47.0 m)) m.

foundry m =
  m = box "iron" 0.0 140.0 0.0 2100.0 105.0 1110.0 m;
  m = box "coat" 0.0 722.0 0.0 982.0 514.0 826.0 m;
  m = box "iron" 0.0 1230.0 0.0 1040.0 84.0 865.0 m;
  m = box "teal" 0.0 1480.0 0.0 808.0 185.0 623.0 m;
  m = box "glass" 0.0 1520.0 0.0 837.0 68.0 649.0 m;
  m = box "coat" 0.0 1720.0 0.0 914.0 111.0 705.0 m;
  m = P.disc "gold" 459.0 1820.0 1915.0 m;
  m = S.pod "glass" 0.0 1900.0 0.0 355.0 237.0 355.0 m;
  m = gate 780.0 (-814.0) 486.0 m;
  m = rod "teal" (0.0,780.0,-917.0) (0.0,780.0,-950.0) 338.0 m;
  m = rod "glass" (0.0,780.0,-950.0) (0.0,780.0,-988.0) 216.0 m;
  m = box "iron" 0.0 282.0 (-920.0) 670.0 78.0 251.0 m;
  S.each sides (fn s m -> (
    x = s * 1450.0;
    m = box "teal" x 588.0 0.0 488.0 380.0 768.0 m;
    m = box "coat" x 976.0 0.0 526.0 93.0 800.0 m;
    m = stack x 400.0 2150.0 m;
    m = stack (x + s * 300.0) 30.0 1540.0 m;
    m = S.each [-1.0,0.0,1.0] (fn i m -> box "glass" (x + i * 223.0) 650.0 (-774.0) 67.0 182.0 35.0 m) m;
    m = S.limb "gold" [(x,1060.0,-419.0,73.0),(x,1270.0,-419.0,73.0),(s * 980.0,1270.0,-419.0,73.0)] m;
    box "iron" (s * 766.0) 694.0 (-811.0) 108.0 436.0 122.0 m)) m.

caravan m =
  m = box "iron" 0.0 488.0 0.0 426.0 147.0 885.0 m;
  m = box "teal" 0.0 683.0 332.0 471.0 131.0 540.0 m;
  m = S.pod "coat" 0.0 838.0 (-475.0) 495.0 395.0 478.0 m;
  m = S.pod "glass" 0.0 925.0 (-640.0) 429.0 268.0 367.0 m;
  m = S.limb "gold" [(0.0,740.0,-945.0,31.0),(0.0,966.0,-1010.0,31.0),(0.0,1160.0,-849.0,31.0),(0.0,1210.0,-625.0,31.0)] m;
  m = S.each sides (fn s m -> (
    m = rod "gold" (s * 364.0,907.0,-462.0) (s * 497.0,907.0,-462.0) 124.0 m;
    rod "glass" (s * 497.0,907.0,-462.0) (s * 515.0,907.0,-462.0) 87.0 m)) m;
  m = box "gold" 0.0 589.0 (-903.0) 392.0 58.0 78.0 m;
  m = S.each [205.0,615.0] (fn z m -> (
    m = box "coat" 0.0 952.0 z 375.0 168.0 197.0 m;
    S.each sides (fn s m -> box "iron" (s * 221.0) 955.0 z 39.0 182.0 201.0 m) m)) m;
  S.each sides (fn s m -> (
    m = rod "iron" (s * 433.0,700.0,38.0) (s * 433.0,1260.0,38.0) 65.0 m;
    m = rod "gold" (s * 433.0,1160.0,38.0) (s * 433.0,1220.0,38.0) 78.0 m;
    m = rod "gold" (s * 444.0,755.0,401.0) (s * 518.0,755.0,401.0) 160.0 m;
    m = rod "iron" (s * 518.0,755.0,401.0) (s * 538.0,755.0,401.0) 91.0 m;
    S.each [-535.0,535.0] (fn z m -> (
      axle = fn x -> (s * x,372.0,z);
      m = rod "iron" (axle 366.0) (axle 757.0) 372.0 m;
      m = S.each (S.count 12.0) (fn i m -> (
        a = (i + 0.5) * S.pi / 6.0;
        tread = fn x -> (s * x,372.0 + 340.0 * Num.cos a,z + 340.0 * Num.sin a,42.0);
        S.limbRibs "iron" 4.0 [tread 405.0,tread 734.0] m)) m;
      m = rod "gold" (axle 757.0) (axle 788.0) 244.0 m;
      m = rod "iron" (axle 788.0) (axle 810.0) 164.0 m;
      rod "coat" (axle 810.0) (axle 860.0) 98.0 m)) m)) m.

workshop m =
  m = box "iron" 0.0 102.0 0.0 827.0 102.0 813.0 m;
  m = rod "coat" (0.0,504.0,-714.0) (0.0,504.0,714.0) 498.0 m;
  m = gate 480.0 (-710.0) 421.0 m;
  m = box "gold" 0.0 414.0 (-824.0) 246.0 223.0 28.0 m;
  m = box "iron" 0.0 360.0 (-858.0) 171.0 162.0 23.0 m;
  m = stack (-227.0) 398.0 1400.0 m;
  S.each sides (fn s m -> (
    x = s * 594.0;
    m = box "teal" x 414.0 0.0 196.0 314.0 699.0 m;
    m = rod "gold" (x,497.0,-698.0) (x,497.0,-754.0) 151.0 m;
    m = rod "glass" (x,497.0,-754.0) (x,497.0,-782.0) 103.0 m;
    S.each [-378.0,0.0,378.0] (fn z m -> box "gold" x 734.0 z 168.0 35.0 52.0 m) m)) m.

press m =
  m = box "iron" 0.0 147.0 0.0 785.0 147.0 650.0 m;
  m = box "coat" 0.0 328.0 0.0 726.0 66.0 596.0 m;
  m = box "teal" 0.0 1395.0 125.0 795.0 124.0 438.0 m;
  m = box "glass" 0.0 1398.0 (-315.0) 308.0 43.0 21.0 m;
  m = S.each sides (fn s m -> (
    m = box "iron" (s * 640.0) 874.0 329.0 118.0 539.0 173.0 m;
    m = rod "gold" (s * 316.0,888.0,0.0) (s * 316.0,1576.0,0.0) 113.0 m;
    rod "iron" (s * 316.0,1520.0,0.0) (s * 316.0,1610.0,0.0) 159.0 m)) m;
  m = box "jaw" 0.0 852.0 (-102.0) 594.0 152.0 451.0 m;
  m = box "die" 0.0 694.0 (-102.0) 576.0 57.0 429.0 m;
  S.each [-315.0,-105.0,105.0,315.0] (fn x m ->
    rod "die" (x - 69.0,726.0,-529.0) (x + 69.0,942.0,-529.0) 51.0 m) m.

rig m =
  m = box "teal" 0.0 354.0 140.0 652.0 126.0 596.0 m;
  m = box "coat" 0.0 595.0 337.0 474.0 207.0 376.0 m;
  m = box "glass" 0.0 693.0 337.0 490.0 66.0 391.0 m;
  m = rod "iron" (-442.0,651.0,-216.0) (442.0,651.0,-216.0) 174.0 m;
  m = S.each [-240.0,-120.0,0.0,120.0,240.0] (fn x m ->
    rod "teal" (x,651.0,-216.0) (x + 52.0,651.0,-216.0) 194.0 m) m;
  m = S.each sides (fn s m -> (
    m = box "iron" (s * 576.0) 193.0 143.0 211.0 193.0 652.0 m;
    m = S.each [-255.0,143.0,541.0] (fn z m ->
      rod "gold" (s * 764.0,188.0,z) (s * 801.0,188.0,z) 128.0 m) m;
    m = rod "gold" (s * 342.0,651.0,-216.0) (s * 448.0,651.0,-216.0) 220.0 m;
    S.limb "gold" [(s * 240.0,742.0,-172.0,55.0),(s * 80.0,1320.0,-422.0,55.0)] m)) m;
  m = S.limbRibs "coat" 8.0 [(0.0,717.0,468.0,186.0),(0.0,1268.0,120.0,169.0),(0.0,1495.0,-322.0,125.0),(0.0,1460.0,-799.0,97.0)] m;
  m = rod "gold" (-138.0,1460.0,-799.0) (138.0,1460.0,-799.0) 143.0 m;
  m = rod "iron" (0.0,1460.0,-799.0) (0.0,1080.0,-799.0) 23.0 m;
  m = rod "line" (0.0,1230.0,-799.0) (0.0,822.0,-799.0) 29.0 m;
  m = box "hook" 0.0 835.0 (-799.0) 90.0 87.0 74.0 m;
  S.limb "hook" [(0.0,810.0,-799.0,35.0),(-90.0,684.0,-799.0,37.0),(0.0,609.0,-799.0,37.0),(103.0,662.0,-799.0,30.0),(107.0,738.0,-799.0,6.0)] m.

# Horizontal flywheel viewed from the front. Spokes leave daylight through the rim.
wheel x y z radius m =
  at = fn a r -> (x + r * Num.cos a,y + r * Num.sin a,z);
  m = S.limbRibs "gold" 8.0 (List.map (fn i ->
    a = i * S.pi / 10.0;
    (x + radius * Num.cos a,y + radius * Num.sin a,z,42.0)) (S.count 21.0)) m;
  m = S.each (S.count 6.0) (fn i m -> rod "gold" (x,y,z) (at (i * S.pi / 3.0) radius) 24.0 m) m;
  rod "iron" (x,y,z - 76.0) (x,y,z + 76.0) 79.0 m.

bench m =
  m = box "iron" 0.0 122.0 0.0 829.0 119.0 610.0 m;
  m = box "coat" 0.0 367.0 0.0 786.0 226.0 578.0 m;
  m = box "teal" 0.0 592.0 0.0 842.0 61.0 619.0 m;
  m = box "iron" 155.0 373.0 (-573.0) 501.0 150.0 33.0 m;
  m = S.each [-1.0,0.0,1.0] (fn i m -> box "gold" 155.0 (365.0 + i * 83.0) (-605.0) 419.0 21.0 18.0 m) m;
  m = rod "iron" (-542.0,369.0,-562.0) (-542.0,648.0,-915.0) 55.0 m;
  m = S.pod "gold" (-542.0) 651.0 (-920.0) 88.0 88.0 88.0 m;
  m = wheel 0.0 921.0 195.0 280.0 m;
  m = S.each sides (fn s m -> (
    x = s * 593.0;
    m = rod "iron" (x,640.0,0.0) (x,1343.0,0.0) 119.0 m;
    m = S.each (S.count 5.0) (fn i m -> (
      h = 734.0 + 109.0 * i;
      rod "coat" (x,h,0.0) (x,h + 61.0,0.0) 162.0 m)) m;
    m = rod "gold" (x,1247.0,0.0) (x,1343.0,0.0) 192.0 m;
    S.pod "glass" x 1384.0 0.0 89.0 92.0 89.0 m)) m;
  S.limb "arc" [(-593.0,1384.0,0.0,28.0),(-290.0,1510.0,0.0,32.0),(-165.0,1410.0,0.0,27.0),
    (42.0,1630.0,0.0,35.0),(139.0,1500.0,0.0,26.0),(291.0,1530.0,0.0,27.0),(593.0,1384.0,0.0,32.0)] m.

assembly m =
  m = box "iron" 0.0 158.0 0.0 723.0 155.0 875.0 m;
  m = S.each (S.count 9.0) (fn i m -> box "teal" 0.0 309.0 (i * 192.0 - 768.0) 435.0 47.0 80.0 m) m;
  m = S.each sides (fn s m -> (
    x = s * 557.0;
    m = box "coat" x 770.0 80.0 120.0 630.0 234.0 m;
    m = box "gold" x 408.0 80.0 148.0 112.0 261.0 m;
    m = rod "coat" (x,1300.0,80.0) (s * 320.0,1549.0,80.0) 149.0 m;
    m = box "iron" (s * 148.0) 423.0 (-198.0) 101.0 67.0 135.0 m;
    m = rod "gold" (s * 148.0,475.0,-198.0) (s * 70.0,704.0,-198.0) 36.0 m;
    m = rod "gold" (s * 70.0,704.0,-198.0) (s * 227.0,988.0,-198.0) 39.0 m;
    rod "iron" (s * 493.0,1180.0,-165.0) (s * 251.0,946.0,-198.0) 45.0 m)) m;
  m = box "coat" 0.0 1550.0 80.0 409.0 123.0 227.0 m;
  m = rod "gold" (-226.0,992.0,-198.0) (226.0,992.0,-198.0) 44.0 m;
  m = S.pod "coat" 0.0 1121.0 (-198.0) 161.0 142.0 137.0 m;
  m = rod "glass" (0.0,1125.0,-274.0) (0.0,1125.0,-361.0) 90.0 m;
  m = rod "iron" (0.0,1310.0,52.0) (0.0,1705.0,52.0) 118.0 m;
  m = rod "ram" (0.0,1236.0,52.0) (0.0,1415.0,52.0) 178.0 m;
  wheel 589.0 1203.0 (-235.0) 292.0 m.

# A continuous four-turn helix scales about the sole. The rigid eye translates.
spring m =
  m = rod "iron" (0.0,0.0,0.0) (0.0,139.0,0.0) 275.0 m;
  m = rod "teal" (0.0,96.0,0.0) (0.0,176.0,0.0) 300.0 m;
  m = S.limbRibs "coil" 7.0 (List.map (fn i -> (
    a = i * S.pi / 6.0;
    (196.0 * Num.cos a,132.0 + 14.0 * i,196.0 * Num.sin a,49.0))) (S.count 49.0)) m;
  m = S.pod "coat" 0.0 1130.0 0.0 506.0 445.0 475.0 m;
  m = rod "gold" (0.0,1143.0,-321.0) (0.0,1143.0,-493.0) 307.0 m;
  m = rod "glass" (0.0,1143.0,-492.0) (0.0,1143.0,-552.0) 239.0 m;
  m = S.pod "glint" (-88.0) 1233.0 (-546.0) 61.0 65.0 23.0 m;
  S.each sides (fn s m -> (
    m = rod "band" (s * 428.0,1112.0,0.0) (s * 535.0,1112.0,0.0) 148.0 m;
    m = rod "gold" (s * 532.0,1112.0,0.0) (s * 561.0,1112.0,0.0) 88.0 m;
    m = rod "band" (s * 146.0,1450.0,85.0) (s * 310.0,1706.0,295.0) 26.0 m;
    S.pod "coat" (s * 310.0) 1706.0 295.0 66.0 60.0 89.0 m)) m.

militia m =
  m = S.each sides (fn s m -> (
    x = s * 345.0;
    z = s * 128.0;
    m = S.each sides (fn t m -> (
      px = x + t * 139.0;
      pz = z + t * 88.0;
      m = box "iron" px 77.0 pz 107.0 76.0 157.0 m;
      m = S.limb "teal" [(px,102.0,pz,95.0),(px,350.0,pz - 54.0,122.0),(x + t * 101.0,585.0,z,112.0)] m;
      m = S.limb "coat" [(x + t * 187.0,923.0,z,114.0),(x + t * 238.0,731.0,z - 135.0,88.0),(x + t * 135.0,842.0,z - 325.0,84.0)] m;
      S.pod "iron" (x + t * 135.0) 842.0 (z - 325.0) 91.0 94.0 89.0 m)) m;
    m = box "coat" x 766.0 z 225.0 249.0 153.0 m;
    m = box "iron" x 635.0 z 242.0 57.0 168.0 m;
    m = box "teal" x 855.0 (z + 175.0) 169.0 223.0 109.0 m;
    m = S.pod "skin" x 1165.0 (z - 35.0) 171.0 216.0 179.0 m;
    m = S.pod (if s < 0.0 then "coat" else "iron") x 1302.0 z 227.0 168.0 222.0 m;
    m = box "gold" x 1295.0 (z - 85.0) 231.0 32.0 204.0 m;
    m = box "iron" x 1196.0 (z - 186.0) 165.0 55.0 49.0 m;
    box "glass" x 1198.0 (z - 230.0) 126.0 28.0 14.0 m)) m;
  m = box "iron" (-333.0) 874.0 (-489.0) 258.0 90.0 109.0 m;
  m = rod "iron" (-222.0,889.0,-548.0) (-46.0,926.0,-985.0) 57.0 m;
  m = rod "gold" (-249.0,773.0,-542.0) (-249.0,773.0,-655.0) 120.0 m;
  m = box "gold" 354.0 700.0 (-297.0) 298.0 468.0 54.0 m;
  m = box "teal" 354.0 700.0 (-343.0) 261.0 426.0 29.0 m;
  m = box "iron" 354.0 989.0 (-375.0) 184.0 57.0 16.0 m;
  rod "gold" (354.0,650.0,-372.0) (354.0,650.0,-414.0) 122.0 m.

# Two staggered mechanics. Keep the arms separate so the grip depends on the tool.
mechanics weld m =
  S.each sides (fn s m -> (
    x = s * (if weld then 369.0 else 520.0);
    z = s * 124.0;
    cloth = if weld or s < 0.0 then "coat" else "teal";
    m = S.each sides (fn t m -> (
      h = x + t * 132.0;
      f = z + t * 107.0;
      m = box "iron" h 82.0 f 114.0 81.0 158.0 m;
      m = S.limb cloth [(h,124.0,f,93.0),(h,342.0,f - 40.0,119.0),(x + t * 104.0,602.0,z,126.0)] m;
      m = S.pod "teal" (x + t * 203.0) 951.0 z 126.0 128.0 155.0 m;
      m = S.pod "gold" (x + t * 227.0) 982.0 (z - 139.0) 34.0 34.0 34.0 m;
      grip = if weld then x + 158.0 * t else x - s * 244.0;
      high = if weld then 826.0 + s * 88.0 else 900.0 + t * 182.0;
      reach = if weld then z - 324.0 else -341.0;
      m = S.limb cloth [(x + t * 200.0,954.0,z,103.0),(x + t * 241.0,764.0,z - 143.0,95.0),(grip,high,reach,74.0)] m;
      S.pod "iron" grip high reach 91.0 96.0 96.0 m)) m;
    m = box cloth x 775.0 z 222.0 248.0 164.0 m;
    m = box "iron" x 603.0 z 237.0 55.0 178.0 m;
    m = box "gold" x 603.0 (z - 176.0) 66.0 43.0 18.0 m;
    if weld then (
      m = rod "gold" (x,591.0,z + 253.0) (x,1192.0,z + 253.0) 123.0 m;
      m = box "iron" x 1114.0 z 155.0 149.0 151.0 m;
      m = box "coat" x 1286.0 (z - 42.0) 208.0 214.0 215.0 m;
      m = box "iron" x 1304.0 (z - 259.0) 176.0 68.0 22.0 m;
      box "glass" x 1304.0 (z - 281.0) 151.0 33.0 17.0 m)
    else (
      m = S.pod "skin" x 1176.0 z 176.0 210.0 174.0 m;
      m = S.pod "iron" x 1328.0 (z + 28.0) 197.0 143.0 195.0 m;
      m = box cloth x 1313.0 z 204.0 42.0 201.0 m;
      m = box "iron" x 1200.0 (z - 150.0) 182.0 73.0 58.0 m;
      S.each sides (fn t m ->
        rod "glass" (x + t * 89.0,1203.0,z - 202.0) (x + t * 89.0,1203.0,z - 226.0) 55.0 m) m))) m.

riveters m =
  m = mechanics True m;
  m = box "teal" (-362.0) 770.0 (-473.0) 224.0 126.0 164.0 m;
  m = rod "gold" (-362.0,770.0,-569.0) (-362.0,770.0,-927.0) 114.0 m;
  m = rod "iron" (-362.0,770.0,-850.0) (-362.0,770.0,-974.0) 146.0 m;
  m = rod "gold" (-362.0,770.0,-970.0) (-362.0,770.0,-1035.0) 78.0 m;
  m = S.limb "iron" [(-362.0,643.0,-470.0,38.0),(-719.0,439.0,-420.0,43.0),(-779.0,522.0,122.0,45.0),(-368.0,678.0,157.0,45.0)] m;
  m = rod "gold" (89.0,855.0,-222.0) (822.0,1034.0,-222.0) 53.0 m;
  m = box "iron" 789.0 1034.0 (-222.0) 137.0 247.0 149.0 m;
  box "teal" 789.0 1199.0 (-222.0) 143.0 60.0 157.0 m.

calibrators m =
  m = mechanics False m;
  m = rod "iron" (0.0,4.0,-361.0) (0.0,142.0,-361.0) 332.0 m;
  m = rod "teal" (0.0,133.0,-361.0) (0.0,546.0,-361.0) 218.0 m;
  m = rod "gold" (0.0,524.0,-361.0) (0.0,635.0,-361.0) 279.0 m;
  m = S.each sides (fn s m -> (
    m = rod "gold" (s * 152.0,601.0,-361.0) (s * 319.0,1024.0,-361.0) 48.0 m;
    rod "iron" (s * 260.0,1016.0,-361.0) (s * 390.0,1016.0,-361.0) 83.0 m)) m;
  m = rod "gold" (0.0,1016.0,-255.0) (0.0,1016.0,-514.0) 327.0 m;
  m = rod "iron" (0.0,1016.0,-512.0) (0.0,1016.0,-551.0) 275.0 m;
  m = S.pod "glass" 0.0 1016.0 (-554.0) 242.0 242.0 109.0 m;
  S.pod "glint" (-76.0) 1112.0 (-642.0) 52.0 52.0 26.0 m.

# The walker balances on short tracked shoes. The ram uses the same wheels
# but a continuous track running nearly the full length of its hull.
tracks x half m =
  S.each sides (fn s m -> (
    m = box "iron" (s * x) 194.0 0.0 193.0 193.0 half m;
    m = box "teal" (s * x) 368.0 0.0 196.0 57.0 (half * 0.94) m;
    S.each [-1.0,0.0,1.0] (fn i m -> (
      z = i * (half - 149.0);
      m = rod "gold" (s * (x + 172.0),193.0,z) (s * (x + 211.0),193.0,z) 124.0 m;
      rod "iron" (s * (x + 209.0),193.0,z) (s * (x + 235.0),193.0,z) 61.0 m)) m)) m.

walkerHull m =
  m = tracks 531.0 489.0 m;
  m = S.each sides (fn s m -> (
    m = S.limb "iron" [(s * 531.0,379.0,0.0,139.0),(s * 557.0,657.0,141.0,136.0),(s * 447.0,997.0,-101.0,155.0)] m;
    m = rod "gold" (s * 597.0,419.0,-154.0) (s * 597.0,684.0,57.0) 59.0 m;
    m = rod "coat" (s * 469.0,1145.0,246.0) (s * 704.0,1145.0,246.0) 297.0 m;
    m = rod "iron" (s * 702.0,1145.0,246.0) (s * 756.0,1145.0,246.0) 159.0 m;
    box "teal" (s * 492.0) 1226.0 (-204.0) 41.0 171.0 182.0 m)) m;
  m = box "iron" 0.0 963.0 0.0 457.0 153.0 490.0 m;
  m = box "gold" 0.0 1204.0 (-143.0) 491.0 183.0 627.0 m;
  m = box "glass" 0.0 1456.0 32.0 417.0 119.0 384.0 m;
  m = box "gold" 0.0 1585.0 32.0 471.0 57.0 428.0 m;
  m = rod "iron" (-334.0,1287.0,492.0) (-334.0,1747.0,492.0) 67.0 m;
  m = S.each (S.span (-3.0) 4.0) (fn i m -> box "iron" (i * 91.0) 1203.0 (-766.0) 23.0 111.0 21.0 m) m;
  m.

patchwork m =
  m = walkerHull m;
  m = rod "iron" (0.0,966.0,-429.0) (0.0,966.0,-1010.0) 103.0 m;
  rod "coat" (0.0,966.0,-918.0) (0.0,966.0,-1001.0) 129.0 m.

breaker m =
  m = tracks 583.0 757.0 m;
  m = box "iron" 0.0 482.0 55.0 554.0 214.0 645.0 m;
  m = box "coat" 0.0 737.0 111.0 748.0 174.0 667.0 m;
  m = box "teal" 0.0 935.0 (-115.0) 402.0 97.0 341.0 m;
  m = S.pod "glass" 0.0 1018.0 (-108.0) 286.0 166.0 241.0 m;
  m = S.each sides (fn s m -> (
    m = S.limbRibs "gold" 10.0 [(s * 248.0,858.0,475.0,119.0),(s * 248.0,1196.0,475.0,119.0),(s * 352.0,1354.0,475.0,119.0),(s * 558.0,1334.0,475.0,116.0),(s * 661.0,1169.0,475.0,105.0)] m;
    m = rod "gold" (s * 346.0,538.0,-455.0) (s * 346.0,538.0,-922.0) 102.0 m;
    rod "iron" (s * 346.0,538.0,-491.0) (s * 346.0,538.0,-672.0) 153.0 m)) m;
  m = box "plate" 0.0 531.0 (-897.0) 642.0 346.0 93.0 m;
  S.each [-360.0,-120.0,120.0,360.0] (fn x m ->
    rod "stripe" (x - 147.0,276.0,-986.0) (x + 147.0,789.0,-986.0) 65.0 m) m.

# Armoured six-legged excavator. A continuous tapered helix wraps the drill.
miningCrab m =
  m = S.each sides (fn s m -> (
    m = S.each [-1.0,0.0,1.0] (fn i m -> (
      x = s * (821.0 - S.abs i * 127.0);
      z = 312.0 * i + 86.0;
      m = S.limb "iron" [(s * 258.0,564.0,z,105.0),(s * 558.0,453.0,z,104.0),(x,81.0,z + i * 122.0,62.0)] m;
      m = S.pod "teal" (s * 558.0) 453.0 z 137.0 119.0 126.0 m;
      box "iron" x 61.0 (z + i * 122.0) 102.0 60.0 119.0 m)) m;
    m = S.limb "coat" [(s * 330.0,707.0,-96.0,151.0),(s * 649.0,1130.0,-269.0,133.0),(s * 693.0,852.0,-556.0,117.0)] m;
    m = rod "gold" (s * 648.0,1115.0,-354.0) (s * 677.0,876.0,-635.0) 62.0 m;
    rod "gold" (s * 568.0,1102.0,-269.0) (s * 780.0,1102.0,-269.0) 88.0 m)) m;
  m = box "iron" 0.0 612.0 38.0 418.0 203.0 508.0 m;
  m = box "coat" 0.0 822.0 68.0 493.0 176.0 561.0 m;
  m = box "iron" 0.0 779.0 (-489.0) 369.0 81.0 57.0 m;
  m = box "glass" 0.0 788.0 (-548.0) 289.0 32.0 18.0 m;
  m = box "teal" 0.0 1014.0 216.0 205.0 72.0 178.0 m;
  m = S.each [-1.0,0.0,1.0] (fn i m -> box "iron" 0.0 1087.0 (216.0 + i * 95.0) 146.0 16.0 22.0 m) m;
  m = S.limbRibs "gold" 12.0 [(-682.0,910.0,-543.0,184.0),(-682.0,715.0,-667.0,188.0),(-682.0,159.0,-1003.0,6.0)] m;
  m = S.limb "iron" (List.map (fn i -> (
    r = 182.0 - i * 4.6;
    a = i * S.pi / 6.0;
    (-682.0 + r * Num.cos a,722.0 - i * 14.0 + r * Num.sin a * 0.52,-663.0 - i * 8.5 - r * Num.sin a * 0.85,23.0))) (S.count 37.0)) m;
  S.each sides (fn s m ->
    S.limb "teal" [(677.0,842.0,-571.0,118.0),(677.0 + s * 164.0,648.0,-728.0,97.0),(677.0 + s * 164.0,445.0,-868.0,68.0),(677.0 + s * 48.0,325.0,-1007.0,9.0)] m) m.

gaugeBattery m =
  m = P.disc "iron" 806.0 0.0 153.0 m;
  m = P.discBevel "coat" 730.0 128.0 504.0 0.16 m;
  m = P.disc "iron" 591.0 481.0 636.0 m;
  m = rod "teal" (-565.0,780.0,212.0) (565.0,780.0,212.0) 261.0 m;
  m = S.each sides (fn s m -> (
    x = s * 248.0;
    m = rod "gold" (s * 514.0,780.0,212.0) (s * 619.0,780.0,212.0) 181.0 m;
    m = rod "iron" (x,787.0,302.0) (x,1514.0,-886.0) 107.0 m;
    m = rod "gold" (x,1443.0,-771.0) (x,1542.0,-932.0) 139.0 m;
    m = rod "iron" (x,1540.0,-927.0) (x,1554.0,-951.0) 92.0 m;
    m = rod "coat" (x,808.0,271.0) (x,1086.0,-185.0) 156.0 m;
    S.limb "gold" [(s * 472.0,397.0,-335.0,41.0),(s * 472.0,713.0,-335.0,41.0),(s * 358.0,864.0,21.0,41.0)] m)) m;
  m = rod "gold" (0.0,544.0,-457.0) (0.0,544.0,-741.0) 317.0 m;
  m = rod "dial" (0.0,544.0,-735.0) (0.0,544.0,-773.0) 263.0 m;
  m = S.each (S.count 9.0) (fn i m -> (
    a = S.pi * (i - 4.0) / 6.0;
    rod "iron" (184.0 * Num.sin a,544.0 + 184.0 * Num.cos a,-775.0) (234.0 * Num.sin a,544.0 + 234.0 * Num.cos a,-775.0) 14.0 m)) m;
  m = rod "coat" (0.0,544.0,-805.0) (144.0,685.0,-805.0) 24.0 m;
  rod "glass" (0.0,544.0,-806.0) (0.0,544.0,-842.0) 52.0 m.

# The local origin follows hoverPos and airRot, including the return bank.
surveyWing m =
  m = S.pod "coat" 0.0 235.0 6.0 236.0 201.0 656.0 m;
  m = S.pod "glass" 0.0 294.0 (-358.0) 202.0 191.0 358.0 m;
  m = rod "gold" (0.0,164.0,-588.0) (0.0,164.0,-722.0) 92.0 m;
  m = rod "iron" (0.0,164.0,-703.0) (0.0,164.0,-745.0) 56.0 m;
  m = S.each sides (fn s m -> (
    m = rod "teal" (s * 109.0,209.0,-123.0) (s * 853.0,322.0,82.0) 85.0 m;
    m = S.each (S.count 5.0) (fn i m -> (
      x = 199.0 + i * 129.0;
      z = i * 36.0 - 138.0;
      m = S.limbRibs "ivory" 8.0 [(s * x,213.0 + i * 21.0,z,69.0),(s * (x + 49.0),193.0 + i * 21.0,z + 217.0,86.0),(s * (x + 102.0),189.0 + i * 21.0,z + 416.0,48.0)] m;
      S.limb "coat" [(s * (x + 102.0),189.0 + i * 21.0,z + 416.0,49.0),(s * (x + 130.0),222.0 + i * 21.0,z + 496.0,5.0)] m)) m;
    m = rod "gold" (s * 278.0,276.0,0.0) (s * 278.0,365.0,0.0) 138.0 m;
    m = rod "iron" (s * 278.0,365.0,0.0) (s * 278.0,385.0,0.0) 81.0 m;
    m = rod "gold" (s * 278.0,384.0,0.0) (s * 278.0,406.0,0.0) 39.0 m;
    S.limb "coat" [(0.0,271.0,428.0,76.0),(s * 168.0,441.0,708.0,68.0),(s * 211.0,495.0,855.0,9.0)] m)) m;
  rod "iron" (0.0,207.0,526.0) (0.0,207.0,711.0) 98.0 m.

lucas m =
  m = S.each sides (fn s m -> (
    m = box "iron" (s * 166.0) 89.0 (s * 86.0) 122.0 88.0 198.0 m;
    m = rod "teal" (s * 166.0,128.0,s * 86.0) (s * 132.0,671.0,0.0) 127.0 m;
    m = S.pod "coat" (s * 253.0) 1037.0 0.0 161.0 144.0 181.0 m;
    box "gold" (s * 142.0) 932.0 (-228.0) 28.0 166.0 24.0 m)) m;
  m = box "coat" 0.0 813.0 0.0 287.0 333.0 217.0 m;
  m = box "iron" 0.0 789.0 (-204.0) 205.0 258.0 31.0 m;
  m = box "gold" 0.0 712.0 (-248.0) 207.0 47.0 36.0 m;
  m = S.pod "teal" 0.0 1168.0 0.0 310.0 104.0 254.0 m;
  m = S.pod "ivory" 0.0 1466.0 69.0 264.0 258.0 227.0 m;
  m = S.pod "skin" 0.0 1417.0 (-82.0) 210.0 216.0 208.0 m;
  m = S.pod "ivory" 0.0 1307.0 (-204.0) 173.0 127.0 108.0 m;
  m = S.each sides (fn s m ->
    S.pod "iron" (s * 82.0) 1461.0 (-271.0) 27.0 34.0 26.0 m) m;
  m = rod "gold" (-163.0,1541.0,-171.0) (-163.0,1541.0,-301.0) 99.0 m;
  m = rod "glass" (-163.0,1541.0,-300.0) (-163.0,1541.0,-323.0) 69.0 m;
  m = S.limb "coat" [(-275.0,1022.0,0.0,131.0),(-410.0,809.0,-118.0,111.0),(-277.0,829.0,-362.0,87.0)] m;
  m = S.pod "iron" (-243.0) 838.0 (-391.0) 104.0 109.0 92.0 m;
  m = S.limb "coat" [(252.0,1027.0,0.0,134.0),(504.0,858.0,-130.0,117.0),(573.0,1090.0,-287.0,89.0)] m;
  m = S.pod "iron" 573.0 1121.0 (-300.0) 99.0 112.0 93.0 m;
  m = wheel 573.0 1376.0 (-300.0) 206.0 m;
  S.each (S.count 12.0) (fn i m -> (
    a = i * S.pi / 6.0;
    box "gold" (573.0 + 242.0 * Num.cos a) (1376.0 + 242.0 * Num.sin a) (-300.0) 39.0 39.0 43.0 m)) m.

# Refit kits retain the original chassis, proportions and tread placement.
polished m =
  m = walkerHull m;
  m = box "ivory" 0.0 1295.0 (-186.0) 501.0 31.0 604.0 m;
  S.each sides (fn s m -> (
    x = s * 183.0;
    m = box "gold" (s * 554.0) 723.0 (-86.0) 171.0 170.0 167.0 m;
    m = box "coat" (s * 554.0) 728.0 (-245.0) 172.0 50.0 39.0 m;
    m = rod "gold" (x,944.0,-431.0) (x,944.0,-1048.0) 98.0 m;
    m = rod "iron" (x,944.0,-1046.0) (x,944.0,-1061.0) 69.0 m;
    rod "gold" (s * 716.0,1145.0,246.0) (s * 779.0,1145.0,246.0) 108.0 m)) m.

deepCore m =
  m = miningCrab m;
  m = box "iron" 0.0 1047.0 86.0 441.0 65.0 385.0 m;
  m = box "coat" 0.0 1140.0 117.0 393.0 77.0 328.0 m;
  m = box "glass" 0.0 1144.0 (-207.0) 225.0 28.0 22.0 m;
  m = S.each sides (fn s m -> (
    m = box "coat" (s * 644.0) 1190.0 (-255.0) 190.0 126.0 214.0 m;
    m = rod "gold" (s * 293.0,1202.0,269.0) (s * 293.0,1397.0,269.0) 76.0 m;
    m = S.limb "gold" [(s * 266.0,1224.0,76.0,44.0),(s * 436.0,1412.0,-73.0,44.0),(s * 635.0,1273.0,-270.0,44.0)] m;
    S.each (S.count 3.0) (fn i m ->
      S.limb "gold" [(677.0 + s * 155.0,658.0 - i * 92.0,-739.0 - i * 63.0,49.0),
        (677.0 + s * 59.0,611.0 - i * 92.0,-777.0 - i * 63.0,5.0)] m) m)) m;
  rod "teal" (-682.0,927.0,-517.0) (-682.0,779.0,-624.0) 239.0 m.

# Open truss and asymmetric trailing wire match the Assembly Line product.
salvage m =
  m = S.each sides (fn s m -> (
    m = box "iron" (s * 218.0) 109.0 (s * 157.0) 163.0 108.0 231.0 m;
    m = box "coat" (s * 218.0) 174.0 (s * 157.0) 143.0 67.0 170.0 m;
    m = rod "gold" (s * 213.0,217.0,s * 157.0) (s * 128.0,676.0,0.0) 54.0 m;
    m = S.pod "iron" (s * 128.0) 686.0 0.0 96.0 96.0 96.0 m;
    rod "gold" (s * 112.0,667.0,0.0) (s * 337.0,1168.0,0.0) 48.0 m)) m;
  m = rod "iron" (-336.0,1160.0,0.0) (336.0,1160.0,0.0) 54.0 m;
  m = rod "iron" (-130.0,678.0,0.0) (130.0,678.0,0.0) 54.0 m;
  m = rod "gold" (-208.0,876.0,0.0) (192.0,1160.0,0.0) 32.0 m;
  m = rod "iron" (0.0,1160.0,0.0) (0.0,1399.0,0.0) 73.0 m;
  m = box "coat" 0.0 1457.0 (-32.0) 221.0 198.0 204.0 m;
  m = rod "iron" (0.0,1435.0,-196.0) (0.0,1435.0,-288.0) 164.0 m;
  m = rod "glass" (0.0,1435.0,-287.0) (0.0,1435.0,-317.0) 116.0 m;
  m = box "teal" 347.0 1160.0 0.0 134.0 101.0 131.0 m;
  m = S.limb "iron" [(373.0,1150.0,0.0,59.0),(582.0,892.0,173.0,41.0),(717.0,789.0,386.0,17.0)] m;
  m = S.limb "gold" [(-319.0,1144.0,0.0,69.0),(-532.0,947.0,-162.0,66.0),(-483.0,1160.0,-419.0,53.0)] m;
  S.each sides (fn s m -> S.limb "iron" [(-483.0,1143.0,-416.0,54.0),(-483.0 + s * 122.0,1211.0,-507.0,46.0),(-483.0 + s * 76.0,1326.0,-647.0,28.0)] m) m.

grandEngine m =
  m = box "iron" 0.0 764.0 0.0 733.0 140.0 857.0 m;
  m = box "coat" 0.0 957.0 0.0 798.0 119.0 884.0 m;
  m = box "teal" 0.0 1237.0 386.0 432.0 228.0 407.0 m;
  m = box "glass" 0.0 1337.0 386.0 451.0 54.0 421.0 m;
  m = box "iron" 0.0 1466.0 386.0 479.0 61.0 447.0 m;
  m = rod "iron" (0.0,1119.0,305.0) (0.0,1119.0,-877.0) 363.0 m;
  m = wheel 0.0 1119.0 (-898.0) 316.0 m;
  m = rod "glass" (0.0,1119.0,-931.0) (0.0,1119.0,-1015.0) 114.0 m;
  S.each sides (fn s m -> (
    x = s * 235.0;
    m = rod "iron" (x,1310.0,-165.0) (x,1777.0,-165.0) 121.0 m;
    m = rod "gold" (x,1649.0,-165.0) (x,1725.0,-165.0) 156.0 m;
    S.each sides (fn t m -> (
      z = t * 556.0;
      m = box "iron" (s * 729.0) 102.0 z 195.0 101.0 226.0 m;
      m = rod "gold" (s * 724.0,172.0,z) (s * 571.0,747.0,z) 96.0 m;
      m = box "coat" (s * 658.0) 526.0 z 161.0 158.0 178.0 m;
      m = box "teal" (s * 623.0) 1153.0 z 156.0 133.0 192.0 m;
      rod "gold" (s * 632.0,1180.0,z) (s * 867.0,1294.0,z - 435.0) 54.0 m)) m)) m.

paints = ["coat","gold","iron","teal","glass"].
meshes = L.concatMap (fn (key,bake,extra) -> (
    m = bake S.empty;
    _ = S.check (S.hasExactly (List.concat [paints,extra]) m) key;
    inside = fn (x,y,z) -> y >= 0.0 and
      (if key == "HQ" then S.abs x <= 2240.0 and S.abs z <= 1250.0 and y <= 2300.0
       else S.abs x <= 950.0 and S.abs z <= 1100.0 and y <= 1800.0);
    _ = S.check (List.all (fn (_,faces) -> List.len faces > 0 and
      List.all (fn (a,b,c) -> inside a and inside b and inside c) faces) (S.groups m)) "bounds {key}";
    List.map (fn (paint,faces) -> ("rec{key}_{paint}",faces)) (S.groups m)))
  [("HQ",foundry,[]),("120",caravan,[]),("121",workshop,[]),
   ("122",press,["jaw","die"]),("123",rig,["line","hook"]),
   ("124",bench,["arc"]),("125",assembly,["ram"]),
   ("126",spring,["coil","glint","band"]),("127",militia,["skin"]),
   ("128",riveters,[]),("129",calibrators,["skin","glint"]),
   ("130",patchwork,[]),("131",breaker,["plate","stripe"]),
   ("132",miningCrab,[]),("133",gaugeBattery,["dial"]),
   ("134",surveyWing,["ivory"]),("135",lucas,["skin","ivory"]),
   ("136",polished,["ivory"]),("137",deepCore,[]),
   ("138",salvage,[]),("139",grandEngine,[])].

> writePath "models/units/recreators.fpr" (S.model "# Generated by scripts/bake-recreators.sol." meshes).
