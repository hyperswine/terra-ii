# Intent: bake the neutral wildlife into models/units/neutral.fpr. Nose faces -Z; each
# animated part is its own material group. Run from the repository root:
#
#   sol scripts/bake-neutral-models.sol
S = use "bake/sculpt".
L = use "std/list".

# Reuse the Hiveform mesh primitives without regenerating that roster.
wildlife : F64 -> S.Sculpt .
wildlife card =
  m = S.empty;
  (scav, bird, bull) = (card == 100.0, card == 101.0, card == 102.0);
  # Rib cage, haunches and overlapping dorsal plates
  (h, w) = S.item [(425.0, 245.0), (635.0, 199.0), (549.0, 480.0)] (card - 100.0);
  m = S.pod "pelt" 0.0 h 0.0 w (w * 0.84) 478.0 m;
  m = S.pod "pelt" 0.0 (h + 48.0) (-192.0) (w + 45.0) w 316.0 m;
  m = S.each (S.count (if bird then 0.0 else 4.0)) (fn i m -> (
      y = h + 60.0 + w * (if i < 3.0 then 0.8 else 0.48) - i * 23.0;
      S.shield (if S.mod i 2.0 != 0.0 then "rust" else "scale") 0.0 y (-261.0 + i * 191.0) (w + 32.0 - i * 14.0) 139.0 244.0 m)) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      # Digitigrade hind legs, folded hocks, splayed toes.
      m = S.limb "pelt" [(s * w * 0.45, h, 192.0, 108.0), (s * w * 0.76, h - 31.0, 290.0, w * 0.57), (s * w * 0.93, h * 0.55, 142.0, w * 0.33), (s * w, 132.0, 405.0, 58.0), (s * w, 61.0, 330.0, 53.0)] m;
      m = S.pod "legs" (s * w) 61.0 300.0 85.0 66.0 117.0 m;
      m = S.each [-1.0, 0.0, 1.0] (fn j m -> (
          S.limb "legs" [(s * w + j * 47.0, 56.0, 237.0, 28.0), (s * w + j * 57.0, 11.0, 140.0, 2.0)] m)) m;
      m = if scav then (
          m = S.each (S.count 9.0) (fn i m -> (
              z = i * 71.0 - 336.0;
              m = S.each (S.count 2.0) (fn j m -> (
                  x = s * (35.0 + j * 79.0);
                  y = h + w + 51.0 - i * 18.0;
                  S.limb (if S.mod (i + j) 3.0 != 0.0 then "scale" else "rust") [(x, y - 41.0, z, 42.0), (x + s * 47.0, y + 66.0, z + 87.0, 28.0), (x + s * 78.0, y + 163.0 - i * 8.0, z + 223.0, 1.0)] m)) m;
              m)) m;
          m = S.each (S.count 7.0) (fn i m -> (
              z = i * 85.0 - 342.0;
              y = h + w + 26.0 - i * 17.0;
              S.sail (if S.mod i 2.0 != 0.0 then "rust" else "scale") (s * 78.0, y - 90.0, z) (s * (w + 127.0 - i * 16.0), y + 175.0 - i * 16.0, z + 260.0) (s * w, y - 130.0, z + 121.0) (s * (w - 50.0), y + 53.0, z + 48.0) m)) m;
          m)
        else if bird then (
          m = S.each (S.count 6.0) (fn i m -> (
              S.limb "scale" [(s * 120.0, h + 87.0 - i * 19.0, -312.0 + i * 73.0, 64.0), (s * 251.0, h + 226.0 - i * 32.0, -190.0 + i * 73.0, 39.0), (s * (341.0 - i * 21.0), h + 348.0 - i * 41.0, 122.0 + i * 78.0, 2.0)] m)) m;
          m = S.each (S.count 4.0) (fn i m -> (
              S.limb "rust" [(s * 188.0, h + 49.0, 43.0 + i * 49.0, 29.0), (s * 207.0, h - 38.0, 110.0 + i * 49.0, 24.0), (s * 168.0, h - 89.0, 121.0 + i * 49.0, 2.0)] m)) m;
          m)
        else (
          m = S.each (S.count 3.0) (fn i m -> (
              m = S.shield "scale" (s * 376.0) (677.0 - i * 41.0) (-237.0 + i * 249.0) 260.0 191.0 259.0 m;
              S.shield "rust" (s * 376.0) (705.0 - i * 41.0) (-237.0 + i * 249.0) 213.0 174.0 210.0 m)) m;
          m);
      # Each arm originates at its shoulder. The Raider has a folding sickle.
      arm = (if s < 0.0 then "left" else "right");
      claw = arm + "Ivory";
      m = if bird then (
          m = S.limb arm [(0.0, 0.0, 0.0, 81.0), (s * 232.0, 117.0, 66.0, 105.0), (s * 331.0, 51.0, -132.0, 97.0), (s * 379.0, -42.0, -348.0, 64.0), (s * 355.0, -171.0, -465.0, 129.0), (s * 299.0, -259.0, -504.0, 80.0)] m;
          m = S.limb claw [(s * 362.0, -197.0, -449.0, 88.0), (s * 332.0, -345.0, -535.0, 56.0), (s * 239.0, -439.0, -574.0, 32.0), (s * 118.0, -493.0, -547.0, 1.0)] m;
          m = S.limb claw [(s * 355.0, -191.0, -457.0, 59.0), (s * 247.0, -239.0, -546.0, 35.0), (s * 141.0, -352.0, -544.0, 1.0)] m;
          m = S.each (S.count 3.0) (fn i m -> (
              S.shield arm (s * (318.0 + i * 20.0)) (34.0 - i * 52.0) (-132.0 - i * 94.0) 138.0 109.0 143.0 m)) m;
          m)
        else (
          a = (if bull then 207.0 else 120.0);
          m = S.limb arm [(0.0, 0.0, 0.0, a), (s * 122.0, -92.0, 38.0, a * 1.1), (s * 192.0, 201.0 - h, -117.0, a * 0.71), (s * 204.0, 41.0 - h, -238.0, a * 0.56)] m;
          m = S.pod arm (s * 204.0) (9.0 - h) (-261.0) (a * 0.86) 88.0 a m;
          m = S.each [-1.0, 0.0, 1.0] (fn j m -> (
              S.limb claw [(s * 204.0 + j * a * 0.5, 27.0 - h, -302.0, a * 0.245), (s * 205.0 + j * a * 0.56, 1.0 - h, -335.0 - a * 0.52, a * 0.2), (s * 210.0 + j * a * 0.64, -62.0 - h, -343.0 - a * 0.77, 2.0)] m)) m;
          m = S.each (S.count 2.0) (fn i m -> (
              S.shield arm (s * (87.0 + i * 59.0)) (63.0 - i * 131.0) ((-i) * 93.0) (a * 1.11) (a * 0.7) (a * 1.1) m)) m;
          m);
      m)) m;
  # Head pivot is the neck, facing -Z. Amber eye clusters sit under bone brows.
  b = (if bull then 316.0 else 169.0);
  m = S.pod "head" 0.0 0.0 (-130.0) b (b * 0.82) (b * 0.83) m;
  m = S.pod "muzzle" 0.0 (-53.0) ((-b) - 113.0) (b * 0.66) (b * 0.48) (b * 0.61) m;
  m = S.pod "jaw" 0.0 ((-b) * 0.63) ((-b) - 96.0) (b * 0.58) (b * 0.19) (b * 0.52) m;
  m = S.each [-1.0, 1.0] (fn s m -> (
      m = S.pod "eye" (s * b * 0.59) 9.0 ((-b) * 0.71 - 125.0) (b * 0.201) (b * 0.119) 41.0 m;
      m = S.pod "eye" (s * b * 0.81) 36.0 ((-b) * 0.51 - 117.0) (b * 0.105) (b * 0.087) 29.0 m;
      m = S.limb "bone" [(s * b * 0.21, 49.0, (-b) - 110.0, 24.0), (s * b * 0.72, 73.0, (-b) * 0.65 - 132.0, 43.0), (s * b * 1.28, 130.0, -73.0, 3.0)] m;
      m = S.each (S.count 3.0) (fn j m -> (
          S.limb "bone" [(s * b * 0.48, (-b) * 0.38, (-b) - 113.0 - j * 32.0, b * 0.095), (s * b * 0.46, (-b) * (0.83 - j * 0.12), (-b) - 146.0 - j * 32.0, 1.0)] m)) m;
      m = if bull then (
          S.shield "head" (s * 122.0) 164.0 (-219.0) 188.0 123.0 259.0 m)
        else (
          m = S.sail "head" (s * 40.0, 70.0, -80.0) (s * 244.0, (if bird then 339.0 else 200.0), 64.0) (s * 166.0, 60.0, -69.0) (s * 143.0, 124.0, -171.0) m;
          S.sail "bone" (s * 94.0, 117.0, -103.0) (s * 208.0, (if bird then 275.0 else 165.0), 26.0) (s * 154.0, 97.0, -100.0) (s * 148.0, 132.0, -149.0) m);
      m = if bird then (
          m = S.limb "head" [(s * 92.0, 58.0, -103.0, 97.0), (s * 176.0, 281.0, -89.0, 60.0), (s * 239.0, 479.0, -18.0, 1.0)] m;
          m = S.limb "bone" [(s * 102.0, 120.0, -178.0, 46.0), (s * 187.0, 327.0, -106.0, 1.0)] m;
          m = S.each (S.count 3.0) (fn j m -> (
              S.limb "head" [(s * 87.0, 21.0 - j * 48.0, -192.0, 51.0), (s * (258.0 + j * 31.0), 61.0 - j * 55.0, -68.0, 39.0), (s * (442.0 - j * 22.0), 123.0 - j * 62.0, 158.0, 1.0)] m)) m;
          S.limb "bone" [(s * 87.0, -69.0, -365.0, 25.0), (s * 98.0, -187.0, -362.0, 1.0)] m)
        else if scav then (
          m = S.limb "bone" [(s * 35.0, 131.0, -167.0, 58.0), (s * 69.0, 58.0, -262.0, 41.0), (s * 67.0, -9.0, -377.0, 27.0), (s * 32.0, -79.0, -425.0, 1.0)] m;
          S.limb "bone" [(s * 134.0, -39.0, -241.0, 25.0), (s * 57.0, -36.0, -352.0, 19.0), (s * 40.0, -58.0, -381.0, 1.0)] m)
        else (
          m = S.limbRibs "bone" 10.0 [(s * 267.0, 77.0, -117.0, 121.0), (s * 521.0, 73.0, -164.0, 88.0), (s * 743.0, 133.0, -218.0, 60.0), (s * 861.0, 241.0, -262.0, 37.0), (s * 888.0, 412.0, -298.0, 1.0)] m;
          m = S.each (S.count 4.0) (fn j m -> (
              S.limb "pelt" [(s * (378.0 + 50.0 * j), 622.0, 17.0 - j * 99.0, 125.0), (s * (451.0 + 51.0 * j), 449.0, -81.0 - j * 109.0, 63.0), (s * (462.0 + 46.0 * j), 250.0, -128.0 - j * 107.0, 1.0)] m)) m;
          m);
      m)) m;
  m = if bird then (
      m = S.limb "tail" [(0.0, 0.0, 0.0, 78.0), (-118.0, 67.0, 266.0, 57.0), (-326.0, 203.0, 443.0, 39.0), (-529.0, 428.0, 493.0, 42.0), (-575.0, 621.0, 390.0, 36.0), (-448.0, 730.0, 308.0, 9.0)] m;
      S.pod "muzzle" 0.0 (-10.0) (-326.0) 66.0 41.0 49.0 m)
    else m;
  m = if scav then (
      m = S.limb "muzzle" [(0.0, 0.0, -303.0, 87.0), (0.0, -55.0, -426.0, 64.0), (0.0, -143.0, -449.0, 3.0)] m;
      m = S.limb "tail" [(0.0, 0.0, 0.0, 91.0), (74.0, 4.0, 216.0, 73.0), (206.0, 68.0, 359.0, 54.0), (330.0, 197.0, 407.0, 42.0), (367.0, 311.0, 373.0, 26.0), (344.0, 392.0, 316.0, 2.0)] m;
      m = S.each (S.count 3.0) (fn i m -> (
          S.shield "tail" (i * 68.0) (38.0 + i * 21.0) (95.0 + i * 101.0) (104.0 - i * 12.0) 72.0 105.0 m)) m;
      m)
    else m;
  m.

out = "models/units/neutral.fpr".

meshes = L.concatMap (fn card -> List.map (fn (part, faces) -> ("wild{S.int card}_{part}", faces)) (S.groups (wildlife card))) (S.span 100.0 103.0).

> writePath out (S.model "# Generated by scripts/bake-neutral-models.sol. Nose faces -Z." meshes).
