"""Replay actual recorded actions for both seats and export human-readable match transcripts."""

import gzip
import json
from pathlib import Path
import subprocess
import tempfile
from experiment import build_native, FACTIONS, stage_sources
from profiles import overlay


def replay(binary, profile, seed, job, actions, want):
    deal = seed + job // 4
    deck = job // 2 % 2
    factions = [deal % 4, deal // 4 % 4]
    if deck:
        factions.reverse()
    events = []
    index = 0
    with subprocess.Popen(
        [binary, profile, str(deal), str(deck)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as proc:
        try:
            for line in proc.stdout:
                tag, data = line.rstrip().split(" ", 1)
                if tag == "options":
                    turn, side, options = data.split(" ", 2)
                    j, n, s, a = actions[index]
                    if (job, int(turn), int(side)) != (j, n, s):
                        raise ValueError("recorded side or round diverged")
                    choice = json.loads(options).index(a)
                    proc.stdin.write(f"{choice}\n")
                    proc.stdin.flush()
                    index += 1
                elif tag == "event":
                    events.append(f"Round {n} | {FACTIONS[factions[s]]} | {data}")
                elif tag == "end":
                    if int(data) != want or index != len(actions):
                        raise ValueError("incomplete replay or outcome mismatch")
                    events.append(
                        "Winner | "
                        + (
                            FACTIONS[factions[0 if want == 1 else 1]]
                            if want
                            else "draw"
                        )
                    )
        finally:
            proc.stdin.close()
        if proc.wait() or not events[-1].startswith("Winner"):
            raise RuntimeError("incomplete replay")
    return events


def review(out):
    recordings = json.loads(
        gzip.decompress((out / "logical-replays.json.gz").read_bytes())
    )
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        stage_sources(work)
        overlay(work)
        binary = work / "replayprobe"
        build_native(work, "replayprobe")
        transcript = []
        count = 0
        for key, record in recordings.items():
            split, profile = key.split("/")
            for j, result in record["seat_zero_results"].items():
                job = int(j)
                actions = [a for a in record["actions"] if a[0] == job]
                events = replay(binary, profile, record["seed"], job, actions, result)
                count += 1
                if split == "confirmation" and job in (4, 25, 44):
                    transcript += [
                        "",
                        f"{profile} | deal {record['seed'] + job // 4} | job {job}",
                        *events,
                    ]
        (out / "reviewed-matches.txt").write_text("\n".join(transcript).strip() + "\n")
        print(f"Verified {count} recorded matches for both seats.")
