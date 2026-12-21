"""Tests for chapter 3's scripts. They use only zeros chapter 2 already published.

Run: python test_chapter3.py
"""
import os
import tempfile
import unittest
from decimal import Decimal

import check_zeros
import compute_zeros

HERE = os.path.dirname(os.path.abspath(__file__))
CH2 = os.path.join(HERE, "..", "02-zeta-rerun", "data")


def published(name):
    with open(os.path.join(CH2, name)) as f:
        return [Decimal(line.split()[1]) for line in f]


class ComputeZeros(unittest.TestCase):
    LO, HI, STRETCH = Decimal("138000.5"), Decimal("139502.3"), Decimal(500)

    @classmethod
    def setUpClass(cls):
        cls.want = [g for g in published("zeta_zeros_100001-200000.txt") if g > cls.LO]
        cls.tmp = tempfile.TemporaryDirectory()
        cls.got = cls.run_it(cls.tmp.name, 4)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def run_it(cls, raw_dir, jobs):
        return compute_zeros.compute(cls.LO, cls.HI, len(cls.want), jobs, raw_dir, cls.STRETCH)

    def test_matches_published(self):
        self.assertEqual(len(self.got), len(self.want))
        self.assertLess(max(abs(a - b) for a, b in zip(self.got, self.want)), Decimal("1e-11"))

    def test_jobs_do_not_matter(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.run_it(d, 1), self.got)

    def test_resume(self):
        files = sorted(os.listdir(self.tmp.name))
        self.assertEqual(len(files), 4)
        victim = os.path.join(self.tmp.name, files[1])
        with open(victim) as f:
            half = f.read()[:1000]
        os.remove(victim)
        with open(victim + ".part", "w") as f:  # what an interrupted run leaves
            f.write(half)
        kept = os.path.join(self.tmp.name, files[0])
        before = os.stat(kept).st_mtime_ns
        self.assertEqual(self.run_it(self.tmp.name, 4), self.got)
        self.assertEqual(os.stat(kept).st_mtime_ns, before, "a finished stretch was recomputed")

    def test_too_few_zeros_is_an_error(self):
        with self.assertRaises(ValueError):
            compute_zeros.compute(self.LO, self.HI, len(self.want) + 1, 4, self.tmp.name, self.STRETCH)


class CheckZeros(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.zeros = published("zeta_zeros_100001-200000.txt")

    def test_good_zeros_pass(self):
        check_zeros.check(self.zeros, 100_001)
        averages = check_zeros.block_averages(self.zeros, 100_001)
        self.assertEqual(len(averages), 10)
        self.assertLess(max(map(abs, averages)), 0.01)

    def test_missing_zero_fails(self):
        with self.assertRaises(ValueError):
            check_zeros.check(self.zeros[:50_000] + self.zeros[50_001:], 100_001)

    def test_doubled_zero_fails(self):
        z = self.zeros
        for twin in (z[50_000], z[50_000] + Decimal("1e-12")):  # exact, and as a bad join would
            with self.assertRaises(ValueError):
                check_zeros.check(z[:50_001] + [twin] + z[50_001:], 100_001)

    def test_missing_and_doubled_fails(self):  # the count is right, so only S(T) can tell
        z = self.zeros
        with self.assertRaises(ValueError):
            check_zeros.check(z[:20_000] + z[20_001:80_000] + [z[80_000], z[80_000] + Decimal("1e-12")]
                              + z[80_001:], 100_001)

    def test_wrong_value_fails(self):
        z = list(self.zeros)
        z[-1] += Decimal("1e-7")  # zero 200,000 is one of LMFDB's reference zeros
        with self.assertRaises(ValueError):
            check_zeros.check(z, 100_001)

    def test_no_reference_zero_fails(self):
        with self.assertRaises(ValueError):
            check_zeros.check(self.zeros[10_000:20_000], 110_001)


if __name__ == "__main__":
    unittest.main()
