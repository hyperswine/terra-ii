#!/usr/bin/env sol

unsafe program.

C = use "sol/lib/project".

# Prefer the locally staged renderer fix for both the launcher and test children.
selectSdk u =
  root = C.need (IO.cwd Unit);
  bin = "{root}/build/resize-sdk/bin";
  ProcessResult present _ _ = C.observe ["test", "-x", "{bin}/qos"];
  if present == 0 then
    path = case C.need (Env.get "PATH") of EnvText p -> "{bin}:{p}" | EnvMissing -> bin;
    _ = C.need (Env.set "PATH" path);
    print "Using local QOS SDK at {bin}"
  else Unit.

# qos build / qos run (QOS Portable SDK, qos.toml) own compiling, linking,
# packaging and launching; this script only sequences them.
>! _ = selectSdk Unit;
  case args Unit of
    ["build"] -> _ = C.live ["qos","build"]; Unit
  | ["run"] -> _ = C.live ["qos","build"]; _ = C.live ["qos","run"]; Unit
  | ["test"] -> _ = C.live ["qos","build"]; print (C.command ["sol","tests/check.sol"])
  | other -> print "Usage: sol project.sol build | run | test".
