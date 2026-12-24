"""Two-pass translation of the Battle Gear 3 EE program, entirely locally."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

from disc import PROGRAM


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory(gt4, tool, elf, extra, generated):
    inputs = [tool, elf, Path(__file__), extra]
    inputs.extend(gt4 / "scripts" / name for name in
                  ("ee_entry_ledger.py", "ee_symbols.py", "spec2_entry_seeds.py"))
    return {"inputs": {path.name: fingerprint(path) for path in inputs},
            "units": {path.name: fingerprint(path) for path in generated.iterdir()
                      if path.is_file() and not path.name.startswith("vu1_")}}  # those are made by vu0.py


def translate(tool, elf, output, entries=None):
    command = [tool, elf, "--out", output]
    if entries:
        command.extend(["--entries", entries])
    report = subprocess.check_output(command, text=True)
    print(report, end="", flush=True)
    match = re.search(r"rejected seeds (\d+)\b", report)
    return int(match[1]) if match else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gt4", type=Path)
    parser.add_argument("translator", type=Path)
    parser.add_argument("game", type=Path)
    parser.add_argument("--extra", type=Path, default=Path(__file__).with_name("entries.txt"),
                        help="entry points found at run time, one hexadecimal address per line")
    args = parser.parse_args()
    sys.path.insert(0, str(args.gt4.resolve() / "scripts"))
    import spec2_entry_seeds as seeds

    elf = args.game / PROGRAM
    output = args.game / "generated"
    receipt = args.game / "translation.json"
    if output.exists() and receipt.is_file() and json.loads(receipt.read_text()) == inventory(
            args.gt4, args.translator, elf, args.extra, output):
        print("Reusing verified translation")
        return
    with tempfile.TemporaryDirectory(dir=args.game) as tmp:
        first = Path(tmp) / "baseline"
        translate(args.translator, elf, first)
        delta = seeds.collect(elf, first)
        extra = {int(line.split("#")[0], 16) for line in args.extra.read_text().splitlines()
                 if line.split("#")[0].strip()}
        addresses = sorted(set(delta["candidates"]) | extra)
        entries = args.game / "entries.txt"
        entries.write_text("".join(f"0x{pc:08X}\n" for pc in addresses), encoding="ascii", newline="\n")
        print(f"Recovered {len(addresses)} additional entries ({len(extra)} from runs)", flush=True)
        staged = Path(tmp) / "generated"
        rejected = translate(args.translator, elf, staged, entries)
        registered = seeds.ledger.translated_entries(staged)
        entry = struct.unpack_from("<I", elf.read_bytes(), 24)[0]
        if entry not in registered:
            raise RuntimeError(f"Missing program entry {entry:#010x}")
        missing = sorted(set(addresses) - registered)
        unsupported = {}
        units = sorted(staged.glob("unit_*.cpp"))
        for unit in units:
            for reason in re.findall(r"stop\([^;\n]*", unit.read_text(errors="replace")):
                unsupported[reason] = unsupported.get(reason, 0) + 1
        summary = {"units": len(units), "entries": len(registered), "seeds": len(addresses),
                   "rejected": rejected, "missing": [f"{pc:#010x}" for pc in missing],
                   "unsupported": unsupported}
        (args.game / "coverage.json").write_text(json.dumps(summary, indent=1) + "\n")
        print(f"{len(units)} units, {len(registered)} dispatch entries, {rejected} rejected seeds, "
              f"{len(missing)} seeds without a dispatch entry, {sum(unsupported.values())} unsupported instructions")
        if missing_extra := extra - registered:
            raise RuntimeError(f"Entry found at run time was not translated: {min(missing_extra):#010x}")
        # Keep unchanged units in place so that Ninja reuses their objects.
        output.mkdir(exist_ok=True)
        for item in staged.iterdir():
            target = output / item.name
            if not target.is_file() or fingerprint(item) != fingerprint(target):
                item.replace(target)
        names = {path.name for path in staged.iterdir()} | {path.name for path in output.iterdir()}
        wanted = set(p.name for p in units) | {"table.cpp", "units.hpp"}
        for name in names - wanted:
            if not name.startswith("vu1_"):
                print("Extra generated file:", name)
        for stale in output.glob("unit_*.cpp"):
            if stale.name not in wanted:
                stale.unlink()
        receipt.write_text(json.dumps(inventory(args.gt4, args.translator, elf, args.extra, output),
                                      sort_keys=True, indent=1) + "\n")


if __name__ == "__main__":
    main()
