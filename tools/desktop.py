"""Build Battle Gear 3 from the player's own disc image and play it: window, controllers, memory card.

The first start (or --prepare) translates and compiles the game, then plays the start of a race unseen so that every vector program is
compiled before the player needs it. Later starts verify the files and go straight to the game."""
import argparse
from contextlib import contextmanager, suppress
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))  # an isolated Python does not add it
import backend
from build import EXE, ROOT
import disc as discs
import linux_tools
import tidy
import together
import vectors

TITLE = "Battle Gear 3"
DATA = "BATTLE_GEAR_3_DATA"
# Right stick positions of accelerator and brake, from the first that has an effect to the first with full effect (docs/STATUS.md). The
# game reads Cross and Square as on and off only. Its default key pattern, A, has analog pedals on that stick; C, D, G and H steer with it.
PEDALS = "79-49,177-207"
# The controller layouts as F1 and F6 offer them for the next start. The choice stands in keys.ini.
LAYOUTS = {"classic": "Classic", "racing-triggers": "Triggers as pedals", "wheel": "Steering wheel"}
# The lines of the page "Steering wheel": name in wheel.ini, text, and the button of the game's key pattern A, numbered from 1 (Select) to 16 (Square).
WHEEL = (("gas", "Accelerator", 15), ("brake", "Brake", 16), ("gear_up", "Gear up", 10), ("gear_down", "Gear down", 9), ("handbrake", "Handbrake", 12), ("view", "View", 1),
         ("flash", "Flash the lights", 11), ("hazard", "Hazard lights", 13), ("start", "Start, held: end race", 4), ("choose", "Menus: choose", 14), ("back", "Menus: back", 15),
         ("up", "Menus: up", 5), ("down", "Menus: down", 7), ("menu_left", "Menus: left", 8), ("menu_right", "Menus: right", 6))
PAD_LIST = ROOT / "third_party/gamecontrollerdb/gamecontrollerdb.txt"  # button layouts of controllers that SDL does not know
CARD = "BattleGear3.ps2"
LIB = ".dll" if os.name == "nt" else ".dylib" if sys.platform == "darwin" else ".so"
# From power-on without a memory card into a race against four rivals. The game asks whether to go on without one; the route answers.
ROUTES = {"prepare": 6600}
CLOCK = "1072915200"  # the time the route was recorded with, 1 January 2004
QUIET = 5  # seconds without news before the setup reports the next step that is done
RUNNER = "build/ps2run" + EXE


NEED_TOOLS = 8  # exit code for the Windows program: bring back the tools that tidy.py took away, then start me again


class ToolsGone(Exception):
    pass


class WrongDisc(ValueError):
    pass


def progress(part, text):
    """RecompLauncher shows these lines during its setup step."""
    print(f"progress {part:.2f} {text}", flush=True)


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as file:
        while block := file.read(1 << 20):
            value.update(block)
    return value.hexdigest()


class Running(RuntimeError):
    def __init__(self):
        super().__init__("The game is already running. Close it before you start it again.")


def grab(handle):
    """Lock an open file; False if another program holds it. The system gives the lock back when that program ends, however it ends."""
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def held(path):
    """Whether another program has locked this file."""
    try:
        with path.open("r+b") as handle:
            return not grab(handle)
    except FileNotFoundError:
        return False
    except PermissionError:  # Windows, for the file beside the memory card: the game shares it with nobody
        return True


