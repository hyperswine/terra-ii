# F64 reference for terra-target-features-v1. Files contain whitespace-delimited
# rows, with the bias first in each neuron row.
parse s = case Try.parseF64 s of Ok v -> v | Err why -> error why.
table path = List.map (fn line -> List.map parse (String.split 32 line))
  (List.filter (fn line -> line != "") (String.lines (readPath path))).

dot : F64 -> (xs : List F64 | measure xs) -> List F64 -> F64 .
dot acc xs ws = case xs of
  [] -> (case ws of [] -> acc | _ -> error "weight dimension mismatch")
  | x :: rest -> case ws of
      w :: remaining -> dot (acc + x * w) rest remaining
    | [] -> error "weight dimension mismatch".
affine xs (bias :: weights) = dot bias xs weights.
affine xs [] = error "missing bias".
relu x = if x > 0.0 then x else 0.0.
layer weights xs = List.map (fn w -> relu (affine xs w)) weights.
score first second output xs =
  h = layer first xs;
  if List.len second == 0 then affine h output else affine (layer second h) output.

measureBatch model data repeats inner width =
    weights = table model;
    rows = table data;
    hidden = List.take width weights;
    tail = List.drop width weights;
    second = List.take (List.len tail - 1) tail;
    output = tail ! (List.len tail - 1);
    _ = List.map (fn r ->
      begin = Sys.uptimeMs Unit;
      scores = foldl (fn previous i -> List.map (score hidden second output) rows)
        [] (List.range 1 (String.parse inner));
      elapsed = Sys.uptimeMs Unit - begin;
      _ = print "ms {elapsed}";
      if r == 0 then print "{List.map F64.str scores}" else Unit) (List.range 0 (String.parse repeats - 1));
    Unit.
main = case args Unit of
  [model,data,repeats,inner] -> measureBatch model data repeats inner 16
  | [model,data,repeats,inner,width] -> measureBatch model data repeats inner (String.parse width)
  | other -> error "expected model, batch, repeats".
