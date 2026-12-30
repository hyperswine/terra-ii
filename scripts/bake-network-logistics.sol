# Intent: bake the Network support machines into models/units/networklogistics.fpr. Each
# moving part pivots on its own vertical bearing, so every machine is a base and a head.
# Run from the repository root:
#
#   sol scripts/bake-network-logistics.sol
S = use "bake/sculpt".
P = use "bake/plates".
L = use "std/list".

sides = [-1.0, 1.0].

hoop : String -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
hoop paint radius height thickness start end_ m =
  S.limbRibs paint 5.0 (List.map (fn a -> (radius * Num.cos a, height, radius * Num.sin a, thickness)) (List.map (fn i -> start + (end_ - start) * i / 20.0) (S.count 21.0))) m.

relay : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
relay base head =
  base = P.disc "iron" 743.0 12.0 236.0 base;
  base = P.discBevel "white" 672.0 213.0 403.0 0.28 base;
  base = P.disc "cyan" 373.0 395.0 441.0 base;
  base = P.disc "steel" 324.0 425.0 552.0 base;
  base = S.each sides (fn s base -> (
      base = P.boxCut "steel" (s * 602.0) (-351.0) 232.0 236.0 4.0 313.0 0.18 60.0 base;
      base = P.box "white" (s * 602.0) (-351.0) 207.0 217.0 256.0 368.0 base;
      P.box "amber" (s * 602.0) (-351.0) 39.0 227.0 267.0 379.0 base)) base;
  base = P.box "iron" 0.0 (-583.0) 254.0 117.0 0.0 234.0 base;
  base = P.box "cyan" 0.0 (-704.0) 181.0 12.0 154.0 186.0 base;
  # Tilt the concave reflector skyward. Its receiver follows the same axis.
  rim = (fn r d -> List.map (fn a -> (r * Num.cos a, 447.0 + r * Num.sin a * 0.8 + d * 0.6, -123.0 + r * Num.sin a * 0.6 - d * 0.8)) (List.map (fn i -> (-i) * S.pi / 12.0) (S.count 24.0)));
  head = S.rings "steel" [rim 0.0 (-95.0), rim 300.0 (-30.0), rim 603.0 162.0] head;
  head = S.rings "white" [rim 603.0 162.0, rim 603.0 226.0, rim 423.0 118.0, rim 230.0 35.0, rim 0.0 0.0] head;
  head = S.rings "cyan" [rim 606.0 174.0, rim 606.0 201.0] head;
  # Raised ribs divide the bowl into panels without hiding the receiver.
  head = S.each (S.spanBy 0.0 24.0 3.0) (fn i head -> (
      S.limbRibs "steel" 4.0 [S.node (S.item (rim 105.0 20.0) i) 10.0, S.node (S.item (rim 423.0 128.0) i) 12.0, S.node (S.item (rim 600.0 236.0) i) 16.0] head)) head;
  head = S.each (S.count 3.0) (fn i head -> (
      S.limb "iron" [S.node (S.item (rim 534.0 188.0) (i * 8.0 + 2.0)) 21.0, (0.0, 796.0, -589.0, 16.0)] head)) head;
  head = S.limb "steel" [(0.0, -32.0, 0.0, 181.0), (0.0, 416.0, 0.0, 104.0)] head;
  head = S.pod "amber" 0.0 796.0 (-589.0) 82.0 82.0 84.0 head;
  (base, head).

