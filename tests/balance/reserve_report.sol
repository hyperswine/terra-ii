# Intent: summarise and validate the matched Level 2 reserve trial CSV files. It replaces
# tests/balance/reserve_report.py and prints the same lines. It catches a trial whose
# control arm no longer reproduces the published weather baseline, a repeated or missing
# match in either arm, and wrong counts in the reserve results quoted in the docs.
#
# Run it from the repository root:
#   sol tests/balance/reserve_report.sol
T = use "table".
L = use "std/list".
M = use "std/map".
O = use "std/option".

root = "evidence".
factions = ["Republic VI", "Southern Empire", "Automaton Network", "HCP", "Hiveform", "NER"].

# A match is one length tier, deal and ordered pair of factions, packed into one number.
packed tier deal first second = ((tier * 100000 + deal) * 6 + first) * 6 + second.
tierOf k = k / 3600000.
factionAt seat k = if seat == 0 then (k / 6) % 6 else k % 6.

# The trial plays every ordered pair on four deals at each of the four lengths.
expected = L.concatMap (fn tier -> L.concatMap (fn deal -> L.concatMap (fn a ->
    List.map (fn b -> packed tier deal a b) (List.filter (fn b -> a != b) (List.range 0 5)))
  (List.range 0 5)) (List.range 500 503)) (List.range 0 3).

# The rows of one arm, by match. `field` answers a named field of a row.
Arm = Type (Arm (List String) (M.Map Int (List String))).

arm filename named value =
  t = T.load "{root}/{filename}";
  chosen = T.column named t;
  cTier = T.column "tier" t;
  cDeal = T.column "deal" t;
  cFirst = T.column "first" t;
  cSecond = T.column "second" t;
  Arm (T.header t) (List.fold (fn found row ->
      if T.cell chosen row != value then found else (
        k = packed (T.whole (T.cell cTier row)) (T.whole (T.cell cDeal row)) (T.whole (T.cell cFirst row)) (T.whole (T.cell cSecond row));
        if M.member k found then error "{filename}: match repeated: tier {T.cell cTier row}, deal {T.cell cDeal row}, {T.cell cFirst row} against {T.cell cSecond row}"
        else M.insert k row found)) M.ints (T.rows t)).

matches a = case a of Arm _ byKey -> byKey.
position name a = case a of Arm header _ -> T.column name (T.Table header []).
rowOf a k = case M.get k (matches a) of O.Some row -> row | O.None -> error "no match {k}".
sameKeys a keys = M.size (matches a) == List.len keys and List.all (fn k -> M.member k (matches a)) keys.

# How many of these (match, seat) sides reached, could call, called and fired the reserve.
counts trial sides = List.map (fn event ->
    at0 = position "{event}0" trial;
    at1 = position "{event}1" trial;
    T.count (fn side -> case side of (k, seat) -> T.cell (if seat == 0 then at0 else at1) (rowOf trial k) == "True") sides)
  ["reached", "legal", "called", "fired"].

spaced xs = String.join " " xs.
shown ns = List.map (fn n -> "{n}") ns.

report filename baseline =
  control = arm filename "arm" "5";
  trial = arm filename "arm" "10";
  _ = if sameKeys trial expected and sameKeys control expected then Unit else error "{filename}: the two arms do not hold exactly the expected matches";
  same = (fn name k -> T.cell (position name control) (rowOf control k) == T.cell (position name baseline) (rowOf baseline k));
  _ = if List.all (fn k -> same "winner" k and same "round" k) expected then Unit else error "{filename}: the control arm differs from the published baseline";
  winner = (fn a k -> T.whole (T.cell (position "winner" a) (rowOf a k)));
  _ = print "{filename} baseline matched {M.size (matches trial)}";
  _ = print "Faction / reached / legal / called / attacked / control wins / trial wins";
  _ = List.map (fn entry -> case entry of (f, name) ->
      seats = L.concatMap (fn k -> List.map (fn seat -> (k, seat)) (List.filter (fn seat -> factionAt seat k == f) [0, 1])) expected;
      wins = (fn a -> T.count (fn side -> case side of (k, seat) -> winner a k == seat + 1) seats);
      print (spaced (List.concat [[name], shown (counts trial seats), shown [wins control, wins trial]])))
    (L.indexed factions);
  _ = print "Length / control rounds / trial rounds / reached / legal / called / attacked";
  _ = List.map (fn tier ->
      keys = List.filter (fn k -> tierOf k == tier) expected;
      rounds = (fn a -> T.fixedExact 2 (List.fold (fn sum k -> sum + T.whole (T.cell (position "round" a) (rowOf a k))) 0 keys) (List.len keys));
      print (spaced (List.concat [["{tier}", rounds control, rounds trial], shown (counts trial (L.concatMap (fn k -> [(k, 0), (k, 1)]) keys))])))
    (List.range 0 3);
  _ = List.map (fn event ->
      at0 = position "{event}0" trial;
      at1 = position "{event}1" trial;
      print "Games with reserve {event} {T.count (fn k -> T.cell at0 (rowOf trial k) == "True" or T.cell at1 (rowOf trial k) == "True") expected}")
    ["called", "fired"];
  print "Changed winners {T.count (fn k -> winner trial k != winner control k) expected}".

> original = arm "weather-v1/curves.csv" "weather" "0";
  _ = report "reserves-v1/six-supply.csv" original;
  report "reserves-v1/paired.csv" original.
