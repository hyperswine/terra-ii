# Style and safety audit · 7 December 2026

Kind: catalogue only. No code was changed in the audit, and this pull request adds documentation only. It is the per-repo extract of a survey of the hyperswine fpr/Sol trees (ARI-53), measured against fprisc's own style docs.

Scanned from this repo's origin default branch at `88c09fc7c4d2` (`88c09fc7c4d2f89db55ee70fd6577509871cade9`), 6–7 December 2026, Australia/Sydney (AEDT, UTC+11).

## Summary

Terra II produced **129** findings (48 high, 47 med, 34 low) across 101 `.fpr` files. **46** files still have a blanket `unsafe …` header, concentrated under `design/`.

`native/mods/coreutil.fpr` is a **fork** of qos `programs/mods/coreutil.fpr` that has diverged from line 9 and re-implements prelude `listAppend` / `listLen` and Bool `and2` / `or2` by hand. `src/scene.fpr`'s `unitModel` spans **429** lines. `src/cardplates.fpr` is an **8,300-line** data file (`plate` alone is about 6,900 lines), and 21 files under `models/` (7,789 lines) are generated geometry checked in as `.fpr`.

The tree does have a measured core (75 measures, 77 preconditions). Seventeen top-level names in `src/` were unreferenced elsewhere in this repo.

| severity | findings |
|---|---|
| high | 48 |
| med | 47 |
| low | 34 |
| **total** | **129** |

| category | high | med | low | total |
|---|---|---|---|---|
| `unsafe-blanket` | 41 | 0 | 5 | 46 |
| `unsafe-sig` | 0 | 7 | 0 | 7 |
| `hand-recursion` | 0 | 5 | 1 | 6 |
| `hand-loop` | 0 | 0 | 2 | 2 |
| `effects-coverage` | 0 | 0 | 1 | 1 |
| `duplicate-helper` | 6 | 28 | 0 | 34 |
| `dead-code` | 0 | 0 | 17 | 17 |
| `long-function` | 1 | 6 | 1 | 8 |
| `data-in-code` | 0 | 1 | 1 | 2 |
| `hal-names` | 0 | 0 | 5 | 5 |
| `bool-case` | 0 | 0 | 1 | 1 |

Scanner totals for this repo (line or file counts, not finding rows):

| measure | count |
|---|---|
| `.fpr` files | 101 |
| `.sol` files | 7 |
| Explicit `: unsafe` signatures | 78 |
| `measure` lines | 75 |
| Precondition lines | 77 |
| `|>` pipeline lines | 24 |
| `error` calls | 110 |
| Bare HAL name lines | 61 |
| Two-arm Bool `case` lines | 4 |
| Headerless `.fpr` files | 55 |

## Style basis

The ideal style is taken from fprisc's own docs and from its best-written modules (`core/prelude.fpr`'s blessed list schemes, `std/list.fpr`'s measured range schemes). These pages live in [hyperswine/fprisc](https://github.com/hyperswine/fprisc):

