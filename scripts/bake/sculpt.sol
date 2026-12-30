# Intent: the shared mesh kernel of the model bakers (scripts/bake-*.sol). A Sculpt is a set
# of named material groups, each a list of triangles in millitiles; the shapes below add
# triangles to one group and answer the new sculpt, so a model reads as a pipeline:
#
#   empty |> pod "shell" 0.0 236.0 40.0 370.0 165.0 409.0 |> each sides (fn s m -> ...)
#
# It is the Sculpt class, shield and place of the earlier Python bakers, in Sol. Every
# expression keeps the order of operations of the Python it replaces, because the bakers
# round to whole millitiles and many vertices sit exactly on a half.
L = use "std/list".

pi : F64 .
pi = 3.141592653589793.

# Groups in the order they were first used. Each group keeps its triangles as batches,
# newest first, so adding a batch does not copy the group.
Sculpt = Type (Sculpt (List (String, List (List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)))))).

empty = Sculpt [].

# Add triangles to a group; a batch with no triangles does not create the group.
add : String -> List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) -> Sculpt -> Sculpt .
add mat faces m = case (faces, m) of
    ([], _) -> m
  | (_, Sculpt parts) ->
      if List.any (fn (name, _) -> name == mat) parts
      then Sculpt (List.map (fn (name, batches) -> if name == mat then (name, faces :: batches) else (name, batches)) parts)
      else Sculpt (List.concat [parts, [(mat, [faces])]]).

# Every triangle raised by a height.
lifted : F64 -> Sculpt -> Sculpt .
lifted height m = case m of Sculpt parts ->
  Sculpt (List.map (fn (name, batches) -> (name, List.map (fn faces -> lowered (0.0 - height) faces) batches)) parts).

# Every triangle raised by a height, except in the groups named.
liftedExcept : List String -> F64 -> Sculpt -> Sculpt .
liftedExcept fixed height m = case m of Sculpt parts ->
  Sculpt (List.map (fn (name, batches) -> if among name fixed then (name, batches) else (name, List.map (fn faces -> lowered (0.0 - height) faces) batches)) parts).

# A group under a new name, moved to the end of the groups.
renamed : String -> String -> Sculpt -> Sculpt .
renamed from to m = case m of Sculpt parts ->
  Sculpt (List.concat [List.filter (fn (name, _) -> name != from and name != to) parts, [(to, [facesOf from m])]]).

# The groups of another sculpt put over this one: a group that exists is replaced where it
# stands, a new one goes to the end.
updated : Sculpt -> Sculpt -> Sculpt .
updated extra m = each (groups extra) (fn (name, faces) into -> case into of Sculpt parts ->
    if List.any (fn (own, _) -> own == name) parts
    then Sculpt (List.map (fn (own, batches) -> if own == name then (own, [faces]) else (own, batches)) parts)
    else Sculpt (List.concat [parts, [(name, [faces])]])) m.

# Move the triangles of one group to the end of another and drop the first group.
merged : String -> String -> Sculpt -> Sculpt .
merged from into m = case m of Sculpt parts ->
  add into (facesOf from m) (Sculpt (List.filter (fn (name, _) -> name != from) parts)).

# The groups with their triangles in the order they were added.
groups : Sculpt -> List (String, List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64))) .
groups m = case m of Sculpt parts -> List.map (fn (name, batches) -> (name, List.concat (L.reverse batches))) parts.

names : Sculpt -> List String .
names m = case m of Sculpt parts -> List.map (fn (name, _) -> name) parts.

# How many triangles the sculpt holds.
triangles : Sculpt -> Int .
triangles m = List.fold (fn total (_, faces) -> total + List.len faces) 0 (groups m).

# Whether the sculpt has exactly these groups, in any order.
hasExactly : List String -> Sculpt -> Bool .
hasExactly wanted m = List.len (names m) == List.len wanted and List.all (fn name -> List.any (fn own -> own == name) (names m)) wanted.

