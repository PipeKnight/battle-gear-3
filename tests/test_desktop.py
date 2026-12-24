"""The player's options and the package versions. No game data."""
import json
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
        """The portable Python for Windows does not look for modules beside a script; -I does the same here."""
        for name in ("backend", "build", "desktop", "disc", "translate", "vu0"):
            with self.subTest(name):
                subprocess.run([sys.executable, "-I", "-B", ROOT / f"tools/{name}.py", "--help"], check=True, stdout=subprocess.DEVNULL)

    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_icon_leaves_the_windows_archive_readable(self):
        """The icon lies behind the archive in the EXE, and Python looks for the archive's end only in the last 64 KB."""
        self.assertLess((ROOT / "packaging/icon.ico").stat().st_size, 32_000, "store the images of 64 pixels and more as PNG")

    def test_versions_agree(self):
        version = next(line.split('"')[1] for line in (ROOT / "tools/package.py").read_text(encoding="utf-8").splitlines() if line.startswith("VERSION"))
        self.assertIn(f'AssemblyInformationalVersion("{version}")', (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"))
        self.assertIn(f'release version="{version.split("-")[0]}"', (ROOT / "packaging/appdata.xml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
