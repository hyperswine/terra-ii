#!/usr/bin/env sol


C = use "sol/lib/project".
Strings = use "std/string".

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

# ---- the vendored native runner: what is copied from where ----------------------------
hostFiles = ["gfx.c", "gfx_gl.inc", "gfx_mesh.inc", "gfx_scene.inc", "gfx_raw.h", "gfx_pixels.h", "font_sdf.h",
             "snd_raw.c", "snd_raw.h", "minimp3.h", "hostlog.c", "hostlog.h",
             "evdev_raw.c", "evdev_raw.h", "mice_raw.c"].
copies = List.map (fn n -> ("hal/unix/{n}", "native/hal/{n}")) hostFiles
       + [("native/gamehost.c", "native/gamehost.c"), ("native/gamehost.fpr", "native/gamehost.fpr"),
          ("native/mods/gamerun.fpr", "native/mods/gamerun.fpr"), ("native/mods/sfx.fpr", "native/mods/sfx.fpr")]
       + List.map (fn n -> ("programs/mods/{n}.fpr", "native/mods/{n}.fpr")) ["scene2d", "fontm", "coreutil", "gameclock"].

sync qos =
  _ = C.check "{qos} has no native game runner (native/mods/gamerun.fpr)" (C.command ["/bin/sh", "-c", "test -f \"$0/native/mods/gamerun.fpr\" && echo yes || echo no", qos] |> Strings.trim |> (fn t -> t == "yes"));
  _ = C.command ["/bin/mkdir", "-p", "native/hal", "native/mods"];
  _ = List.map (fn pair -> (from, to) = pair; C.command ["/bin/cp", "{qos}/{from}", to]) copies;
  revision = Strings.trim (C.command ["/usr/bin/git", "-C", qos, "rev-parse", "HEAD"]);
  dirty = Strings.trim (C.command ["/usr/bin/git", "-C", qos, "status", "--porcelain", "--", "native", "hal/unix", "programs/mods"]);
  _ = C.writeText "native/SOURCE" ("qos {revision}{if dirty == "" then "" else " (with uncommitted changes)"}\n"
        + Strings.join "" (List.map (fn pair -> (from, to) = pair; "{to} <- {from}\n") copies));
  print "native/ synced from qos {revision}: {List.len copies} files".

# ---- the native build -----------------------------------------------------------------
words argv = case Proc.runNow (ProcessSpec argv "" [] "" 0) of
    Ok (ProcessResult 0 out _) -> Strings.words out
  | _ -> [].
flagged flag xs = List.concat (List.map (fn x -> [flag, x]) xs).

# The 0.23.0 release predates String.at and the new MVU driver.
# Let an explicit FPR_HOME win. Prefer the adjacent development build
# on workspaces still running the 0.23 bootstrapper.
compiler root =
  sibling = "{root}/../fprisc";
  local = case C.need (Env.get "FPR_HOME") of
    EnvText dir -> dir
  | EnvMissing -> if Strings.trim (C.command ["fpr","--version"]) == "fpr 0.23.0" and
      C.observe ["test","-x","{sibling}/fpr"] == ProcessResult 0 "" "" then sibling else "";
  if local=="" then ["fpr"] else ["FPR_HOME={local}","{local}/fpr"].

buildNative u =
  os = Strings.trim (C.command ["uname", "-s"]);
  arch = Strings.trim (C.command ["uname", "-m"]);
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
  root = Strings.trim (C.command ["pwd", "-P"]);
  _ = C.command ["/bin/mkdir", "-p", "build"];
  _ = C.live ["/bin/echo", "Building Terra II (FP-RISC game and native host). This can take a couple of minutes."];
  _ = C.live (["/usr/bin/env", "FPR_PATH={root}/native"] + compiler root + ["build", "src/terra2.fpr", "-o", "build/terra2", "--harts", "1"]
             + flagged "--with" srcs + flagged "--cflag" cflags + flagged "--link" (glfwL + sys));
  root.

runNative root =
  _ = C.check "No native executable. Run sol project.sol build native first." ((C.observe ["test", "-x", "build/terra2"]) == ProcessResult 0 "" "");
  _ = C.live ["/bin/echo", "Starting Terra II..."];
  # music and saves are found from the project: FPR_ASSETS, data/terra2-native
  _ = C.live ["/usr/bin/env", "FPR_ASSETS={root}", "FPR_GAME_DATA={root}/data/terra2-native", "build/terra2"];
  Unit.

>! case args Unit of
    ["build"] -> _ = C.live ["qos","build"]; Unit
  | ["run"] -> _ = C.live ["qos","build"]; _ = C.live ["qos","run"]; Unit
  | ["test"] -> _ = C.live ["qos","build"]; print (C.command ["sol","tests/check.sol"])
  | ["build", "native"] -> _ = buildNative Unit; print "native: build/terra2"
  | ["run", "native"] -> runNative (buildNative Unit)
  | ["run", "native", "--no-build"] -> runNative (C.need (IO.cwd Unit))
  | ["sync-native", qos] -> sync qos
  | other -> print "Usage: sol project.sol build | run | test | build native | run native [--no-build] | sync-native QOS_CHECKOUT".