@contextmanager
def locked(folder, data):
    """One setup at a time; a second start waits for the first, but not for a game."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "setup.lock").open("a+b") as handle:
        start, said = time.monotonic(), False
        while not grab(handle):
            if held(data / "game.lock"):
                raise Running
            if not said and time.monotonic() - start > 2:
                said = True
                print("Another start is still at work; waiting for it to end", flush=True)
            if os.name == "nt" and time.monotonic() - start > 1800:
                raise RuntimeError("Another setup is still running")
            time.sleep(0.5)
        yield


@contextmanager
def playing(data, card):
    """Marks this data folder as in use. A second game would get no memory card, so nothing played there could be saved.
    The refusal and the look at the lock beside the card come from the TOCA Race Driver projects (8f30352)."""
    with (data / "game.lock").open("a+b") as handle:
        for _ in range(10):  # another start may just be looking
            if grab(handle):
                break
            time.sleep(0.1)
        else:
            raise Running
        if card and held(Path(f"{card}.lock")):  # a game whose start program was ended
            raise Running
        yield


class Log:
    """What the setup prints also goes to a file: a launcher may show only that it failed."""
    def __init__(self, path):
        self.path, self.screen = path, sys.stdout

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("w", encoding="utf-8", errors="replace")
        self.file.write(f"{TITLE} {version()}, setup, {time.strftime('%Y-%m-%d %H:%M:%S')}\n{system()}\n")
        sys.stdout = self
        return self

    def write(self, text):
        self.file.write(text)
        self.file.flush()
        return self.screen.write(text)

    def flush(self):
        self.screen.flush()

    def __exit__(self, kind, error, trace):
        sys.stdout = self.screen
        if isinstance(error, ToolsGone):
            self.file.close()
            self.path.unlink()  # nothing failed; the setup begins once more
            return
        if error:
            self.file.write(f"Error: {error}\n")
        self.file.close()
        if error:
            print(f"Setup log: {self.path}", flush=True)


def version():
    file = ROOT / "VERSION"
    return file.read_text().strip() if file.is_file() else "source"


def system():
    """The system, processor count and memory, for the setup log. Nothing that names the player."""
    try:
        name = re.search(r'^PRETTY_NAME="?([^"\n]*)', Path("/etc/os-release").read_text(), re.M)[1]
    except (OSError, TypeError):
        name = platform.platform()
    free = available_memory()
    return f"{name}, {platform.machine()}, {os.cpu_count()} processors" + (f", {free >> 20} MB of memory free" if free else "")


def available_memory():
    try:
        return int(re.search(r"^MemAvailable:\s*(\d+) kB", Path("/proc/meminfo").read_text(), re.M)[1]) << 10
    except (OSError, TypeError):
        return None


def compile_jobs():
    """Six at most. The largest compiler process seen took 350 MB, so each gets 512 MB of the free memory."""
    free = available_memory()
    return max(1, min(6, os.cpu_count() or 1, free // (512 << 20) if free else 6))


def installed(slot):
    try:
        receipt = json.loads((slot / "ready.json").read_text())
        return RUNNER in receipt and all(digest(slot / name) == value for name, value in receipt.items())
    except (OSError, ValueError, AttributeError):
        return False


def environment(slot, compiler, api="auto"):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}
    env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(slot / "vu"), PS2_VU_LIVE_DRAIN="1", PS2_VU_CXX=str(compiler),
               PS2_WHEEL_FFB="off", PS2_WINDOW_TITLE=TITLE, PS2_NO_LOG_COPY="1",
               PS2_FIELD_LINES="1", PS2_FIELD_MOTION="2",  # the game splits its text over two fields and moves in both; see docs/STATUS.md
               PS2_SQUEEZED_ART="1")  # and above 1x each field gets the whole text
    if api == "software":
        env["PS2_GS"] = "cpu"
    elif api != "auto":
        env["PS2_GPU_BACKEND"] = api
    return env


def watch(command, env, stream, look, timeout=3600):
    """together.run() that calls look() once a second while the program runs. It gives up only after `timeout` seconds in which neither the log grew nor
    look() returned something new. How long the program takes in all does not matter: a slow computer may need hours (found in my Tourist Trophy port)."""
    with together.started(command, env=env, stdout=stream, stderr=subprocess.STDOUT) as part:
        seen, since = None, time.monotonic()
        while True:
            try:
                status = part.wait(1)
                break
            except subprocess.TimeoutExpired:
                now = look(), os.fstat(stream.fileno()).st_size
                if now != seen:
                    seen, since = now, time.monotonic()
                elif time.monotonic() - since > timeout:
                    raise
    if status:
        raise subprocess.CalledProcessError(status, command[0])


def programs_made(vu, text, known):
    """Vector programs finished so far: those of the finished libraries, which the log names, and those in the files compiled for the next one.
    known keeps what was counted: each file is opened once only, because Windows cannot delete a file that somebody reads."""
    made = sum(int(n) for n in re.findall(r" new vector programs compiled in [\d.]+ s \((\d+) with", text))
    for file in vu.glob("work-*/src/vu1_*.o"):
        try:
            if file not in known:
                known[file] = file.with_suffix(".cpp").read_text(errors="replace").count("(Vu0Regs &r, std::uint8_t *mem) {\n")
            made += known[file]
        except OSError:  # the library is finished and its folder just goes away
            pass
    return made


def picture_reached(folder):
    """How far an unseen race is: the number of the last picture that the game wrote. The ones before it are deleted."""
    done = sorted((int(re.sub(r"\D", "", file.stem)), file) for file in folder.glob("*.ppm"))
    for _, file in done[:-1]:  # the last one can still be open
        with suppress(OSError):
            file.unlink()
    return done[-1][0] if done else 0


def warm(slot, command, compiler, program, jobs=2):
    """Compile the vector programs. The software renderer draws only now and then, so no graphics card is needed."""
    (slot / "vu").mkdir(exist_ok=True)
    env = environment(slot, compiler, "software")
    env.update(PS2_TEST_DRAW_EVERY="1000", PS2_VU_LIVE_PRIORITY="normal", PS2_VU_LIVE_JOBS=str(jobs), PS2_VU_LIVE_CHUNK=str(16 * jobs))
    asked = programs = shown = total = reached = 0
    known, news = {}, time.monotonic()
    for part, name, frames in ((0.75, "prepare", ROUTES["prepare"]), (0.98, "reload", 1)):
        progress(part, "Checking the vector programs" if name == "reload" else "Preparing the vector programs")
        presses = []
        if name in ROUTES:
            for line in (ROOT / f"tests/{name}.route").read_text().splitlines():
                if line.split("#")[0].strip():
                    presses += ["--press", line.split("#")[0].strip()]
        with tempfile.TemporaryDirectory(dir=slot) as temp:
            env.pop("PS2_VU_PREPARE", None)
            if name == "prepare":  # the race starts only some of the programs
                folder = Path(temp) / "programs"
                folder.mkdir()
                for total, (file, memory) in enumerate(vectors.images(program), 1):
                    (folder / file).write_bytes(memory)
                env["PS2_VU_PREPARE"] = str(folder)
            log = slot / f"warm-{name}.log"

            def look():  # minutes pass here on a slow computer; without a sign of life they look like a hang. Returns how far the run is, for watch()
                nonlocal shown, reached, news
                if name not in ROUTES:
                    return None
                made = max(shown, min(programs_made(slot / "vu", log.read_text(errors="replace"), known), total))  # a library is uncounted for a moment
                picture = max(reached, picture_reached(Path(temp)))
                if made > shown:
                    text = f"Preparing the vector programs, {made} of {total}"
                elif picture > reached and time.monotonic() - news >= QUIET:  # the race goes on when all programs are ready
                    text = f"Playing the start of a race unseen, picture {picture} of {frames}"
                else:
                    return made, picture
                shown, reached, news = made, picture, time.monotonic()
                progress(0.75 + 0.11 * made / max(total, 1) + 0.11 * picture / frames, text)
                return made, picture
            with log.open("wb") as stream:
                watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt",
                       "--rtc", CLOCK, "--frames", str(frames), *(["--frames-dir", temp, "--frame-every", "100"] if name in ROUTES else []), *presses], env, stream, look)
            missed = (Path(temp) / "misses.txt").exists()
        text = log.read_text(errors="replace")
        if missed or f"stopped after {frames} frames" not in text or "frame limit reached" not in text:
            raise RuntimeError(f"The game stopped early while preparing; see {log}")
        if "did not finish compiling" in text or "building failed" in text:
            raise RuntimeError(f"A vector program could not be compiled; see {log}")
        for places, made in re.findall(r"\] (\d+) new vector programs compiled in [\d.]+ s \((\d+) with", text):
            asked += int(places)
            programs += int(made)
    loaded = re.search(r"\] loaded (\d+) compiled vector programs from ", text)
    if not programs or not loaded or int(loaded[1]) != programs:
        raise RuntimeError(f"{programs} vector programs were compiled, but the next start loaded {loaded[1] if loaded else 'none'}")
    left = f"; {asked - programs} places left out, because the generator compiles no program there" if asked > programs else ""
    print(f"{programs} vector programs ready{left}", flush=True)


@contextlib.contextmanager
def scratch(folder):
    """A folder for the time being. What cannot be deleted at once stays. tempfile does this only since Python 3.10, and Apple's tools bring 3.9."""
    place = tempfile.mkdtemp(dir=folder)
    try:
        yield place
    finally:
        shutil.rmtree(place, ignore_errors=True)


