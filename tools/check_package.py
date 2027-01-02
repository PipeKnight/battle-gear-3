"""Test the tools inside an unpacked player package without any game data.

A tiny made-up PlayStation 2 program is translated, compiled with the complete runner and run: headless, then twice in a
window on SDL's dummy screen, where the second start must reuse the vector programs the first one compiled. The folder's name has letters that
the old code pages of Windows cannot take."""
import argparse
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile


def fixture():
    """Store 0x5AA5 at 0x101000, send a small vector program to VIF1 and wait. From the Tourist Trophy port's check_runtime.py."""
    words = [0x3C080010, 0x34095AA5, 0xAD091000, 0x3C0B1000]
    for offset in range(0x100, 0x150, 16):
        words.extend((0x790A0000 | offset, 0x7D6A5000))
    words.extend((0x1000FFFF, 0))
    nop = (0x8000033C, 0x000002FF)
    vif = (0, 0, 0, 0x4A070000, 0x42010003, nop[1], *nop, nop[0], 0x400002FF,
           *nop, 0x1002002A, nop[1], 0x48000800, nop[1], *nop, 0x14000000, 0)
    code = struct.pack("<16I", *words).ljust(0x100, b"\0") + struct.pack("<20I", *vif)
    entry = 0x100000
    header = struct.pack("<16sHHIIIIIHHHHHH", b"\x7fELF\x01\x01\x01", 2, 8, 1, entry, 52, 0, 0, 52, 32, 1, 0, 0, 0)
    return (header + struct.pack("<8I", 1, 0x100, entry, entry, len(code), len(code), 5, 0x100)).ljust(0x100, b"\0") + code


def first_unit(work, compiler):
    """Translate and compile a made-up program of the first vector unit, as the setup does with the game's own."""
    import backend
    import build
    upper = [15 << 21 | 2 << 16 | 3 << 11 | 1 << 6 | code for code in (0x28, 0x29, 0x2A, 0x2C, 0x2D)]  # ADD, MADD, MUL, SUB, MSUB on x, y, z, w
    pairs = [(0x8000033C, word) for word in upper] + [(0x8000033C, 0x400002FF), (0x8000033C, 0x2FF)]  # the last but one ends it
    image, out = work / "vu0-test.bin", work / "vu0-test"
    image.write_bytes(b"".join(struct.pack("<2I", *pair) for pair in pairs).ljust(4096, b"\0"))
    subprocess.run([work / ("build/vurecomp" + build.EXE), "-", out, "--vu0-image", image, "0"], check=True)
    files = sorted(out.glob("*.cpp"))
    if not any("vu0_" in file.read_text() for file in files):
        raise SystemExit("The program of the first vector unit was not translated")
    include = work / ("src-" + backend.revision()[:12]) / "runtime/include"
    for file in files:
        subprocess.run([compiler, "-std=c++20", "-O2", *build.simd_flags(compiler, "auto").split(), "-I", include, "-I", out, "-c", file,
                        "-o", out / "test.o"], check=True)
    print(f"Package: a program of the first vector unit translated and compiled, {len(files)} files")


EXE = ".exe" if os.name == "nt" else ""


