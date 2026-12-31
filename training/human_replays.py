"""Inspect Terra II live replays or emit player-visible decisions as JSON Lines."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / "data/terra2-native/terra2/replays-v1"
NAMES = ("End turn", "Deploy", "Advance", "Retreat", "Attack", "Charge", "Fire",
         "Toggle overwatch", "Ability", "Move", "Recall", "Flip", "Evolve", "Clear raid", "Spatial", "Requisition", "Recover scrap")


def records(path):
    with path.open("rb") as source:
        for header in source:
            # Native GameHost frames each append. A QOS Game.replay dump is plain text.
            if header.strip().isdigit():
                size = int(header)
                data = source.read(size)
                if len(data) != size:
                    raise ValueError("truncated replay record")
            else:
                data = header
            yield data.decode().rstrip("\n")


def load(path):
    games = []
    current = None
    for line in records(path):
        parts = line.split(" ", 5)
        if parts[0] == "B":
            _, version, kind, match, base, board = parts
            if board.startswith("terra2 "):
                rules = "unversioned"
            else:
                rules, board = board.split(" ", 1)
            if version != "1" or kind not in ("new", "resume"):
                raise ValueError("unsupported replay header")
            base = int(base)
            if kind == "resume" and current and current["match"] == match and rules == current["rules"] and base >= current["base"]:
                events = current["events"]
                keep = base - current["base"]
                if keep > len(events):
                    raise ValueError("missing events before resume")
                del events[keep:]  # the player continued from this persisted checkpoint
                checkpoints = current["checkpoints"]
                for offset in list(checkpoints):
                    if offset >= keep:
                        del checkpoints[offset]
                checkpoints[keep] = board
            else:
                current = dict(match=match, rules=rules, base=base, board=board, checkpoints={}, events=[])
                games.append(current)
            continue
        if current is None:
            raise ValueError("event without starting checkpoint")
        index, tag, *fields = line.split()
        if int(index) != current["base"] + len(current["events"]) + 1:
            raise ValueError(f"nonconsecutive replay event {index}")
        if tag == "D":
            turn, choice, level, raw, human, teacher, legal, state, memory = fields
            event = dict(tag=tag, turn=int(turn), choice=int(choice), level=int(level),
                         raw=json.loads(raw), human=json.loads(human), teacher=json.loads(teacher),
                         legal=json.loads(legal), state=json.loads(state), memory=json.loads(memory))
            if event["teacher"] not in event["legal"]:
                raise ValueError("reviewer selected an unavailable action")
        elif tag == "C":
            event = dict(tag=tag, command=" ".join(fields))
        elif tag == "AMBUSH":
            previous = current["events"][-1] if current["events"] else None
            if (not previous or previous["tag"] != "A" or previous["raw"][0] != 4
                    or fields not in (["1"], ["2"])):
                raise ValueError("invalid ambush response")
            event = dict(tag=tag, choice=int(fields[0]))
        elif tag == "A":
            event = dict(tag=tag, side=int(fields[0]), raw=json.loads(fields[1]))
        elif tag == "T":
            event = dict(tag=tag, side=int(fields[0]))
        elif tag == "E":
            winner, turn, player_hq, enemy_hq = map(int, fields)
            event = dict(tag=tag, result=1 if winner == 1 else -1, turn=turn,
                         hq=[player_hq, enemy_hq])
        else:
            raise ValueError(f"unknown event {tag}")
        current["events"].append(event)
    return games


def describe(action):
    kind, param, z, c, tz, tc = action
    def slot(row, col):
        return "HQ" if row == 3 else f"{'front' if row == 1 else 'rear'} {col+1}"
    if kind in (0, 15):
        return NAMES[kind]
    if kind == 1:
        return f"Deploy hand card {param+1} to {slot(tz, tc)}"
    text = f"{NAMES[kind]} at {slot(z, c)}"
    if kind == 14:
        def spatial(row, col):
            return ("enemy " + slot(row - 2, col)) if row > 2 else slot(row, col)
        first = spatial(*divmod(param, 5))
        return f"{text}, {first}" if param == tz * 5 + tc else f"{text}, {first} to {spatial(tz, tc)}"
    if kind == 12:
        return f"{text} with trait {param}"
    return text if kind in (5, 7, 10, 11) else f"{text} to {slot(tz, tc)}"


def verify(game, engine):
    inputs, expected = [], []
    result = None
    for offset, event in enumerate(game["events"]):
        if offset in game["checkpoints"]:
            inputs.append("B " + game["checkpoints"][offset])
        tag = event["tag"]
        if tag == "T":
            inputs.append(f'T {event["side"]}')
        elif tag == "C":
            inputs.append("C " + event["command"])
        elif tag in ("D", "A"):
            side = 0 if tag == "D" else 1
            inputs.append("A " + " ".join(map(str, [side, *event["raw"]])))
            if tag == "D":
                expected.append(event["state"])
        elif tag == "AMBUSH":
            # In the live game this follows the attack declaration. The
            # playback engine resolves the whole attack in a single step.
            inputs[-1] += f' {event["choice"]}'
        elif tag == "E":
            result = [1 if event["result"] == 1 else 2, event["turn"], *event["hq"]]
    script = "\n".join([str(len(inputs)), game["board"], *inputs]) + "\n"
    run = subprocess.run([engine], input=script, text=True, stdout=subprocess.PIPE, check=True)
    actual = [json.loads(line[6:]) for line in run.stdout.splitlines() if line.startswith("state ")]
    if actual != expected:
        raise ValueError("replayed player observations differ from the recording")
    final = [list(map(int, line.split()[1:])) for line in run.stdout.splitlines() if line.startswith("final ")]
    if len(final) != 1 or (result is not None and final[0] != result):
        raise ValueError("replayed result differs from the recording")
    print(f"Verified {len(inputs)} replay steps, including {len(expected)} player decisions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT)
    cmd = parser.add_subparsers(dest="command", required=True)
    cmd.add_parser("list")
    watch = cmd.add_parser("watch")
    watch.add_argument("game", type=int, help="game number from list")
    verify_cmd = cmd.add_parser("verify", help="play saved actions through the native rules")
    verify_cmd.add_argument("game", type=int)
    verify_cmd.add_argument("--engine", type=Path, help="previously built human_playback executable")
    export = cmd.add_parser("export")
    export.add_argument("output", type=Path)
    args = parser.parse_args()
    if not args.file.is_file():
        parser.error(f"no replay journal at {args.file}")
    games = load(args.file)
    if args.command in ("watch", "verify") and not 1 <= args.game <= len(games):
        parser.error("game number out of range")
    if args.command == "export" and args.output.resolve() == args.file.resolve():
        parser.error("output would overwrite the replay")
    if args.command == "verify":
        if args.engine:
            verify(games[args.game-1], args.engine.resolve())
        else:
            root = Path(__file__).resolve().parents[1]
            with tempfile.TemporaryDirectory() as tmp:
                engine = Path(tmp)/"playback"
                subprocess.run(["fpr", "build", "training/human_playback.fpr", "-o", engine],
                               cwd=root, env=dict(os.environ, FPR_PATH=str(root/"native")), check=True)
                verify(games[args.game-1], engine)
        return
    rows = []
    for number, game in enumerate(games, 1):
        events = game["events"]
        result = events[-1]["result"] if events and events[-1]["tag"] == "E" else None
        if args.command == "list":
            print(number, {1:"win", -1:"loss", None:"unfinished"}[result],
                  sum(e["tag"] == "D" for e in events), "player choices")
        elif args.command == "watch" and args.game == number:
            for event in events:
                tag = event["tag"]
                if tag == "D":
                    print(f'Round {event["turn"]}, you: {describe(event["raw"])}')
                    if event["human"] != event["teacher"]:
                        print(f'  Level {event["level"]}: {describe(event["teacher"])}')
                elif tag == "C":
                    print("Console:", event["command"])
                elif tag == "A":
                    print("Enemy:", describe(event["raw"]))
                elif tag == "AMBUSH":
                    print("Ambush:", "fire" if event["choice"] == 1 else "hold")
                elif tag == "T":
                    print("Player turn" if event["side"] == 0 else "Enemy turn")
                else:
                    print("Victory" if result == 1 else "Defeat", "HQs", event["hq"])
        elif args.command == "export" and result is not None and all(e["tag"] != "C" for e in events):
            for e in events:
                if e["tag"] == "D":
                    header = list(map(int, game["board"].split("|")[1].split()[1:]))
                    schema = {"terra-ii-weather-v1": "terra-human-weather-v1",
                              "terra-ii-recreators-v1": "terra-human-recreators-v1",
                              "terra-ii-logistics-v1": "terra-human-logistics-v1"}.get(game["rules"], "terra-human-v1")
                    rows.append(dict(schema=schema, rules=game["rules"], game=number, result=result,
                                     difficulty=header[20], extended=header[21], first_side=header[13],
                                     **{k:v for k,v in e.items() if k not in ("tag", "raw")}))
    if args.command == "export":
        with args.output.open("w") as output:
            for row in rows:
                print(json.dumps(row, separators=(",", ":")), file=output)
        print(f"Exported {len(rows)} decisions")


if __name__ == "__main__":
    main()
