# Intent: bevelled plates and boxes shared by the vehicle, walker and drone bakers. It
# is plate and box of the earlier Python armour baker, with the same arithmetic.
S = use "sculpt".
L = use "std/list".

# Convex plate between heights lo and hi with a lit bevel; the outline is (x, z) points.
# Outward normals are restored after mirroring. shift slides the top by (x, z).
plateShift : String -> List (F64, F64) -> F64 -> F64 -> F64 -> (F64, F64) -> S.Sculpt -> S.Sculpt .
plateShift mat given lo hi bevel shift m = case shift of (shiftX, shiftZ) ->
  (n = S.len given;
   x = List.fold (fn total (u, _) -> total + u) 0.0 given / n;
   z = List.fold (fn total (_, v) -> total + v) 0.0 given / n;
   turned = List.fold (fn total ((a, b), (c, d)) -> total + (a * d - b * c)) 0.0 (L.zip given (S.turn given));
   outline = if turned > 0.0 then L.reverse given else given;
   ring = (fn k y t -> List.map (fn (u, v) -> (x + (u - x) * k + t * shiftX, y, z + (v - z) * k + t * shiftZ)) outline);
   S.rings mat (List.concat [
     [ring 0.0 lo 0.0, ring 1.0 lo 0.0],
     if bevel == 0.0 then [] else [ring 1.0 (lo + (hi - lo) * 0.62) 0.62],
     [ring (1.0 - bevel) hi 1.0, ring 0.0 hi 1.0]]) m).

plateBevel : String -> List (F64, F64) -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
plateBevel mat outline lo hi bevel m = plateShift mat outline lo hi bevel (0.0, 0.0) m.

# The usual plate: bevel 0.12.
plate : String -> List (F64, F64) -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
plate mat outline lo hi m = plateBevel mat outline lo hi 0.12 m.

# A box about (x, z); w and d are half extents, consistent with the other miniature
# bakers. cut trims the four corners.
boxCut : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
boxCut mat x z w d lo hi bevel cut m =
  corners = if cut == 0.0 then [(-w, -d), (-w, d), (w, d), (w, -d)] else [
    (-w + cut, -d), (-w, -d + cut), (-w, d - cut), (-w + cut, d),
    (w - cut, d), (w, d - cut), (w, -d + cut), (w - cut, -d)];
  plateBevel mat (List.map (fn (a, b) -> (x + a, z + b)) corners) lo hi bevel m.

boxBevel : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
boxBevel mat x z w d lo hi bevel m = boxCut mat x z w d lo hi bevel 0.0 m.

# The usual box: bevel 0.12, square corners.
box : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
box mat x z w d lo hi m = boxBevel mat x z w d lo hi 0.12 m.

# A 24-sided disc of a given radius centred on the axis at depth z.
discAt : String -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
discAt mat radius lo hi bevel z m =
  plateBevel mat (List.map (fn i -> (radius * Num.cos (i * S.pi / 12.0), z - radius * Num.sin (i * S.pi / 12.0))) (S.count 24.0)) lo hi bevel m.

discBevel : String -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
discBevel mat radius lo hi bevel m = discAt mat radius lo hi bevel 0.0 m.

# The usual disc: bevel 0.08.
disc : String -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
disc mat radius lo hi m = discBevel mat radius lo hi 0.08 m.

# Horizontal elliptical sections (x, y, z, w, d), including top and bottom faces.
loftSides : String -> F64 -> List (F64, F64, F64, F64, F64) -> S.Sculpt -> S.Sculpt .
loftSides ink sides levels m =
  point = (fn level -> case level of (x, y, z, _, _) -> (x, y, z));
  cap = (fn level -> List.map (fn _ -> point level) (S.count sides));
  S.rings ink (List.concat [
    List.map cap (List.take 1 levels),
    List.map (fn (x, y, z, w, d) -> List.map (fn i -> (x + w * Num.cos (2.0 * S.pi * i / sides), y, z - d * Num.sin (2.0 * S.pi * i / sides))) (S.count sides)) levels,
    List.map cap (List.take 1 (L.reverse levels))]) m.

loft : String -> List (F64, F64, F64, F64, F64) -> S.Sculpt -> S.Sculpt .
loft ink levels m = loftSides ink 10.0 levels m.

# A block of half extents w, h, d about (x, y, z). Raised corners leave a bevel highlight
# even at the battlefield camera scale.
block : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> S.Sculpt -> S.Sculpt .
block ink x y z w h d m =
  outline = [(-0.7, -1.0), (-1.0, -0.7), (-1.0, 0.7), (-0.7, 1.0), (0.7, 1.0), (1.0, 0.7), (1.0, -0.7), (0.7, -1.0)];
  S.rings ink (List.map (fn (a, b) -> List.map (fn (i, j) -> (x + w * i * a, y + h * b, z + d * j * a)) outline)
    [(0.0, -1.0), (1.0, -1.0), (1.0, 0.69), (0.84, 1.0), (0.0, 1.0)]) m.