def starts(slot, command, compiler):
    """Whether the built game runs at all: one picture with the software renderer."""
    log = slot / "warm-start.log"
    try:
        with scratch(slot) as temp, log.open("wb") as stream:
            watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--frames", "1"],
                  environment(slot, compiler, "software"), stream, lambda: None, timeout=600)
    except (OSError, subprocess.SubprocessError):
        return False
    return "stopped after 1 frames" in log.read_text(errors="replace")


def warm_or_say(slot, command, compiler, program, jobs=2):
    """A slow or busy computer may not finish the vector programs. The game compiles what is missing while it runs, so the setup goes on and says so.
    Only a game that does not start at all stops it. What was finished stays: a library gets its name when it is complete."""
    try:
        warm(slot, command, compiler, program, jobs)
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        if not starts(slot, command, compiler):
            raise
        why = "nothing moved any more" if isinstance(error, subprocess.TimeoutExpired) else error
        print(f"The vector programs were not all prepared: {why}. The game compiles the rest while you play and can stutter then", flush=True)


def warm_card(slot, command, compiler, api="auto"):
    """Let the graphics driver compile the game's shaders now. Otherwise it does so at the first start, behind a black window. The driver keeps them
    for later starts, if it has a cache; NVIDIA's on Linux keeps them apart by DISPLAY, so the environment stays as it is. Never a reason to fail."""
    progress(0.99, "Preparing the graphics card")
    env = environment(slot, compiler, api)
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PS2_NO_SDL_PICTURE="1")  # no window, but the card draws
    if sys.platform == "darwin":
        env["PS2_SDL_RENDERER"] = "1"  # SDL has no Metal window without a screen; the card's programs are made all the same
    log = slot / "warm-card.log"
    try:
        with scratch(slot) as temp, log.open("wb") as stream:
            watch([*command, "--game-dir", temp, "--quick-dir", temp, "--no-record", "--misses", Path(temp) / "misses.txt", "--window",
                   "--frames", "2"], env, stream, lambda: None, timeout=180)
        text = log.read_text(errors="replace")
        if "using the software renderer" in text:
            print(f"No graphics card with {'Metal' if sys.platform == 'darwin' else 'Direct3D 12 or Vulkan' if os.name == 'nt' else 'Vulkan'} could be used. The processor will draw the picture, which is too slow to play", flush=True)
            return
        ready = "stopped after 2 frames" in text and re.search(r"^\[gpu\] .* on (Vulkan|Direct3D 12|Metal)$", text, re.M) and "FAILED" not in text
    except (OSError, subprocess.SubprocessError):
        ready = False
    print("Graphics card ready" if ready else f"The graphics card was not prepared, so the first start can take longer; see {log}", flush=True)


