# WCET and type-level suggestions for Terra II

Kind: suggestions, no code changed. Written against Terra II `main` at
`ff02fc4` (24 December 2026, 7:55 AM AEDT), which was still `origin/main`
when this page was written. Nothing here is a decision. Each item is a place
where type-level invariants (refined types) or function preconditions could
be applied, for Jack to accept, change or drop. No WCET site was found:
WCET bounds RV32 builtin-profile images, and Terra II is a hosted game.

The shared limits (where refined types may appear, record fields, public API
changes, what WCET bounds) are in fprisc's page
`docs/2026-12-24-WCET-TYPELEVEL-SUGGESTIONS.md`, in the matching fprisc pull
request.

## 1. Method

- **Read** each site on `ff02fc4`.
- **Counted** the plate data lengths with a script (§2.2).

Not checked: Terra II was not built or run for this page. `native/README.md`
says the native build was "tested with 0.24.0-dev". Whether that compiler
accepts refined constructor fields was not tested; the fprisc probes used
`3b9ebdbb`.

## Implementation follow-up

The card decoder now checks five-character record alignment once per plate.
FP-RISC 0.24 rejects a remainder expression in a parameter precondition, so
alignment is an ordinary entry check. The decoder uses numeric preconditions
for a non-negative offset and a crop below half the 92-pixel plate width.
The headless catalogue test checks direct artwork and the four explicit
reserve aliases. Board access still accepts out-of-range columns: the terminal
inspector passes user-entered coordinates directly to `slotOf`.

## 2. Suggested sites

### 2.1 `src/board.fpr:43-44`, `slotOf` and `setSlot`

```
slotOf p z c = L.getWithDefault noU c (rowOf p z).
setSlot p z c u = setRow p z (Pr.setAt (rowOf p z) c u).
```

- **Today:** the column `c` is a plain `Int`. `List.setAt`
  (fprisc `std/list.fpr:273-274`) returns the list unchanged when the index
  is out of range or negative, and `getWithDefault` returns `noU` for a
  missing index. So a bad column is silent.
- **Suggestion:** a precondition `c >= 0 and c < 5` on `c` in `slotOf` and
  `setSlot`, or a column refinement.
- **Would catch:** a bad column at the call, instead of a silent no-op or
  `noU`.
- **Already nearby:** `lane` (`src/rules.fpr:753`) tests
  `c < 0 or c > 4` by hand and returns `False`.
- **Caveats:** callers that pass a computed column and rely on the silent
  behaviour would need a check first. Callers were not traced.

### 2.2 `src/cardart.fpr:77-93`, `localSpans`

```
localSpans data i rem w h crop id acc =
  flags = String.at data (i+4) - 48;
```

- **Today:** `localSpans` reads `String.at data (i+4)`, and `artwork`
  (lines 95-97) starts it with
  `(String.len data + 4) / 5` records (line 97). If the length of `data`
  were not a multiple of 5, the last record would read past the end.
- **Checked now:** `src/cardplates.fpr` defines 100 numbered `plate` literals, and
  every one has a length that is a multiple of 5. The fallback
  `plate id = ""` (line 10086) has length 0. So no current plate has a
  trailing partial record.
- **Suggestion:** a precondition that states the record length, for example
  on a helper that checks `i + 4 < len data`, or a test that every plate
  length is a multiple of 5, so a later change to the generated data is
  caught.
- **Caveat:** `String.at` has an index precondition in current fprisc, so a
  read past the end is a precondition failure rather than silent. Which
  compiler Terra II uses decides how that shows.

### 2.3 `src/cards.fpr:10`, `Card`

```
Card = Type (Card id name cost atk def gen drain kind soft).
```

- **Today:** the fields are bare lowercase names, so they are not typed, and
  refined fields need typed fields first. `cardOf k` (line 133) falls back to
  `Card k "?" 99 0 1 0 0 0 0`.
- **Suggestion:** give the fields types first. After that, ranges such as a
  non-negative cost could be refined fields.
- **Caveat:** typing the fields may change what callers can pass, and the
  fallback uses a cost of 99, which a range would have to allow.

## 3. Sites that already use these features

- `src/turnplans.fpr:25`, `:28` and `:42`: `choose`, `chooseWithHead` and
  `branch` take `(depth : Int | depth > 0)`; `branchWithHead` (line 45) adds
  `measure depth`.

## 4. Corrections to the survey notes

- The survey said it had not checked whether the plate data is always a
  multiple of 5 bytes. It is: all 100 numbered plate literals and the empty fallback
  have lengths that are multiples of 5.
