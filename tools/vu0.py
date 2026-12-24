"""Compile the programs of the first vector unit from the code block in the game program.

The runner compiles programs of the second unit while playing, but interprets those of the first unless they are in the
build. This game keeps them in one block that it uploads in two parts, and starts them at fixed addresses (its VCALLMS
instructions), so no recording run is needed.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the portable Python does not add it
from disc import PROGRAM  # noqa: E402

PARTS = ((0x000, 0x2F93D8, 0x800), (0x800, 0x2F9BE0, 0x660))  # address in the unit, place in the program file, bytes
SHA256 = "637208bb5ba5da9e32301535b006f7b45b84d33c79709eb9c56f60fa9f7e88e4"
STARTS = (0x00, 0x10, 0x20, 0x30, 0x50, 0x60, 0x70, 0x80, 0x90, 0xA0, 0xB0)


def image(program):
    code = bytearray(4096)
    for address, place, size in PARTS:
        code[address:address + size] = program[place:place + size]
    if hashlib.sha256(code).hexdigest() != SHA256:
        raise SystemExit("The game program does not hold the expected vector code")
    return bytes(code)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generator", type=Path, help="vurecomp")
    parser.add_argument("game", type=Path)
    args = parser.parse_args()
    block = args.game / "vu0.bin"
    block.write_bytes(image((args.game / PROGRAM).read_bytes()))
    subprocess.run([args.generator, "-", args.game / "generated", "--vu0-image", block,
                    ",".join(f"{start:x}" for start in STARTS)], check=True)
    table = (args.game / "generated/vu1_table.cpp").read_text()
    if table.count("vu0_") < len(STARTS):
        raise SystemExit("Not every program of the first vector unit was compiled")


if __name__ == "__main__":
    main()
