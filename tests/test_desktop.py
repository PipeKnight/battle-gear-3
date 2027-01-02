"""The player's options and the package versions. No game data."""
import argparse
import ast
import contextlib
import io
import json
import os
import re
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import tidy
import disc


@contextlib.contextmanager
def unusable_input():
    """Windows: the standard input is a number that cannot be copied, as a program that has closed its console leaves it. Error 50 if this process
    has a handle of a kind that Windows refuses to copy, otherwise error 6 with a number that belongs to nothing."""
    import _winapi
    import ctypes
    from ctypes import wintypes
    kernel, me, name = ctypes.WinDLL("kernel32"), _winapi.GetCurrentProcess(), wintypes.DWORD(-10)
    kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE

    def refusal(handle):
        try:
            _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, True, _winapi.DUPLICATE_SAME_ACCESS))
        except OSError as error:
            return error.winerror
    handle = next((h for h in range(4, 4000, 4) if refusal(h) == 50), 0x7FFFFFF0)
    before = kernel.GetStdHandle(name)
    kernel.SetStdHandle(name, handle)
    try:
        yield refusal(handle)
    finally:
        kernel.SetStdHandle(name, before)


class Input(unittest.TestCase):
    # Both tests and the input above come from the Kaido Battle 2 project (4139e38).
    @unittest.skipUnless(os.name == "nt", "only Windows copies the input for a new program")
    def test_an_unusable_input_stops_neither_the_setup_nor_the_game(self):
        import build
        import together
        import translate
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/TEST.ELF").write_bytes(b"made up")
            (slot / "made_up.py").write_text("print('translated')")
            args = argparse.Namespace(data_dir=slot / "data", api="auto", controls="classic", window_controls=None, size=None, presentation="standard", vsync=None,
                                      scale=None, fullscreen=False, no_card=True, frames=None)
            game = [sys.executable, "-I", "-c", "print('the game runs')"]

            def play():
                with mock.patch.object(desktop, "runner_command", return_value=game):
                    desktop.play(args, slot, "TEST.ELF", "disc.iso", sys.executable)
                self.assertIn("the game runs", next((args.data_dir / "logs").iterdir()).read_text())

            def part():
                with (slot / "part.log").open("wb") as log:
                    together.run(game, stdout=log)
            for name, start in (("version of the compiler", lambda: desktop.slot_for(slot, b"made up")), ("start of the game", play),
                                ("part of the setup", part), ("choice of the processor", lambda: build.simd_flags(sys.executable, "auto")),
                                ("translation", lambda: translate.translate(sys.executable, slot / "made_up.py", slot / "out"))):
                with self.subTest(name), mock.patch.dict(os.environ, CXX=sys.executable), contextlib.redirect_stdout(io.StringIO()):
                    with unusable_input() as code:
                        self.assertIn(code, (6, 50))
                        start()

    def test_the_layout_follows_the_last_choice(self):
        with tempfile.TemporaryDirectory() as temp:
            keys = Path(temp) / "keys.ini"

            def start(controls=None, window=None):
                args = argparse.Namespace(data_dir=Path(temp), controls=controls, window_controls=window)
                said = desktop.choose_layout(args).split("|")
                self.assertEqual(said[:5], ["start_controls", "Controller layout", "classic=Classic", "racing-triggers=Triggers as pedals", "wheel=Steering wheel"])
                return args.controls, said[5:]
            self.assertEqual(start(), ("classic", ["@used=classic", "@next=classic"]))
            self.assertEqual(start(window="wheel"), ("wheel", ["@used=wheel", "@next=wheel"]))
            self.assertFalse(keys.exists())
            keys.write_bytes(b"cross = Return\r\nstart_controls = wheel\r\n")  # as F6 in the game writes it
            self.assertEqual(start(), ("wheel", ["@used=wheel", "@next=wheel"]))
            self.assertEqual(start("classic"), ("classic", ["@used=classic", "@next=wheel", "@fixed"]))
            self.assertEqual(start(window="racing-triggers")[0], "racing-triggers")  # the start window came later
            self.assertEqual(keys.read_bytes(), b"cross = Return\r\nstart_controls = racing-triggers\r\n")
            self.assertEqual(start()[0], "racing-triggers")
            keys.write_bytes(b"start_controls = skates\n")
            self.assertEqual(start()[0], "classic")

    def test_auto_is_only_the_resolution_of_who_chose_none(self):
        code = "import os; e = os.environ.get; print('scale', e('PS2_SCALE'), e('PS2_AUTO_SCALE'), e('PS2_PAD_PROFILE'), e('PS2_START_SETTINGS')[:14])"
        for scale, api, said in ((None, "auto", "None default"), (None, "vulkan", "None default"), (None, "software", "None None"), ("auto", "auto", "2 1"), ("1", "auto", "1 0"),
                                 ("3", "auto", "3 0"), ("low-spec", "auto", "1 0")):
            with self.subTest(scale=scale, api=api), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()), \
                    mock.patch.object(desktop, "runner_command", return_value=[sys.executable, "-I", "-c", code]):
                args = argparse.Namespace(data_dir=Path(temp) / "data", api=api, controls=None, window_controls="wheel", size=None, presentation="standard", vsync=None,
                                          scale=scale, fullscreen=False, no_card=True, frames=None)
                desktop.play(args, Path(temp), "TEST.ELF", "disc.iso", sys.executable)
                self.assertIn(f"scale {said} wheel start_controls", next((args.data_dir / "logs").iterdir()).read_text())

    def test_the_wheels_lines_are_in_the_form_of_the_engine(self):
        names, labels, buttons = zip(*desktop.WHEEL)
        self.assertEqual((names[:2], buttons[:2]), (("gas", "brake"), (15, 16)))
        self.assertEqual(len(set(names)), len(names))
        self.assertTrue(all(len(label) <= 21 and not set("|;") & set(label) for label in labels))
        self.assertTrue(all(1 <= button <= 16 for button in buttons))

    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("game/generated/a.cpp", "game/translation.json", "game/vu0.bin", "build/vurecomp", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLPM_654.34")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_finished_setup_is_cleaned_once_and_asks_for_the_tools_only_to_compile(self):
        """setup() with a made-up build: ready at once, cleaned once, and only a changed game needs the tools. From my Racing Battle port (de23fa7)."""
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            temp = Path(temp).resolve()
            slot = temp / "setup/slot"
            (slot / "build").mkdir(parents=True)
            (slot / desktop.RUNNER).write_text("game")
            (slot / "build/build.ninja").write_text("old")
            (slot / "tmplz5xp7ww").mkdir()  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "ready.json").write_text(json.dumps({desktop.RUNNER: desktop.digest(slot / desktop.RUNNER)}))
            args = argparse.Namespace(disc=temp / "disc.iso", data_dir=temp, setup_dir=temp / "setup", direct=False, jobs=1, cpu="auto", api="software")
            with mock.patch.object(desktop, "slot_for", lambda *a: (slot, sys.executable)), mock.patch.object(desktop.discs, "Disc"), mock.patch.object(desktop.discs, "known"), \
                    mock.patch.object(desktop.discs, "recognize", return_value=(b"made up", "1.02", "NTSC")), mock.patch.object(desktop.linux_tools, "use"), \
                    mock.patch.object(desktop, "starts", return_value=True) as starts, mock.patch.dict(os.environ, {"BATTLE_GEAR_3_TOOLS": "tidied"}):
                desktop.setup(args)
                self.assertFalse((slot / "build/build.ninja").exists())
                self.assertEqual(list(slot.glob("tmp*")), [])
                desktop.setup(args)
                self.assertEqual(starts.call_count, 1)
                (slot / desktop.RUNNER).write_text("changed")
                with self.assertRaises(desktop.ToolsGone), desktop.Log(temp / "logs/setup-1.log"):
                    desktop.setup(args)
                self.assertFalse((temp / "logs/setup-1.log").exists())
                args.direct = True
                self.assertRaisesRegex(RuntimeError, "run --prepare", desktop.setup, args)
            self.assertEqual(said.getvalue().count("Deleting what only the setup needed"), 1)

    def test_a_finished_build_moves_with_its_compiler(self):
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_every_start_with_its_output_elsewhere_names_its_input(self):
        import package
        for name in package.TOOLS:
            if not name.endswith(".py"):
                continue
            for call in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess":
                    options = {option.arg for option in call.keywords}
                    if call.func.attr == "check_output" or options & {"stdout", "stderr", "capture_output"}:
                        self.assertTrue(options & {"stdin", "input"}, f"{name}, line {call.lineno}")


