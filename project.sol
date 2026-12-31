#!/usr/bin/env sol

profile sol, effects.

C = use "sol/lib/project".
Fx = use "std/effect".

# Two ways to build and run the same sources:
#
#   sol project.sol build | run | test        QOS Portable: `qos build` /
#       `qos run` (the SDK, qos.toml) compile, link, package and launch
#   sol project.sol build native | run native   a plain executable,
#       build/terra2, with no QOS: `fpr build` with the runner and host
#       sources vendored under native/ (native/README.md). Needs fpr, a C
#       compiler and GLFW (pkg-config glfw3).
#   sol project.sol run native --no-build     launch the last native build
#   sol project.sol sync-native QOS_CHECKOUT   refresh native/ from a qos
#       checkout that has the native game runner, and record its revision
#   sol project.sol sync-native --dry-run QOS_CHECKOUT   say what that would
#       copy and write, and change nothing

# ---- the vendored native runner: what is copied from where ----------------------------
hostFiles = ["gfx.c", "gfx_gl.inc", "gfx_mesh.inc", "gfx_scene.inc", "gfx_raw.h", "gfx_pixels.h", "font_sdf.h",
             "snd_raw.c", "snd_raw.h", "minimp3.h", "hostlog.c", "hostlog.h",
             "evdev_raw.c", "evdev_raw.h", "mice_raw.c"].
copies = List.map (fn n -> ("hal/unix/{n}", "native/hal/{n}")) hostFiles
       + [("native/gamehost.c", "native/gamehost.c"), ("native/gamehost.fpr", "native/gamehost.fpr"),
          ("native/mods/gamerun.fpr", "native/mods/gamerun.fpr"), ("native/mods/sfx.fpr", "native/mods/sfx.fpr")]
       + List.map (fn n -> ("programs/mods/{n}.fpr", "native/mods/{n}.fpr")) ["scene2d", "fontm", "coreutil", "gameclock"].

# What sync-native does to this checkout goes through Host, so the entry can
# choose between doing it and describing it. `ask` is a question put to the
# host (does the runner exist, which revision is it): both handlers really
# ask it, so a dry run reports the true revision. The checker counts any
# process as irreversible, which is why `ask` cannot be declared `observe`.
Host = Effect {
  ask : List String -> String | irreversible,
  makeDirs : List String -> Unit | irreversible,
  copy : String -> String -> Unit | irreversible,
  save : String -> String -> Unit | irreversible
}.

# Answers the qos revision it read, for the entry to report.
sync : String -> String | effect Host, IO.
sync qos =
  found = perform Host.ask ["/bin/sh", "-c", "test -f \"$0/native/mods/gamerun.fpr\" && echo yes || echo no", qos];
  _ = C.check "{qos} has no native game runner (native/mods/gamerun.fpr)" (found == "yes");
  _ = perform Host.makeDirs ["native/hal", "native/mods"];
  _ = Fx.each (fn pair -> (from, to) = pair; perform Host.copy "{qos}/{from}" to) copies;
  revision = perform Host.ask ["/usr/bin/git", "-C", qos, "rev-parse", "HEAD"];
  dirty = perform Host.ask ["/usr/bin/git", "-C", qos, "status", "--porcelain", "--", "native", "hal/unix", "programs/mods"];
  _ = perform Host.save "native/SOURCE" ("qos {revision}{if dirty == "" then "" else " (with uncommitted changes)"}\n"
        + String.join "" (List.map (fn pair -> (from, to) = pair; "{to} <- {from}\n") copies));
  revision.

onHost : (Unit -> a | effect Host, IO) -> a | effect IO.
onHost k = handle
    Host.ask argv -> String.trim (C.command argv)
  | Host.makeDirs dirs -> (_ = C.command (["/bin/mkdir", "-p"] + dirs); Unit)
  | Host.copy from to -> (_ = C.command ["/bin/cp", from, to]; Unit)
  | Host.save path text -> C.writeText path text
  in { k Unit }.

# The dry run: the questions are asked, nothing is created, copied or written.
# Each copy is compared with what is here now, so the output is also a list of
# what has drifted from qos.
same from to = case C.observe ["/usr/bin/cmp", "-s", from, to] of ProcessResult 0 _ _ -> True | _ -> False.
described : (Unit -> a | effect Host, IO) -> a | effect IO.
described k = handle
    Host.ask argv -> String.trim (C.command argv)
  | Host.makeDirs dirs -> print "would make sure of {String.join ", " dirs}"
  | Host.copy from to -> print "would copy {from} -> {to}{if same from to then " (no change)" else " (CHANGES it)"}"
  | Host.save path text -> print "would write {path}, starting: {case String.lines text of first :: _ -> first | [] -> ""}"
  in { k Unit }.

