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
parser.add_argument("--long-hand", action="store_true")
parser.add_argument("--stages", action="store_true", help="Build a temporary instrumented copy")
parser.add_argument("--runner", type=Path, default=Path.home() /
                    ".qos/0.6.4/libexec/qos-portable/modules/programs/mods/gamerun.fpr")
args = parser.parse_args()
project, out = args.project.resolve(), args.out.resolve()
out.mkdir(parents=True, exist_ok=False)
source = Path(__file__).with_name("present.c").resolve()
if args.stages:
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
    (copy / "src/profile_runner.fpr").write_text(runner)
    subprocess.run(["qos", "+0.6.4", "build", str(copy)], check=True)
    project = copy
os.chdir(out)
glfw = subprocess.check_output(["brew", "--prefix", "glfw"], text=True).strip()
subprocess.run(["clang", "-dynamiclib", f"-I{glfw}/include", f"-L{glfw}/lib",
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
    game = subprocess.Popen(["qos", "+0.6.4", "run", str(project), "--disk", str(out / "disk")],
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
        sample("steady", lambda: None, 6)
        def preview():
            for code in [1, 108, 108, 2]:
                key(code)
        sample("open preview", preview, .7)
        def scroll():
            for _ in range(8):
                key(106)
        sample("scroll hand", scroll, .6)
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
            if line.startswith("[action] "):
                action = line[9:]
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