# The triangles of one group; none when the group does not exist.
facesOf : String -> Sculpt -> List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) .
facesOf mat m = L.concatMap (fn (name, faces) -> if name == mat then faces else []) (groups m).

# Run a step for each item, threading the sculpt: the bakers' "for" loops.
each : List a -> (a -> s -> s) -> s -> s .
each items step m = List.fold (fn acc item -> step item acc) m items.

# The bakers' numbers are all floats, counters included, so that every expression keeps
# the arithmetic of the Python it came from. 0.0, 1.0, ... n-1: Python's range(n).
count : F64 -> List F64 .
count n = List.map F64.ofInt (List.range 0 (Num.round n - 1)).

# first, first+1, ... before-1: Python's range(first, before).
span : F64 -> F64 -> List F64 .
span first before = List.map F64.ofInt (List.range (Num.round first) (Num.round before - 1)).

# first, first+by, ... below before: Python's range(first, before, by) for a positive step.
spanBy : F64 -> F64 -> F64 -> List F64 .
spanBy first before by = List.map (fn i -> first + i * by) (count (floorDiv (before - first + by - 1.0) by)).

# Each item with its position, counting from a given number: Python's enumerate.
indexedFrom : F64 -> List a -> List (F64, a) .
indexedFrom first items = List.map (fn (i, item) -> (first + F64.ofInt i, item)) (L.indexed items).

indexed : List a -> List (F64, a) .
indexed items = indexedFrom 0.0 items.

len : List a -> F64 .
len items = F64.ofInt (List.len items).

# The item at a position; a negative position counts from the end.
item : List a -> F64 -> a .
item items at = case List.drop (if at < 0.0 then List.len items + Num.round at else Num.round at) items of
    found :: _ -> found
  | [] -> error "no item {Num.round at} in a list of {List.len items}".

# Whether a name is one of those listed.
among : String -> List String -> Bool .
among name listed = List.any (fn one -> one == name) listed.

# Whether a number is one of those listed.
oneOf : F64 -> List F64 -> Bool .
oneOf value listed = List.any (fn one -> one == value) listed.

# The items from a position on, and those before a position: Python's xs[n:] and xs[:n].
from : F64 -> List a -> List a .
from start items = List.drop (Num.round start) items.

upTo : F64 -> List a -> List a .
upTo stop items = List.take (if stop < 0.0 then List.len items + Num.round stop else Num.round stop) items.

# A number times itself.
sq : F64 -> F64 .
sq x = x * x.

# A number with its fraction dropped, toward zero.
trunc : F64 -> F64 .
trunc x = if x >= 0.0 then F64.ofInt (Num.floor x) else 0.0 - F64.ofInt (Num.floor (0.0 - x)).

# The items from one position up to, not including, another; a negative end counts from
# the end of the list.
slice : F64 -> F64 -> List a -> List a .
slice start stop items = upTo ((if stop < 0.0 then len items + stop else stop) - start) (from start items).

# The value listed for a pair of numbers.
pickPair : (F64, F64) -> List ((F64, F64), a) -> a .
pickPair key table = case key of (first, second) -> case List.filter (fn ((a, b), _) -> a == first and b == second) table of
    (_, value) :: _ -> value
  | [] -> error "no entry for ({Num.round first}, {Num.round second})".

# A list with one more item at its end: the bakers' append.
push : a -> List a -> List a .
push item items = List.concat [items, [item]].

# A list walked forwards (1) or backwards (-1): Python's xs[::step] for the mirrored sides.
stride : F64 -> List a -> List a .
stride step items = if step == 1.0 then items else if step == -1.0 then L.reverse items else error "stride takes 1 or -1, not {F64.str step}".

# The value listed for a key: the bakers' small lookup tables.
pick : F64 -> List (F64, a) -> a .
pick key table = case List.filter (fn (k, _) -> k == key) table of
    (_, value) :: _ -> value
  | [] -> error "no entry for {Num.round key}".

abs : F64 -> F64 .
abs v = if v < 0.0 then 0.0 - v else v.

