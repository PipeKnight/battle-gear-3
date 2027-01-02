"""Translate a PlayStation 2 program into C++, entirely locally.

tools/entries.txt lists the code addresses of Battle Gear 3 that the translator cannot find by itself. --scan adds what the scanners of
GT4Recomp find to that list."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(inputs, generated):
    return {"inputs": {path.name: fingerprint(path) for path in inputs},
            "units": {path.name: fingerprint(path) for path in generated.iterdir()
                      if path.is_file() and not path.name.startswith("vu1_")}}  # those are made by vu0.py


def translate(tool, elf, output, entries=None):
    command = [tool, elf, "--out", output]
    if entries:
        command.extend(["--entries", entries])
    report = subprocess.check_output(command, stdin=subprocess.DEVNULL, text=True)
    print(report, end="", flush=True)


def addresses(path):
    lines = (line.split("#")[0].strip() for line in path.read_text().splitlines())
    return {int(line, 16) for line in lines if line}


def scan(gt4, tool, elf, entries, work):
    sys.path.insert(0, str(gt4.resolve() / "scripts"))
    import spec2_entry_seeds as seeds
    translate(tool, elf, work / "baseline")
    found = addresses(entries) | set(seeds.collect(elf, work / "baseline")["candidates"])
    notes = [line for line in entries.read_text().splitlines() if line.startswith("#")]
    entries.write_bytes(("\n".join([*notes, *(f"0x{pc:08X}" for pc in sorted(found))]) + "\n").encode())  # write_text(newline=) needs Python 3.10
    print(f"{len(found)} addresses in {entries}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("translator", type=Path)
    parser.add_argument("elf", type=Path)
    parser.add_argument("game", type=Path, help="private folder for generated/ and its receipt")
    parser.add_argument("--entries", type=Path, help="extra code addresses, one per line")
    parser.add_argument("--scan", type=Path, metavar="GT4", help="first extend the list with the scanners of this checkout")
    args = parser.parse_args()
    output, receipt = args.game / "generated", args.game / "translation.json"
    with tempfile.TemporaryDirectory(dir=args.game) as temp:
        if args.scan:
            scan(args.scan, args.translator, args.elf, args.entries, Path(temp))
        inputs = [args.translator, args.elf, Path(__file__), *([args.entries] if args.entries else [])]
        if output.exists() and receipt.is_file() and json.loads(receipt.read_text()) == inventory(inputs, output):
            print("Reusing verified translation")
            return
        plain = None
        if args.entries:
            plain = Path(temp) / "entries.txt"
            plain.write_bytes("".join(f"0x{pc:08X}\n" for pc in sorted(addresses(args.entries))).encode("ascii"))
        staged = Path(temp) / "generated"
        translate(args.translator, args.elf, staged, plain)
        units = sorted(staged.glob("unit_*.cpp"))
        stops = sum(len(re.findall(rb"\bstop\(", unit.read_bytes())) for unit in units)
        print(f"{len(units)} units, {stops} unsupported instructions", flush=True)
        # Keep unchanged units in place so that Ninja reuses their objects.
        output.mkdir(exist_ok=True)
        wanted = {path.name for path in staged.iterdir()}
        for item in list(staged.iterdir()):
            target = output / item.name
            if not target.is_file() or fingerprint(item) != fingerprint(target):
                item.replace(target)
        for old in list(output.iterdir()):
            if old.name not in wanted and not old.name.startswith("vu1_"):
                old.unlink()
        receipt.write_text(json.dumps(inventory(inputs, output), sort_keys=True, indent=1) + "\n")


if __name__ == "__main__":
    main()
