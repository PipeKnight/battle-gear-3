"""How long does a key press take until the picture changes? No game data.

usage: input_lag.py RUNNER [--seconds 20] [--set NAME=VALUE ...] [--fullscreen] [--pal]     Windows and Linux with X11
       input_lag.py RUNNER --all [--out FILE]       every mode one after the other, about five minutes; leave keyboard and mouse alone
       input_lag.py --elf FILE      only write the test program; tools/build.py --elf FILE makes a runner of it

A small program of our own shows a black picture, and a white one as long as Circle is held. This script presses and lets go of the real key at random
moments and watches one point of the real screen. The test program reads the pad from memory (PS2_TEST_PAD_WORD) and draws in the same frame, so
what is measured is the runtime. The runner itself writes when it saw the key, when the game took it over, when the picture was finished and when it was
handed to the screen (PS2_LAG_LOG); this script adds the moment of the press, from the same clock of the system. --screen also watches one point of the
real screen, which takes time itself (Windows: up to a refresh and more).

It leaves nothing behind but what the graphics driver keeps of any program (Windows: %LOCALAPPDATA%/D3DSCache): its files lie in a temporary folder that it deletes, it changes no setting of the system and does not move the mouse. It presses
only the K key, only while its own window is in front, and lets go of it in every case. When another window comes to the front, it ends at once."""
import argparse
import ctypes
import os
from pathlib import Path
import random
import re
import statistics
import struct
import subprocess
import sys
import tempfile
import time

WORD = 0x103000


def program():
    base, data, code = 0x102000, bytearray(), []

    def put(value):
        data.extend(struct.pack("<Q", value))
        return len(data) - 8

    def packet(colour):
        while len(data) % 16:
            data.append(0)
        at = len(data)
        regs = [(0x1A, 1), (0x4C, 10 << 16), (0x18, 0), (0x40, 639 << 16 | 447 << 48), (0x47, 0x30000), (0x4E, 1 << 32), (0x00, 6),
                (0x01, colour | 0x3F800000 << 32), (0x05, 0), (0x05, 640 << 4 | 448 << 20)]
        put(len(regs) | 1 << 15 | 1 << 60)
        put(0xE)
        for register, value in regs:
            put(value)
            put(register)
        return at, len(regs) + 1

    t = {"zero": 0, "base": 16, "a": 8, "b": 9, "c": 10, "d": 11}
    i = lambda op, rs, rt, imm: code.append(op << 26 | t[rs] << 21 | t[rt] << 16 | imm & 0xFFFF)
    LUI, ORI, LW, SW, LD, SD, BEQ, ANDI, ADDIU = 15, 13, 35, 43, 55, 63, 4, 12, 9
    black, size = packet(0x80000000)
    white, _ = packet(0x80FFFFFF)
    i(LUI, "zero", "base", base >> 16)
    i(ORI, "base", "base", base & 0xFFFF)
    for address, value in ((0x12000000, 0xFF25), (0x12000020, 0), (0x12000070, 10 << 9), (0x12000080, 636 | 50 << 12 | 3 << 23 | 2559 << 32 | 223 << 44)):
        i(LUI, "zero", "a", address >> 16)
        i(LD, "base", "b", put(value))
        i(SD, "a", "b", address & 0xFFFF)
    i(LUI, "zero", "a", 0x1000)
    i(ORI, "a", "a", 0xE000)
    i(ORI, "zero", "b", 1)
    i(SW, "a", "b", 0)  # D_CTRL: DMA on
    again = len(code)
    i(LUI, "zero", "a", 0x1200)
    i(LW, "a", "b", 0x1000)  # CSR
    i(ANDI, "b", "b", 8)  # the vertical blank has begun
    i(BEQ, "b", "zero", -3)
    code.append(0)
    i(ORI, "zero", "b", 8)
    i(SW, "a", "b", 0x1000)
    i(LUI, "zero", "c", WORD >> 16)
    i(LW, "c", "c", WORD & 0xFFFF)
    i(ADDIU, "base", "d", black)
    i(BEQ, "c", "zero", 2)
    code.append(0)
    i(ADDIU, "base", "d", white)
    i(LUI, "zero", "a", 0x1000)
    i(ORI, "a", "a", 0xA000)  # the GIF's DMA channel
    i(SW, "a", "d", 0x10)
    i(ORI, "zero", "b", size)
    i(SW, "a", "b", 0x20)
    i(ORI, "zero", "b", 0x101)
    i(SW, "a", "b", 0)
    i(BEQ, "zero", "zero", again - len(code) - 1)
    code.append(0)
    entry = 0x100000
    text = struct.pack(f"<{len(code)}I", *code).ljust(base - entry, b"\0") + data
    header = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01", 2, 8, 1, entry, 52, 0, 0, 52, 32, 1, 0, 0, 0)
    return (header + struct.pack("<8I", 1, 0x100, entry, entry, len(text), len(text), 7, 0x100)).ljust(0x100, b"\0") + text


class Lost(Exception):
    pass