convoy : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
convoy base head =
  base = P.boxCut "iron" 0.0 0.0 479.0 884.0 155.0 402.0 0.12 97.0 base;
  base = P.boxCut "steel" 0.0 20.0 555.0 833.0 326.0 502.0 0.1 75.0 base;
  base = P.boxCut "white" 0.0 (-575.0) 503.0 339.0 438.0 859.0 0.19 110.0 base;
  base = P.boxCut "iron" 0.0 (-761.0) 480.0 175.0 567.0 787.0 0.2 80.0 base;
  base = S.each [-259.0, 259.0] (fn x base -> (
      base = P.box "steel" x (-546.0) 82.0 156.0 850.0 888.0 base;
      base = S.each [-633.0, -545.0, -457.0] (fn z base -> (
          P.boxBevel "iron" x z 61.0 18.0 885.0 899.0 0.0 base)) base;
      base)) base;
  base = P.box "cyan" 0.0 (-924.0) 368.0 26.0 642.0 727.0 base;
  base = S.each sides (fn s base -> (
      base = S.each [-588.0, 177.0, 622.0] (fn z base -> (
          base = S.limbRibs "iron" 10.0 [(s * 350.0, 236.0, z, 226.0), (s * 628.0, 236.0, z, 226.0), (s * 645.0, 236.0, z, 1.0)] base;
          S.limbRibs "amber" 8.0 [(s * 647.0, 236.0, z, 112.0), (s * 659.0, 236.0, z, 108.0), (s * 661.0, 236.0, z, 1.0)] base)) base;
      base = P.box "amber" (s * 339.0) (-897.0) 76.0 43.0 431.0 510.0 base;
      P.box "steel" (s * 445.0) 414.0 78.0 401.0 486.0 631.0 base)) base;
  base = P.disc "amber" 216.0 488.0 560.0 base;
  head = S.limb "iron" [(0.0, 0.0, 0.0, 133.0), (0.0, 673.0, 28.0, 102.0), (436.0, 799.0, 235.0, 76.0), (657.0, 686.0, 335.0, 65.0)] head;
  head = S.limb "white" [(0.0, 71.0, 0.0, 147.0), (0.0, 536.0, 28.0, 119.0)] head;
  head = S.limb "white" [(76.0, 682.0, 61.0, 110.0), (410.0, 800.0, 214.0, 93.0)] head;
  head = S.limb "amber" [(16.0, 224.0, 17.0, 151.0), (16.0, 291.0, 17.0, 151.0)] head;
  head = S.pod "cyan" 0.0 661.0 33.0 132.0 128.0 123.0 head;
  head = S.limb "steel" [(657.0, 726.0, 335.0, 76.0), (657.0, 559.0, 335.0, 161.0)] head;
  head = S.limbRibs "amber" 12.0 [(657.0, 563.0, 335.0, 146.0), (657.0, 513.0, 335.0, 145.0), (657.0, 510.0, 335.0, 1.0)] head;
  (base, head).

handler : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
handler base head =
  (base, head) = S.each sides (fn s (base, head) -> (
      x = s * 222.0;
      base = S.pod "amber" x 373.0 (-172.0) 59.0 58.0 42.0 base;
      base = P.box "iron" x 0.0 148.0 236.0 5.0 145.0 base;
      base = S.limb "steel" [(x, 91.0, 0.0, 124.0), (x, 373.0, -90.0, 87.0), (s * 133.0, 661.0, 0.0, 97.0)] base;
      base = S.limb "white" [(x, 154.0, 0.0, 134.0), (x, 352.0, -82.0, 102.0)] base;
      base = P.boxCut "steel" (s * 641.0) 227.0 174.0 268.0 0.0 414.0 0.16 40.0 base;
      base = P.box "cyan" (s * 641.0) 227.0 32.0 263.0 409.0 428.0 base;
      head = S.limb "iron" [(s * 277.0, 438.0, 0.0, 110.0), (s * 430.0, 75.0, -104.0, 81.0), (s * 259.0, 47.0, -498.0, 63.0)] head;
      head = S.limb "white" [(s * 295.0, 392.0, -18.0, 132.0), (s * 402.0, 148.0, -81.0, 102.0)] head;
      head = S.pod "amber" (s * 271.0) 48.0 (-498.0) 75.0 93.0 92.0 head;
      (base, head))) (base, head);
  base = P.boxCut "iron" 0.0 0.0 238.0 163.0 541.0 731.0 0.13 48.0 base;
  head = P.boxCut "steel" 0.0 0.0 201.0 144.0 (-49.0) 469.0 0.19 63.0 head;
  head = P.boxCut "white" 0.0 (-72.0) 272.0 142.0 178.0 482.0 0.14 65.0 head;
  head = P.box "cyan" 0.0 (-219.0) 122.0 15.0 355.0 395.0 head;
  head = P.box "iron" 0.0 0.0 86.0 88.0 448.0 638.0 head;
  head = P.boxCut "white" 0.0 (-70.0) 169.0 272.0 579.0 831.0 0.13 52.0 head;
  head = P.box "iron" 0.0 (-331.0) 139.0 34.0 593.0 801.0 head;
  head = P.box "steel" 0.0 (-59.0) 97.0 146.0 827.0 842.0 head;
  head = P.box "cyan" 0.0 (-59.0) 27.0 115.0 842.0 854.0 head;
  head = S.pod "amber" 0.0 686.0 (-361.0) 74.0 75.0 38.0 head;
  head = P.boxCut "iron" 0.0 (-501.0) 215.0 143.0 (-90.0) 178.0 0.12 36.0 head;
  head = S.each sides (fn s head -> (
      P.box "amber" (s * 117.0) (-501.0) 29.0 151.0 (-81.0) 186.0 head)) head;
  (base, head).

