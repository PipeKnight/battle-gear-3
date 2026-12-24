from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from probe import compare


class CompareTest(unittest.TestCase):
    LIST = ["aa  frame_00060.ppm", "bb  frame_00120.ppm\n"]

    def test_shorter_run_compares_shared_frames(self):
        self.assertIn("1 shared captures match", compare(self.LIST, self.LIST[:1]))

    def test_changed_frame_fails(self):
        with self.assertRaisesRegex(ValueError, "1 of 2 shared captures differ, first frame_00120"):
            compare(self.LIST, [self.LIST[0], "cc  frame_00120.ppm"])

    def test_nothing_shared_fails(self):
        with self.assertRaisesRegex(ValueError, "No captured frame"):
            compare(self.LIST, ["aa  frame_00180.ppm"])


if __name__ == "__main__":
    unittest.main()