ALL = [(hz + full, sets, hz, full) for full in ((), ("--fullscreen",)) for hz, choices in (
    ((), (["PS2_PAD_LATCH=early"], [], ["PS2_PRESENT_MODE=fifo"], ["PS2_PRESENT_MODE=fifo", "PS2_FRAME_LATENCY=1"], ["PS2_PRESENT_MODE=fifo", "PS2_FRAME_LATENCY=3"],
          ["PS2_PRESENT_MODE=fifo", "PS2_PICTURE_QUEUE=1"], ["PS2_PRESENT_MODE=mailbox", "PS2_FRAME_LATENCY=1"], ["PS2_PRESENT_MODE=immediate"])),
    (("--pal",), ([], ["PS2_PRESENT_MODE=fifo"], ["PS2_PRESENT_MODE=immediate"]))) for sets in choices]


class X11:
    def __init__(self):
        self.x, self.t = ctypes.CDLL("libX11.so.6"), ctypes.CDLL("libXtst.so.6")
        P, U, I, L = ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong
        self.x.XOpenDisplay.restype, self.x.XOpenDisplay.argtypes = P, [ctypes.c_char_p]
        self.x.XDefaultRootWindow.restype, self.x.XDefaultRootWindow.argtypes = L, [P]
        self.x.XGetImage.restype, self.x.XGetImage.argtypes = P, [P, L, I, I, U, U, L, I]
        self.x.XGetPixel.restype, self.x.XGetPixel.argtypes = L, [P, I, I]
        self.x.XDestroyImage.argtypes = self.x.XFlush.argtypes = [P]
        self.x.XKeysymToKeycode.argtypes, self.x.XKeysymToKeycode.restype = [P, L], ctypes.c_ubyte
        self.x.XDisplayWidth.argtypes = self.x.XDisplayHeight.argtypes = [P, I]
        self.t.XTestFakeKeyEvent.argtypes = [P, U, I, L]
        self.d = self.x.XOpenDisplay(None)
        if not self.d:
            sys.exit("No X display")
        self.root = self.x.XDefaultRootWindow(self.d)
        self.code = self.x.XKeysymToKeycode(self.d, ord("k"))
        self.at = self.x.XDisplayWidth(self.d, 0) // 2, self.x.XDisplayHeight(self.d, 0) // 2

    def key(self, down):
        self.t.XTestFakeKeyEvent(self.d, self.code, down, 0)
        self.x.XFlush(self.d)

    def in_front(self, game):
        return True

    def bright(self):
        image = self.x.XGetImage(self.d, self.root, *self.at, 1, 1, 0xFFFFFFFF, 2)
        value = self.x.XGetPixel(image, 0, 0)
        self.x.XDestroyImage(image)
        return value & 0xFF


