"""Test driver beside the game: reads car positions, answers with ordinary pad input (see patches/test-driver.patch).

The PS2_DRIVE hook and the follow-the-leader method come from the Enthusia project. The input is also written to
inputs.txt, so that probe.py --inputs replays the same run without this program.
"""
import argparse
import json
import math
from pathlib import Path
import struct

# SLPM_654.34 v1.02: x, y, z in metres, pitch, heading; the player is car 0. Direction is (sin, cos) of the heading.
CARS, STRIDE, COUNT = 0x271878, 0x90, 5
BUTTONS = {"none": 0, "start": 1 << 3, "up": 1 << 4, "right": 1 << 5, "down": 1 << 6, "left": 1 << 7,
           "circle": 1 << 13, "cross": 1 << 14, "square": 1 << 15}


class Link:
    """One exchange per video frame over two named pipes."""

    def __init__(self, folder):
        self.commands = open(folder / "commands", "wb", 0)
        self.replies = open(folder / "replies", "rb")

    def frame(self):
        header = self.replies.read(8)
        return struct.unpack("<Q", header)[0] if len(header) == 8 else None

    def read(self, address, size):
        self.commands.write(b"R" + struct.pack("<II", address, size))
        data = self.replies.read(size)
        if len(data) != size:
            raise EOFError("The game stopped during a memory read")
        return data

    def pressure(self, button, value):
        """Hold a button part of the way in the next pad."""
        self.commands.write(b"P" + struct.pack("<BB", button.bit_length() - 1, value))

    def pad(self, buttons, stick):
        self.commands.write(b"G" + struct.pack("<HBB", buttons, stick, 0))


class Pilot:
    """Follow the path that a rival has driven, slowing to a share of its speed in corners."""

    def __init__(self, leader, pace, top, state=None):
        self.leader, self.pace, self.top = leader, pace, top
        self.s = state or {"trail": [], "speed": [], "last": None, "at": 0, "yaw": None, "slow": 0,
                           "back": 0, "test": 0, "sign": 0}

    def step(self, cars):
        s = self.s
        (x, _, z, _, yaw), rival = cars[0], cars[self.leader or 0]
        me, lead = (x, z), (rival[0], rival[2])
        if s["last"] is None:
            s["last"], s["yaw"] = [me, lead], yaw
            if self.leader:
                s["trail"], s["speed"] = [me], [99.0]
        v = math.dist(me, s["last"][0]) * 60
        lead_speed = math.dist(lead, s["last"][1]) * 60
        s["last"] = [me, lead]
        turn, s["yaw"] = math.remainder(yaw - s["yaw"], math.tau), yaw
        trail, speed = s["trail"], s["speed"]
        if self.leader and math.dist(trail[-1], lead) > 1:
            trail.append(lead)
            s["moving"] = s.get("moving") or lead_speed > 25  # the standing start is no corner
            speed.append(lead_speed if s["moving"] else 99.0)
        if not s["sign"]:  # find out once which way the stick turns the car
            if v > 8:
                s["test"] += 1
            if s["test"] == 1:
                s["from"] = yaw
            if s["test"] < 40:
                return BUTTONS["cross"], 160 if s["test"] else 128, v, 0.0
            s["sign"] = int(math.copysign(1, math.remainder(yaw - s["from"], math.tau)))
        window = range(max(0, s["at"] - 5), min(len(trail), s["at"] + 60))
        s["at"] = at = min(window, key=lambda i: math.dist(trail[i], me))
        offset = math.dist(trail[at], me)
        if not self.leader and (offset > 60 or at > 0.97 * len(trail) and v < 2):  # past the finish: hands off
            s["parked"] = s.get("parked", 0) + 1
            if s["parked"] > 60:
                return 0, 128, v, offset
        ahead, look = at, 7 + 0.38 * v
        while ahead < len(trail) - 1 and math.dist(trail[ahead], me) < look:
            ahead += 1
        dx, dz = trail[ahead][0] - x, trail[ahead][1] - z
        error = math.remainder(math.atan2(dx, dz) - yaw, math.tau) if math.hypot(dx, dz) > 1 else 0.0
        limit, gone = self.top, 0.0
        for i in range(at, len(trail) - 1):
            limit = min(limit, math.sqrt((self.pace * speed[i]) ** 2 + 2 * 7 * max(0.0, gone - 4)))
            gone += math.dist(trail[i], trail[i + 1])
            if gone > 200:
                break
        limit = max(limit, 6.0)
        if s["back"]:  # against a wall: reverse out with opposite lock
            s["back"] -= 1
            return BUTTONS["square"], 128 - int(110 * s["sign"] * math.copysign(1, error)), v, offset
        s["slow"] = s["slow"] + 1 if v < 2 and at > 5 else 0
        if s["slow"] > 120:
            s["slow"], s["back"] = 0, 120
        steer = max(-1.0, min(1.0, 1.7 * error - 6.0 * turn))
        stick = max(0, min(255, int(128 + 127 * s["sign"] * steer)))
        buttons = (BUTTONS["square"] if v > limit + 1.5 else
                   BUTTONS["cross"] if v < limit and (abs(steer) < 0.5 or v < 12) else 0)
        return buttons, stick, v, offset


