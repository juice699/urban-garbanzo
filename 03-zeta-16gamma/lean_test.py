"""
Chapter 3's test: do zeros 200,001 to 2,000,000 lean at {16 * gamma}?

At a given scale a, every zero gamma has a fractional part {a * gamma}. If the
zeros don't care about that scale, half of them land in the middle half,
[1/4, 3/4). A "lean" is a share that differs from half by more than chance.

  - The question: the scale 16, where chapter 2 saw a faint lean.
  - The control: the scales ln(x) / 2 pi for x = 2 to 13. Landau's formula
    (1911) says the zeros lean there when x is a prime or a power of one, and
    says by how much. If this test can't see those leans, its verdict on 16
    means nothing.

The thresholds are fixed in PREREGISTRATION.md.

Usage:
    python lean_test.py --predict                  # needs no zeros
    python lean_test.py data/zeta_zeros_*.txt --json data/shares.json
"""

import argparse
import json
import math

from check_zeros import load

FIRST, LAST = 200_001, 2_000_000
T1, T2 = 139501.9690829796, 1131944.4718248623  # heights of zeros 200,000 and 2,000,000
NUMBERS = range(2, 14)
CONTROL_TOLERANCE = 0.0015  # 0.15 points, 4 standard deviations at 1,800,000 zeros
PASS_MARK = 3.0             # one-sided


def scale(x: int) -> float:
    return math.log(x) / (2 * math.pi)


def share(zeros: list, a: float) -> float:
    """Share of zeros with {a * gamma} in [1/4, 3/4)."""
    return sum(1 for g in zeros if 0.25 <= a * g % 1 < 0.75) / len(zeros)


def deviation(n: int) -> float:
    """Standard deviation of a share of n zeros, if chance is all there is."""
    return 0.5 / math.sqrt(n)


def z_score(s: float, n: int) -> float:
    return (s - 0.5) / deviation(n)


def mangoldt(x: int) -> float:
    """ln p if x is a power of a prime p, otherwise 0."""
    p = next(d for d in range(2, x + 1) if x % d == 0)
    while x % p == 0:
        x //= p
    return math.log(p) if x == 1 else 0.0


def predicted(x: int, t1: float, t2: float, n: int) -> float:
    """Share Landau's formula predicts at scale(x), for the n zeros from t1 to t2.

    Landau: the sum of x^(i gamma) over those zeros is close to
    -(t2 - t1) / (2 pi) * mangoldt(x) / sqrt(x). The window [1/4, 3/4) is a sum
    of waves with odd frequencies k = 1, 3, 5, ...; putting x^k into Landau's
    formula for each and adding them up gives an arctangent.
    """
    return 0.5 + (t2 - t1) * mangoldt(x) * math.atan(1 / math.sqrt(x)) / (math.pi**2 * n)


def control_ok(pairs: dict) -> bool:
    """pairs: {x: (predicted share, measured share)}"""
    return all(abs(m - p) <= CONTROL_TOLERANCE for p, m in pairs.values())


def verdict(control: bool, z: float) -> str:
    if not control:
        return "no verdict"
    return "replicated" if z > PASS_MARK else "did not replicate"


def kind(x: int) -> str:
    if not mangoldt(x):
        return ""
    return "prime" if abs(mangoldt(x) - math.log(x)) < 1e-12 else "power of a prime"


def run(first: int, zeros: list) -> dict:
    n = len(zeros)
    registered = (first, first + n - 1) == (FIRST, LAST)
    t1, t2 = (T1, T2) if registered else (zeros[0], zeros[-1])
    sd = deviation(n)
    print(f"zeros {first} to {first + n - 1}: {n} zeros; chance gives 50% +/- {100 * sd:.3f}\n")

    print(" x  predicted  measured  difference")
    pairs = {x: (predicted(x, t1, t2, n), share(zeros, scale(x))) for x in NUMBERS}
    for x, (p, m) in pairs.items():
        print(f"{x:2d}   {100 * p:.3f}%   {100 * m:.3f}%   {100 * (m - p):+.3f}   {kind(x)}".rstrip())
    s = share(zeros, 16)
    z = z_score(s, n)
    most = max(0.0, s + 1.645 * sd - 0.5)
    print(f"\n{{16 gamma}}: {100 * s:.3f}%  (z = {z:+.2f}, one-sided p = {0.5 * math.erfc(z / math.sqrt(2)):.2g})")
    print(f"a lean of more than {100 * most:.3f} points is ruled out (95% confidence)")

    result = {"first": first, "last": first + n - 1, "deviation": sd,
              "numbers": [{"x": x, "kind": kind(x), "predicted": p, "measured": m} for x, (p, m) in pairs.items()],
              "sixteen": {"measured": s, "z": z, "largest_lean": most},
              "control_ok": None, "verdict": None}
    if registered:
        ok = control_ok(pairs)
        result.update(control_ok=ok, verdict=verdict(ok, z))
        print(f"\ncontrol: {'pass' if ok else 'FAIL'}\nverdict on {{16 gamma}}: {result['verdict']}")
    else:
        print("\nnot the pre-registered zeros: no verdict")
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("zeros", nargs="*")
    ap.add_argument("--predict", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    if a.predict:
        n = LAST - FIRST + 1
        print(f"zeros {FIRST} to {LAST}: {n} zeros; chance gives 50% +/- {100 * deviation(n):.3f}\n")
        print(" x  predicted")
        for x in NUMBERS:
            print(f"{x:2d}   {100 * predicted(x, T1, T2, n):.3f}%   {kind(x)}".rstrip())
        print(f"\ncontrol passes if every share is within {100 * CONTROL_TOLERANCE:.2f} points of its prediction")
        print(f"{{16 gamma}} replicates if z > {PASS_MARK:g}: "
              f"a share above {100 * (0.5 + PASS_MARK * deviation(n)):.3f}%")
        return
    if not a.zeros:
        ap.error("give the zero files, or --predict")
    first, zeros = load(a.zeros)
    result = run(first, [float(g) for g in zeros])
    if a.json:
        with open(a.json, "w") as f:
            json.dump(result, f, indent=1)
            f.write("\n")


if __name__ == "__main__":
    main()
