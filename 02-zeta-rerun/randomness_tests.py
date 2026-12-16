"""
Lightweight NIST-style statistical tests for digit sequences.

Runs three classic tests from the NIST SP 800-22 family against a stream
of hex digits (e.g. pi's), converted to bits:

  1. Monobit frequency  -- are 0s and 1s balanced?
  2. Runs test          -- do runs of identical bits have the right lengths?
  3. Chi-square on hex  -- do all 16 hex digits appear equally often?

Each test yields a p-value. Convention: p >= 0.01 means "consistent with
randomness" (fail to reject). One test failing occasionally is normal;
systematic failure across large samples would be a publishable discovery,
since pi's normality is unproven.

Usage:
    python randomness_tests.py pi_digits.txt
    python bbp.py 0 --run 2000 | python randomness_tests.py -
"""

import math
import sys


def _bits_clean(hexstr: str) -> list[int]:
    """Convert hex string to bit list, 4 bits per digit, MSB first."""
    out = []
    for ch in hexstr:
        v = int(ch, 16)
        out += [(v >> 3) & 1, (v >> 2) & 1, (v >> 1) & 1, v & 1]
    return out


def monobit(bits: list[int]) -> float:
    """NIST frequency (monobit) test. Returns p-value."""
    n = len(bits)
    s = abs(sum(2 * b - 1 for b in bits))
    return math.erfc(s / math.sqrt(2 * n))


def runs(bits: list[int]) -> float:
    """NIST runs test. Returns p-value (or -1 if prerequisite fails)."""
    n = len(bits)
    pi_hat = sum(bits) / n
    if abs(pi_hat - 0.5) >= 2 / math.sqrt(n):
        return -1.0  # monobit must pass first
    v = 1 + sum(1 for i in range(n - 1) if bits[i] != bits[i + 1])
    num = abs(v - 2 * n * pi_hat * (1 - pi_hat))
    den = 2 * math.sqrt(2 * n) * pi_hat * (1 - pi_hat)
    return math.erfc(num / den)


def chi_square_hex(hexstr: str) -> float:
    """Chi-square uniformity test over the 16 hex symbols. Returns p-value."""
    n = len(hexstr)
    expected = n / 16
    counts = [0] * 16
    for ch in hexstr:
        counts[int(ch, 16)] += 1
    chi2 = sum((c - expected) ** 2 / expected for c in counts)
    # p-value via regularized upper incomplete gamma, df = 15
    return _gamma_q(15 / 2, chi2 / 2)


def _gamma_q(a: float, x: float) -> float:
    """Regularized upper incomplete gamma Q(a, x), series/continued fraction."""
    if x < a + 1:
        # series for P, then Q = 1 - P
        term = 1.0 / a
        total = term
        k = a
        while abs(term) > 1e-15 * abs(total):
            k += 1
            term *= x / k
            total += term
        p = total * math.exp(-x + a * math.log(x) - math.lgamma(a))
        return 1.0 - p
    # continued fraction for Q (Lentz)
    tiny = 1e-300
    b = x + 1 - a
    c = 1 / tiny
    d = 1 / b
    h = d
    for i in range(1, 200):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        c = b + an / c
        c = tiny if abs(c) < tiny else c
        d = 1 / d
        h *= d * c
    return h * math.exp(-x + a * math.log(x) - math.lgamma(a))


def report(hexstr: str) -> None:
    hexstr = "".join(ch for ch in hexstr.upper() if ch in "0123456789ABCDEF")
    bits = _bits_clean(hexstr)
    print(f"Sample: {len(hexstr)} hex digits ({len(bits)} bits)\n")
    for name, p in [
        ("Monobit frequency", monobit(bits)),
        ("Runs", runs(bits)),
        ("Chi-square (hex uniformity)", chi_square_hex(hexstr)),
    ]:
        verdict = "PASS (consistent with random)" if p >= 0.01 else (
            "SKIPPED (monobit prerequisite)" if p < 0 else "FAIL (non-random signal)")
        print(f"  {name:<30} p = {max(p, 0):.4f}   {verdict}")


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "-"
    data = sys.stdin.read() if src == "-" else open(src).read()
    # tolerate bbp.py's labeled output
    data = data.split(":")[-1]
    report(data)