class Windows:
    def __init__(self):
        self.u, self.g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
        self.u.SetProcessDPIAware()
        self.u.GetForegroundWindow.restype = ctypes.c_void_p
        self.u.GetDC.restype, self.g.GetPixel.argtypes = ctypes.c_void_p, [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        self.screen = self.u.GetDC(None)
        self.at = self.u.GetSystemMetrics(0) // 2, self.u.GetSystemMetrics(1) // 2

    def key(self, down):
        self.u.keybd_event(0x4B, self.u.MapVirtualKeyW(0x4B, 0), 0 if down else 2, 0)

    def in_front(self, game):
        pid = ctypes.c_ulong()
        self.u.GetWindowThreadProcessId(ctypes.c_void_p(self.u.GetForegroundWindow()), ctypes.byref(pid))
        return pid.value == game.pid

    def bright(self):
        return self.g.GetPixel(self.screen, *self.at) & 0xFF


def wait(seconds, screen, game):
    if not screen.in_front(game):
        raise Lost
    time.sleep(seconds)


def changes(log):
    """What the runner wrote so far: held, and the times of poll, latch, post and present in ms of the common clock."""
    found = re.findall(r"\[lag\] ([0-9A-F]{4}) poll (\d+) latch (\d+) post (\d+) present (\d+)", log.read_text(errors="replace"))
    return [(int(held, 16) != 0, *(int(t) / 1e6 for t in times)) for held, *times in found]


def warm_up(screen, game, log, most=45):
    """The first pictures can be slow (programs are compiled, the driver starts): press until ten answers in a row came within 100 ms."""
    end, held, rng = time.monotonic() + most, False, random.Random(5)
    while time.monotonic() < end:
        held = not held
        wait(0, screen, game)
        screen.key(held)
        time.sleep(0.12 + rng.random() * 0.05)
        last = changes(log)[-10:]
        if len(last) == 10 and all(c[4] - c[1] < 100 for c in last) and not held:
            return True
    screen.key(False)
    return False


def measure(screen, seconds, game, seed=1):
    """Presses and lets go at random moments; (held, time in ms) of each."""
    rng, sent, end = random.Random(seed), [], time.monotonic() + seconds
    while time.monotonic() < end:
        for held in (True, False):
            wait(0.12 + rng.random() * 0.05, screen, game)
            sent.append((held, time.perf_counter_ns() / 1e6))
            screen.key(held)
    time.sleep(0.5)
    return sent


def on_screen(screen, game, count=10):
    times = []
    for held in (True, False) * count:
        wait(0.2, screen, game)
        start = time.perf_counter()
        screen.key(held)
        while (screen.bright() > 24) != held and time.perf_counter() - start < 1:
            pass
        times.append(1000 * (time.perf_counter() - start))
    return statistics.median(times)


def one(screen, runner, seconds, sets, pal, full, name="", watch=False):
    label = f"{name or ' '.join(sets) or 'as built'}{', full screen' if full else ''}{', 50 Hz' if pal else ''}"
    with tempfile.TemporaryDirectory(prefix="input lag ", ignore_cleanup_errors=True) as temp:
        temp = Path(temp)
        (temp / "TEST.ELF").write_bytes(program())
        (temp / "keys.ini").write_text("circle = K\n")
        env = {**os.environ, "PS2_TEST_PAD_WORD": f"{WORD:x}", "PS2_KEYS": str(temp / "keys.ini"), "SDL_AUDIODRIVER": "dummy", "PS2_EE_LIVE": "0", "PS2_NO_LOG_COPY": "1",
               "PS2_WINDOW_TITLE": "Input lag test", "PS2_LAG_LOG": "1", **dict(s.split("=", 1) for s in sets)}
        with (temp / "log.txt").open("wb") as log:
            game = subprocess.Popen([runner, temp / "TEST.ELF", "--pal" if pal else "--ntsc", "--fullscreen" if full else "--window", "--game-dir", temp,
                                     "--quick-dir", temp, "--no-record"], env=env, cwd=temp, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
            try:
                time.sleep(4)
                for _ in range(25):
                    if screen.in_front(game):
                        break
                    time.sleep(0.2)
                steady = warm_up(screen, game, temp / "log.txt")
                sent = measure(screen, seconds, game)
                seen = f", {on_screen(screen, game):.0f} ms until the screen shows it" if watch else ""
            finally:
                screen.key(False)
                ended = game.poll()
                game.kill()
                game.wait()
        said, answers = (temp / "log.txt").read_text(errors="replace"), changes(temp / "log.txt")
    lines = [line for line in said.splitlines() if "presenting with" in line or "] cadence" in line]
    parts = []
    for i, (held, at) in enumerate(sent):
        until = sent[i + 1][1] if i + 1 < len(sent) else at + 400
        answer = next((c for c in answers if c[0] == held and at <= c[1] < until), None)
        if answer:
            parts.append([answer[4] - at, answer[1] - at, *(answer[k + 1] - answer[k] for k in (1, 2, 3))])
    if len(parts) < max(10, len(sent) * 0.8) or ended is not None:
        return False, f"{label}: {len(parts)} of {len(sent)} changes found, runner {f'ended with {ended}' if ended is not None else 'still ran'}\n{said[-3000:]}"
    total, *means = (statistics.mean(p[k] for p in parts) for k in range(5))
    q = statistics.quantiles([p[0] for p in parts], n=20)
    error = 1.96 * statistics.stdev(p[0] for p in parts) / len(parts) ** 0.5
    return True, (f"{label}: {total:.1f} ms +-{error:.1f} from the key to the present call (5 % {q[0]:.1f}, 95 % {q[18]:.1f}; {len(parts)} of {len(sent)} changes{'' if steady else ', NOT STEADY'}{seen}) = "
                  f"{means[0]:.1f} until seen + {means[1]:.1f} until the game has it + {means[2]:.1f} until its picture is finished + {means[3]:.1f} until presented | "
                  + " | ".join(line[:110] for line in lines[:1] + lines[-1:]))


def main():
    p = argparse.ArgumentParser(description=__doc__.replace("%", "%%"), formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("runner", type=Path, nargs="?")
    p.add_argument("--elf", type=Path)
    p.add_argument("--seconds", type=float, default=10)
    p.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--pal", action="store_true")
    p.add_argument("--all", action="store_true")
    p.add_argument("--screen", action="store_true")
    p.add_argument("--out", type=Path)
    p.add_argument("--name", default="")
    a = p.parse_args()
    if a.elf:
        a.elf.write_bytes(program())
    if not a.runner:
        return
    screen, runner, good, said = Windows() if os.name == "nt" else X11(), a.runner.resolve(), True, []

    def say(text):
        print(text, flush=True)
        said.append(text)
        if a.out:
            a.out.write_text("\n".join(said) + "\n", encoding="utf-8")
    try:
        for sets, pal, full in [(sets, bool(hz), bool(full)) for _, sets, hz, full in ALL] if a.all else [(a.set, a.pal, a.fullscreen)]:
            ok, text = one(screen, runner, a.seconds, sets, pal, full, a.name, a.screen)
            good &= ok
            say(text)
    except Lost:
        say("Another window came to the front: ended, nothing more is pressed.")
        good = False
    if not good:
        sys.exit(1)


if __name__ == "__main__":
    main()