service : S.Sculpt -> S.Sculpt -> (S.Sculpt, S.Sculpt) .
service base head =
  base = P.disc "iron" 616.0 9.0 178.0 base;
  base = P.disc "steel" 468.0 166.0 291.0 base;
  base = P.disc "amber" 305.0 273.0 332.0 base;
  base = P.boxCut "steel" 0.0 0.0 204.0 204.0 295.0 1260.0 0.07 56.0 base;
  base = S.each sides (fn s base -> (
      base = P.boxCut "white" (s * 176.0) 0.0 139.0 263.0 607.0 1147.0 0.12 49.0 base;
      base = P.box "cyan" 0.0 (s * 216.0) 27.0 56.0 358.0 1173.0 base;
      base = S.limb "iron" [(s * 748.0, 0.0, 0.0, 173.0), (s * 727.0, 492.0, 0.0, 84.0), (s * 509.0, 589.0, 0.0, 68.0), (s * 331.0, 446.0, 0.0, 32.0)] base;
      base = S.limb "white" [(s * 748.0, 151.0, 0.0, 112.0), (s * 727.0, 420.0, 0.0, 100.0)] base;
      base = S.pod "cyan" (s * 723.0) 502.0 0.0 87.0 87.0 87.0 base;
      S.pod "amber" (s * 332.0) 446.0 0.0 64.0 64.0 64.0 base)) base;
  # Through-hole exposes the glowing service core even in the overhead view.
  head = hoop "iron" 537.0 0.0 108.0 0.0 (2.0 * S.pi) head;
  head = hoop "amber" 451.0 (-37.0) 48.0 0.0 (2.0 * S.pi) head;
  head = S.each (S.count 4.0) (fn i head -> (
      a = i * S.pi / 2.0;
      head = hoop "white" 552.0 58.0 81.0 a (a + 1.19) head;
      hoop "cyan" 546.0 74.0 53.0 (a + 1.25) (a + 1.49) head)) head;
  head = P.disc "steel" 215.0 (-79.0) (-41.0) head;
  head = P.disc "amber" 183.0 (-84.0) (-28.0) head;
  (base, head).

out = "models/units/networklogistics.fpr".

paints = ["white", "iron", "steel", "cyan", "amber"].

meshes = L.concatMap (fn (card, bake) -> case bake S.empty S.empty of (base, head) ->
    L.concatMap (fn (part, mesh) ->
        _ = S.check (S.hasExactly paints mesh) "depot{S.int card} {part} uses exactly the five paints";
        List.map (fn (paint, faces) -> ("depot{S.int card}_{part}_{paint}", faces)) (S.groups mesh))
      [("base", base), ("head", head)])
  (S.indexedFrom 40.0 [relay, convoy, handler, service]).

> writePath out (S.model "# Generated by scripts/bake-network-logistics.sol." meshes).
