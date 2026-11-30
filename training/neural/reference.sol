# F64 reference for terra-target-features-v1. Files contain whitespace-delimited
# rows, with the bias first in each of the 17 parameter rows.
parse s = case Try.parseF64 s of Ok v -> v | Err why -> error why.
table path = List.map (fn line -> List.map parse (Str.split 32 line))
  (List.filter (fn line -> line != "") (Str.lines (readPath path))).

dot : F64 -> (xs : List F64 | measure xs) -> List F64 -> F64 .
dot acc xs ws = case xs of
  [] -> (case ws of [] -> acc | _ -> error "weight dimension mismatch")
  | x :: rest -> case ws of
      w :: remaining -> dot (acc + x * w) rest remaining
    | [] -> error "weight dimension mismatch".
affine xs (bias :: weights) = dot bias xs weights.
affine xs [] = error "missing bias".
relu x = if x > 0.0 then x else 0.0.
score hidden output xs = affine (List.map (fn w -> relu (affine xs w)) hidden) output.

main = case args Unit of
  [model,data,repeats,inner] ->
    weights = table model;
    rows = table data;
    hidden = List.take 16 weights;
    output = weights ! 16;
    _ = List.map (fn r ->
      begin = Sys.uptimeMs Unit;
      scores = foldl (fn previous i -> List.map (score hidden output) rows)
        [] (List.range 1 (Str.parse inner));
      elapsed = Sys.uptimeMs Unit - begin;
      _ = print "ms {elapsed}";
      if r == 0 then print "{List.map F64.str scores}" else Unit) (List.range 0 (Str.parse repeats - 1));
    Unit
  | other -> error "expected model, batch, repeats".