| Source | Rule |
|---|---|
| [`docs/archive/2026-09-02-DESIGN_PATTERNS.md`](https://github.com/hyperswine/fprisc/blob/main/docs/archive/2026-09-02-DESIGN_PATTERNS.md) §5 | Recursion schemes and `\|>` wherever possible. Explicit recursion is the exception and should be justifiable on the spot. Prefer builtin composition; do not spam helpers. |
| DESIGN_PATTERNS §2–§4, §6 | Data-last argument order so values pipe; one config record with `Module.defaults`; MVU, with effects as data returned from `update`; `Str.*` over bare HAL names (D1, proposed); one spelling per operation (D2). |
| [`docs/2026-11-29-STYLE-SWEEP.md`](https://github.com/hyperswine/fprisc/blob/main/docs/2026-11-29-STYLE-SWEEP.md) | Receive loops belong on `Sys.loop`; two-arm Bool `case` becomes `if`; drop blanket `unsafe module.` headers; replace prelude aliases with std. |
| [`docs/2026-09-19-PROFILES.md`](https://github.com/hyperswine/fprisc/blob/main/docs/2026-09-19-PROFILES.md) | `unsafe base.` is the blanket marker; `profile base, effects.` turns on effects and coeffects; a file with no header is Base. |
| [`docs/2026-11-29-PRECONDITIONS-SWEEP.md`](https://github.com/hyperswine/fprisc/blob/main/docs/2026-11-29-PRECONDITIONS-SWEEP.md) | Turn argument-validation `Err` into preconditions; replace `unsafe` structural walks with `measure`. |
| [`docs/2026-12-02-SURFACE-ERGONOMICS-IMPACT-ANALYSIS.md`](https://github.com/hyperswine/fprisc/blob/main/docs/2026-12-02-SURFACE-ERGONOMICS-IMPACT-ANALYSIS.md) | Prefer measured `List.foldRange` / `mapRange` / `buildRange` (and the planned `Int.foldRange` / `Int.times`) over hand loops. |
| [`docs/2026-11-25-STDLIB-DEPRECATIONS.md`](https://github.com/hyperswine/fprisc/blob/main/docs/2026-11-25-STDLIB-DEPRECATIONS.md), `compiler/Infer/Builtins.hs:86` | Deprecated std module aliases were removed in v0.17.0. `intMax` / `intMin` are refused in new commits (Int is arbitrary-precision in v1.0). |

## Findings

Findings are grouped by category, then by severity. A category with 40 or fewer rows is shown in full; larger ones give the count and the highest-severity examples. Every count below was taken from the audit tables; nothing was invented.

### `unsafe-blanket` (46: 41 high, 5 low)

A file-level `unsafe program/module/base/extbase` header marks every binding unsafe and hides real unsafety (STYLE-SWEEP, PROFILES).

Default suggested fix: Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures

This category is too large for a full table here. Showing 25 examples (20 of 41 high, 5 of 5 low). 21 further sites are counted in the summary table.

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `design/catalogue.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/deckusage.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/drawmatch.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/drawprobe.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/ecologyarena.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/ecologyvaluefit.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/extendedarena.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/factionarena.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/level3timing.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/lookmatch.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/memorybranches.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/memorymatches.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/openingprobe.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/overrideleague.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/overrideprobe.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/passedcards.fpr:2` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/powertrace.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/replayprobe.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/searchweights.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `design/turnsearch.fpr:1` | high | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `tests/balance/curve.fpr:2` | low | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `tests/balance/hive-evolution.fpr:1` | low | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `tests/balance/hive-neutral.fpr:1` | low | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `tests/balance/matches.fpr:2` | low | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |
| `tests/headless/game.fpr:5` | low | Blanket `unsafe program.` marks every binding unsafe and hides real unsafety | Move to `profile base, effects.` and give only the genuinely unsafe functions explicit signatures | M |

### `unsafe-sig` (7: 7 med)

Functions that carry an explicit `: unsafe` signature. Prefer a `measure` or precondition so the checker can prove the function, or a measured std scheme.

Default suggested fix: Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `native/mods/coreutil.fpr:9` | med | 24 function(s) carry explicit `: unsafe` signatures (first at this line) | Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme | M |
| `src/actions.fpr:20` | med | 9 function(s) carry explicit `: unsafe` signatures (first at this line) | Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme | M |
| `src/ai.fpr:19` | med | 3 function(s) carry explicit `: unsafe` signatures (first at this line) | Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme | M |
| `src/game.fpr:37` | med | 7 function(s) carry explicit `: unsafe` signatures (first at this line) | Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme | M |
| `src/model.fpr:115` | med | 1 function(s) carry explicit `: unsafe` signatures (first at this line) | Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme | M |
| `src/rules.fpr:175` | med | 29 function(s) carry explicit `: unsafe` signatures (first at this line) | Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme | M |
| `src/turnplans.fpr:36` | med | 5 function(s) carry explicit `: unsafe` signatures (first at this line) | Give each a `measure`/precondition so the checker proves it, or move it behind a measured std scheme | M |

### `hand-recursion` (6: 5 med, 1 low)

A list walked by explicit recursion (`Nil` / `::`) where a fold, map, filter or measured scheme fits (DESIGN_PATTERNS §5).

Default suggested fix: Express as `List.fold`/`List.map`/`filter` (or a measured scheme); keep explicit recursion only when justified

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `native/mods/coreutil.fpr:95` | med | `listAppend` walks a list by explicit recursion (Nil / ::) | Express as `List.fold`/`List.map`/`filter` (or a measured scheme); keep explicit recursion only when justified | S |
| `native/mods/coreutil.fpr:97` | med | `listLen` walks a list by explicit recursion (Nil / ::) | Express as `List.fold`/`List.map`/`filter` (or a measured scheme); keep explicit recursion only when justified | S |
| `src/cards.fpr:134` | med | `reps` walks a list by explicit recursion (Nil / ::) | Express as `List.fold`/`List.map`/`filter` (or a measured scheme); keep explicit recursion only when justified | S |
| `src/cards.fpr:206` | med | `range` walks a list by explicit recursion (Nil / ::) | Express as `List.fold`/`List.map`/`filter` (or a measured scheme); keep explicit recursion only when justified | S |
| `src/save.fpr:140` | med | `unitsOf` walks a list by explicit recursion (Nil / ::) | Express as `List.fold`/`List.map`/`filter` (or a measured scheme); keep explicit recursion only when justified | S |
| `tests/headless/game.fpr:39` | low | `ticks` walks a list by explicit recursion (Nil / ::) | Express as `List.fold`/`List.map`/`filter` (or a measured scheme); keep explicit recursion only when justified | S |

### `hand-loop` (2: 2 low)

A hand-rolled counting loop (`i + 1` against a bound). Prefer measured `List.foldRange`/`mapRange` or the planned `Int.foldRange`.

Default suggested fix: Use `List.foldRange`/`mapRange` (measured) or the planned `Int.foldRange`

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `native/mods/fontm.fpr:109` | low | `wGo` is a hand-rolled counting loop (i + 1 against a bound) | Use `List.foldRange`/`mapRange` (measured) or the planned `Int.foldRange` | S |
| `src/terminal.fpr:82` | low | `ptGo` is a hand-rolled counting loop (i + 1 against a bound) | Use `List.foldRange`/`mapRange` (measured) or the planned `Int.foldRange` | S |

### `effects-coverage` (1: 1 low)

How many files opt into `profile base, effects.` and how many effect, coeffect or pure annotations exist.

Default suggested fix: Move libraries to the effects profile and annotate effects/coeffects, narrowest first

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| (repo) | low | 0 of 101 .fpr files are on `profile base, effects.`; 0 effect/coeffect/pure annotations in total | Move libraries to the effects profile and annotate effects/coeffects, narrowest first | L |

### `duplicate-helper` (34: 6 high, 28 med)

The same top-level name is defined in three or more non-test files. Some hits are sibling modules that share an API name (`open`, `stop`); treat the raw count as an upper bound.

Default suggested fix: Keep one definition in a shared module (or use the std/prelude one) and import it

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `design/deckusage.fpr` | high | `one` is defined in 14 files: design/deckusage.fpr, design/drawmatch.fpr, design/ecologyarena.fpr, design/ecologyvaluefit.fpr, design/extendedarena.fpr … | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/deckusage.fpr` | high | `play` is defined in 15 files: design/deckusage.fpr, design/drawmatch.fpr, design/ecologyarena.fpr, design/ecologyvaluefit.fpr, design/extendedarena.fpr … | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/deckusage.fpr` | high | `turn` is defined in 11 files: design/deckusage.fpr, design/drawmatch.fpr, design/ecologyarena.fpr, design/ecologyvaluefit.fpr, design/extendedarena.fpr … | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/ecologyarena.fpr` | high | `features` is defined in 8 files: design/ecologyarena.fpr, design/memorymatches.fpr, design/overrideprobe.fpr, src/cardmemory.fpr, src/ecologyvalue.fpr … | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/extendedarena.fpr` | high | `choose` is defined in 12 files: design/extendedarena.fpr, design/lookmatch.fpr, design/memorymatches.fpr, design/searchweights.fpr, design/turnsearch.fpr … | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/passedcards.fpr` | high | `score` is defined in 7 files: design/passedcards.fpr, evidence/level2-override-v1/gatefit.fpr, src/ecologyvalue.fpr, src/policy.fpr, src/turnnet.fpr … | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/credits.fpr` | med | `ability` is defined in 4 files: design/credits.fpr, src/factionsound.fpr, src/publicfeatures.fpr, training/publicfeatures.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/credits.fpr` | med | `aura` is defined in 3 files: design/credits.fpr, src/publicfeatures.fpr, training/publicfeatures.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/credits.fpr` | med | `parts` is defined in 3 files: design/credits.fpr, src/terminal.fpr, src/wreck.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/credits.fpr` | med | `scope` is defined in 3 files: design/credits.fpr, src/publicfeatures.fpr, training/publicfeatures.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/deckusage.fpr` | med | `initial` is defined in 4 files: design/deckusage.fpr, src/actionpolicy.fpr, src/music.fpr, training/fullpolicy.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/deckusage.fpr` | med | `side` is defined in 5 files: design/deckusage.fpr, design/drawmatch.fpr, src/ecologyvalue.fpr, src/fullfeatures.fpr, training/fullfeatures.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/ecologyarena.fpr` | med | `units` is defined in 3 files: design/ecologyarena.fpr, design/powertrace.fpr, src/save.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/extendedarena.fpr` | med | `target` is defined in 3 files: design/extendedarena.fpr, design/overrideprobe.fpr, design/replayprobe.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/factionarena.fpr` | med | `match` is defined in 3 files: design/factionarena.fpr, training/trainer.fpr, training/trainingmatch.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/factionarena.fpr` | med | `pick` is defined in 5 files: design/factionarena.fpr, design/memorybranches.fpr, native/mods/sfx.fpr, src/input.fpr, src/policy.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/lookmatch.fpr` | med | `advance` is defined in 4 files: design/lookmatch.fpr, design/memorymatches.fpr, src/actions.fpr, src/turnplans.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/lookmatch.fpr` | med | `key` is defined in 5 files: design/lookmatch.fpr, scripts/fetch-model.sol, scripts/gui.sol, src/input.fpr, src/turnplans.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/lookmatch.fpr` | med | `sample` is defined in 5 files: design/lookmatch.fpr, src/cardmemory.fpr, src/turnplans.fpr, training/cardmemory.fpr, training/fullsearch.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/lookmatch.fpr` | med | `value` is defined in 4 files: design/lookmatch.fpr, src/actionpolicy.fpr, training/fullpolicy.fpr, training/strategicinputs.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/memorymatches.fpr` | med | `finish` is defined in 4 files: design/memorymatches.fpr, design/passedcards.fpr, design/valuematches.fpr, src/turnplans.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/overrideprobe.fpr` | med | `card` is defined in 5 files: design/overrideprobe.fpr, design/passedcards.fpr, src/publicfeatures.fpr, src/ui.fpr, training/publicfeatures.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `design/replayprobe.fpr` | med | `select` is defined in 3 files: design/replayprobe.fpr, training/decisionprobe.fpr, training/diagnostics.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `native/mods/coreutil.fpr:1` | med | Forked copy of qos programs/mods/coreutil.fpr that has diverged (differs from line 9); re-implements prelude listAppend/listLen and Bool and2/or2 by hand | Depend on one shared coreutil (or prelude/std List) instead of a fork | M |
| `native/mods/gamerun.fpr` | med | `draw` is defined in 3 files: native/mods/gamerun.fpr, src/headquarters.fpr, src/rules.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `native/mods/scene2d.fpr` | med | `ring` is defined in 3 files: native/mods/scene2d.fpr, src/scene.fpr, src/weapons.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `native/mods/sfx.fpr` | med | `attack` is defined in 4 files: native/mods/sfx.fpr, src/actions.fpr, src/factionsound.fpr, training/strategicinputs.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `native/mods/sfx.fpr` | med | `shot` is defined in 3 files: native/mods/sfx.fpr, scripts/gui.sol, training/strategicinputs.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `src/cardmemory.fpr` | med | `bits` is defined in 3 files: src/cardmemory.fpr, src/hive.fpr, training/cardmemory.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `src/fullfeatures.fpr` | med | `hand` is defined in 4 files: src/fullfeatures.fpr, src/publicfeatures.fpr, training/fullfeatures.fpr, training/publicfeatures.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `src/fullfeatures.fpr` | med | `state` is defined in 4 files: src/fullfeatures.fpr, src/publicfeatures.fpr, training/fullfeatures.fpr, training/publicfeatures.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `src/fullfeatures.fpr` | med | `unit` is defined in 3 files: src/fullfeatures.fpr, training/fullfeatures.fpr, training/strategiccheck.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `src/model.fpr` | med | `number` is defined in 3 files: src/model.fpr, training/neural/probe.fpr, training/targetprobe.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |
| `training/fullrun.fpr` | med | `integer` is defined in 4 files: training/fullrun.fpr, training/fulltrace.fpr, training/searchrun.fpr, training/trainer.fpr | Keep one definition in a shared module (or use the std/prelude one) and import it | M |

### `dead-code` (17: 17 low)

A top-level name that is never referenced elsewhere in this repo. Confirm there is no out-of-repo importer before deleting.

Default suggested fix: Delete it (verify no out-of-repo importer first)

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `src/board.fpr:31` | low | `hqDamage` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/effects.fpr:83` | low | `abilCost` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:13` | low | `skyTop` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:90` | low | `sideCol` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:93` | low | `sideLight` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:96` | low | `hqCol` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:99` | low | `dark` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:100` | low | `khaki` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:127` | low | `cardFacePlay` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:130` | low | `cardRimPlay` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:131` | low | `cardArtRim` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:139` | low | `drainBg` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:140` | low | `drainRim` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/palette.fpr:142` | low | `supCol` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/rules.fpr:373` | low | `hasId` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/scene.fpr:594` | low | `tintMid` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |
| `src/scene.fpr:897` | low | `depotWindows` is defined but never referenced anywhere else in the repo | Delete it (verify no out-of-repo importer first) | S |

### `long-function` (8: 1 high, 6 med, 1 low)

A function whose definition spans 60 lines or more.

Default suggested fix: Split into named steps / a `|>` pipeline of smaller functions

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `src/scene.fpr:906` | high | `unitModel` spans 429 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |
| `native/mods/fontm.fpr:10` | med | `adv` spans 96 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |
| `native/mods/scene2d.fpr:546` | med | `font` spans 96 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |
| `src/actionpolicy.fpr:17` | med | `value` spans 61 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |
| `src/cards.fpr:13` | med | `cardOf` spans 97 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |
| `src/flavor.fpr:4` | med | `text` spans 89 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |
| `src/input.fpr:25` | med | `key` spans 62 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |
| `tests/headless/game.fpr:882` | low | `hiveRules` spans 68 lines | Split into named steps / a `\|>` pipeline of smaller functions | M |

### `data-in-code` (2: 1 med, 1 low)

Generated or bulk data checked in as `.fpr` source.

Default suggested fix: Move to a data asset (JSON/binary) loaded at build time, or generate it

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `src/cardplates.fpr:1` | med | 8300-line data file in source (`plate` alone spans ~6.9k lines) | Move to a data asset (JSON/binary) loaded at build time, or generate it | M |
| `models/` | low | 21 model files (7789 lines) are generated geometry checked in as .fpr | Generate at build time or keep as assets | M |

### `hal-names` (5: 5 low)

Bare HAL string names (`strlen`, `charAt`, `substr`, `chr`, `strcat`) instead of `Str.*` (DESIGN_PATTERNS §6 D1, proposed).

Default suggested fix: Use `Str.*` (DESIGN_PATTERNS §6 D1, proposed)

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `native/mods/coreutil.fpr` | low | 18 lines use bare HAL string names (strlen/charAt/substr/chr/strcat) | Use `Str.*` (DESIGN_PATTERNS §6 D1, proposed) | S |
| `native/mods/scene2d.fpr` | low | 11 lines use bare HAL string names (strlen/charAt/substr/chr/strcat) | Use `Str.*` (DESIGN_PATTERNS §6 D1, proposed) | S |
| `src/cardart.fpr` | low | 6 lines use bare HAL string names (strlen/charAt/substr/chr/strcat) | Use `Str.*` (DESIGN_PATTERNS §6 D1, proposed) | S |
| `src/save.fpr` | low | 5 lines use bare HAL string names (strlen/charAt/substr/chr/strcat) | Use `Str.*` (DESIGN_PATTERNS §6 D1, proposed) | S |
| `src/terminal.fpr` | low | 12 lines use bare HAL string names (strlen/charAt/substr/chr/strcat) | Use `Str.*` (DESIGN_PATTERNS §6 D1, proposed) | S |

### `bool-case` (1: 1 low)

A two-arm `case … of True/False` that STYLE-SWEEP writes as `if`.

Default suggested fix: Write `if … then … else` (STYLE-SWEEP)

| file:line | severity | what's wrong | suggested fix | effort |
|---|---|---|---|---|
| `native/mods/coreutil.fpr` | low | 4 two-arm `case … of True/False` matches | Write `if … then … else` (STYLE-SWEEP) | S |

## Cross-repo items that affect this repo

- **`native/mods/coreutil.fpr` is a fork of qos `programs/mods/coreutil.fpr`** and has diverged from line 9. It also re-implements prelude list helpers. qos itself still copies `and2` / `or2` into many other files.
- **dungeon** was extracted around the same origin commit (`7b5f9c12…`) and shares the `slotRow` / game-rules shape.
- No versions.db or toolchain lock was found in this repo.

## Suggested pre-v1 fix order

This is a suggested order only. Nothing in this pull request implements it.

1. **Retire the coreutil fork (M).** Depend on one shared coreutil or on prelude/std List, and drop the hand-rolled `listAppend` / `listLen` / `and2` / `or2`.
2. **Replace blanket headers (M).** `design/` first (catalogue, deckusage, drawmatch, …), then the rest of the 46 files.
3. **Move data out of source (M).** `src/cardplates.fpr` (8,300 lines) and the 21 `models/` geometry files.
4. **Split `unitModel` (M).** `src/scene.fpr:906` spans 429 lines; also `fontm.adv` and `scene2d.font` at 96 lines each.
5. **Schemes and cosmetics (S).** Remaining list walks, `wGo`-style loops, Bool `case` in coreutil, bare HAL names, and the 17 unreferenced `src/` names after an importer check.

## What was not checked

This catalogue is a mechanical scan plus a sampled fpr 0.18.0 (`84102710`) `--editor-json` pass, and a read of the sites that scan highlighted. It is not a proof, and it is not a runtime test.

**Out of scope for every repo in the survey**

- Mac-only code paths and macOS launchers.
- Native, QEMU and hardware runtime behaviour.
- The Playground archive (652 files, counted only, not catalogued).
- Haskell sources (the fprisc compiler, neomusic, NeoProlog, simple-risc) and other non-fpr/Sol languages.
- Docs snapshots and generated store blobs under `.fpr/`.

**Limits of the scan itself**

- `duplicate-helper` counts any name defined in three or more non-test files, so sibling modules that share an API name (`open`, `stop`, `build`) inflate the total. Treat it as an upper bound.
- List-walk and counting-loop checks match code patterns (a self-recursive definition with `Nil`/`::`, or `+ 1` against a bound). They do not understand when a function is the scheme layer itself (prelude primitives are marked as such where they appeared).
- Dead-code sampling looked only at qos `programs/mods` + `std/` and terra-ii `src/`. A name used from another repo would show up as unreferenced here.
- Compiler type errors from the audit harness were discarded as unreliable (`fpr --stdcheck` still passes those std modules). Only SafetyError results from a root check of fprisc `std/` are reported, and only 53 of 86 std modules returned results in that pass.

- Dead-code candidates are from `src/` only.
- Generated model geometry was counted as data-in-code, not re-generated.

---

Effort key used in the tables: **S** = minutes to an hour, **M** = a focused session, **L** = a multi-PR change. Severity is scaled by file role (library and app code higher; tests, benches and examples lower).
