"""Run a bounded boot with a fresh capture directory, no memory card and a fixed clock."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
from disc import PROGRAM  # noqa: E402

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


def compare(reference, hashes):
    """Compare the frames that both SHA-256 lists have."""
    old, new = ({name: digest for digest, name in map(str.split, lines)} for lines in (reference, hashes))
    shared = old.keys() & new.keys()
    if not shared:
        raise ValueError("No captured frame is in the reference")
    different = sorted(name for name in shared if old[name] != new[name])
    if different:
        raise ValueError(f"{len(different)} of {len(shared)} shared captures differ, first {different[0]}")
    return (f"{len(shared)} shared captures match ({len(new) - len(shared)} only in this run, "
            f"{len(old) - len(shared)} only in the reference):")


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
    parser.add_argument("--memcard", type=Path, help="card image; the run uses and keeps a copy, card.ps2")
    parser.add_argument("--trace", action="append", default=[], choices=("io", "threads", "syscalls", "iop", "iop-hle"))
    parser.add_argument("--vu", choices=("interpret", "live"), default="live")
    parser.add_argument("--build", default="build", help="folder of the runner in the work folder, such as build-avx2")
    parser.add_argument("--env", action="append", default=[], metavar="NAME=VALUE", help="extra setting for the runner")
    parser.add_argument("--gs", choices=("cpu", "vulkan"), default="cpu", help="software or graphics card")
    parser.add_argument("--draw-every", type=int, metavar="N",
                        help="long software runs: draw only around every Nth frame, use with --every N")
    parser.add_argument("--sound", action="store_true", help="save the sound chip output as chip.wav")
    parser.add_argument("--inputs", type=Path, help="replay inputs.txt of a --drive run as plain pad input")
    parser.add_argument("--drive", metavar="OPTIONS", help="run tools/drive.py with these options")
    parser.add_argument("--timeout", type=int, default=1500)
    parser.add_argument("--reference", type=Path, help="compare every capture with this SHA-256 list")
    args = parser.parse_args()
    if not 0 < args.every <= args.frames:
        parser.error("Capture at least once")
    work = args.work.resolve(strict=True)
    game = work / "game"
    vu = work / args.build.replace("build", "vu", 1)  # vector programs belong to one runner
    disc = args.disc.resolve(strict=True)
    subprocess.run([sys.executable, "-B", Path(__file__).with_name("disc.py"), disc, game], check=True)
    folder = Path(tempfile.mkdtemp(prefix="probe-", dir=work))
    print(f"Probe: {folder}", flush=True)
    command = [work / args.build / "ps2run", PROGRAM, "--disc", disc, "--ntsc", "--frames", str(args.frames),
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
        shutil.copyfile(args.memcard, folder / "card.ps2")
        command.extend(["--memcard", folder / "card.ps2"])
    if args.inputs:
        rows = [tuple(map(int, line.split())) for line in args.inputs.read_text().splitlines()]
        for (frame, buttons, stick), (end, _, _) in zip(rows, [*rows[1:], (args.frames + 1, 0, 0)]):
            command.extend(["--axis", f"{frame}:lx:{stick}:{end - frame}"])
            for bit, name in ((3, "start"), (13, "circle"), (14, "cross"), (15, "square")):
                if buttons >> bit & 1:
                    command.extend(["--press", f"{frame}:{name}:{end - frame}"])
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1")
    env.update({"PS2_GS": "cpu"} if args.gs == "cpu" else {"PS2_GS": "gpu", "PS2_GPU_BACKEND": "vulkan"})
    if args.draw_every:
        env["PS2_TEST_DRAW_EVERY"] = str(args.draw_every)
    env.update(item.split("=", 1) for item in args.env)
    if args.vu == "interpret":
        env["PS2_VU_INTERPRET"] = "1"
    else:
        vu.mkdir(exist_ok=True)
        env.update(PS2_VU_LIVE=str(vu), PS2_VU_LIVE_DRAIN="1", PS2_VU_LIVE_JOBS="2",
                   PS2_VU_CXX=shutil.which(os.environ.get("CXX", "clang++")))
    if args.sound:
        env["PS2_DUMP_AUDIO"] = str(folder / "chip.wav")
    driver = None
    if args.drive is not None:
        for name in ("commands", "replies"):
            os.mkfifo(folder / name)
        env["PS2_DRIVE"] = f"{folder / 'commands'},{folder / 'replies'}"
        driver = subprocess.Popen([sys.executable, "-B", Path(__file__).with_name("drive.py"), folder,
                                   *shlex.split(args.drive)])
    problem = ""
    with (folder / "boot.log").open("wb") as log:
        runner = subprocess.Popen(command, cwd=game, env=env, stdout=log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + args.timeout
        while runner.poll() is None:
            # Either side can wait on a pipe for ever once the other has gone.
            if driver and driver.poll():
                problem = "the test driver failed"
            elif time.monotonic() > deadline:
                problem = "timeout"
            if problem:
                runner.kill()
            time.sleep(0.2)
    code = runner.returncode
    if driver:
        try:
            driver.wait(10)
        except subprocess.TimeoutExpired:
            driver.kill()
    result, hashes = summarize(folder, args.frames)
    print(json.dumps(result), "exit", code, problem)
    if args.reference:
        try:
            print(compare(args.reference.read_text().splitlines(), hashes), args.reference.name)
        except ValueError as error:
            raise SystemExit(str(error))
    if code or problem or not result["complete"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
