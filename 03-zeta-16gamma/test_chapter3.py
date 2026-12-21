"""Tests for chapter 3's scripts. They use only zeros chapter 2 already published.

Run: python test_chapter3.py
"""
import contextlib
import io
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from decimal import Decimal

import check_zeros
import compute_zeros
import lean_test
import picture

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


class LeanTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = [float(g) for g in published("zeta_zeros_1-100000.txt")]
        cls.b = [float(g) for g in published("zeta_zeros_100001-200000.txt")]

    def test_chapter2_numbers(self):
        for zeros, share, z in ((self.a[2200:], 0.5067, 4.16), (self.b, 0.5021, 1.32)):
            got = lean_test.share(zeros, 16)
            self.assertEqual(round(got, 4), share)
            self.assertEqual(round(lean_test.z_score(got, len(zeros)), 2), z)

    def test_primes_match_landau(self):
        zeros = self.a + self.b
        for x in range(2, 14):
            want = lean_test.predicted(x, 0, zeros[-1], len(zeros))
            self.assertLess(abs(lean_test.share(zeros, lean_test.scale(x)) - want), 0.0045, x)

    def test_which_numbers_lean(self):
        leaning = [x for x in range(2, 14) if lean_test.predicted(x, 0, 139502, 200000) != 0.5]
        self.assertEqual(leaning, [2, 3, 4, 5, 7, 8, 9, 11, 13])

    def test_verdict_table(self):
        v = lean_test.verdict
        self.assertEqual(v(False, 9.0), "no verdict")
        self.assertEqual(v(False, 0.0), "no verdict")
        self.assertEqual(v(True, 3.01), "replicated")
        self.assertEqual(v(True, 3.0), "did not replicate")
        self.assertEqual(v(True, -5.0), "did not replicate")

    def test_control_catches_a_wrong_scale(self):
        good = {x: (0.5, 0.5014) for x in range(2, 14)}
        self.assertTrue(lean_test.control_ok(good))
        self.assertFalse(lean_test.control_ok({**good, 7: (0.5, 0.5016)}))
        self.assertFalse(lean_test.control_ok({**good, 7: (0.5, 0.4984)}))

    def test_wrong_range_refused(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = lean_test.run(100_001, self.b)
        self.assertIsNone(result["verdict"])
        self.assertIn("not the pre-registered zeros: no verdict", out.getvalue())


class Picture(unittest.TestCase):
    def result(self, sixteen):
        return {"first": 200001, "last": 2000000, "sixteen": {"measured": sixteen},
                "numbers": [{"x": x, "kind": lean_test.kind(x), "measured": m,
                             "predicted": lean_test.predicted(x, lean_test.T1, lean_test.T2, 1800000)}
                            for x, m in zip(range(2, 14), [.524, .532, .518, .538, .4999, .539,
                                                           .513, .52, .5001, .539, .5, .5388])]}

    def test_valid_and_complete(self):
        for sixteen in (0.5045, 0.5, 0.4993):  # leaning, flat, leaning the other way
            svg = picture.draw(self.result(sixteen))
            text = [t.text for t in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")]
            for want in ["2", "13", "{16\u03b3}", "53.9%", f"{100 * sixteen:.2f}%"]:
                self.assertIn(want, text)

    def test_bars_stay_inside(self):
        root = ET.fromstring(picture.draw(self.result(0.4993)))
        width = float(root.get("width"))
        for r in root.iter("{http://www.w3.org/2000/svg}rect"):
            self.assertGreaterEqual(float(r.get("width")), 0)
            self.assertLessEqual(float(r.get("x", 0)) + float(r.get("width")), width)


if __name__ == "__main__":
    unittest.main()
