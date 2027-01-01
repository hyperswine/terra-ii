# Suggestions: using Sol effects and handlers in Terra II scripts

30 December 2026

Terra II has 27 `.sol` scripts: `project.sol`, `tests/check.sol`,
`scripts/gui.sol`, `scripts/fetch-model.sol`, 16 mesh bakers under
`scripts/bake*.sol`, 4 balance report scripts under `tests/balance/`,
2 design tools under `design/`, and `training/neural/reference.sol`.
None currently use `profile sol, effects.` or `sol/lib/ops.sol`.

The 16 mesh bakers (`scripts/bake-*.sol`, `scripts/bake/{sculpt,plates}.sol`)
are mostly pure geometry generation and should stay plain Sol. The
scripts that coordinate external tools, live GUI windows, HTTP fetches,
and evidence validation are where Sol effects and coeffects would pay
off directly.

## Summary of opportunities

| Area | Candidate files | Effect / coeffect | Concrete payoff |
|---|---|---|---|
| Native runner sync & builds | `project.sol` (`sync-native`, `build native`) | `Ops.Process`, `Ops.FileWrite`, `QosRoot`/`FprHome` coeffects | `sync-native --dry-run` preview; remove ad-hoc env/path probing |
| Headless & GUI test harness | `tests/check.sol`, `scripts/gui.sol` | `Ops.Process`, `Ops.Workspace`, `Gui` effect | Guaranteed GUI/FIFO/PPM cleanup on failure; offline unit tests for snapshot polling |
| Poly Haven asset fetcher | `scripts/fetch-model.sol` | `HttpFetch`, `Ops.FileWrite` | Local response cache while tuning `--cell`/`--height`; offline glTF parser tests |
| Balance report validators | `tests/balance/{air,reserve,weather}_report.sol` | `Check` / `Ops.Warning`, `Ops.FileWrite` | `--check` (diff-only, no overwrite) and collect-all mismatch reporting |
| Generated mesh drift checks | `scripts/bake-*.sol` (thin wrapper only) | `Ops.FileWrite` | Optional `--check` mode to verify `models/**/*.fpr` matches the bakers without rewriting |

## 1. Dry-run and coeffects for `project.sol`

[`project.sol`](../project.sol) currently shells out directly via
`C.command` and `Proc.runNow` to:

- Copy 22 files from a `qos` checkout into `native/` and write
  `native/SOURCE` (`sync-native QOS_CHECKOUT`).
- Probe `FPR_HOME` / adjacent dev builds and invoke `fpr build` + C
  compilation (`build native`).

Routing those calls through `Ops.Process.run` and
`Ops.FileWrite.writeText` with a `FprHome` / `QosRoot` coeffect unlocks:

- **`sol project.sol sync-native --dry-run <qos>`**: lists the exact
  files that would be copied and prints the `native/SOURCE` revision
  header without mutating `native/`.
- **Offline tests of `sync-native` and `build native` flags**: verify
  copy lists, dirty-tree detection, and `pkg-config glfw3` flag
  assembly with a stub `Ops.Process` handler.

## 2. Scoped cleanup and testability for `scripts/gui.sol` and `tests/check.sol`

[`scripts/gui.sol`](../scripts/gui.sol) and
[`tests/check.sol`](../tests/check.sol) manage several external
resources at once: a headless temp disk directory, a live GLFW game
process, an input FIFO, `/private/tmp/{tag}-{n}.ppm` captures, and
`/usr/bin/sips` PNG conversions. Right now, if `waitCapture`,
`waitReady`, or a header `C.check` fails with `error`, cleanup of the
spawned process, FIFO, and scratch files depends on manual sequencing.

Using `sol/lib/ops.sol` here gives two concrete wins:

- **Managed workspace and process teardown**: binding the headless disk
  and scratch directory via `with managed (...) as Ops.Workspace in { ... }`
  and wrapping the GUI job in a handler ensures the child process is
  terminated and temp files are removed even on timeout or assertion
  failure.
- **Testable snapshot/polling logic**: if `gui.sol` performs file reads
  and `sips` via `Ops.FileRead` / `Ops.Process`, you can test
  `waitCapture`, PPM dimension checks, and timeout errors in milliseconds
  without launching a GLFW window.

## 3. Caching and offline testing for `scripts/fetch-model.sol`

[`scripts/fetch-model.sol`](../scripts/fetch-model.sol) performs three
live `Http.request` GET calls per run (`api.polyhaven.com/files/ASSET`,
the `.gltf`, and the `.bin`) before clustering vertices by `--cell` and
scaling to `--height`.

Extracting a tiny `HttpFetch` effect:

```sol
profile sol, effects.

HttpFetch = Effect {
  get : String -> Bytes
}.
```

gives two immediate workflows without changing the glTF/clustering code:

- **Local cache handler**: caches fetched JSON/glTF/bin blobs under
  `.cache/polyhaven/` so iterating on `--cell` and `--height` to tune
  triangle counts is instant and offline.
- **Fixture test handler**: feeds a small recorded glTF + `.bin` in
  memory to verify vertex clustering, centering, and `.fpr` emission in
  CI with no network access.

## 4. `--check` and collect-all modes for balance report scripts

[`tests/balance/air_report.sol`](../tests/balance/air_report.sol),
[`tests/balance/reserve_report.sol`](../tests/balance/reserve_report.sol),
and [`tests/balance/weather_report.sol`](../tests/balance/weather_report.sol)
all load evidence CSVs, check match pairing/reproducibility, and (in
`air_report.sol`) rewrite summary CSVs.

Routing assertions through a `Check` / `Ops.Warning` effect and output
writes through `Ops.FileWrite` lets all three share two handler modes:

- **Audit / collect-all mode**: reports *every* missing, duplicated, or
  drifted match across all tiers and arms in one run rather than
  stopping on the first `error`.
- **`--check` (no-write) mode**: compares what `air_report.sol` would
  write to `evidence/air-ii/summary.csv` and `paired.csv` against the
  files on disk and fails if they differ—useful in CI without mutating
  the working tree.

## 5. Keep the mesh bakers pure (optional `--check` at the write boundary)

The 16 bakers under `scripts/bake-*.sol` and `scripts/bake/` should stay
plain Sol for all geometry math. The only place an effect helps is if a
single shared emitter helper performs `Ops.FileWrite.writeText`, which
would let a top-level `--check` handler verify that committed
`models/**/*.fpr` files match the current Sol bakers without rewriting
them.

## Suggested rollout order

1. **Pilot on `scripts/fetch-model.sol`** (smallest self-contained
   script; `HttpFetch` cache handler pays off immediately when tuning
   props).
2. **Add a shared `Ops.runLive` / `Ops.runDry` wrapper in
   `project.sol`** to give `sync-native` a `--dry-run` mode and clean up
   env/path probing.
3. **Wrap `tests/check.sol` and `scripts/gui.sol`** with `Ops.Workspace`
   and `Ops.Process` so GUI test failures always clean up cleanly, then
   add collect-all / `--check` handlers to `tests/balance/*_report.sol`.
