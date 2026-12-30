# Intent: validate the paired Terra II ENV trials and render a compact result ledger. It
# replaces tests/balance/weather_report.py and prints the same Markdown. It catches a trial
# file with a repeated, missing or unfinished match, original rules that no longer reproduce
# the published controller, and, with --repeat, a rerun whose results differ outside timing.
#
# Run it from the repository root:
#   sol tests/balance/weather_report.sol [DATA] [--repeat DIRECTORY]
# DATA defaults to evidence/weather-v1. --repeat compares the four Level 2 CSVs of another
# run with DATA, leaving out the two timing columns.
T = use "table".
L = use "std/list".
M = use "std/map".
O = use "std/option".

names = ["Original", "Proposed", "Moderate", "Aggressive", "Proposed+", "Moderate+", "Aggressive+"].
factions = ["Republic", "Empire", "Network", "HCP", "Hiveform", "NER"].
lengths = ["Standard", "Extended I", "Extended II", "Extended III"].

# A match is one length tier, deal and ordered pair of factions, packed into one number;
# an arm's matches sit `span` apart.
packed tier deal first second = ((tier * 100000 + deal) * 6 + first) * 6 + second.
span = 100000000.
tierOf k = k / 3600000.

# Every arm of a batch holds exactly the same matches, so a batch is one map from
# (arm, match) to its row, the matches it must hold, and the file's header.
Batch = Type (Batch (List String) (List Int) (M.Map Int (List Int))).

batch data name deals arms =
  t = T.numbers (T.load "{data}/{name}.csv");
  at = (fn field -> T.column field t);
  cTier = at "tier";
  cDeal = at "deal";
  cFirst = at "first";
  cSecond = at "second";
  cWinner = at "winner";
  cActions = at "actions";
  config = List.map at ["weather", "pressure", "seat", "candidate"];
  expected = L.concatMap (fn tier -> L.concatMap (fn deal -> L.concatMap (fn x ->
      List.map (fn y -> packed tier deal x y) (List.filter (fn y -> x != y) (List.range 0 5)))
    (List.range 0 5)) deals) (List.range 0 3);
  found = List.fold (fn held row ->
      own = List.map (fn c -> T.cell c row) config;
      arm = (case List.filter (fn e -> case e of (_, a) -> a == own) (L.indexed arms) of (i, _) :: _ -> i | [] -> error "{name}: a match from an arm that is not part of this batch: weather, pressure, seat, candidate = {own}");
      k = packed (T.cell cTier row) (T.cell cDeal row) (T.cell cFirst row) (T.cell cSecond row);
      winner = T.cell cWinner row;
      actions = T.cell cActions row;
      if M.member (arm * span + k) held or (winner != 1 and winner != 2) or actions <= 0 or actions > 801 then error "{name} duplicate or unfinished match: tier, deal, first, second = {[T.cell cTier row, T.cell cDeal row, T.cell cFirst row, T.cell cSecond row]}"
      else M.insert (arm * span + k) row held) M.ints (T.rows t);
  _ = List.map (fn e -> case e of (i, arm) ->
      if List.all (fn k -> M.member (i * span + k) found) expected then Unit else error "{name} incomplete arm {arm}") (L.indexed arms);
  _ = if M.size found == List.len arms * List.len expected then Unit else error "{name}: matches outside the schedule";
  Batch (T.header t) expected found.

# One arm of a batch: its rows by match.
Group = Type (Group (List String) (List Int) Int (M.Map Int (List Int))).
group i b = case b of Batch header expected found -> Group header expected i found.
position name g = case g of Group header _ _ _ -> T.column name (T.Table header []).
keysOf g = case g of Group _ expected _ _ -> expected.
rowOf g k = case g of Group _ _ i found -> (case M.get (i * span + k) found of O.Some row -> row | O.None -> error "no match {k}").
rowsOf g = List.map (rowOf g) (keysOf g).
field name g k = T.cell (position name g) (rowOf g k).

changed g baseline = (
  a = position "winner" g;
  b = position "winner" baseline;
  T.count (fn k -> T.cell a (rowOf g k) != T.cell b (rowOf baseline k)) (keysOf g)).