class Tests:
    """The engine's own tests. One that fails does not keep the others from running; finish() ends the check if any did."""

    def __init__(self, work):
        self.work, self.failed = work, []

    def run(self, name, *options, most=120, quiet=False, env=None, **settings):
        said = " ".join([name, *options, *(f"{key}={value[:24]}" for key, value in settings.items())])
        try:
            code = subprocess.run([self.work / f"build/{name}{EXE}", *options], cwd=self.work, timeout=most, stdout=subprocess.DEVNULL if quiet else None,
                                  env=dict(os.environ if env is None else env, **settings)).returncode
        except subprocess.TimeoutExpired:
            code = f"none, stopped after {most} s"
        except OSError as error:
            code = f"none, {error}"
        if code:
            self.failed.append(said)
            print(f"Package: TEST FAILED: {said}: exit {code}", flush=True)

    def finish(self):
        if self.failed:
            raise SystemExit(f"Package: {len(self.failed)} tests failed:\n  " + "\n  ".join(self.failed))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("support", type=Path, help="the support folder of an unpacked package")
    p.add_argument("--jobs", type=int, default=3)
    args = p.parse_args()
    support = args.support.resolve()
    if not (support / "runtime.zip").is_file():
        raise SystemExit("The package has no runtime.zip")
    subprocess.run([sys.executable, "-B", Path(__file__).with_name("check_artifacts.py"), support / "runtime.zip"], check=True)
    sys.path.insert(0, str(support / "tools"))
    import backend
    import desktop
    assert backend.ROOT == support
    with tempfile.TemporaryDirectory(prefix="no disc [test] \u0141 \u0418 ", dir=support.parent) as temp:
        work = Path(temp)
        (work / "game").mkdir()
        program = work / "game/TEST.ELF"
        program.write_bytes(fixture())
        subprocess.run([sys.executable, "-X", "utf8", "-B", support / "tools/build.py", "--elf", program, "--work", work, "--downloads", support.parent / "downloads",
                        "--jobs", str(args.jobs), "--simd", "auto"], check=True)
        compiler = shutil.which(os.environ.get("CXX", "clang++"))
        first_unit(work, compiler)
        env = desktop.environment(work, compiler, "software")
        env.update(PS2_PEEK="101000,4", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_SDL_RENDERER="1", PS2_VU_LIVE_DELAY_MS="300")
        (work / "vu").mkdir()
        logs = {}
        for name, frames, options in (("headless", 50, []), ("window", 2, ["--window"]), ("window again", 2, ["--window"])):
            if name == "window":
                shutil.rmtree(work / "vu")
            log = work / f"{name}.log"
            with log.open("wb") as stream:
                code = subprocess.run([work / desktop.RUNNER, program, "--ntsc", "--frames", str(frames), "--no-record", "--game-dir", work,
                                       "--quick-dir", work, *options], env=env, cwd=work, stdout=stream, stderr=subprocess.STDOUT,
                                      timeout=300).returncode
            logs[name] = log.read_text(errors="replace")
            if code or "[peek] 00101000: 00005AA5" not in logs[name] or f"stopped after {frames} frames" not in logs[name]:
                raise SystemExit(f"{name}: exit {code}\n{logs[name][-4000:]}")
        built = sum(int(n) for n in re.findall(r"\] (\d+) new vector programs compiled in ", logs["window"]))
        loaded = re.search(r"\] loaded (\d+) compiled vector programs from ", logs["window again"])
        if not built or not loaded or int(loaded[1]) != built or "new vector programs compiled" in logs["window again"]:
            raise SystemExit(f"Vector programs were not reused:\n{logs['window again'][-4000:]}")
        print(f"Package: runner built and run headless and in a window; {built} vector programs compiled once and reused")
        # The start of a player, who chooses nothing. The machines that build the packages have no graphics card, those with Windows only Microsoft's
        # Basic Render Driver: there the software renderer has to draw. The second round takes that driver all the same, to see what it does; its result is only shown.
        card = desktop.environment(work, compiler, "auto")
        card.update(PS2_PEEK="101000,4", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_NO_SDL_PICTURE="1")
        if sys.platform == "darwin":
            card["PS2_SDL_RENDERER"] = "1"  # SDL has no Metal window without a screen
        for name, extra in (("own choice", {}), *((("software adapter", {"PS2_GPU_SOFTWARE_ADAPTER": "1"}),) if os.name == "nt" else ())):
            log = work / f"{name}.log"
            try:
                with log.open("wb") as stream:
                    code = subprocess.run([work / desktop.RUNNER, program, "--ntsc", "--frames", "2", "--no-record", "--game-dir", work, "--quick-dir", work, "--window"],
                                          env=dict(card, **extra), cwd=work, stdout=stream, stderr=subprocess.STDOUT, timeout=600).returncode
            except subprocess.TimeoutExpired:
                code = "none, stopped after 600 s"
            text = log.read_text(errors="replace")
            seen = [line for line in text.splitlines() if line.startswith(("[gpu]", "[gs]", "[crash]"))]
            print(f"Package: {name}: exit {code}", *(seen if extra else [line for line in seen if "adapter" in line or " on " in line or "software renderer" in line]), sep="\n  ")
            if not extra and (code or "[peek] 00101000: 00005AA5" not in text):
                raise SystemExit(f"{name}: exit {code}\n{text[-4000:]}")
        subprocess.run(["cmake", "--build", work / "build", "-j", str(args.jobs), "--target", "ps2displaysettingstest", "ps2exitcompilerstest", "ps2secondpartstest", "ps2discbesidetest", "ps2autoscaletest", "ps2startsettingstest", "ps2wheelpagetest", "ps2squeezedarttest", "ps2fullpicturetest", "ps2tallpicturetest", "ps2padtest", "ps2fieldmotiontest", "ps2startsdltest", "ps2frameclocktest", "ps2uploadtest", "ps2vuroundtest", "ps2vucleanuptest"], check=True)
        tests = Tests(work)
        for name in ("ps2displaysettingstest", "ps2exitcompilerstest", "ps2secondpartstest", "ps2discbesidetest", "ps2autoscaletest", "ps2startsettingstest", "ps2wheelpagetest"):
            tests.run(name)
        tests.run("ps2discbesidetest", "late", most=240)  # as on a busy computer
        tests.run("ps2fieldmotiontest")
        # at these scales where there is a graphics card or a driver that stands in for one, else at 1x with the software renderer; the last line says which
        drawn = dict(env, PS2_GS="gpu", PS2_AUTO_SCALE="0", PS2_GPU_SOFTWARE_ADAPTER="1")
        for scale, art in (("1", "1"), ("2", "1"), ("3", "1"), ("2", "0")):
            tests.run("ps2squeezedarttest", most=300, env=drawn, PS2_SCALE=scale, PS2_SQUEEZED_ART=art)
        full = {"PS2_FULL_PICTURE": "1"}
        tests.run("ps2fullpicturetest", most=300, env=env, PS2_GS="cpu", **full)
        for extra in ({"PS2_GS": "cpu"}, {"PS2_SCALE": "1"}, {"PS2_SCALE": "2"}, *(({"PS2_SCALE": "3"},) if os.name != "nt" else ())):  # Windows draws very slowly without a card
            tests.run("ps2tallpicturetest", most=600, env=drawn, PS2_FULL_PICTURE_OVER="1", **full, **extra)
        tests.run("ps2tallpicturetest", most=300, env=env, PS2_GS="cpu")
        for name, most in (("ps2startsdltest", 120), ("ps2frameclocktest", 120), ("ps2uploadtest", 120), ("ps2vuroundtest", 300), ("ps2vucleanuptest", 300)):
            tests.run(name, most=most)
        stick, lines = {"PS2_PAD_PEDAL_STICK": desktop.PEDALS}, {"PS2_WHEEL_ACTIONS": desktop.wheel_lines()}
        for layout, extra in (("classic", {}), ("racing-triggers", {}), ("racing-triggers", stick), ("wheel", {}), ("wheel", stick), ("wheel", lines), ("wheel", stick | lines)):
            tests.run("ps2padtest", quiet=True, env=env, PS2_PAD_PROFILE=layout, **extra)
        listed = args.support.resolve() / "third_party/gamecontrollerdb/gamecontrollerdb.txt"  # every 8BitDo entry of the list
        tests.run("ps2padtest", most=240, quiet=True, env=env, PS2_PAD_LIST=str(listed), PS2_PAD_LIST_PLATFORM="Windows")
        tests.finish()
        print("Package: controller tests passed for the classic, racing trigger and wheel layouts, with the pedals on the right stick and this game's lines of the page Steering wheel, and for the list of controllers")


if __name__ == "__main__":
    main()