class Program(unittest.TestCase):
    def test_only_the_known_program_is_accepted(self):
        with self.assertRaisesRegex(ValueError, "another version.*found SLPM-65434, version 9.99, program [0-9a-f]{12}, 104 bytes"):
            disc.known(b"\x7fELF" + bytes(100), "9.99")


class Sources(unittest.TestCase):
    def test_patches_say_which_files_are_new(self):
        """git apply, as the build uses it, refuses a new file that a section with a git header calls an old one. The program "patch" does not, so a try with it proves nothing."""
        for name in (ROOT / "patches/order.txt").read_text().splitlines():
            old, git = "", False
            for line in (ROOT / "patches" / name).read_text(encoding="utf-8").splitlines():
                if line.startswith("diff "):
                    git = line.startswith("diff --git ")
                elif line.startswith("--- "):
                    old = line.split()[1]
                elif git and line.startswith("@@ -0,0 "):
                    self.assertEqual(old, "/dev/null", name)

    def test_every_file_that_the_workflow_names_is_in_git(self):
        named = set()
        for file in (ROOT / ".github/workflows").glob("*.yml"):
            named |= set(re.findall(r"(?<![\w./\\-])(?:(?:tests|tools|packaging|patches|docs)/[\w./-]*\.\w+|recomplauncher\.json|LICENSE)\b", file.read_text(encoding="utf-8")))
        self.assertTrue({"tools/package.py", "recomplauncher.json"} <= named)
        try:
            known = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not a checkout")
        self.assertEqual(sorted(named - set(known)), [])

    def test_the_tests_for_windows_find_every_name_they_use(self):
        """They run on Windows only, so a missing name would show there first. Each is loaded here, and what it takes from this project's modules has to be there."""
        files = sorted((ROOT / "tests").glob("windows_*.py"))
        self.assertGreater(len(files), 2)
        code = "import runpy,sys"
        if os.name != "nt":  # stand-ins for what only Windows has; subprocess has to be loaded before them
            code += ",ctypes,subprocess;from unittest import mock;ctypes.WinDLL=ctypes.windll=mock.MagicMock();ctypes.WINFUNCTYPE=ctypes.CFUNCTYPE;sys.modules['msvcrt']=mock.MagicMock()"
        code += ";runpy.run_path(sys.argv[1],run_name='loaded')"
        own = {path.stem for folder in ("tests", "tools") for path in (ROOT / folder).glob("*.py")}
        for path in files:
            with self.subTest(path.name), mock.patch.object(sys, "path", [str(ROOT / "tests"), str(ROOT / "tools"), *sys.path]):
                done = subprocess.run([sys.executable, "-B", "-c", code, path], env=dict(os.environ, SystemRoot=os.environ.get("SystemRoot", "C:/Windows")), stdin=subprocess.DEVNULL, capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr[-600:])
                tree = ast.parse(path.read_text(encoding="utf-8"))
                taken = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names} & own
                for node in ast.walk(tree):
                    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in taken:
                        self.assertTrue(hasattr(__import__(node.value.id), node.attr), f"line {node.lineno}: {node.value.id}.{node.attr}")
                    if isinstance(node, ast.ImportFrom) and node.module in own:
                        for alias in node.names:
                            self.assertTrue(hasattr(__import__(node.module), alias.name), f"line {node.lineno}: {node.module}.{alias.name}")

    def test_a_package_is_compared_with_what_it_was_made_from(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one", Path(temp) / "two"
            for folder in (one, two):
                (folder / "usr/share").mkdir(parents=True)
                for name in ("AppRun", "usr/share/a.txt", "usr/share/b.txt"):
                    (folder / name).write_text(name)
                if os.name != "nt":  # Windows asks for a special right to make a link
                    (folder / "link").symlink_to("usr/share/a.txt")
            self.assertEqual(package.different(one, two), [])
            (one / "usr/share/b.txt").write_text("other")
            (two / "usr/more").write_text("")
            expected = ["usr/more", "usr/share/b.txt"]
            if os.name != "nt":
                (one / "link").unlink()
                (one / "link").write_text("AppRun")  # a file in the place of a link
                (two / "AppRun").chmod(0o755)
                expected = ["AppRun", "link", *expected]
            self.assertEqual(package.different(one, two), expected)


class PlayersPython(unittest.TestCase):
    def test_nothing_is_newer_than_python_3_9(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "tests/player_python.py")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_the_folder_for_the_time_being_goes_away(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError), desktop.scratch(temp) as place:
                (Path(place) / "misses.txt").write_text("x")
                raise ValueError
            self.assertEqual(os.listdir(temp), [])
            with desktop.scratch(temp) as place:
                shutil.rmtree(place)  # already gone: no error either


class Player(unittest.TestCase):
    def test_vector_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        # A stand-in for the runner: it fails in every long run and passes the short one, or fails there too.
        for short, passes in (("print('[ee] stopped after 1 frames, 1 cycles: frame limit reached')", True), ("raise SystemExit(1)", False)):
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", f"import sys\nif sys.argv[sys.argv.index('--frames') + 1] == '1': {short}\nelse: raise SystemExit(1)"]
                if passes:
                    desktop.warm_or_say(Path(temp), command, "clang++", b"")
                    self.assertIn("were not all prepared", said.getvalue())
                else:
                    with self.assertRaises(subprocess.CalledProcessError):
                        desktop.warm_or_say(Path(temp), command, "clang++", b"")

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        """The runner names the places it was asked for and, in brackets, the programs made: the generator leaves some places to the interpreter."""
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  "print('[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu' if n == '1' else "
                  "'[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\\n"
                  "[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in'); "
                  "print(f'[ps2run] stopped after {n} frames: frame limit reached')")
        for loaded, right in ((24, True), (26, False), (22, False)):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", runner % loaded]
                if right:
                    desktop.warm(Path(temp), command, "clang++", b"")
                    self.assertIn("24 vector programs ready; 2 places left out", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, f"24 vector programs were compiled, but the next start loaded {loaded}"):
                        desktop.warm(Path(temp), command, "clang++", b"")

    def test_the_setup_shows_how_many_vector_programs_are_done(self):
        """A stand-in for the runner compiles two files, makes a library of them and goes on with the next one."""
        runner = """if True:
            import pathlib, shutil, sys, time
            work = pathlib.Path(sys.argv[1]) / "vu/work-1/src"
            if sys.argv[sys.argv.index("--frames") + 1] == "1":
                print("[vu-live +0.0s] loaded 5 compiled vector programs from 2 files in vu")
                print("[ee] stopped after 1 frames, 5 cycles: frame limit reached")
                raise SystemExit
            def make(name, programs):
                (work / f"vu1_{name}.cpp").write_text("void vu1_x(Vu0Regs &r, std::uint8_t *mem) {\\n}\\n" * programs)
                (work / f"vu1_{name}.o").write_text("")
                time.sleep(2.2)
            work.mkdir(parents=True)
            make("000", 2)
            make("001", 1)
            shutil.rmtree(work.parent)
            print("[vu-live +9.1s] 4 new vector programs compiled in 9.0 s (3 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in", flush=True)
            work.mkdir(parents=True)
            make("000", 2)
            shutil.rmtree(work.parent)  # for a moment nothing says that these two are done
            pictures = pathlib.Path(sys.argv[sys.argv.index("--frames-dir") + 1])
            (pictures / "frame_00050.ppm").write_text("")
            time.sleep(2.2)
            print("[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in", flush=True)
            for number in (100, 200, 6500):
                (pictures / f"frame_{number:06d}.ppm").write_text("")
                if number != 100:
                    time.sleep(2.2)
            print(f"[ee] stopped after {sys.argv[sys.argv.index('--frames') + 1]} frames, 5 cycles: frame limit reached")
            """
        images = [(f"0_{n:04X}.bin", b"") for n in range(6)]
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch("vectors.images", return_value=images), mock.patch.object(desktop, "QUIET", 0):
            desktop.warm(Path(temp), [sys.executable, "-c", runner, temp], "clang++", b"")
        self.assertEqual(re.findall(r"progress ([\d.]+) Preparing the vector programs, (\d of \d)", said.getvalue()), [("0.79", "2 of 6"), ("0.81", "3 of 6"), ("0.84", "5 of 6")])
        self.assertEqual(re.findall(r"progress ([\d.]+) Playing the start of a race unseen, picture (\d+ of \d+)", said.getvalue()), [("0.84", "50 of 6600"), ("0.84", "200 of 6600"), ("0.95", "6500 of 6600")])
        self.assertIn("5 vector programs ready; 1 places left out", said.getvalue())

    def test_the_setup_says_which_steps_of_the_compiler_are_done(self):
        lines = ["[1/40] a\n", "[2/40] b\n", "900 units, 0 unsupported instructions\n", "[0/1] Re-running CMake...\n", "[1/1000] c\n", "[10/1000] d\n", "[11/1000] e\n", "[12/1000] f\n"]
        clock = iter((0, 1, 7, 7, 8, 9, 9, 10, 15, 15))  # start; every step looks once and once more when it is reported
        with contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(desktop.time, "monotonic", lambda: next(clock)):
            desktop.compiling(lines)
        self.assertEqual(said.getvalue().splitlines(), ["progress 0.04 Building the translator, 2 of 40", "900 units, 0 unsupported instructions",
                                                        "progress 0.06 Compiling the game, 10 of 1000", "progress 0.06 Compiling the game, 12 of 1000"])

    def test_an_unseen_run_that_never_ends_is_stopped(self):
        with tempfile.TemporaryDirectory() as temp, (Path(temp) / "log").open("wb") as log:
            start = time.monotonic()
            with self.assertRaises(subprocess.TimeoutExpired):
                desktop.watch([sys.executable, "-c", "import time; time.sleep(60)"], None, log, lambda: None, timeout=1)
            self.assertLess(time.monotonic() - start, 20)

    def test_pictures_count_as_progress(self):
        """A slow computer needs more than two hours for the unseen race and is not stopped; a race that stands still is, an hour after its last picture.
        The runner and the clock are made up. The log says nothing meanwhile, as when all vector programs are there already."""
        for last in (6600, 1000):
            clock = [0.0]

            class Runner:
                def __init__(self, command, log):
                    self.command, self.log, self.returncode, self.asked = [str(c) for c in command], log, None, 0

                def option(self, name):
                    return self.command[self.command.index(name) + 1]

                def poll(self):
                    return self.returncode

                def wait(self, timeout):
                    frames = int(self.option("--frames"))
                    if frames > 1:
                        clock[0] += 55.5  # two looks for each picture
                        self.asked += 1
                        number = self.asked // 2 * 100
                        if number <= last and not self.asked % 2:
                            (Path(self.option("--frames-dir")) / f"frame_{number:06d}.ppm").write_text("")
                        if number < frames:
                            raise subprocess.TimeoutExpired(self.command, timeout)
                    self.log.write(b"[vu-live +9.1s] 5 new vector programs compiled in 9.0 s (5 with jump targets), switched in\n" if frames > 1 else
                                   b"[vu-live +0.0s] loaded 5 compiled vector programs from 2 files in vu\n")
                    self.log.write(f"[ee] stopped after {frames} frames, 5 cycles: frame limit reached\n".encode())
                    self.log.flush()
                    self.returncode = 0
                    return 0

            @contextlib.contextmanager
            def started(command, stdout, **options):
                yield Runner(command, stdout)

            with self.subTest(last), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, \
                    mock.patch("vectors.images", return_value=[("0_0000.bin", b"")]), mock.patch.object(desktop.together, "started", started), \
                    mock.patch.object(desktop.time, "monotonic", lambda: clock[0]):
                if last == 6600:
                    desktop.warm(Path(temp), ["runner"], "clang++", b"")
                    self.assertIn("5 vector programs ready", said.getvalue())
                    self.assertGreater(clock[0], 7300)
                else:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        desktop.warm(Path(temp), ["runner"], "clang++", b"")
                    self.assertTrue(3600 < clock[0] - 1110 < 3720, clock[0])

    def test_lines_in_the_log_count_as_progress(self):
        with tempfile.TemporaryDirectory() as temp, (Path(temp) / "log").open("wb") as log:
            desktop.watch([sys.executable, "-c", "import time\nfor n in range(7): print(n, flush=True); time.sleep(1)"], None, log, lambda: None, timeout=4)

    def test_every_tool_starts_with_the_portable_python(self):
        """The portable Python for Windows does not look for modules beside a script; -I does the same here.
        -S leaves out added packages, which players do not have. --help must work without them and without other programs."""
        packaged = subprocess.check_output([sys.executable, "-I", "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import package; "
                                            "print(*package.TOOLS)", ROOT / "tools"], text=True).split()
        packaged = [Path(name).stem for name in packaged if name.endswith(".py")]
        self.assertIn("build", packaged)
        for path in sorted((ROOT / "tools").glob("*.py")):
            with self.subTest(path.stem):
                packaged = [name for name in packaged if name != path.stem]
                subprocess.run([sys.executable, "-I", "-S", "-B", path, "--help"], check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, PATH=""))
        self.assertEqual(packaged, [], "packaged tools that do not exist")

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and "Error: a reason" in text and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_the_setup_says_whether_a_graphics_card_can_be_used(self):
        adapter, end = "[gpu] A card (driver 1) on Vulkan", "[ps2run] stopped after 2 frames"
        cases = (([adapter, end], "Graphics card ready"), ([adapter], "was not prepared"), ([adapter, "[gpu] a draw program FAILED", end], "was not prepared"),
                 (["[gs] WebGPU unavailable, using the software renderer", end], "too slow to play"))
        for lines, answer in cases:
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as out:
                desktop.warm_card(Path(temp), [sys.executable, "-c", f"print({chr(10).join(lines)!r})"], "clang++")
            self.assertIn(answer, out.getvalue())

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    @unittest.skipUnless(os.name == "nt", "Linux and macOS end only the parts of the setup")
    def test_an_editor_opened_after_a_setup_stays_open(self):
        for free in (False, True):
            code = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\ntogether.run([sys.executable,'-c','pass'])\n"
                    + "together.let_go()\n" * free + "print(subprocess.Popen([sys.executable,'-c','import time;time.sleep(4);print(1)']).pid,flush=True)")
            with self.subTest(free=free):  # the editor writes a line when nobody ends it
                said = subprocess.run([sys.executable, "-c", code], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout.split()
                self.assertEqual(said[1:], ["1"] if free else [])

    def test_a_part_that_ends_by_the_broken_pipe_leaves_nothing_either(self):
        part = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=subprocess.DEVNULL)\n"
                "while True: print('line',flush=True);time.sleep(0.01)")  # as Ninja with a compiler of its own process group
        setup = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                 f"with together.started([sys.executable,'-c',{part!r}],stdout=subprocess.PIPE) as p:\n for line in p.stdout: print('up',flush=True)")
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()
            start = time.monotonic()
            process.stderr.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)

    def test_a_second_start_is_refused_while_the_game_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            setup, data = Path(temp) / "setup", Path(temp)
            code = (f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({str(setup)!r}),pathlib.Path({temp!r})):\n"
                    f" with desktop.playing(pathlib.Path({temp!r}),None): print('up',flush=True);sys.stdin.read()")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as game:
                self.assertEqual(game.stdout.readline().strip(), b"up")
                start = time.monotonic()
                with self.assertRaises(desktop.Running), desktop.locked(setup, data):
                    pass
                with self.assertRaises(desktop.Running), desktop.locked(Path(temp) / "other", data), desktop.playing(data, None):
                    pass
                self.assertLess(time.monotonic() - start, 10)
                game.kill()  # a crash leaves both files behind, but no lock
                game.wait()
            self.assertTrue((data / "game.lock").exists())
            with desktop.locked(setup, data), desktop.playing(data, data / desktop.CARD):
                pass

    def test_a_second_start_waits_for_a_setup(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            code = (f"import sys,time;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({temp!r}),pathlib.Path({temp!r})):\n"
                    " print('up',flush=True);time.sleep(4)")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as other:
                self.assertEqual(other.stdout.readline().strip(), b"up")
                with desktop.locked(Path(temp), Path(temp)):
                    pass
            self.assertEqual(said.getvalue(), "Another start is still at work; waiting for it to end\n")

    def test_a_game_without_its_start_program_still_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            data, card = Path(temp), Path(temp) / desktop.CARD
            lock = Path(f"{card}.lock")
            if os.name == "nt":  # as the runtime does
                import ctypes
                kernel = ctypes.WinDLL("kernel32")
                kernel.CreateFileW.restype, kernel.CloseHandle.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
                game = kernel.CreateFileW(str(lock), 0xC0000000, 0, None, 4, 0x04000080, None)
                self.assertNotIn(game, (None, ctypes.c_void_p(-1).value))
                close = lambda: kernel.CloseHandle(game)
            else:
                game = lock.open("w")
                self.assertTrue(desktop.grab(game))
                close = game.close
            try:
                with self.assertRaises(desktop.Running), desktop.playing(data, card):
                    pass
                with desktop.playing(data, None):  # such a start needs no card
                    pass
            finally:
                close()
            with desktop.playing(data, card):
                pass

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        # "game" is true only while a start with these arguments shows no window of our own first, nor a console on Windows
        self.assertEqual(profile["start"]["opens"], "game")
        self.assertIn("--direct", profile["start"]["args"])
        self.assertIn('bool quiet = args.Contains("--direct") &&', (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_every_choice_of_the_start_window_is_an_option(self):
        """From my WRC II Extreme port."""
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,)]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 5)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            nothing = "--window-controls classic" if '"controls"' in setting else ""  # said, so that it can undo what F6 in the game chose
            self.assertEqual([options for _, options in choices].count(nothing), 1, setting)
            self.assertEqual(choices[0][1], nothing, "the first choice is the one of a new player")
            for name, options in choices:
                with mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *options.split()]), contextlib.redirect_stderr(io.StringIO()) as said:
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_the_package_takes_sources_and_misses_no_include(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            (source / "runtime").mkdir()
            (source / "tests").mkdir()
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("README.md", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""),
                                  ("runtime/NOTICE", ""), ("runtime/notes.txt", ""), ("tests/check.py", "")):
                (source / name).write_text(content)
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source)]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/NOTICE", "runtime/a.cpp", "runtime/b.h"])
            self.assertFalse(any(map(package.wanted, ("tests/check.py", "runtime/../a.cpp", "other/a.cpp", "a.cpp"))))
            (source / "runtime/c.hpp").write_text('#include "table.tab"\n')
            (source / "runtime/table.tab").write_text("")
            with self.assertRaisesRegex(RuntimeError, "runtime/table.tab"):
                package.runtime_files(source)

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)