# Rows are read with the header of the group they came from.
Rows = Type (Rows (List String) (List (List Int))).
allOf g = case g of Group header _ _ _ -> Rows header (rowsOf g).
inTier tier g = case g of Group header _ _ _ -> Rows header (List.map (rowOf g) (List.filter (fn k -> tierOf k == tier) (keysOf g))).
joined a b = case a of Rows header xs -> (case b of Rows _ ys -> Rows header (List.concat [xs, ys])).
col name rs = case rs of Rows header _ -> T.column name (T.Table header []).
list rs = case rs of Rows _ xs -> xs.
size rs = List.len (list rs).
sum name rs = T.total (col name rs) (list rs).
positive name rs = (c = col name rs; T.count (fn r -> T.cell c r > 0) (list rs)).
firstWins rs = (c = col "winner" rs; T.count (fn r -> T.cell c r == 1) (list rs)).
seatWins rs = (w = col "winner" rs; s = col "seat" rs; T.count (fn r -> T.cell w r == T.cell s r + 1) (list rs)).

per : Int -> Int -> Int -> String .
per decimals a b = T.fixed decimals (T.ratio a b).
# a / b / 1000 as Python computed it: two divisions of floats, then two decimals.
thousandth : Int -> Int -> String .
thousandth a b = T.fixed 2 (T.ratio a b / F64.ofInt 1000).

row cells = "| {String.join " | " cells} |".
shown ns = List.map (fn n -> "{n}") ns.

# Elapsed time and worst action latency depend on the host and system load.
compareRepeat data other = List.map (fn name ->
    a = T.numbers (T.load "{data}/{name}");
    b = T.numbers (T.load "{other}/{name}");
    _ = if T.header a == T.header b then Unit else error "non-reproducible result in {name}: the columns differ";
    kept = List.filter (fn e -> case e of (_, h) -> h != "us" and h != "peakUs") (L.indexed (T.header a));
    steady = (fn r -> List.map (fn e -> case e of (i, _) -> T.cell i r) kept);
    pairs = L.zip (T.rows a) (T.rows b);
    _ = List.map (fn e -> case e of (i, (x, y)) -> if steady x == steady y then Unit else error "non-reproducible result in {name} at line {i + 2}") (L.indexed pairs);
    if List.len (T.rows a) == List.len (T.rows b) then Unit else error "non-reproducible result in {name} at line {List.len pairs + 2}")
  ["curves.csv", "ecology.csv", "train.csv", "test.csv"].

