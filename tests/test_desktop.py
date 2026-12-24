"""The player's options and the package versions. No game data."""
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import disc


class Program(unittest.TestCase):
    def test_only_the_known_program_is_accepted(self):
        with self.assertRaisesRegex(ValueError, "another version"):
            disc.known(b"\x7fELF" + bytes(100))


class Player(unittest.TestCase):
    def test_every_tool_starts_with_the_portable_python(self):
        """The portable Python for Windows does not look for modules beside a script; -I does the same here.
        --help must work without other programs and change nothing."""
        icons = [(ROOT / f"packaging/icon.{kind}").stat().st_mtime_ns for kind in ("ico", "icns")]
        packaged = subprocess.check_output([sys.executable, "-I", "-B", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import package; "
                                            "print(*package.TOOLS)", ROOT / "tools"], text=True).split()
        packaged = [Path(name).stem for name in packaged if name.endswith(".py")]
        self.assertIn("build", packaged)
        for path in sorted((ROOT / "tools").glob("*.py")):
            with self.subTest(path.stem):
                packaged = [name for name in packaged if name != path.stem]
                subprocess.run([sys.executable, "-I", "-B", path, "--help"], check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, PATH=""))
        self.assertEqual(icons, [(ROOT / f"packaging/icon.{kind}").stat().st_mtime_ns for kind in ("ico", "icns")])
        self.assertEqual(packaged, [], "packaged tools that do not exist")

    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_icons_are_complete(self):
        import icons
        ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("ico", "icns"))
        self.assertEqual([size for size, _ in icons.read_ico(ico)], list(icons.ICO))
        self.assertEqual(icons.read_icns(icns), icons.ICNS)
        self.assertLess(len(ico), icons.ICO_LIMIT, "Python could not open the Windows program as an archive; see tools/icons.py")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08")):
            with self.assertRaises(ValueError):
                icons.read_icns(damaged)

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


if __name__ == "__main__":
    unittest.main()
