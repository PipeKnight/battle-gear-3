"""Recognize a Battle Gear 3 disc by its contents and extract the boot program."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

PROGRAM, SERIAL = "SLPM_654.34", "SLPM-65434"
SHA256 = "55b049ae6f049b6ed8a2892c57307f8700818f3e0763bad3ea19fbdb2e9358c6"  # of its boot program, version 1.02
SIZE = 3500508
SECTOR = 2048


class Disc:
    def __init__(self, path):
        self.file = open(path, "rb")
        try:
            self._open(path.stat().st_size)
        except ValueError:
            self.file.close()  # Windows cannot delete an open file
            raise

    def _open(self, size):
        self.size = size
        volume = self.read(16 * SECTOR, SECTOR)
        if volume[:6] != b"\x01CD001":
            raise ValueError("This file is not a plain .iso disc image. Images in other forms, such as .chd, .cso or .bin, have to be converted to .iso first")
        self.volume = volume[40:72].decode("ascii", "replace").strip()
        self.sectors = struct.unpack_from("<I", volume, 80)[0]
        lba, size = struct.unpack_from("<I4xI", volume, 158)
        self.files = {}
        self._walk(lba, size, "", 0)

    def read(self, offset, size):
        self.file.seek(offset)
        data = self.file.read(size)
        if len(data) != size:
            raise ValueError(f"Disc image is truncated at byte {offset + len(data)}")
        return data

    def _walk(self, lba, size, prefix, depth):
        if depth > 8 or size > 1 << 24:
            raise ValueError("Unreasonable directory structure")
        data = self.read(lba * SECTOR, size)
        for start in range(0, size, SECTOR):
            pos = start
            while pos < min(start + SECTOR, size) and data[pos]:
                length = data[pos]
                child, bytes_ = struct.unpack_from("<I4xI", data, pos + 2)
                raw = data[pos + 33:pos + 33 + data[pos + 32]]
                if raw not in (b"\0", b"\1"):
                    name = prefix + raw.decode("ascii", "replace").split(";")[0]
                    if data[pos + 25] & 2:
                        self._walk(child, bytes_, name + "/", depth + 1)
                    else:
                        self.files[name] = (child, bytes_)
                pos += length

    def data(self, name, limit=1 << 26):
        lba, size = self.files[name]
        if size > limit:
            raise ValueError(f"{name} is unexpectedly large")
        return self.read(lba * SECTOR, size)

    def digest(self, name):
        lba, left = self.files[name]
        self.file.seek(lba * SECTOR)
        digest = hashlib.sha256()
        while left:
            block = self.file.read(min(left, 1 << 20))
            if not block:
                raise ValueError(f"{name} is truncated")
            digest.update(block)
            left -= len(block)
        return digest.hexdigest()


def boot(disc):
    if "SYSTEM.CNF" not in disc.files:
        raise ValueError("SYSTEM.CNF is missing: not a PS2 disc")
    text = disc.data("SYSTEM.CNF", 4096).decode("ascii", "replace")
    values = dict(re.findall(r"^\s*(\w+)\s*=\s*(\S+)", text, re.M))
    match = re.fullmatch(r"cdrom0:\\?([^;\\]+)(?:;1)?", values.get("BOOT2", ""), re.I)
    if not match:
        raise ValueError(f"Unrecognized BOOT2 line: {values.get('BOOT2')}")
    return match[1], values.get("VER", "?"), values.get("VMODE", "?")


def recognize(disc):
    program, version, mode = boot(disc)
    if program != PROGRAM:
        raise ValueError(f"Expected Battle Gear 3 (Japan, SLPM-65434), found {program}")
    if disc.sectors * SECTOR > disc.size:
        raise ValueError("Disc image is truncated")
    if mode != "NTSC" or program not in disc.files:
        raise ValueError(f"Custom boot setup: {program}, {mode}")
    elf = disc.data(program)
    if elf[:4] != b"\x7fELF" or struct.unpack_from("<H", elf, 18)[0] != 8:
        raise ValueError(f"{program} is not a MIPS program")
    return elf, version, mode


def known(elf, version):
    """The list of code addresses and the vector programs belong to one version of the program."""
    found = hashlib.sha256(elf).hexdigest()
    if found != SHA256:
        raise ValueError(f"This is another version of the game, or its program was changed: found {SERIAL}, version {version}, program {found[:12]}, "
                         f"{len(elf)} bytes. Only the original version 1.02, program {SHA256[:12]}, {SIZE} bytes, is supported")


def inventory(disc):
    """Everything on the disc, with hashes for programs and modules."""
    result = {}
    for name, (lba, size) in sorted(disc.files.items()):
        head = disc.read(lba * SECTOR, 4) if size >= 4 else b""
        item = {"lba": lba, "size": size}
        if head == b"\x7fELF" or name.upper().endswith((".IRX", ".IMG", ".CNF", ".ELF")):
            item["sha256"] = disc.digest(name)
            item["elf"] = head == b"\x7fELF"
        result[name] = item
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("game", type=Path, nargs="?", help="private directory for the extracted program")
    parser.add_argument("--inventory", action="store_true", help="also write disc.json with every file")
    args = parser.parse_args()
    disc = Disc(args.disc)
    if args.inventory and args.game:
        args.game.mkdir(parents=True, exist_ok=True)
        (args.game / "disc.json").write_text(json.dumps(inventory(disc), indent=1) + "\n")
    elf, version, mode = recognize(disc)
    print(f"{PROGRAM} v{version} {mode}, volume {disc.volume!r}, {len(disc.files)} files, "
          f"program {hashlib.sha256(elf).hexdigest()}")
    if args.game:
        args.game.mkdir(parents=True, exist_ok=True)
        target = args.game / PROGRAM
        if not target.is_file() or target.read_bytes() != elf:
            target.write_bytes(elf)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(f"Battle Gear 3: {error}")