class PackageTests(unittest.TestCase):
    """tools/check_package.py runs all of the engine's tests, also after one that failed, and fails at the end."""

    def test_all_run_and_the_failures_are_named(self):
        import check_package
        codes = {"one": 0, "two": 3, "three": 0, "four": None, "five": 0}
        ran = []

        def stand_in(command, *, timeout, env, **_):
            name = Path(command[0]).name.removesuffix(check_package.EXE)
            ran.append((name, env.get("PS2_SCALE"), command[1:]))
            if codes[name] is None:
                raise subprocess.TimeoutExpired(command, timeout)
            return argparse.Namespace(returncode=codes[name])
        with mock.patch.object(check_package.subprocess, "run", stand_in), contextlib.redirect_stdout(io.StringIO()) as said:
            tests = check_package.Tests(Path("work"))
            for name in codes:
                tests.run(name, "late", env={"A": "1"}, PS2_SCALE="2")
            with self.assertRaises(SystemExit) as end:
                tests.finish()
        self.assertEqual(ran, [(name, "2", ["late"]) for name in codes])
        self.assertIn("2 tests failed:\n  two late PS2_SCALE=2\n  four late PS2_SCALE=2", str(end.exception))
        self.assertIn("two late PS2_SCALE=2: exit 3", said.getvalue())
        check_package.Tests(Path("work")).finish()  # nothing failed: nothing happens

if __name__ == "__main__":
    unittest.main()
