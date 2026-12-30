# Intent: what the balance reports share: reading a CSV with a header row into whole-number
# rows, and printing a ratio the way the retired Python reports printed it, so the committed
# result files stay byte for byte the same. A wrong rounding here would change published
# figures in evidence/, which is what the comparison against those files catches.
Csv = use "csv".
L = use "std/list".

# --- tables: a header and rows of fields ---
Table a = Type (Table (List String) (List (List a))).

load path = case Csv.parse (readPath path) of
    Ok (header :: rows) -> Table header rows
  | Ok [] -> error "{path}: empty"
  | Err why -> error "{path}: {why}".

# A decimal whole number, with an optional minus sign. Anything else stops the run.
whole text =
  negative = String.startsWith "-" text;
  digits = if negative then String.slice text 1 (String.len text) else text;
  codes = List.map (fn i -> String.at digits i) (List.range 0 (String.len digits - 1));
  _ = if digits == "" or List.any (fn c -> c < 48 or c > 57) codes then error "not a whole number: '{text}'" else Unit;
  n = List.fold (fn acc c -> acc * 10 + c - 48) 0 codes;
  if negative then 0 - n else n.

numbers t = case t of Table header rows -> Table header (List.map (fn row -> List.map whole row) rows).
header t = case t of Table h _ -> h.
rows t = case t of Table _ rs -> rs.

# The position of a named column; an unknown name stops the run.
column name t = case List.filter (fn e -> case e of (_, h) -> h == name) (L.indexed (header t)) of
    (i, _) :: _ -> i
  | [] -> error "no column named {name}".
cell i row = case List.drop i row of x :: _ -> x | [] -> error "short row".

total i rs = List.fold (fn acc row -> acc + cell i row) 0 rs.
count test rs = List.len (List.filter test rs).
highest i rs = List.fold (fn acc row -> if cell i row > acc then cell i row else acc) 0 rs.

# --- numbers as Python printed them ---
ratio : Int -> Int -> F64 .
ratio a b = if b == 0 then error "ratio: nothing to divide by" else F64.ofInt a / F64.ofInt b.

# x times 10^places as a whole number, rounding the exact binary value of x, halves to even:
# what Python's round(x, places) and its "{x:.2f}" both do. x is not negative.
scaled : Int -> F64 -> Int .
scaled places x =
  bits = Num.bits x;
  _ = if bits < 0 then error "scaled: a negative number" else Unit;
  field = (bits / 4503599627370496) % 2048;
  low = bits % 4503599627370496;
  mantissa = if field == 0 then low else low + 4503599627370496;
  power = if field == 0 then (-1074) else field - 1075;
  n = mantissa * Int.pow 10 places;
  if power >= 0 then n * Int.pow 2 power else (
    d = Int.pow 2 (0 - power);
    q = n / d;
    r = n % d;
    if 2 * r > d or (2 * r == d and q % 2 == 1) then q + 1 else q).

padded width text = if String.len text >= width then text else "{String.repeat (width - String.len text) "0"}{text}".

# n / 10^places with exactly that many decimals: Python's "{x:.2f}".
places : Int -> Int -> String .
places p n = if p == 0 then "{n}" else "{n / Int.pow 10 p}.{padded p "{n % Int.pow 10 p}"}".

# Trailing zeros of the decimals dropped, but never the first decimal.
trimmed p n =
  decimals = padded p "{n % Int.pow 10 p}";
  kept = List.fold (fn most i -> if String.at decimals i != 48 and i + 1 > most then i + 1 else most) 1 (List.range 0 (p - 1));
  "{n / Int.pow 10 p}.{String.slice decimals 0 kept}".

# Python's "{x:.Nf}" of a float.
fixed : Int -> F64 -> String .
fixed p x = places p (scaled p x).

# Python's str(round(x, N)) of a float: the shortest form, never without one decimal.
rounded : Int -> F64 -> String .
rounded p x = trimmed p (scaled p x).

# Python's "{x:.Nf}" of an exact fraction a/b (a Decimal mean): halves to even on the true value.
fixedExact : Int -> Int -> Int -> String .
fixedExact p a b =
  n = a * Int.pow 10 p;
  q = n / b;
  r = n % b;
  places p (if 2 * r > b or (2 * r == b and q % 2 == 1) then q + 1 else q).
