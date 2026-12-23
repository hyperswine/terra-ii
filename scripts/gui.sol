Fifo = use "sol/lib/fifo".
Unix = use "sol/lib/unix".
C = use "sol/lib/project".
P = use "sol/lib/proc".
J = use "std/jsondoc".

event code value = C.need (Bytes.fromList (List.map (fn n -> 0) (List.range 1 16) +
  [1,0,code%256,code / 256,value,0,0,0])).
key fifo code =
  _ = C.need (Fifo.write 5000 fifo (Bytes.concat [event code 1,event code 0]));
  sleepMs 300.
readMaybe path = case Stream.openRead path 65536 of
    Err why -> Err why
  | Ok r ->
      (result,r2) = Stream.foldChunks (fn acc b -> b :: acc) [] r;
      _ = C.need (Stream.closeRead r2);
      mapOk (fn chunks -> Bytes.concat (List.rev chunks)) result.
waitCapture : String -> (tries : Int | measure tries) -> Bytes .
waitCapture path tries | tries <= 0 = error "snapshot timed out: {path}".
waitCapture path tries = case readMaybe path of
    Ok b -> if Bytes.len b == 17 + 1920*1080*3 then b
      else _ = sleepMs 100; waitCapture path (tries - 1)
  | Err why -> _ = sleepMs 100; waitCapture path (tries - 1).
waitReady : String -> (tries : Int | measure tries) -> Unit .
waitReady path tries | tries <= 0 = error "graphics did not become ready; see {path}".
waitReady path tries = case readMaybe path of
    Ok bytes -> text = C.need (Utf8.decode bytes);
      if String.contains "[desktopgl] GLFW" text then sleepMs 500
      else _ = sleepMs 100; waitReady path (tries - 1)
  | Err why -> _ = sleepMs 100; waitReady path (tries - 1).
shot tag fifo n label =
  source = "/private/tmp/{tag}-{n}.ppm";
  present = C.need (Unix.existsNow source);
  _ = C.check "existing snapshot {source}" (not present);
  _ = key fifo 25;
  b = waitCapture source 200;
  header = C.need (Bytes.slice 0 17 b);
  _ = C.check "wrong snapshot dimensions" (header == C.need (Utf8.encode "P6\n1920 1080\n255\n"));
  _ = C.need (Fs.renameNow source "evidence/{label}.ppm" True);
  _ = C.command ["/usr/bin/sips","-s","format","png","evidence/{label}.ppm","--out","evidence/{label}.png"];
  b.

waitExit : ProcessJob -> (tries : Int | measure tries) -> Unit .
waitExit job tries =
  (result,next) = Proc.poll job;
  if C.need result then
    PipelineResult code codes out errors = C.need (Proc.wait next);
    C.check "game exited unsuccessfully: {code}/{codes}/{errors}" (code == 0)
  else if tries <= 0 then _ = C.need (Proc.cancel next); error "game did not shut down"
  else _ = sleepMs 100; waitExit next (tries - 1).

start id =
  root = C.need (IO.cwd Unit);
  scratch = tempDir "{id}-gui";
  fifo = "{scratch}/keys.evd";
  _ = C.need (Fifo.create fifo);
  log = "{root}/evidence/game.log";
  _ = C.need (Unix.removeIfExists log);
  # `qos run` creates the fresh disk, checks the image against its SDK and execs the host.
  # It starts in the project, so the qos launcher picks the SDK qos.toml names: from the
  # scratch directory it picked the machine's default, which refuses an image another
  # SDK ABI built.
  stage = P.inDir root (P.withEnv "FPR_ASSETS" root (P.withEnv "FPR_EVDEV" fifo (P.spec ["qos","run",root,"--disk","{scratch}/disk","--trace"])));
  job = C.need (P.startLoggedWithFifo log fifo (P.withTimeout 120000 stage));
  _ = waitReady log 600;
  (job,fifo,scratch).