max : F64 -> F64 -> F64 .
max a b = if b > a then b else a.

min : F64 -> F64 -> F64 .
min a b = if b < a then b else a.

# A pair with the smaller number first.
ordered : (F64, F64) -> (F64, F64) .
ordered pair = case pair of (a, b) -> if b < a then (b, a) else pair.

# Remainder of whole numbers, with the sign of the divisor as in Python.
mod : F64 -> F64 -> F64 .
mod a b = if whole a == a and whole b == b then F64.ofInt (Num.round a % Num.round b) else error "mod of a fraction: {F64.str a} by {F64.str b}".

# Whole-number division rounding down, as Python's //. The bakers only divide whole numbers
# this way; a fraction stops the bake instead of being rounded quietly.
floorDiv : F64 -> F64 -> F64 .
floorDiv a b = if whole a == a and whole b == b then F64.ofInt (Num.round a / Num.round b) else error "floorDiv of a fraction: {F64.str a} by {F64.str b}".

# Python's sum: from zero, left to right.
sum : List F64 -> F64 .
sum values = List.fold (fn total v -> total + v) 0.0 values.

# Python's math.radians.
radians : F64 -> F64 .
radians degrees = degrees * (pi / 180.0).

xOf : (F64, F64, F64) -> F64 .
xOf p = case p of (x, _, _) -> x.
yOf : (F64, F64, F64) -> F64 .
yOf p = case p of (_, y, _) -> y.
zOf : (F64, F64, F64) -> F64 .
zOf p = case p of (_, _, z) -> z.

# A whole number as text, for mesh names.
int : F64 -> String .
int v = "{Num.round v}".

sides : List F64 .
sides = [-1.0, 1.0].

whole : F64 -> F64 .
whole v = F64.ofInt (Num.round v).

wholePoint : (F64, F64, F64) -> (F64, F64, F64) .
wholePoint p = case p of (x, y, z) -> (whole x, whole y, whole z).

samePoint : (F64, F64, F64) -> (F64, F64, F64) -> Bool .
samePoint a b = case (a, b) of ((ax, ay, az), (bx, by, bz)) -> ax == bx and ay == by and az == bz.

# Whether three points are all different.
distinct : (F64, F64, F64) -> (F64, F64, F64) -> (F64, F64, F64) -> Bool .
distinct a b c = not (samePoint a b or samePoint a c or samePoint b c).

# A triangle rounded to whole millitiles, or nothing when rounding made two corners meet.
solid : ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) -> List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) .
solid face = case face of (a, b, c) ->
  (ra = wholePoint a; rb = wholePoint b; rc = wholePoint c;
   if samePoint ra rb or samePoint ra rc or samePoint rb rc then [] else [(ra, rb, rc)]).

turn : List a -> List a .
turn xs = case xs of [] -> [] | first :: rest -> List.concat [rest, [first]].

# Skin between consecutive closed rings of points, two triangles a quad.
rings : String -> List (List (F64, F64, F64)) -> Sculpt -> Sculpt .
rings mat levels m = add mat (L.concatMap (fn (low, high) ->
    L.concatMap (fn ((a, b), (c, d)) -> List.concat [solid (a, b, d), solid (a, d, c)])
      (L.zip (L.zip low (turn low)) (L.zip high (turn high))))
  (L.zip levels (List.drop 1 levels))) m.

# An ellipsoid of half extents w, h, depth about (x, y, z).
pod : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> Sculpt -> Sculpt .
pod mat x y z w h depth m = rings mat (List.map (fn level ->
    lat = pi * level / 5.0 - pi / 2.0;
    List.map (fn a -> (x + w * Num.cos lat * Num.cos (a * pi / 5.0), y + h * Num.sin lat, z - depth * Num.cos lat * Num.sin (a * pi / 5.0))) (count 10.0))
  (count 6.0)) m.