def runner_command(slot, program, image):
    return [str(slot / RUNNER), str(slot / "game" / program), "--disc", str(image), "--ntsc"]


def clean(args, slot, command, compiler):
    """Once for every finished setup. The game is ready already and stays so, whatever happens here."""
    note = slot / "tidied.txt"
    if note.exists():
        return
    print("Deleting what only the setup needed", flush=True)
    for old in slot.glob("tmp*"):  # an earlier clean-up was ended by force; whoever comes here holds the lock, so nobody uses them
        shutil.rmtree(old, ignore_errors=True)
    gone = tidy.build_files(slot, backend.revision(), lambda: starts(slot, command, compiler))
    if not gone:
        print("The files of the build stay, because the game did not start without them", flush=True)
    portable = args.data_dir / "cache/portable"
    if os.name == "nt" and Path(compiler).resolve().is_relative_to(portable):  # the tools of the start program, not a compiler of the system
        tidy.tools(portable, args.setup_dir / "downloads")
    try:
        note.write_text("done\n" if gone else "the files of the build are needed\n")
    except OSError:
        pass  # a full disk; the next start tries again


def slot_for(base, elf):
    """The folder of the build that belongs to this game, this version and this compiler; None without a compiler."""
    compiler = shutil.which(os.environ.get("CXX", "clang++"))
    if not compiler:
        return None, None
    key = hashlib.sha256(elf)
    key.update(backend.revision().encode())
    said = subprocess.check_output([compiler, "--version"], stdin=subprocess.DEVNULL)
    # without the lines that name the compiler's own folder: moved together with it, a finished build stays valid
    key.update(b"\n".join(line.strip() for line in said.splitlines() if not line.startswith((b"InstalledDir:", b"Configuration file:"))))
    for name in ("build.py", "desktop.py", "disc.py", "entries.txt", "linux_tools.py", "translate.py", "vectors.py", "vu0.py"):
        key.update((ROOT / "tools" / name).read_bytes())
    return base / key.hexdigest()[:20], compiler