report data =
  curves = batch data "curves" (List.range 500 507) (List.map (fn w -> [w, 0, 2, 0]) (List.range 0 6));
  base = group 0 curves;
  final = T.numbers (T.load "evidence/doctrine-v1/final.csv");
  at = (fn name -> T.column name final);
  published = List.filter (fn r -> T.cell (at "arm") r == 5 and T.cell (at "level") r == 2) (T.rows final);
  agrees = (fn r ->
    k = packed (T.cell (at "tier") r) (T.cell (at "deal") r) (T.cell (at "first") r) (T.cell (at "second") r);
    List.all (fn name -> T.cell (at name) r == field name base k) ["winner", "round", "actions", "env"]);
  _ = if List.len published == List.len (keysOf base) and List.all agrees published then Unit else error "original rules differ from the published controller";
  variants = batch data "ecology" (List.range 500 507) [[5, 1, 2, 0], [5, 2, 2, 0]];
  arms = L.zip (List.concat [names, ["Stronger raids", "More raids"]]) (List.concat [List.map (fn i -> group i curves) (List.range 0 6), [group 0 variants, group 1 variants]]);
  _ = print "# ENV v1 paired results\n";
  _ = print "Each row covers 960 matches. Changes count winner flips from Original for weather or from Moderate+ for ecology. GEN and ATK count matches affected. Hits count matches and individual damage packets. Time covers action selection.\n";
  _ = print "| Rules | Rounds | First wins | Changes | GEN | ATK | Hits | Spawns | Raid HQ | µs/action |";
  _ = print "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|";
  _ = List.map (fn e -> case e of (i, (name, g)) ->
      rs = allOf g;
      reference = if i < 7 then base else group 5 curves;
      print (row [name, per 2 (sum "round" rs) (size rs), "{firstWins rs}", "{changed g reference}", "{positive "genLost" rs}", "{positive "weakened" rs}",
        "{positive "hits" rs} / {sum "hits" rs}", "{sum "spawns" rs}", "{sum "raidHQ" rs}", per 1 (sum "us" rs) (sum "actions" rs)]))
    (L.indexed arms);
  _ = print "\n## Phase duration and impact\n";
  _ = print "240 games per length. Starts count individual owner turns. Severe includes critical. Both counts require hazardous weather. ATK counts weakened unit observations at turn start.\n";
  _ = print "| Rules | Length | Rounds | First wins | Starts | UV | Cold | Severe | Critical | GEN lost | ATK | Hits |";
  _ = print "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|";
  _ = List.map (fn e -> case e of (name, g) -> List.map (fn t -> case t of (tier, label) ->
      rs = inTier tier g;
      print (row (List.concat [[name, label, per 2 (sum "round" rs) (size rs), "{firstWins rs}"],
        List.map (fn k -> "{sum k rs}") ["starts", "uv", "cold", "severe", "critical", "genLost", "weakened", "hits"]])))
    (L.indexed lengths)) arms;
  _ = print "\n## Faction wins out of 320\n";
  _ = print "| Rules | {String.join " | " factions} |\n|---|{String.repeat 6 "---:|"}";
  _ = List.map (fn e -> case e of (name, g) ->
      rs = allOf g;
      w = col "winner" rs;
      first = col "first" rs;
      second = col "second" rs;
      print (row (name :: List.map (fn f -> "{T.count (fn r -> T.cell (if T.cell w r == 1 then first else second) r == f) (list rs)}") (List.range 0 5))))
    arms;
  train = batch data "train" (List.range 600 603) (L.concatMap (fn s -> List.map (fn i -> [5, 0, s, i]) (List.range 1 8)) [0, 1]);
  _ = print "\n## Training against frozen Level 2\n";
  _ = print "960 matches per candidate. Candidate 8 is the zero-weight control. Ties prefer fewer exposure packets across both sides and then fewer active weights.\n";
  _ = print "| Candidate | Wins | Packets |\n|---|---:|---:|";
  scores = List.map (fn i ->
      rs = joined (allOf (group (i - 1) train)) (allOf (group (8 + i - 1) train));
      active = if i == 5 then 4 else if i == 6 then 3 else if i == 7 then 1 else if i == 8 then 0 else 5;
      _ = print (row ["{i}", "{seatWins rs}", "{sum "hits" rs}"]);
      (i, [seatWins rs, 0 - sum "hits" rs, 0 - active]))
    (List.range 1 8);
  # the best score, the earliest candidate on a tie
  better = (fn a b -> case a of [a1, a2, a3] -> (case b of [b1, b2, b3] -> a1 > b1 or (a1 == b1 and (a2 > b2 or (a2 == b2 and a3 > b3))) | _ -> False) | _ -> False);
  best = (case List.fold (fn top e -> case top of (_, held) -> (case e of (_, score) -> if better score held then e else top)) (0, [0 - 1, 0, 0]) scores of (i, _) -> i);
  test = batch data "test" (List.range 700 707) [[5, 0, 0, best], [5, 0, 1, best]];
  a = group 0 test;
  b = group 1 test;
  both = joined (allOf a) (allOf b);
  _ = print "\n## Held-out candidate {best}\n";
  _ = print "{seatWins both} wins in {size both} games. The winner changed on {changed a b} of {List.len (keysOf a)} deals when swapping controllers.\n";
  _ = print "| Length | First seat / 240 | Second seat / 240 | Total / 480 |\n|---|---:|---:|---:|";
  _ = List.map (fn t -> case t of (tier, label) ->
      left = seatWins (inTier tier a);
      right = seatWins (inTier tier b);
      print (row [label, "{left}", "{right}", "{left + right}"]))
    (L.indexed lengths);
  search = batch data "search" [700] [[5, 0, 0, best], [5, 0, 1, best]];
  sa = group 0 search;
  sb = group 1 search;
  found = joined (allOf sa) (allOf sb);
  _ = print "\n## Level 3 search compatibility\n";
  _ = print "{seatWins found} wins in {size found} games. The winner changed on {changed sa sb} of {List.len (keysOf sa)} deals when swapping controllers. One seed per ordered matchup and length. Timings include both seats.\n";
  _ = print "| Length | Wins / 60 | Mean ms/action | Slowest ms |\n|---|---:|---:|---:|";
  List.map (fn t -> case t of (tier, label) ->
      subset = joined (inTier tier sa) (inTier tier sb);
      print (row [label, "{seatWins subset}", thousandth (sum "us" subset) (sum "actions" subset), per 2 (T.highest (col "peakUs" subset) (list subset)) 1000]))
    (L.indexed lengths).

usage = "usage: sol tests/balance/weather_report.sol [DATA] [--repeat DIRECTORY]".

> case args Unit of
    [] -> (_ = report "evidence/weather-v1"; Unit)
  | [data] -> (if String.startsWith "-" data then error usage else (_ = report data; Unit))
  | ["--repeat", other] -> (_ = compareRepeat "evidence/weather-v1" other; _ = report "evidence/weather-v1"; Unit)
  | [data, "--repeat", other] -> (_ = compareRepeat data other; _ = report data; Unit)
  | ["--repeat", other, data] -> (_ = compareRepeat data other; _ = report data; Unit)
  | _ -> error usage.
