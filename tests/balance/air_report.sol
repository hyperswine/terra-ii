# Intent: check pairing and summarize the native air-study CSVs. It replaces
# tests/balance/air_report.py and rewrites evidence/air-ii/summary.csv and paired.csv from
# the three study files. It catches a study file with a repeated or missing match, a match
# with no winner, and a summary that no longer follows from the study files.
#
# Run it from the repository root:
#   sol tests/balance/air_report.sol
T = use "table".
L = use "std/list".
M = use "std/map".
O = use "std/option".
Ord = use "std/order".

dir = "evidence/air-ii".

# One match is identified by level, tier, seed and the two factions, packed into one number.
packed level tier seed first second = (((level * 4 + tier) * 8 + seed) * 6 + first) * 6 + second.

# The schedule every study must hold exactly: Levels 1 and 2 play every ordered pair on
# eight seeds, Level 3 plays neighbouring factions on one seed.
expected = L.concatMap (fn level -> L.concatMap (fn tier -> L.concatMap (fn seed -> L.concatMap (fn x ->
    List.map (fn y -> packed level tier seed x y)
      (List.filter (fn y -> x != y and (level < 3 or (x - y) % 6 == 1 or (x - y) % 6 == 5)) (List.range 0 5)))
  (List.range 0 5)) (List.range 0 (if level == 3 then 0 else 7))) (List.range 0 3)) [1, 2, 3].

Study = Type (Study String (List String) (List (List Int)) (M.Map Int (List Int))).

study name =
  t = T.numbers (T.load "{dir}/{name}-study.csv");
  at = (fn field -> T.column field t);
  cFirst = at "first";
  cLevel = at "level";
  cSecond = at "second";
  cSeed = at "seed";
  cTier = at "tier";
  cWinner = at "winner";
  key = (fn row -> packed (T.cell cLevel row) (T.cell cTier row) (T.cell cSeed row) (T.cell cFirst row) (T.cell cSecond row));
  byKey = List.fold (fn found row ->
      winner = T.cell cWinner row;
      if M.member (key row) found or (winner != 1 and winner != 2) then error "invalid result in {name}: level, tier, seed, first, second = {List.take 5 row}"
      else M.insert (key row) row found) M.ints (T.rows t);
  if M.size byKey != List.len expected or not (List.all (fn k -> M.member k byKey) expected) then error "{name}: unmatched schedule"
  else Study name (T.header t) (T.rows t) byKey.

nameOf s = case s of Study name _ _ _ -> name.
rowsOf s = case s of Study _ _ rows _ -> rows.
tableOf s = case s of Study _ header rows _ -> T.Table header rows.
matchOf s k = case s of Study name _ _ byKey -> (case M.get k byKey of O.Some row -> row | O.None -> error "{name}: no match {k}").

# Python's round(mean(...), N): its mean of whole numbers is itself a whole number when the
# division is exact, and prints without decimals.
mean : Int -> Int -> Int -> String .
mean decimals sum n = if n == 0 then error "mean of no matches" else if sum % n == 0 then "{sum / n}" else T.rounded decimals (T.ratio sum n).
average : Int -> Int -> List (List Int) -> String .
average decimals i rows = mean decimals (T.total i rows) (List.len rows).

summarize s label rows =
  at = (fn field -> T.column field (tableOf s));
  cFirst = at "first";
  cSecond = at "second";
  cWinner = at "winner";
  sum = (fn field -> T.total (at field) rows);
  seatWins = (fn faction -> T.count (fn r -> (T.cell cWinner r == 1 and T.cell cFirst r == faction) or (T.cell cWinner r == 2 and T.cell cSecond r == faction)) rows);
  List.concat [
    [nameOf s, label, "{List.len rows}", "{T.count (fn r -> T.cell cWinner r == 1) rows}",
     average 2 (at "round") rows, "{T.highest (at "round") rows}"],
    List.map (fn field -> "{sum field}") ["air_calls", "sorties", "rear_strikes", "cancelled", "aa", "counters", "watch_orders", "counter_orders"],
    [T.rounded 1 (T.ratio (sum "decision_us") (sum "actions")), "{T.highest (at "max_us") rows}"],
    List.map (fn faction -> "{seatWins faction}") (List.range 0 5)].