# A pod about a point.
podAt : String -> (F64, F64, F64) -> F64 -> F64 -> F64 -> Sculpt -> Sculpt .
podAt mat centre w h depth m = case centre of (x, y, z) -> pod mat x y z w h depth m.

cross : (F64, F64, F64) -> (F64, F64, F64) -> (F64, F64, F64) .
cross a b = case (a, b) of ((ax, ay, az), (bx, by, bz)) -> (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx).

norm : (F64, F64, F64) -> (F64, F64, F64) .
norm a = case a of (x, y, z) -> (length = Num.sqrt (x * x + y * y + z * z); (x / length, y / length, z / length)).

# A tube through nodes (x, y, z, radius) with the given number of ribs around it.
limbRibs : String -> F64 -> List (F64, F64, F64, F64) -> Sculpt -> Sculpt .
limbRibs mat ribs nodes m =
  before = case nodes of [] -> [] | first :: _ -> first :: nodes;
  after = case L.reverse nodes of [] -> [] | final :: _ -> List.concat [List.drop 1 nodes, [final]];
  rings mat (List.map (fn ((node, prev), next) -> case (node, prev, next) of ((x, y, z, r), (px, py, pz, _), (nx, ny, nz, _)) ->
      (axis = norm (nx - px, ny - py, nz - pz);
       side = norm (cross axis (case axis of (_, _, az) -> if (if az < 0.0 then 0.0 - az else az) < 0.9 then (0.0, 0.0, 1.0) else (1.0, 0.0, 0.0)));
       up = cross axis side;
       List.map (fn a -> case (side, up) of ((sx, sy, sz), (ux, uy, uz)) ->
           (angle = a * 2.0 * pi / ribs;
            (x + r * (sx * Num.cos angle + ux * Num.sin angle), y + r * (sy * Num.cos angle + uy * Num.sin angle), z + r * (sz * Num.cos angle + uz * Num.sin angle))))
         (count ribs)))
    (L.zip (L.zip nodes before) after)) m.

limb : String -> List (F64, F64, F64, F64) -> Sculpt -> Sculpt .
limb mat nodes m = limbRibs mat 6.0 nodes m.

# The mean of a ring of points, each coordinate summed in order.
centre : List (F64, F64, F64) -> (F64, F64, F64) .
centre ring = (sum (List.map xOf ring) / len ring, sum (List.map yOf ring) / len ring, sum (List.map zOf ring) / len ring).

# Combine two points coordinate by coordinate.
both : (F64 -> F64 -> F64) -> (F64, F64, F64) -> (F64, F64, F64) -> (F64, F64, F64) .
both f a b = case (a, b) of ((ax, ay, az), (bx, by, bz)) -> (f ax bx, f ay by, f az bz).

# A point with a radius: Python's (*point, radius).
node : (F64, F64, F64) -> F64 -> (F64, F64, F64, F64) .
node p r = case p of (x, y, z) -> (x, y, z, r).

# A thin fin of four triangles; its corners are kept unrounded until the mesh is written.
sail : String -> (F64, F64, F64) -> (F64, F64, F64) -> (F64, F64, F64) -> (F64, F64, F64) -> Sculpt -> Sculpt .
sail mat root tip back ridge m = add mat [(root, tip, ridge), (tip, back, ridge), (back, root, ridge), (root, back, tip)] m.

# Pointed shell with two sloping faces and a raised median keel.
shield : String -> F64 -> F64 -> F64 -> F64 -> F64 -> F64 -> Sculpt -> Sculpt .
shield mat x y z width rise length m =
  outline = [(0.0, -1.0), (0.64, -0.64), (1.0, 0.22), (0.68, 0.89), (0.0, 0.62), (-0.68, 0.89), (-1.0, 0.22), (-0.64, -0.64)];
  rim = List.map (fn (a, b) -> (x + a * width, y + rise * (if (if a < 0.0 then 0.0 - a else a) < 0.7 then 0.17 else 0.0), z + b * length)) outline;
  spine = List.map (fn (a, b) -> (x + a * width * 0.62, y + rise * (if b > 0.0 then 0.54 else 0.42), z + b * length * 0.57)) outline;
  ridge = (x, y + rise, z + 0.07 * length);
  underside = (x, y - rise * 0.12, z);
  add mat (L.concatMap (fn ((a, b), (hi, hj)) -> [(a, hi, hj), (a, hj, b), (hi, ridge, hj), (a, b, underside)])
    (L.zip (L.zip rim (turn rim)) (L.zip spine (turn spine)))) m.

