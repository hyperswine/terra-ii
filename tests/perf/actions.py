"""Run a macOS Terra II match with an isolated disk and record swap intervals by action."""
import argparse
import csv
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("project", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("--steady-seconds", type=int, default=6)
parser.add_argument("--long-hand", action="store_true")
parser.add_argument("--pixels", action="store_true", help="Save settled hand and preview crops outside the timing windows")
parser.add_argument("--stages", action="store_true", help="Build a temporary instrumented copy")
parser.add_argument("--sdk", type=Path, help="Use a standalone SDK executable instead of the version manager")
parser.add_argument("--runner", type=Path, help="Override the gamerun module used for profiling")
args = parser.parse_args()
qos = [str(args.sdk.resolve())] if args.sdk else ["qos", "+0.6.5"]
project, out = args.project.resolve(), args.out.resolve()
out.mkdir(parents=True, exist_ok=False)
source = Path(__file__).with_name("present.c").resolve()
if args.stages:
    sdk_root = args.sdk.resolve().parents[1] if args.sdk else Path.home() / ".qos/0.6.5/libexec/qos-portable"
    if args.runner is None:
        args.runner = sdk_root / "modules/programs/mods/gamerun.fpr"
    temporary = tempfile.TemporaryDirectory(prefix="terra-stages-")
    copy = Path(temporary.name)
    for folder in ["src", "models"]:
        shutil.copytree(project / folder, copy / folder)
    shutil.copy2(project / "qos.toml", copy)
    main = copy / "src/terra2.fpr"
    def replace_once(text, old, new):
        if text.count(old) != 1:
            raise ValueError("Stage probe could not locate " + old)
        return text.replace(old, new)
    text = replace_once(main.read_text(), 'use "mods/gamerun"', 'use "profile_runner"')
    text = replace_once(text, "(m, cs) = Gm.updateAt now msg w.game;",
                        'start = Sys.mtime Unit; (m, cs) = Gm.updateAt now msg w.game; '
                        '_ = logStage "update" start;')
    text = replace_once(text, "tree = Ui.uiTree w.faces.slots m;", "startHud = Sys.mtime Unit; tree = Ui.uiTree w.faces.slots m;")
    text = replace_once(text, "then ({ w | game=m,", 'then _ = logStage "hud" startHud; ({ w | game=m,')
    text = replace_once(text, "else (hud, faces) = Ui.layout tree m w.faces;",
                        'else (hud, faces) = Ui.layout tree m w.faces; _ = logStage "hud" startHud;')
    main.write_text(text + '\nlogStage name start = us = (Sys.mtime Unit - start) / 10; print "[stage] {name} {us}".\n')
    runner = replace_once(args.runner.read_text(), "vw app w = case G.view app w.game of",
                          'vw app w = start = Sys.mtime Unit; frame = G.view app w.game; '
                          'us = (Sys.mtime Unit - start) / 10; _ = print "[stage] scene {us}"; phase = w.game.phase; _ = print "[pose-ms] {phase}"; case frame of')
    # Use the exact MVU loop from this SDK. Trace interval boundaries in
    # guest monotonic ticks so actor waits and scheduled sleep can be separated.
    mvu_path = args.runner.resolve().parents[3] / "compiler/std/mvu.fpr"
    mvu = re.sub(r'= use "(?!std/)([^"]+)"', r'= use "std/\1"', mvu_path.read_text())
    # The graphics service consumes the SDK's nominal protocol constructors.
    mvu = re.sub(r'^Rv + = Type [^\n]+', '', mvu, flags=re.M)
    mvu = re.sub(r'\b(Render|Dims|Poll|Rv)\b', r'Protocol.\1', mvu)
    mvu = 'Protocol = use "std/mvu".\n' + mvu
    mvu = replace_once(mvu, "  events = case AC.deadlineAfter", '  _ = traceFrame fr "poll"; events = case AC.deadlineAfter')
    mvu = replace_once(mvu, "    | Ok evs0 -> loopEvents", '    | Ok evs0 -> _ = traceFrame fr "inputs-done"; loopEvents')
    mvu = replace_once(mvu, "  result = case AC.deadlineAfter cfg.serviceMs of", '  _ = traceFrame fr "submit"; result = case AC.deadlineAfter cfg.serviceMs of')
    mvu = replace_once(mvu, "        _ = drop lastR;\n        _ = tickWait cfg.mt t0 cfg.tick;",
                       '        _ = traceFrame fr "reply"; _ = drop lastR; '
                       'requested = Int.max 0 (cfg.tick - (Sys.mtime Unit - t0)); '
                       '_ = print "[sleep] {fr} {requested}"; _ = traceFrame fr "sleep-start"; _ = tickWait cfg.mt t0 cfg.tick; '
                       '_ = traceFrame fr "wake";')
    mvu = replace_once(mvu, "  vs = vl self env (vw, vh) model;", '  _ = traceFrame fr "worker"; vs = vl self env (vw, vh) model;')
    mvu = replace_once(mvu, "  result = AC.sendAwaitUntil deadline self render", '  _ = traceFrame fr "dispatch"; result = AC.sendAwaitUntil deadline self render')
    mvu += '\ntraceFrame fr label = t = Sys.mtime Unit; print "[frame] {fr} {label} {t}".\n'
    runner = replace_once(runner, 'use "std/mvu"', 'use "profile_mvu"')
    traced = replace_once(mvu, "  _ = AC.sendSure self from (id, result);",
                          '  _ = traceFrame fr "worker-reply"; _ = AC.sendSure self from (id, result);')
    (copy / "src/profile_mvu.fpr").write_text(traced)
    def sdk_module(name):
        return re.sub(r'= use "(?!std/|mods/)([^"]+)"', r'= use "mods/\1"',
                      args.runner.with_name(name + ".fpr").read_text())
    services = sdk_module("services").replace('use "mods/graphics"', 'use "profile_graphics"')
    graphics = sdk_module("graphics")
    graphics = replace_once(graphics, "  (st2, tidy2) = AC.tidy me (st, tidy);",
        '  start = Sys.mtime Unit; (st2, tidy2) = AC.tidy me (st, tidy); end = Sys.mtime Unit; '
        '_ = (if end - start > 10000 then print "[cleanup] {start} {end}" else Unit);')
    (copy / "src/profile_services.fpr").write_text(services)
    (copy / "src/profile_graphics.fpr").write_text(graphics)
    runner = replace_once(runner, 'use "mods/services"', 'use "profile_services"')
    (copy / "src/profile_runner.fpr").write_text(runner)
    subprocess.run(qos + ["build", str(copy)], check=True)
    project = copy
os.chdir(out)
glfw = subprocess.check_output(["brew", "--prefix", "glfw"], text=True).strip()
subprocess.run(["clang", "-dynamiclib", f"-I{glfw}/include", f"-L{glfw}/lib", "-framework", "OpenGL",
                str(source), "-lglfw", "-o", "pace.dylib"], check=True)
os.mkfifo("keys")
fd = os.open("keys", os.O_RDWR)
clock = lambda: time.clock_gettime_ns(time.CLOCK_UPTIME_RAW)
windows = []
codes = {c: start + i for start, row in [(16, "qwertyuiop"), (30, "asdfghjkl"),
         (44, "zxcvbnm"), (2, "1234567890")] for i, c in enumerate(row)}
codes.update({" ": 57, ".": 52})


def key(code, delay=.18):
    os.write(fd, b"".join(struct.pack("<qqHHi", 0, 0, 1, code, v) for v in (1, 0)))
    time.sleep(delay)


def wait_for(message):
    for _ in range(300):
        if message in Path("play.log").read_text(errors="replace"):
            return
        if game.poll() is not None:
            break
        time.sleep(.1)
    raise RuntimeError(message)


def command(line):
    for char in line:
        key(codes[char], .07)
    key(28)
    wait_for("term: > " + line)


def capture(label):
    if not args.pixels:
        return
    time.sleep(.5)
    request = Path("capture-cards")
    request.touch()
    for _ in range(200):
        if not request.exists():
            break
        time.sleep(.01)
    else:
        raise RuntimeError("Card capture timed out")
    for part in ["hand", "preview"]:
        Path(part + ".rgb").rename(label + "-" + part + ".rgb")


def sample(name, action, settle):
    print("[action] " + name, file=log, flush=True)
    start = clock()
    action()
    time.sleep(settle)
    windows.append((name, start, clock()))
    print("[action] end", file=log, flush=True)


env = dict(os.environ, FPR_EVDEV=str(out / "keys"), FPR_ASSETS=str(project),
           FPR_GFX_SIZE="1920x1080", DYLD_INSERT_LIBRARIES=str(out / "pace.dylib"))
if args.stages:
    env["FPR_GFX_PROFILE"] = "1"
with open("play.log", "a") as log:
    game = subprocess.Popen(qos + ["run", str(project), "--disk", str(out / "disk")],
                            stdout=log, stderr=log, env=env)
    try:
        wait_for("[desktopgl] GLFW")
        time.sleep(2)
        key(28)
        wait_for("turn 1 side 0")
        key(20)
        for side, cards in [("me", [7, 11, 75, 46]), ("en", [1, 32, 4, 25])]:
            for column, card in enumerate(cards, 1):
                command(f"place {side} 1 {column} {card}")
        for card in ([5, 21, 75] if args.long_hand else [5]):
            command(f"deal me {card}")
        key(1)
        for code in [103, 103, 3, 28, 30]:
            key(code)
        sample("steady", lambda: None, args.steady_seconds)
        def preview():
            for code in [1, 108, 108, 2]:
                key(code)
        sample("open preview", preview, .7)
        capture("first")
        def scroll():
            for _ in range(8):
                key(106)
        sample("scroll hand", scroll, .6)
        capture("scrolled")
        for code in [103, 103, 4]:
            key(code)
        def cast():
            key(18)
            key(28)
            wait_for("uses Smite")
        sample("Smite", cast, .8)
        sample("end turn", lambda: key(57), 2)
        wait_for("turn 1 side 1")
        sample("resize", lambda: Path("resize-window").touch(), 2)
        assert not Path("resize-window").exists()
        key(16)
        assert game.wait(timeout=20) == 0
    finally:
        os.close(fd)
        if game.poll() is None:
            game.terminate()
            game.wait(timeout=10)
with open("windows.csv", "w") as f:
    writer = csv.writer(f)
    writer.writerow(["action", "start_ns", "end_ns"])
    writer.writerows(windows)
times = [t for t, in struct.iter_unpack("Q", Path("presents.bin").read_bytes())]
with open("frames.csv", "w") as f, open("actions.csv", "w") as summary:
    writer = csv.writer(f)
    writer.writerow(["action", "present_ns", "frame_ms"])
    stats = csv.writer(summary)
    stats.writerow(["action", "intervals", "fps", "p95_ms", "max_ms", "over_50ms"])
    for name, start, end in windows:
        intervals = [(b, (b-a)/1e6) for a, b in zip(times, times[1:]) if start <= b <= end]
        writer.writerows((name, b, ms) for b, ms in intervals)
        ms = sorted(duration for b, duration in intervals)
        stats.writerow([name, len(ms), 1000*len(ms)/sum(ms), ms[math.ceil(.95*len(ms))-1],
                        ms[-1], sum(t > 50 for t in ms)])

if args.stages:
    action = None
    with open("stages.csv", "w") as f:
        writer = csv.writer(f)
        writer.writerow(["action", "stage", "ms"])
        previous_submit = None
        for line in Path("play.log").read_text().splitlines():
            if "[action] " in line:
                action = line.split("[action] ", 1)[1]
                previous_submit = None
            elif action and action != "end":
                stage = re.fullmatch(r"\[stage\] (\w+) (\d+)", line)
                if stage:
                    writer.writerow([action, stage[1], int(stage[2])/1000])
                frame = re.match(r"\[gfx-profile\] frame start_us=(\d+) drawn_us=(\d+) submitted_us=(\d+)", line)
                if frame:
                    start, drawn, submitted = map(int, frame.groups())
                    if previous_submit is not None:
                        writer.writerow([action, "between renders", (start-previous_submit)/1000])
                    previous_submit = submitted
                    writer.writerow([action, "draw", (drawn-start)/1000])
                    writer.writerow([action, "present", (submitted-drawn)/1000])

    with open("frame_trace.csv", "w") as trace:
        writer = csv.writer(trace)
        writer.writerow(["action", "frame", "event", "guest_ticks"])
        action = "setup"
        render_frame = None
        for line in Path("play.log").read_text().splitlines():
            if "[action] " in line:
                action = line.split("[action] ", 1)[1]
            mark = re.search(r"\[frame\] (\d+) ([\w-]+) (\d+)", line)
            if mark:
                writer.writerow([action, *mark.groups()])
                if mark[2] == "dispatch":
                    render_frame = mark[1]
            render = re.search(r"\[gfx-profile\] frame start_us=(\d+) drawn_us=(\d+) submitted_us=(\d+)", line)
            if render and render_frame is not None:
                for event, micros in zip(("draw", "drawn", "swap"), render.groups()):
                    writer.writerow([action, render_frame, event, int(micros) * 10])
                render_frame = None
            delay = re.search(r"\[sleep\] (\d+) (\d+)", line)
            if delay:
                writer.writerow([action, delay[1], "requested-sleep", delay[2]])
