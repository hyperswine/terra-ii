# Exercise the actual entry point in a disposable checkout.
C = use "sol/lib/project".
mainTest u =
  root = tempDir "terra-sync-test";
  src = "{root}/fake qos";
  _ = C.command ["mkdir","-p","{root}/scripts","{root}/native/hal","{src}/native/mods","{src}/hal/unix","{src}/programs/mods"];
  _ = C.command ["cp","project.sol",root];
  _ = C.command ["cp","scripts/exchange.c","{root}/scripts"];
  _ = C.command ["cp","-R","native/hal/.","{src}/hal/unix"];
  _ = C.command ["cp","native/gamehost.c","native/gamehost.fpr","{src}/native"];
  _ = C.command ["cp","native/mods/gamerun.fpr","native/mods/sfx.fpr","{src}/native/mods"];
  _ = C.command ["cp","-R","native/mods/.","{src}/programs/mods"];
  _ = C.command ["git","-C",src,"init","-q"];
  _ = C.command ["git","-C",src,"-c","user.name=Fixture","-c","user.email=fixture@example.org","commit","-q","--allow-empty","-m","fixture"];
  _ = C.writeText "{root}/native/hal/gfx.c" "old";
  _ = C.writeText "{root}/native/README.md" "keep";
  _ = C.command ["cp","-R","{root}/native","{root}/baseline"];
  invoke = fn flags -> C.observe (["/bin/sh","-c","cd \"$1\" && shift && exec sol project.sol sync-native \"$@\"","test",root] + flags + [src]);
  unchanged = fn unused -> C.command ["diff","-r","{root}/baseline","{root}/native"];
  last = "{src}/programs/mods/gameclock.fpr";
  _ = C.command ["mv",last,"{last}.away"];
  _ = List.map (fn flags -> ProcessResult code out err = invoke flags;
       _ = C.check "missing source accepted: {out} {err}" (code != 0 and String.contains "gameclock.fpr" (out + err));
       unchanged Unit) [["--dry-run"],[]];
  _ = C.command ["mv","{last}.away",last];
  ProcessResult dry report why = invoke ["--dry-run"];
  _ = C.check "preview failed: {why}" (dry == 0 and String.contains "CHANGES it" report);
  _ = unchanged Unit;
  # Force publication to fail after all copies, including SOURCE.
  _ = C.writeText "{root}/scripts/exchange.c" "int main(void) \{ return 1; \}";
  ProcessResult bad out err = invoke [];
  _ = C.check "expected exchange failure: {out} {err}" (bad != 0 and String.contains "exchange" (out + err) and String.contains "exited 1" (out + err));
  _ = unchanged Unit;
  _ = C.command ["cp","scripts/exchange.c","{root}/scripts"];
  ProcessResult good text reason = invoke [];
  _ = C.check "sync failed: {text} {reason}" (good == 0);
  _ = C.command ["cmp","{root}/native/hal/gfx.c","{src}/hal/unix/gfx.c"];
  _ = C.command ["cmp","{root}/native/README.md","{root}/baseline/README.md"];
  _ = C.command ["grep","gameclock.fpr","{root}/native/SOURCE"];
  ProcessResult again lines problem = invoke ["--dry-run"];
  _ = C.check "not idempotent: {problem}" (again == 0 and not (String.contains "CHANGES it" lines));
  _ = C.command ["mv","{root}/native","{root}/published"];
  ProcessResult initial message problem2 = invoke [];
  _ = C.check "first sync failed: {message} {problem2}" (initial == 0);
  _ = C.command ["cmp","{root}/published/SOURCE","{root}/native/SOURCE"];
  _ = C.command ["mv","{root}/native/hal","{root}/outside"];
  _ = C.command ["ln","-s","{root}/outside","{root}/native/hal"];
  _ = List.map (fn flags -> ProcessResult code info problem3 = invoke flags;
       C.check "followed destination link" (code != 0 and String.contains "unsafe native directory" (info + problem3)))
       [["--dry-run"],[]];
  _ = C.check "staging directory leaked" (C.command ["find",root,"-name",".native-sync.*"] == "");
  print "native sync checks passed".
>! mainTest Unit.
