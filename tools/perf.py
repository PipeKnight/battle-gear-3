"""Time the start of a Quick Race against four rivals from a saved state, 1x and 2x, on all cores and on two of them.

Meaningful only while nothing else uses the machine, so run it alone. The input is the recorded race start
(tests/race-start.inputs) given as --press and --axis, so no driver process takes part. Every measured run comes after an
unmeasured one at the same scale, and the script fails if a measured run compiled or interpreted a vector program. Drawing is
uncapped (--limit: at the game's own speed) and goes to SDL's dummy video driver, so the figures leave out presenting to a real screen,
and SDL does not draw the picture on the processor (PS2_NO_SDL_PICTURE). Adapted from perf.py of
the Bomberman Kart project; the method comes from The Fast and the Furious.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from probe import CLOCK, PROGRAM  # noqa: E402

FIRST = 5560        # the frame of the saved state
BUDGET = 1000 / 60  # ms per frame at 60 Hz
PAUSE = 1000.0      # a longer frame means that the job was paused: the run does not count
BUTTONS = {3: "start", 4: "up", 5: "right", 6: "down", 7: "left", 8: "l2", 9: "r2", 10: "l1", 11: "r1", 12: "triangle",
           13: "circle", 14: "cross", 15: "square"}


def presses(path, end):
    """The recorded first pad as runner options."""
    rows = [tuple(map(int, line.split()[:3])) for line in path.read_text().splitlines()]
    rows = [r for r in rows if r[0] <= end]
    options, held = [], {}
    for (frame, buttons, stick), after in zip(rows, [r[0] for r in rows[1:]] + [end + 1]):
        options += ["--axis", f"{frame}:lx:{stick}:{after - frame}"]
        for bit, name in BUTTONS.items():
            if buttons >> bit & 1:
                held.setdefault(bit, frame)
            elif bit in held:
                options += ["--press", f"{held[bit]}:{name}:{frame - held.pop(bit)}"]
    for bit, frame in held.items():
        options += ["--press", f"{frame}:{BUTTONS[bit]}:{end + 1 - frame}"]
    return options


def threads(pid):
    """CPU milliseconds used so far by thread name."""
    used, tick = {}, 1000 / os.sysconf("SC_CLK_TCK")
    for stat in Path(f"/proc/{pid}/task").glob("*/stat"):
        try:
            name, rest = stat.read_text().split("(", 1)[1].rsplit(")", 1)
        except (OSError, IndexError):
            continue  # this thread has just ended
        fields = rest.split()
        used[name] = used.get(name, 0) + (int(fields[11]) + int(fields[12])) * tick
    return used


def rows_of(path):
    return path.read_text().count("\n") - 1 if path.exists() else 0


def measure(rows, skip=5):
    """rows: frame, wall ms, CPU ms, waits for window and sound, shapes, interpreted vector programs. Loading takes the first few."""
    rows = rows[skip:]
    wall = sorted(float(r[1]) for r in rows)
    cpu = sorted(float(r[2]) for r in rows)
    at = lambda values, part: values[min(len(values) - 1, int(len(values) * part))]
    slowest = wall[-max(1, len(wall) // 100):]
    return {"frames": len(wall), "average_fps": round(len(wall) * 1000 / sum(wall), 1),
            "one_percent_low_fps": round(len(slowest) * 1000 / sum(slowest), 1),
            "median_ms": at(wall, .5), "p95_ms": at(wall, .95), "p99_ms": at(wall, .99), "worst_ms": wall[-1],
            "worst_frame": int(max(rows, key=lambda r: float(r[1]))[0]), "over_budget": sum(m > BUDGET for m in wall),
            "median_cpu_ms": at(cpu, .5), "average_cpu_ms": round(sum(cpu) / len(cpu), 2),
            "interpreted_vector_calls": sum(int(r[6]) for r in rows)}


def pace(rows, skip=65):
    """The game at its own speed: how far it falls behind a steady 59.94 Hz clock. The first second settles the pace."""
    step, behind, most, late = 1001 / 60, 0.0, 0.0, 0
    wall = [float(r[1]) for r in rows[skip:]]
    for ms in wall:
        behind = max(0.0, behind + ms - step)
        most, late = max(most, behind), late + (behind > step)
    return {"frames": len(wall), "speed_percent": round(100 * step * len(wall) / sum(wall), 2), "frames_over_25_ms": sum(ms > 25 for ms in wall),
            "frames_a_step_behind": late, "most_behind_ms": round(most, 1), "worst_ms": max(wall)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("disc", type=Path)
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--state", type=Path, help="default: grid.state in the work folder, saved at frame 5560")
    parser.add_argument("--build", default="build", help="folder of the runner in the work folder, such as build-avx2")
    parser.add_argument("--runner", type=Path)
    parser.add_argument("--frames", type=int, default=1200)
    parser.add_argument("--cores", type=int, nargs="+", default=[0, 2], help="how many of the allowed cores; 0: all")
    parser.add_argument("--scales", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--profile", action="store_true", help="write perf.data in every measured run, not for speed figures")
    parser.add_argument("--limit", action="store_true", help="measured runs at the game's own speed: does it keep up?")
    parser.add_argument("--check-state", action="store_true", help="save a state at the end of the unmeasured runs")
    args = parser.parse_args()
    work = args.work.resolve()
    disc = args.disc.resolve(strict=True)
    state = (args.state or work / "grid.state").resolve(strict=True)
    runner = (args.runner or work / args.build / "ps2run").resolve(strict=True)
    out, vu = (work / args.build.replace("build", kind, 1) for kind in ("perf", "perf-vu"))
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    vu.mkdir(exist_ok=True)
    end, allowed = FIRST + args.frames, sorted(os.sched_getaffinity(0))
    inputs = presses(ROOT / "tests/race-start.inputs", end)
    results = {"allowed_cores": allowed, "load_before": os.getloadavg()}

    def run(name, scale, cores, save=False, profile=False, limited=False):
        folder = out / name
        folder.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_NO_LOG_COPY="1", PS2_GPU_BACKEND="vulkan", PS2_VU_CXX=shutil.which("clang++-18") or "clang++",
                   PS2_VU_LIVE=str(vu), PS2_VU_LIVE_DRAIN="1", PS2_SCALE=str(scale), PS2_AUTO_SCALE="0", PS2_NO_LIMIT="1",
                   PS2_FRAME_LOG="frames.txt", PS2_VU0_STATS="1", PS2_NO_SDL_PICTURE="1",
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        command = [runner, work / "game" / PROGRAM, "--disc", disc, "--ntsc", "--load-state", state,
                   "--frames", str(end), "--window", "--game-dir", folder, "--quick-dir", folder, "--no-record", "--rtc", str(CLOCK),
                   "--misses", "misses.txt", *inputs]
        if limited:
            del env["PS2_NO_LIMIT"]
        if save:
            command += ["--save-state", f"{end - 10}:{folder / 'state.bin'}"]
        if profile:
            command = ["perf", "record", "-q", "-e", "cycles:u", "-F", "997", "-g", "-o", folder / "perf.data", "--", *command]
        first = last = None
        seen, limit = 0, time.monotonic() + 400
        with (folder / "run.log").open("wb") as log:
            process = subprocess.Popen([str(c) for c in command], cwd=folder, env=env, stdout=log, stderr=subprocess.STDOUT,
                                       preexec_fn=lambda: os.sched_setaffinity(0, cores))
            while process.poll() is None:
                if time.monotonic() > limit:
                    process.kill()
                    process.wait()
                    raise RuntimeError(f"No end after 400 s: {folder / 'run.log'}")
                # The frame log arrives in blocks, so a sample counts only at the moment it has grown.
                done = rows_of(folder / "frames.txt")
                if done > max(seen, 5) and "ps2 emulation" in (used := threads(process.pid)):
                    first, last = first or (done, used), (done, used)
                seen = done
                time.sleep(0.02)
        if process.returncode:
            raise RuntimeError(f"The runner ended with {process.returncode}: {folder / 'run.log'}")
        per_frame.clear()
        if first and last[0] > first[0]:
            per_frame.update({n: round((ms - first[1].get(n, 0)) / (last[0] - first[0]), 2) for n, ms in last[1].items()
                              if ms - first[1].get(n, 0) >= last[0] - first[0] >> 3})
        text = (folder / "run.log").read_text(errors="replace")
        vu0_calls[:] = [line for line in text.splitlines() if line.startswith("[vu0] compiled")][-1:]
        misses = folder / "misses.txt"
        if f"stopped after {end} frames" not in text or "WebGPU unavailable" in text or misses.exists() and misses.stat().st_size:
            raise RuntimeError(f"Incomplete run or no GPU: {folder / 'run.log'}")
        return [line.split() for line in (folder / "frames.txt").read_text().splitlines()[1:]]

    vu0_calls = []  # the first vector unit: what the runner counted after the last full million of programs
    per_frame = {}  # CPU milliseconds per frame and thread in the last run
    known = lambda: {p.name for p in vu.iterdir()}
    for scale in args.scales:
        for attempt in range(1, 5):     # until every vector program of the scene is in the folder
            before = known()
            rows = run(f"prepare-{scale}x-{attempt}", scale, allowed, args.check_state)
            if known() == before and not sum(int(r[6]) for r in rows[5:]):
                break
        else:
            raise RuntimeError("vector programs were still being compiled in the fourth unmeasured run")
    ready = known()
    for count in args.cores:
        cores = allowed[:count] if count else allowed
        for scale in args.scales:
            name = f"{len(cores)}-cores-{scale}x"
            for attempt in range(3):
                shutil.rmtree(out / name, ignore_errors=True)
                rows = run(name, scale, cores, profile=args.profile, limited=args.limit)
                paused = max(float(r[1]) for r in rows[5:])
                if paused < PAUSE:
                    break
                print(f"{name}: paused for {paused / 1000:.0f} s, measuring again", flush=True)
            else:
                raise RuntimeError(f"{name}: paused three times")
            results[name] = (pace if args.limit else measure)(rows) | {"thread_cpu_ms": dict(sorted(per_frame.items(), key=lambda x: -x[1])), "first_unit": "".join(vu0_calls)}
            print(name, json.dumps(results[name]), flush=True)
            if known() != ready or sum(int(r[6]) for r in rows[5:]):
                raise RuntimeError(f"{name}: a vector program was compiled or interpreted while measuring")
    results["load_after"] = os.getloadavg()
    results["vector_programs"] = len(ready)
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print(f"load {results['load_before'][0]:.1f} before, {results['load_after'][0]:.1f} after; {len(ready)} files in {vu}; "
          f"per-frame figures: {out}/*/frames.txt")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"perf: {error}")