# ---- the native build -----------------------------------------------------------------
words argv = case Proc.runNow (ProcessSpec argv "" [] "" 0) of
    Ok (ProcessResult 0 out _) -> String.words out
  | _ -> [].
flagged flag xs = List.concat (List.map (fn x -> [flag, x]) xs).

# The 0.23.0 release predates String.at and the new MVU driver.
# Let an explicit FPR_HOME win. Prefer the adjacent development build
# on workspaces still running the 0.23 bootstrapper.
compiler root =
  sibling = "{root}/../fprisc";
  local = case C.need (Env.get "FPR_HOME") of
    EnvText dir -> dir
  | EnvMissing -> if String.trim (C.command ["fpr","--version"]) == "fpr 0.23.0" and
      C.observe ["test","-x","{sibling}/fpr"] == ProcessResult 0 "" "" then sibling else "";
  if local=="" then ["fpr"] else ["FPR_HOME={local}","{local}/fpr"].

buildNative u =
  os = String.trim (C.command ["uname", "-s"]);
  arch = String.trim (C.command ["uname", "-m"]);
  glfwC = words ["pkg-config", "--cflags", "glfw3"];
  glfwL = words ["pkg-config", "--libs", "glfw3"];
  _ = C.check "GLFW is needed (pkg-config glfw3 found nothing)" (glfwL != []);
  alsa = if os == "Darwin" then [] else words ["pkg-config", "--libs", "alsa"];
  snd = if os == "Darwin" then ["-DQOSP_SND_AQ"] else if alsa == [] then [] else ["-DQOSP_SND_ALSA"];
  archC = if arch == "arm64" or arch == "aarch64" then ["-ffixed-x27", "-ffixed-x28", "-DFPR_HART_X28"] else [];
  sys = if os == "Darwin" then ["-framework", "OpenGL", "-framework", "AudioToolbox", "-framework", "CoreFoundation", "-lpthread", "-lm"]
        else ["-lGL", "-lpthread", "-lm"] + alsa;
  srcs = ["native/gamehost.c"] + List.map (fn n -> "native/hal/{n}.c") ["gfx", "hostlog", "evdev_raw", "mice_raw", "snd_raw"];
  cflags = ["-Inative/hal", "-DQOSP_GFX", "-DFPR_DESKTOP_GL"] + snd + archC + glfwC;
  root = String.trim (C.command ["pwd", "-P"]);
  _ = C.command ["/bin/mkdir", "-p", "build"] >>
      C.live ["/bin/echo", "Building Terra II (FP-RISC game and native host). This can take a couple of minutes."];
  # Two harts: the game runs on the first, and Level 3's search puts half of
  # its sampled worlds on the second (src/turnplans.fpr, chooseShared).
  _ = C.live (["/usr/bin/env", "FPR_PATH={root}/native"] + compiler root + ["build", "src/terra2.fpr", "-o", "build/terra2", "--harts", "2"]
             + flagged "--with" srcs + flagged "--cflag" cflags + flagged "--link" (glfwL + sys));
  root.

runNative root =
  _ = C.check "No native executable. Run sol project.sol build native first." ((C.observe ["test", "-x", "build/terra2"]) == ProcessResult 0 "" "") >>
      C.live ["/bin/echo", "Starting Terra II..."];
  # music and saves are found from the project: FPR_ASSETS, data/terra2-native
  C.live ["/usr/bin/env", "FPR_ASSETS={root}", "FPR_GAME_DATA={root}/data/terra2-native", "build/terra2"] >>
  Unit.

>! case args Unit of
    ["build"] -> _ = C.live ["qos","build"]; Unit
  | ["run"] -> _ = C.live ["qos","build"]; _ = C.live ["qos","run"]; Unit
  | ["test"] -> _ = C.live ["qos","build"]; print (C.command ["sol","tests/check.sol"])
  | ["build", "native"] -> _ = buildNative Unit; print "native: build/terra2"
  | ["run", "native"] -> runNative (buildNative Unit)
  | ["run", "native", "--no-build"] -> runNative (C.need (IO.cwd Unit))
  | ["sync-native", "--dry-run", qos] -> (revision = described (fn _ -> sync qos); print "dry run against qos {revision}: nothing was changed")
  | ["sync-native", qos] -> (revision = onHost (fn _ -> sync qos); print "native/ synced from qos {revision}: {List.len copies} files")
  | other -> print "Usage: sol project.sol build | run | test | build native | run native [--no-build] | sync-native [--dry-run] QOS_CHECKOUT".
