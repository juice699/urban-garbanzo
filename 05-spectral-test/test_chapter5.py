"""Tests for chapter 5's scripts. They use only data earlier chapters published.

Run: gcc -O2 -o dft dft.c -lm && python test_chapter5.py
"""
import cmath
import hashlib
import math
import os
import random
import tempfile
import unittest

import extract_digits
import spectral_test as st

HERE = os.path.dirname(os.path.abspath(__file__))
CH2 = os.path.join(HERE, "..", "02-zeta-rerun", "data")


class Transform(unittest.TestCase):
    def test_matches_a_plain_fourier_sum(self):
        n, rng = 256, random.Random(5)
        blocks = ["".join(rng.choice("01") for _ in range(n)) for _ in range(3)]
        limit = n * math.log(20)
        for block, d in zip(blocks, st.blocks_d("".join(blocks), n)):
            x = [1 if b == "1" else -1 for b in block]
            peaks = [abs(sum(v * cmath.exp(-2j * math.pi * k * j / n) for j, v in enumerate(x))) ** 2 for k in range(n // 2)]
            self.assertAlmostEqual(d, st.d_value(sum(p < limit for p in peaks), n))

    def test_a_pure_tone_fails(self):
        tone = "".join("1" if math.sin(2 * math.pi * 0.1234 * i) > 0 else "0" for i in range(4 * st.BLOCK))
        self.assertTrue(all(abs(d) > 3 for d in st.blocks_d(tone)))


class Digits(unittest.TestCase):
    def test_reproduces_chapter_2_byte_for_byte(self):
        with tempfile.NamedTemporaryFile("r", suffix=".txt") as out:
            rows = extract_digits.load([os.path.join(CH2, "zeta_zeros_100001-200000.txt")])
            with open(out.name, "w") as f:
                f.write("".join(extract_digits.seven(h) for _, h in rows) + "\n")
            mine = open(out.name, "rb").read()
        self.assertEqual(hashlib.sha256(mine).hexdigest(),
                         hashlib.sha256(open(os.path.join(CH2, "zeta_hex_200k.txt"), "rb").read()).hexdigest())

    def test_no_rounding(self):
        self.assertEqual(extract_digits.seven("10.999999999999"), "FFFFFFF")
        self.assertEqual(extract_digits.seven("10.500000000000"), "8000000")
        self.assertEqual(extract_digits.seven("10.499999999999"), "7FFFFFF")

    def test_streams(self):
        s = st.streams("8123456" "0FEDCBA")
        self.assertEqual(s["first_bits"], "10")
        self.assertEqual(len(s["all"]), 56)
        self.assertEqual(len(s["without_first_digit"]), 48)
        self.assertEqual(st.same_share("1100"), 2 / 3)


class Verdicts(unittest.TestCase):
    def result(self, fails, share):
        return {"streams": {k: {"fails": v} for k, v in fails.items()}, "same_first_bit": share}

    def test_all_right(self):
        r = self.result({"all": True, "first_bits": True, "without_first_digit": False, "control": False}, 0.35)
        self.assertEqual(st.verdicts(r), {"first_bits": True, "without_first_digit": True, "same_first_bit": True})

    def test_wrong(self):
        r = self.result({"all": False, "first_bits": False, "without_first_digit": True, "control": False}, 0.40)
        self.assertEqual(st.verdicts(r), {"first_bits": False, "without_first_digit": False, "same_first_bit": False})

    def test_control_failing_gives_no_verdict(self):
        r = self.result({"all": False, "first_bits": True, "without_first_digit": False, "control": True}, 0.35)
        self.assertIsNone(st.verdicts(r))


class Rehearsal(unittest.TestCase):
    """The whole test on zeros 100,001-200,000, which chapter 2 published."""

    def test_published_zeros(self):
        r = st.run(open(os.path.join(CH2, "zeta_hex_200k.txt")).read().strip(), st.yardstick())
        self.assertFalse(r["streams"]["control"]["fails"])
        self.assertTrue(r["streams"]["first_bits"]["fails"])
        self.assertFalse(r["streams"]["without_first_digit"]["fails"])
        self.assertAlmostEqual(r["same_first_bit"], 0.40349, places=5)


if __name__ == "__main__":
    unittest.main()
