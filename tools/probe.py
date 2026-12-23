"""Run a bounded boot with a fresh capture directory, no memory card and a fixed clock."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from disc import PROGRAM

CLOCK = 1072915200  # 1 January 2004 UTC


def summarize(folder, frames):
    log = (folder / "boot.log").read_bytes()
    stop = re.search(rb"\[ee\] stopped after (\d+) frames, (\d+) cycles: ([^\r\n]+)", log)
    hashes, pictures = [], 0
    for path in sorted(folder.glob("frame_*.ppm")):
        data = path.read_bytes()
        header = re.match(rb"P6\n(\d+) (\d+)\n255\n", data)
        if not header or len(data) - header.end() != 3 * int(header[1]) * int(header[2]):
            raise RuntimeError(f"Invalid frame: {path.name}")
        pixels = data[header.end():]
        pictures += bool(pixels) and pixels != pixels[:3] * (len(pixels) // 3)
        hashes.append(f"{hashlib.sha256(data).hexdigest()}  {path.name}\n")
    (folder / "SHA256SUMS").write_text("".join(hashes), encoding="ascii", newline="\n")
    misses = (folder / "misses.txt").read_text().split() if (folder / "misses.txt").exists() else []
    result = {"frames": int(stop[1]) if stop else None, "cycles": int(stop[2]) if stop else None,
              "stop": stop[3].decode(errors="replace") if stop else "no stop line",
              "captures": len(hashes), "non_uniform": pictures, "misses": misses}
    result["complete"] = bool(stop and result["frames"] == frames
                              and result["stop"] == "frame limit reached" and not misses)
    (folder / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    return result, hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("--work", type=Path, default=Path(__file__).resolve().parents[1] / "local")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--every", type=int, default=60)
    parser.add_argument("--press", action="append", default=[], metavar="FRAME:BUTTON:DURATION")
    parser.add_argument("--axis", action="append", default=[], metavar="SPEC")
    parser.add_argument("--load-state", type=Path)
    parser.add_argument("--save-state", metavar="FRAME:FILE")
    parser.add_argument("--memcard", type=Path, help="card image to use; changed by the game")
    parser.add_argument("--trace", action="append", default=[], choices=("io", "threads", "syscalls", "iop", "iop-hle"))
    parser.add_argument("--vu", choices=("interpret", "live"), default="interpret")
    parser.add_argument("--timeout", type=int, default=1500)
    parser.add_argument("--reference", type=Path, help="compare every capture with this SHA-256 list")
    args = parser.parse_args()
    if not 0 < args.every <= args.frames:
        parser.error("Capture at least once")
    work = args.work.resolve(strict=True)
    game = work / "game"
    disc = args.disc.resolve(strict=True)
    subprocess.run([sys.executable, "-B", Path(__file__).with_name("disc.py"), disc, game], check=True)
    folder = Path(tempfile.mkdtemp(prefix="probe-", dir=work))
    print(f"Probe: {folder}", flush=True)
    command = [work / "build/ps2run", PROGRAM, "--disc", disc, "--ntsc", "--frames", str(args.frames),
               "--frame-every", str(args.every), "--frames-dir", folder, "--misses", folder / "misses.txt",
               "--quick-dir", folder, "--no-record", "--rtc", str(CLOCK)]
    for option, values in (("--press", args.press), ("--axis", args.axis)):
        for value in values:
            command.extend([option, value])
    command.extend("--trace-" + name for name in args.trace)
    if args.load_state:
        command.extend(["--load-state", args.load_state.resolve(strict=True)])
    if args.save_state:
        command.extend(["--save-state", args.save_state])
    if args.memcard:
        command.extend(["--memcard", args.memcard.resolve()])
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env.update(PS2_GS="cpu", PS2_EE_LIVE="0")
    if args.vu == "interpret":
        env["PS2_VU_INTERPRET"] = "1"
    else:
        env.update(PS2_VU_LIVE=str(work / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_CXX=os.environ.get("CXX", "clang++"))
    timed_out = False
    with (folder / "boot.log").open("wb") as log:
        try:
            code = subprocess.run(command, cwd=game, env=env, stdout=log, stderr=subprocess.STDOUT,
                                  timeout=args.timeout).returncode
        except subprocess.TimeoutExpired:
            timed_out, code = True, None
    result, hashes = summarize(folder, args.frames)
    print(json.dumps(result), "exit", code, "TIMEOUT" if timed_out else "")
    if args.reference:
        if sorted(args.reference.read_text().splitlines()) != sorted(line.rstrip() for line in hashes):
            raise SystemExit("Captures differ from the reference")
        print(f"All {len(hashes)} captures match {args.reference.name}")
    if code or timed_out or not result["complete"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
