#!/usr/bin/env python3
"""pi_stream の検証: 既知の桁との一致と、小さいバッファでのダンプ。"""

import io
import itertools
import unittest

from pi_stream import DumpBuffer, pi_digits

# 小数点以下100桁 (既知の値)
KNOWN_100 = (
    "14159265358979323846264338327950288419716939937510"
    "58209749445923078164062862089986280348253421170679"
)


class TestPiDigits(unittest.TestCase):
    def test_first_100_decimal_digits(self):
        digits = list(itertools.islice(pi_digits(), 101))
        self.assertEqual(digits[0], 3)
        self.assertEqual("".join(map(str, digits[1:])), KNOWN_100)


class TestDumpBuffer(unittest.TestCase):
    def test_small_buffer_dumps_repeatedly_and_keeps_everything(self):
        fp = io.StringIO()
        buf = DumpBuffer(fp, threshold=10)
        for ch in "3." + KNOWN_100:
            buf.write(ch)
            # バッファが閾値以上に膨らんだまま残っていないこと
            self.assertLess(buf._size, 10)
        buf.close()
        self.assertEqual(fp.getvalue(), "3." + KNOWN_100)
        self.assertGreater(buf.dump_count, 1)


if __name__ == "__main__":
    unittest.main()