def compiling(lines):
    """The output of tools/build.py, with Ninja's count of its steps as progress: once for each hundredth, and every finished step after some seconds without news."""
    shown, translated, news = 0.0, False, time.monotonic()
    for line in lines:
        step = re.match(r"\[([1-9]\d*)/(\d+)\] ", line)
        if not step:
            translated |= line.startswith("Reusing verified translation") or "unsupported instructions" in line
            if not re.match(r"\[0/\d+\] ", line):
                print(line, end="", flush=True)
            continue
        done, late = int(step[1]) / int(step[2]), time.monotonic() - news >= QUIET
        if translated and (done >= shown + 0.01 or late):
            shown = max(shown, done)
            progress(0.05 + 0.68 * shown, f"Compiling the game, {step[1]} of {step[2]}")
        elif late:
            progress(0.04, f"Building the translator, {step[1]} of {step[2]}")
        else:
            continue
        news = time.monotonic()


def setup(args):
    base = args.setup_dir
    try:
        source = discs.Disc(args.disc)
        elf, version_, _ = discs.recognize(source)
        discs.known(elf, version_)
    except ValueError as error:
        raise WrongDisc(error)
    if sys.platform == "linux":
        linux_tools.use(base)
    slot, compiler = slot_for(base, elf)
    program, image = discs.PROGRAM, args.disc
    if slot and installed(slot):
        print("Using the verified build", flush=True)
        if not args.direct:
            clean(args, slot, runner_command(slot, program, image), compiler)
        return slot, program, image, compiler
    if args.direct:
        raise RuntimeError("The game is not prepared yet, or its files changed; run --prepare")
    if os.environ.get("BATTLE_GEAR_3_TOOLS") == "tidied":
        raise ToolsGone
    if sys.platform == "linux":
        linux_tools.provide(base, lambda part, text: progress(0.01 + 0.02 * part, text))
        slot, compiler = slot_for(base, elf)
    elif missing := [name for name, tool in (("Clang (clang++)", compiler), ("CMake", shutil.which("cmake")), ("Ninja", shutil.which("ninja"))) if not tool]:
        raise RuntimeError(f"This system lacks {', '.join(missing)}. The setup needs them to compile the game; the README says how to install them")
    progress(0.03, f"Reading {TITLE} {discs.SERIAL}")
    (slot / "ready.json").unlink(missing_ok=True)
    (slot / "tidied.txt").unlink(missing_ok=True)
    for rest in ("spare", "spent"):
        shutil.rmtree(slot / rest, ignore_errors=True)
    progress(0.04, "Translating the game")
    with together.started([sys.executable, "-X", "utf8", "-B", ROOT / "tools/build.py", "--disc", image, "--work", slot, "--downloads", base / "downloads",
                           "--jobs", str(args.jobs), "--simd", args.cpu], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as build:
        compiling(build.stdout)
        build.wait()  # its output ends a moment before it does; leaving the block then would end it by force
    if build.returncode:
        raise RuntimeError("The game could not be built; the messages above say why")
    if (slot / "vu").exists():
        shutil.rmtree(slot / "vu")  # may hold a half-written library from an interrupted setup
    warm_or_say(slot, runner_command(slot, program, image), compiler, elf, args.jobs)
    if args.api != "software":
        warm_card(slot, runner_command(slot, program, image), compiler, args.api)
    files = [slot / RUNNER, slot / "game" / program, *(slot / "build").glob("*.dll"), *(slot / "vu").glob("*" + LIB)]
    part = slot / "ready.part"
    part.write_text(json.dumps({f.relative_to(slot).as_posix(): digest(f) for f in files}, indent=2))
    part.replace(slot / "ready.json")
    for old in base.glob("*/ready.json"):  # an update leaves the former build unused
        if old.parent != slot and re.fullmatch("[0-9a-f]{20}", old.parent.name):
            shutil.rmtree(old.parent, ignore_errors=True)
    clean(args, slot, runner_command(slot, program, image), compiler)
    return slot, program, image, compiler


def wheel_lines():
    """WHEEL in the form of the engine, see host/wheel.hpp."""
    return ";".join(f"{word}|{name}|{button}|" for word, name, button in WHEEL)


def choose_layout(args):
    """Settles args.controls and returns the line for the game's menu. --controls wins; then the start window; then keys.ini, where F1 and F6 write their choice."""
    keys, line = args.data_dir / "keys.ini", rb"(?im)^([ \t]*start_controls[ \t]*=[ \t]*)([^\s#;]*)"
    text = keys.read_bytes() if keys.is_file() else b""
    found = [word.lower().decode("ascii", "replace") for _, word in re.findall(line, text)]
    stored = found[-1] if found and found[-1] in LAYOUTS else None  # as in the game the last line of a name counts
    if args.window_controls and found and stored != args.window_controls:  # chosen later than what stands there
        keys.write_bytes(re.sub(line, lambda m: m[1] + args.window_controls.encode(), text))
    following, fixed = args.window_controls or stored or "classic", args.controls is not None
    args.controls = args.controls or following
    return "|".join(["start_controls", "Controller layout", *(f"{word}={name}" for word, name in LAYOUTS.items()), f"@used={args.controls}", f"@next={following}", *(["@fixed"] if fixed else [])])


def play(args, slot, program, image, compiler):
    data = args.data_dir
    (data / "logs").mkdir(parents=True, exist_ok=True)
    env = environment(slot, compiler, args.api)
    layouts = choose_layout(args)
    env.update(PS2_START_SETTINGS=layouts, PS2_WHEEL_ACTIONS=wheel_lines())
    env.update(PS2_KEYS=str(data / "keys.ini"), PS2_PAD_PROFILE=args.controls, PS2_PAD_PEDAL_STICK=PEDALS, PS2_PAD_LIST=str(PAD_LIST),
               PS2_PAD_EMPTY="0")  # this game does not pause for a lost controller, so it need not see an empty port; see docs/STATUS.md
    if args.size:
        env["PS2_WINDOW_SIZE"] = args.size
    if args.presentation == "sdl":
        env["PS2_SDL_RENDERER"] = "1"
    if args.vsync:
        env.update(PS2_PRESENT_MODE="fifo" if args.vsync == "on" else "immediate", SDL_RENDER_VSYNC="1" if args.vsync == "on" else "0")
    if args.scale == "low-spec":
        env.update(PS2_AUTO_SCALE="0", PS2_SCALE="1", PS2_NO_VU_THREAD="1", PS2_HW_CHECK_THREADS="0", PS2_VU_LIVE_JOBS="1")
    elif args.scale:
        env.update(PS2_SCALE="2" if args.scale == "auto" else args.scale, PS2_AUTO_SCALE="1" if args.scale == "auto" else "0")
    elif args.api != "software":
        env["PS2_AUTO_SCALE"] = "default"  # the F1 menu's choice; Auto for a player who has made none, because moving things have half the lines at 1x
    if os.environ.get("PS2_DISC_BESIDE") in ("0", "1"):
        env["PS2_DISC_BESIDE"] = os.environ["PS2_DISC_BESIDE"]  # 0: read the disc image on the game's own thread again
    command = [*runner_command(slot, program, image), "--game-dir", str(data), "--quick-dir", str(data),
               "--fullscreen" if args.fullscreen else "--window"]
    if not args.no_card:
        command += ["--memcard", str(data / CARD)]
    if args.frames:
        command += ["--frames", str(args.frames), "--no-record"]
    log = data / "logs" / (time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}.log")
    print(f"Session log: {log}", flush=True)
    with playing(data, None if args.no_card else data / CARD), log.open("wb") as stream:
        code = subprocess.run(command, env=env, cwd=data, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT).returncode
    if code:
        raise RuntimeError(f"The game ended with an error ({code}); see {log}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--disc", type=Path, required=True, help="your disc image (.iso)")
    p.add_argument("--data-dir", type=Path, default=Path(os.environ.get(DATA, ROOT / "local/player")), help="memory card, keys, quick saves, logs")
    p.add_argument("--setup-dir", type=Path, help="the compiled game; default: cache/setup in the data folder")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--inspect-disc", action="store_true", help="only check the disc image")
    mode.add_argument("--prepare", action="store_true", help="set the game up without starting it")
    mode.add_argument("--direct", action="store_true", help="start a prepared game; never build")
    p.add_argument("--jobs", type=int, default=compile_jobs(), help="compile jobs at the same time")
    p.add_argument("--cpu", choices=("auto", "avx2", "sse4.1", "sse2"), default="auto")
    p.add_argument("--api", choices=("auto", "vulkan", "dx12", "software"), default="auto")
    p.add_argument("--presentation", choices=("standard", "sdl"), default="standard")
    p.add_argument("--controls", choices=tuple(LAYOUTS), help="default: the choice in the F1 menu, at first classic")
    p.add_argument("--window-controls", choices=tuple(LAYOUTS), help=argparse.SUPPRESS)  # from the start window; F1 and F6 may still change it
    p.add_argument("--scale", choices=("auto", "1", "2", "3", "4", "low-spec"), help="default: the choice in the F1 menu, at first auto")
    p.add_argument("--size", metavar="WIDTHxHEIGHT")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--vsync", choices=("on", "off"))
    p.add_argument("--no-card", action="store_true")
    p.add_argument("--frames", type=int, help="stop after this many frames")
    args = p.parse_args()
    size = re.fullmatch(r"(\d{3,4})x(\d{3,4})", args.size) if args.size else None
    if args.size and not (size and 320 <= int(size[1]) <= 7680 and 240 <= int(size[2]) <= 4320):
        p.error("--size takes a window size such as 1280x960")
    if args.jobs < 1 or (args.frames is not None and args.frames < 1):
        p.error("--jobs and --frames take positive numbers")
    args.disc = args.disc.resolve(strict=True)
    if args.inspect_disc:
        discs.known(*discs.recognize(discs.Disc(args.disc))[:2])
        print(discs.SERIAL)
        return
    args.data_dir = args.data_dir.resolve()
    args.setup_dir = (args.setup_dir or args.data_dir / "cache/setup").resolve()
    if os.name != "nt" and DATA in os.environ and "--data-dir" not in sys.argv:  # on Windows the start program has said it
        print(f"The game's files are in {args.data_dir}", flush=True)
    with locked(args.setup_dir, args.data_dir):
        if args.direct:
            ready = setup(args)
        else:
            with Log(args.data_dir / "logs" / time.strftime("setup-%Y%m%d-%H%M%S.log")):
                ready = setup(args)
        together.let_go()
        if not args.prepare:
            play(args, *ready)


if __name__ == "__main__":
    try:
        main()
    except ToolsGone:
        sys.exit(NEED_TOOLS)
    except WrongDisc as error:
        if "--prepare" in sys.argv:
            print(f"wrong-input game {error}", flush=True)
        sys.exit(f"{TITLE}: Error: {error}")
    except Running as error:
        print(f"{TITLE}: {error}", file=sys.stderr)
        sys.exit(3)  # both start programs know this number
    except (RuntimeError, ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit(f"{TITLE}: Error: {error}")