# Copy a sculpt into another at (x, z), scaled and turned about the vertical axis.
place : Sculpt -> F64 -> F64 -> F64 -> F64 -> Sculpt -> Sculpt .
place src x z size yaw dst =
  move = (fn p -> case p of (a, b, c) -> (x + size * (a * Num.cos yaw + c * Num.sin yaw), b * size, z + size * (c * Num.cos yaw - a * Num.sin yaw)));
  each (groups src) (fn (mat, faces) into -> add mat (List.map (fn (p, q, r) -> (move p, move q, move r)) faces) into) dst.

# The triangles moved down by a pivot height, for groups drawn about their own pivot.
lowered : F64 -> List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) -> List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) .
lowered pivot faces =
  down = (fn p -> case p of (x, y, z) -> (x, y - pivot, z));
  List.map (fn (a, b, c) -> (down a, down b, down c)) faces.

# Whether every corner lies within a limit of the vertical axis in x and in z.
within : F64 -> List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) -> Bool .
within limit faces =
  inside = (fn p -> case p of (x, _, z) -> abs x < limit and abs z < limit);
  List.all (fn (a, b, c) -> inside a and inside b and inside c) faces.

# Whether every corner of every group lies within a limit of the vertical axis.
allWithin : F64 -> Sculpt -> Bool .
allWithin limit m = List.all (fn (_, faces) -> within limit faces) (groups m).

# The lowest corner height among triangles.
lowest : List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) -> F64 .
lowest faces = case L.concatMap (fn ((_, a, _), (_, b, _), (_, c, _)) -> [a, b, c]) faces of
    [] -> error "no triangles to measure"
  | first :: rest -> List.fold min first rest.

# Stop the bake when a model breaks a rule its baker states.
check : Bool -> String -> Unit .
check holds rule = if holds then Unit else error "bake check failed: {rule}".

# --- writing a model file ---
number : F64 -> String .
number v = "{Num.round v}".

faceText : ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) -> String .
faceText face = case face of ((ax, ay, az), (bx, by, bz), (cx, cy, cz)) ->
  "{number ax} {number ay} {number az} {number bx} {number by} {number bz} {number cx} {number cy} {number cz}".

# One definition: the triangles as strings of twelve, each number a whole millitile.
mesh : String -> List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64)) -> String .
mesh name faces =
  texts = List.map faceText faces;
  rows = List.map (fn start -> "\"{String.join " " (List.take 12 (List.drop start texts))} \"") (List.map (fn i -> i * 12) (List.range 0 ((List.len texts + 11) / 12 - 1)));
  "{name} = {String.join "\n  + " rows}.".

# The meshes of named parts, each drawn about its own pivot height: "<prefix>_<part>_<paint>".
partMeshes : String -> List (String, Sculpt, F64) -> List (String, List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64))) .
partMeshes prefix parts = L.concatMap (fn (part, sculpt, pivot) ->
    List.map (fn (paint, faces) -> ("{prefix}_{part}_{paint}", lowered pivot faces)) (groups sculpt)) parts.

# The whole file: a heading comment, the definitions and the table of them.
model : String -> List (String, List ((F64, F64, F64), (F64, F64, F64), (F64, F64, F64))) -> String .
model heading meshes =
  table = String.join ",\n  " (List.map (fn (name, _) -> "(\"{name}\",{name})") meshes);
  String.join "\n" (List.concat [[heading], List.map (fn (name, faces) -> mesh name faces) meshes, ["meshes = [{table}].", ""]]).
