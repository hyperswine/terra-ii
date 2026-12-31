# native/ — the vendored native game runner

Everything Terra II needs to build as a plain executable with no QOS:

```sh
sol project.sol build native    # build/terra2
sol project.sol run native      # build, then run with FPR_ASSETS and saves set to this project
sol project.sol run native --no-build  # replay the last build without compiling source edits
```

Use a matching FP-RISC compiler and standard library (tested with 0.24.0-dev,
checkout `c1d20df5c1e6`), a C compiler and GLFW (`pkg-config glfw3`).
The 0.23.0 compiler predates the current string operations and MVU runner.
With that bootstrap version on the path, the native build can use `../fprisc/fpr`.
Set `FPR_HOME` to a built checkout containing `fpr` to select it explicitly.
The QOS build (`sol project.sol build | run | test`)
does not read this directory.

## What is here

| Path | What it is |
|---|---|
| `mods/gamerun.fpr` | The native runner: `Run.run` with the QOS runner's config, as one frame loop |
| `mods/sfx.fpr`, `mods/scene2d.fpr`, `mods/fontm.fpr`, `mods/coreutil.fpr` | The QOS modules the game uses (`sfx` plays through the host synthesizer) |
| `mods/gameclock.fpr` | The pure parts (`silent`, `clock`) the native runner shares with the QOS runner |
| `gamehost.fpr`, `gamehost.c` | FP-RISC entry points over the host code |
| `hal/` | QOS Portable's host renderer, input, sound and log sources |
| `SOURCE` | The qos revision these files came from, and where each came from |

The native build puts this directory on `FPR_PATH`, so the game's
`use "mods/gamerun"` and the other `mods/...` names resolve here; the QOS
build resolves the same names in the SDK.

## These are copies: do not edit them here

The files are copied from the qos repository (main). Change them there, then
refresh the copies:

```sh
sol project.sol sync-native /path/to/qos
```

`sync-native` copies the listed files and rewrites `SOURCE`. To see first
which copies would change, and change nothing:

```sh
sol project.sol sync-native --dry-run /path/to/qos
```

Both modes check that each source is a readable file, identify the Git
revision and check destination types. The preview compares file contents
without staging anything. Apply requires a C compiler and a filesystem
supporting atomic directory exchange on macOS or Linux. It copies the
current tree into a private sibling directory, replaces the listed files
and `SOURCE` there, then publishes the complete tree in one operation
(`scripts/exchange.c`). A failed copy or exchange leaves the original
directory in place. Avoid concurrent edits during sync. The preview cannot
predict later disk-space or publication failures.

Run `sol tests/sync-native.sol` for the disposable checkout tests.

A fix made only here is lost at the next sync, and a fix made only in qos (the mesh table
that grows, 2 December 2026) is missing here until one.

## Intention: a proper package later

Vendoring is a stopgap. The intended end state is that the native runner is
a library package any std/game app depends on (`fpr pkg`), versioned and
installed like other FP-RISC libraries, with this directory and
`sync-native` removed. What that needs first:

- `fpr pkg` carrying C sources and link flags, or the runner's host code
  shipped another way (source-only packages are what it has today; whether
  it can carry C was not checked);
- the runner merged to qos main, and a decision on which repository owns it
  (qos, fprisc, or its own);
- the host libraries (GLFW) bundled or statically linked, so a built game
  can be given to someone else.

Until then: Linux has the flags in `project.sol` but was not run, and the
executable loads the system's GLFW.
