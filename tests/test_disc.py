"""Disc recognition with small synthetic images; no game data."""
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from disc import Disc, PROGRAM, SECTOR, recognize  # noqa: E402


def record(name, lba, size):
    raw = name.encode()
    body = struct.pack("<I", lba) + struct.pack(">I", lba) + struct.pack("<I", size) + struct.pack(">I", size)
    data = bytes([0, 0]) + body + bytes(7) + bytes([0, 0, 0]) + bytes([1, 0, 0, 1]) + bytes([len(raw)]) + raw
    data += b"\0" * (len(data) % 2)
    return bytes([len(data)]) + data[1:]


def image(program=PROGRAM, mode="NTSC", elf=None, gap=0):
    """gap: sectors in front of SYSTEM.CNF; on the real disc two large files lie there. Its directory gives its size in bytes, not in whole sectors."""
    elf = elf or b"\x7fELF" + bytes(14) + struct.pack("<H", 8) + bytes(32)
    cnf = f"BOOT2 = cdrom0:\\{program};1\r\nVER = 1.00\r\nVMODE = {mode}\r\n".encode()
    data = bytearray((24 + gap) * SECTOR)
    data[16 * SECTOR:16 * SECTOR + 6] = b"\x01CD001"
    struct.pack_into("<I", data, 16 * SECTOR + 80, 24 + gap)
    listing = record("SYSTEM.CNF;1", 21 + gap, len(cnf)) + record(program + ";1", 22 + gap, len(elf))
    data[20 * SECTOR:20 * SECTOR + len(listing)] = listing
    struct.pack_into("<I4xI", data, 16 * SECTOR + 158, 20, len(listing) if gap else SECTOR)
    data[(21 + gap) * SECTOR:(21 + gap) * SECTOR + len(cnf)] = cnf
    data[(22 + gap) * SECTOR:(22 + gap) * SECTOR + len(elf)] = elf
    return bytes(data)


class DiscTest(unittest.TestCase):
    def check(self, data, error=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "disc [test].iso"
            path.write_bytes(data)
            if error:
                with self.assertRaisesRegex(ValueError, error):
                    self.recognized(path)
            else:
                self.assertEqual(self.recognized(path)[1:], ("1.00", "NTSC"))

    def recognized(self, path):
        disc = Disc(path)
        try:
            return recognize(disc)
        finally:
            disc.file.close()  # Windows cannot delete an open file

    def test_accepts_japanese_disc(self):
        self.check(image())
        self.check(image(gap=3000))

    def test_rejects_other_discs(self):
        self.check(image("SLUS_207.21"), "found SLUS_207.21")
        self.check(image(mode="PAL"), "Custom boot setup")
        self.check(image(elf=b"nope" * 16), "not a MIPS program")
        self.check(b"\0" * 40 * SECTOR, "not a plain .iso disc image")

    def test_rejects_truncated_image(self):
        self.check(image()[:22 * SECTOR + 8], "truncated")


if __name__ == "__main__":
    unittest.main()
