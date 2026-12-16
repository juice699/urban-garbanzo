"""
pi-lab's Act III, rerun on 97,800 zeros no earlier test has touched.

Takes zeros 2201-100000, extracts the first K hex digits of each fractional
part exactly as pi-lab did (floor(frac * 16^K), written out in order), and runs
pi-lab's unchanged randomness_tests.py on the concatenated stream. Then checks
each digit position on its own, and asks what the original 300-zero anomaly
would have looked like here if it had been real.

Usage:
    python digit_test.py data/zeta_zeros_1-100000.txt --out data/zeta_hex_100k.txt
    python digit_test.py data/zeta_zeros_100001-200000.txt --first 100001 \
        --out data/zeta_hex_200k.txt
"""

import argparse
import math
import os
import sys
from decimal import Decimal
from fractions import Fraction

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import randomness_tests as rt  # noqa: E402  (pi-lab's file, unchanged)


def hex_digits(value: str, k: int) -> str:
    frac = Fraction(Decimal(value)) % 1
    return format(int(frac * 16**k), "X").zfill(k)


def chi2_stat(digits: str) -> float:
    e = len(digits) / 16
    return sum((digits.count(c) - e) ** 2 / e for c in "0123456789ABCDEF")


def chi2_for_p(p: float) -> float:
    """Chi-square value (15 degrees of freedom) whose upper-tail p-value is p."""
    lo, hi = 0.0, 5000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if rt._gamma_q(7.5, mid / 2) > p else (lo, mid)
    return lo


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("zeros")
    ap.add_argument("--digits", type=int, default=7)
    ap.add_argument("--first", type=int, default=2201)
    ap.add_argument("--out")
    a = ap.parse_args()

    rows = [line.split() for line in open(a.zeros)]
    per_zero = [hex_digits(v, a.digits) for i, v in rows if int(i) >= a.first]
    stream = "".join(per_zero)
    if a.out:
        open(a.out, "w").write(stream + "\n")

    print(f"zeros {a.first}-{rows[-1][0]}: {len(per_zero)} zeros x {a.digits} hex digits\n")
    rt.report(stream)

    print("\nEach digit position on its own (chi-square, 15 df):")
    for pos in range(a.digits):
        col = "".join(z[pos] for z in per_zero)
        print(f"  digit {pos + 1}: chi2 = {chi2_stat(col):6.2f}   p = {rt.chi_square_hex(col):.4f}")

    # Pre-registered test 2 (PREREGISTRATION.md): the first two bits of the
    # second hex digit differ exactly when {16*gamma} lies in [1/4, 3/4).
    n = len(per_zero)
    mid = sum(1 for z in per_zero if (int(z[1], 16) >> 3) != ((int(z[1], 16) >> 2) & 1))
    zscore = (mid - n / 2) / (n / 4) ** 0.5
    print(f"\n{{16*gamma}} in [1/4, 3/4): {mid} of {n} zeros = {mid / n:.4f}  "
          f"(z = {zscore:+.2f}; one-sided p = {0.5 * math.erfc(zscore / 2 ** 0.5):.4f})")

    # If the original anomaly were a real property of the digits, its excess
    # over the null expectation (15) would grow in proportion to sample size.
    c0 = chi2_for_p(0.004)
    excess = (c0 - 15) / 7200
    expect = 15 + excess * len(stream)
    print(f"\nOriginal anomaly: p = 0.004 on 7,200 digits means chi2 = {c0:.1f}.")
    print(f"Had it been real, this sample should show chi2 near {expect:.0f}; "
          f"it shows {chi2_stat(stream):.1f}.")


if __name__ == "__main__":
    main()