summaryOf s =
  at = (fn field -> T.column field (tableOf s));
  cLevel = at "level";
  cTier = at "tier";
  all = rowsOf s;
  fast = List.filter (fn r -> T.cell cLevel r <= 2) all;
  List.concat [
    [summarize s "levels1-2" fast],
    List.map (fn level -> summarize s "level{level}" (List.filter (fn r -> T.cell cLevel r == level) all)) [1, 2, 3],
    List.map (fn tier -> summarize s "tier{tier}" (List.filter (fn r -> T.cell cTier r == tier) fast)) (List.range 0 3)].

# Each study's matches beside the same match under the control rules.
pairedOf control s =
  at = (fn field -> T.column field (tableOf s));
  cActions = at "actions";
  cDecisionUs = at "decision_us";
  cFirst = at "first";
  cLevel = at "level";
  cRound = at "round";
  cSecond = at "second";
  cSeed = at "seed";
  cTier = at "tier";
  cWinner = at "winner";
  packedRow = (fn r -> packed (T.cell cLevel r) (T.cell cTier r) (T.cell cSeed r) (T.cell cFirst r) (T.cell cSecond r));
  L.concatMap (fn level -> List.map (fn tier ->
      rows = List.filter (fn r -> T.cell cLevel r == level and T.cell cTier r == tier) (rowsOf s);
      moved = (fn w -> T.count (fn r -> T.cell cWinner (matchOf control (packedRow r)) == w and T.cell cWinner r != w) rows);
      # mean decision time per action of each match, in rising order, as exact fractions
      latency = L.sortWith (fn a b -> case a of (au, aa) -> (case b of (bu, ba) -> Ord.int (au * ba) (bu * aa)))
        (List.map (fn r -> (T.cell cDecisionUs r, T.cell cActions r)) rows);
      p95 = case List.drop ((95 * List.len rows - 1) / 100) latency of (us, actions) :: _ -> T.rounded 2 (T.ratio us actions) | [] -> error "no matches at level {level}, tier {tier}";
      winnerHp = List.fold (fn acc r -> acc + T.cell (if T.cell cWinner r == 1 then at "hq1" else at "hq2") r) 0 rows;
      List.concat [
        [nameOf s, "{level}", "{tier}", "{List.len rows}", "{moved 1}", "{moved 2}"],
        List.map (fn field -> average 3 (at field) rows) ["air_alive", "support_alive", "income", "spent", "env"],
        [mean 3 winnerHp (List.len rows), "{T.count (fn r -> T.cell cRound r > 30) rows}", p95]])
    (List.range 0 3)) [1, 2, 3].

lines rs = String.join "" (List.map (fn r -> "{String.join "," r}\n") rs).

> studies = List.map study ["control", "candidate", "final"];
  control = (case studies of first :: _ -> first | [] -> error "no studies");
  _ = writePath "{dir}/summary.csv" (lines (
    String.words (String.replace "," " " "arm,group,games,first_wins,mean_round,max_round,calls,sorties,rear,cancelled,aa,counters,watch_orders,counter_orders,mean_us,max_us,rep,emp,net,hcp,hive,ner")
    :: L.concatMap summaryOf studies));
  writePath "{dir}/paired.csv" (lines (
    ["arm", "level", "tier", "games", "first_to_second", "second_to_first", "mean_air_alive", "mean_support_alive",
     "mean_income", "mean_spent", "mean_env", "mean_winner_hp", "games_over_30", "p95_match_mean_us"]
    :: L.concatMap (pairedOf control) studies)).