def registration(path):
    """Presses from the main menu through Main Race registration, as {frame: buttons}. Never log or print these."""
    keys = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    values = dict(line.split("=", 1) for line in path.read_text().split())
    codes = values["ID"], values["PASSWORD"]
    if any(len(code) != 8 or set(code) - set(keys) for code in codes):
        raise SystemExit("The code file needs ID= and PASSWORD= with 8 letters or digits each")
    plan = {}

    def enter(frame, text, step=20):
        row = column = 0
        for target in [divmod(keys.index(key), 10) for key in text] + [(3, 9)]:  # the last one is END
            moves = ["down" if target[0] > row else "up"] * abs(target[0] - row)
            moves += ["right" if target[1] > column else "left"] * abs(target[1] - column)
            for button in [*moves, "circle"]:
                plan[frame] = BUTTONS[button]
                frame += step
            row, column = target

    for frame, button in ((3000, "down"), (3180, "circle"), (3360, "circle"), (3540, "circle"), (4400, "down"),
                          (4520, "circle"), (4760, "circle"), (4980, "down"), (5100, "circle"), (7760, "down"),
                          (7880, "circle"), (10540, "down"), (10660, "circle")):
        plan[frame] = BUTTONS[button]
    enter(3660, "0", 40)
    enter(5260, codes[0])
    enter(8040, codes[1])
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--dump", metavar="FIRST:STEP:COUNT", help="save guest RAM at these frames")
    parser.add_argument("--pedals", action="append", default=[], metavar="FRAME:THROTTLE:BRAKE",
                        help="from this frame on hold Cross and Square at pressures from 0 to 255; path.txt gets them and the speed in m/s")
    parser.add_argument("--hold", action="append", default=[], metavar="FRAME:BUTTON:STICK",
                        help="fixed input from this frame on")
    parser.add_argument("--follow", type=int, metavar="CAR", help="drive along the path of this rival, 1 to 4")
    parser.add_argument("--path", type=Path, help="drive along the path in this pilot.json of an earlier run")
    parser.add_argument("--pace", type=float, default=0.85, help="share of the rival's speed in corners")
    parser.add_argument("--top", type=float, default=50, help="speed limit, m/s")
    parser.add_argument("--until", type=int, help="stop following at this frame")
    parser.add_argument("--tap", action="append", default=[], metavar="FRAME:BUTTON", help="press for 8 frames")
    parser.add_argument("--save", type=int, help="write pilot.json at this frame")
    parser.add_argument("--resume", type=Path, help="pilot.json that belongs to the loaded state")
    parser.add_argument("--register", type=Path, help="type the entry codes from this private file")
    args = parser.parse_args()
    plan = registration(args.register) if args.register else {}
    state = json.loads((args.resume or args.path).read_text()) if args.resume or args.path else None
    if args.path and not args.resume:
        state.update(last=None, at=0, slow=0, parked=0, back=0, test=0, sign=0)
    pilot = (args.follow or args.path) and Pilot(args.follow, args.pace, args.top, state)
    taps = [(int(f), BUTTONS[b]) for f, b in (item.split(":") for item in args.tap)]
    first, step, count = map(int, args.dump.split(":")) if args.dump else (0, 1, 0)
    holds = sorted((int(f), BUTTONS[b], int(s)) for f, b, s in (item.split(":") for item in args.hold))
    pedals = sorted(tuple(map(int, item.split(":"))) for item in args.pedals)
    link = Link(args.folder)
    held = last = None
    with open(args.folder / "inputs.txt", "w") as inputs, open(args.folder / "drive.txt", "w") as log, \
            open(args.folder / "path.txt", "w") as path:
        while (frame := link.frame()) is not None:
            if frame >= first and (frame - first) % step == 0 and (frame - first) // step < count:
                (args.folder / f"ram_{frame:05d}.bin").write_bytes(link.read(0, 32 << 20))
            now = 0, 128
            for start, buttons, stick in holds:
                if frame >= start:
                    now = buttons, stick
            if pilot and not (args.until and frame >= args.until):
                data = link.read(CARS, STRIDE * COUNT)
                cars = [struct.unpack_from("<5f", data, STRIDE * car) for car in range(COUNT)]
                *now, v, offset = pilot.step(cars)
                now = tuple(now)
                path.write(f"{frame} {cars[0][0]:.3f} {cars[0][1]:.3f} {cars[0][2]:.3f} {cars[0][3]:.4f}\n")
                if frame % 60 == 0:
                    log.write(f"{frame} pos {cars[0][0]:.0f},{cars[0][1]:.0f},{cars[0][2]:.0f} km/h {v * 3.6:.0f} "
                              f"off {offset:.1f} stick {now[1]} buttons {now[0]:04x} "
                              f"trail {pilot.s['at']}/{len(pilot.s['trail'])} sign {pilot.s['sign']}\n")
                    log.flush()
                if frame == args.save:
                    (args.folder / "pilot.json").write_text(json.dumps(pilot.s))
            for start, buttons in taps:
                if start <= frame < start + 8:
                    now = now[0] | buttons, now[1]
            for start in range(frame - 7, frame + 1):
                now = now[0] | plan.get(start, 0), now[1]
            if pedals:
                place = struct.unpack("<3f", link.read(CARS, 12))
                throttle, brake = next(((t, b) for f, t, b in reversed(pedals) if frame >= f), (0, 0))
                path.write(f"{frame} {throttle} {brake} {math.dist(place, last or place) * 60:.3f}\n")
                last = place
                for button, value in ((BUTTONS["cross"], throttle), (BUTTONS["square"], brake)):
                    if value:
                        now = now[0] | button, now[1]
                        link.pressure(button, value)
            link.pad(*now)
            if now != held and not plan:
                held = now
                inputs.write(f"{frame} {now[0]} {now[1]}\n")
    if pilot:
        (args.folder / "pilot.json").write_text(json.dumps(pilot.s))


if __name__ == "__main__":
    main()
