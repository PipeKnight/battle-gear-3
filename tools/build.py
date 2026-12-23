"""Translate Battle Gear 3 and build the headless runner with the pinned backend."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

import backend

ROOT = Path(__file__).resolve().parents[1]
GT4 = "fa4ce44e6083b317110bb82a3e63d9c3d023953c"


def run(*command):
    subprocess.run(command, check=True)


def dependency(path, repo, revision):
    if not path.exists():
        run("git", "init", "-q", path)
        run("git", "-C", path, "fetch", "--depth=1", f"https://github.com/{repo}.git", revision)
        run("git", "-C", path, "checkout", "-q", "--detach", revision)
    head = subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True).strip()
    if head != revision:
        raise SystemExit(f"Expected {repo} at {revision}; check {path}")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--disc", type=Path)
    mode.add_argument("--tools-only", action="store_true", help="translator and runtime, no disc required")
    parser.add_argument("--gt4", type=Path, help="existing pinned gt4-staticrecomp checkout")
    parser.add_argument("--downloads", type=Path, default=ROOT / "local/downloads")
    parser.add_argument("--work", type=Path, default=ROOT / "local")
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    work = args.work.resolve()
    if work.is_relative_to(ROOT) and not work.is_relative_to(ROOT / "local"):
        parser.error("Use local/ or a directory outside the checkout for private build data")
    work.mkdir(parents=True, exist_ok=True)
    gt4 = dependency(args.gt4.resolve() if args.gt4 else work / "gt4", "AlexWooz/gt4-staticrecomp", GT4)
    game = work / "game"
    if args.disc:
        run(sys.executable, "-B", ROOT / "tools/disc.py", args.disc.resolve(strict=True), game)
    source = work / ("src-" + backend.revision()[:12])
    backend.prepare(source, args.downloads.resolve())
    build = work / "build"
    configure = ["cmake", "-S", source, "-B", build, "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release",
                 f"-DCMAKE_CXX_COMPILER={os.environ.get('CXX', 'clang++')}",
                 "-DCMAKE_CXX_FLAGS=-ffp-contract=off"]
    make = ["cmake", "--build", build, "-j", str(args.jobs), "--target"]
    run(*configure, "-DPS2_GENERATED=")
    run(*make, "eerecomp", "ps2runtime")
    if args.tools_only:
        return
    run(sys.executable, "-B", ROOT / "tools/translate.py", gt4, build / "eerecomp", game)
    run(*configure, f"-DPS2_GENERATED={game / 'generated'}")
    run(*make, "ps2run")
    print("Runner:", build / "ps2run")


if __name__ == "__main__":
    main()
