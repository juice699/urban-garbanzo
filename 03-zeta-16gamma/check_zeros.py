"""
Check the zeros before anything is measured on them.

  1. Numbered in order, one line each, each higher than the last.
  2. Nothing missed: S(T) = N(T) - theta(T)/pi - 1 averages to zero. A missed
     zero shifts every later value by -1 and a doubled one by +1, so the average
     over any block of 10,000 zeros would give it away.
  3. The right values and the right numbers: LMFDB's zeros (Platt's
     computation, accurate to 2.5e-31) match ours to within 1e-9.

Usage:
    python check_zeros.py data/zeta_zeros_*.txt
"""

import math
import sys
from decimal import Decimal

# https://www.lmfdb.org/zeros/zeta/list?N=999998&limit=5 and ?N=1999998&limit=5
# (retrieved 2026-12-20). The first three are from chapter 2's verify_zeros.py.
LMFDB = {
    199998: "139500.7324583663681243005592095860344",
    199999: "139501.2211739661446417130113758479742",
    200000: "139501.9690829795591104492636935494413",
    200001: "139502.6435908417829848090640719253428",
    200002: "139503.2465005789200835328096532388067",
    999998: "600268.4774001422969070088461331024862",
    999999: "600269.0055602489571109488534572573657",
    1000000: "600269.6770124449555212339142704907441",
    1000001: "600270.3010907116986600982584851750614",
    1000002: "600270.7478705943661335579732221375304",
    1999998: "1131943.4852381888655729983989041935142",
    1999999: "1131943.9881810397564634935979535572526",
    2000000: "1131944.4718248622684915332156719102521",
}


def load(paths: list) -> tuple:
    """Read data files in any order. Returns (number of the first zero, zeros)."""
    rows = []
    for path in paths:
        with open(path) as f:
            rows += [(int(n), Decimal(g)) for n, g in map(str.split, f)]
    rows.sort()
    first = rows[0][0]
    if [n for n, _ in rows] != list(range(first, first + len(rows))):
        raise ValueError("the zeros are not numbered one after another")
    return first, [g for _, g in rows]


def theta(t: float) -> float:
    """Riemann-Siegel theta function (asymptotic series, plenty for t > 1000)."""
    return (t / 2 * math.log(t / (2 * math.pi)) - t / 2 - math.pi / 8
            + 1 / (48 * t) + 7 / (5760 * t**3))


def block_averages(zeros: list, first: int, size: int = 10_000) -> list:
    """Average of S(T), taken at the zeros themselves, over each block."""
    s = [first + i - 0.5 - theta(float(g)) / math.pi - 1 for i, g in enumerate(zeros)]
    return [sum(s[i:i + size]) / len(s[i:i + size]) for i in range(0, len(s), size)]


def check(zeros: list, first: int) -> None:
    if any(b <= a for a, b in zip(zeros, zeros[1:])):
        raise ValueError("the zeros are not in increasing order")
    averages = block_averages(zeros, first)
    worst = max(averages, key=abs)
    if abs(worst) >= 0.2:
        raise ValueError(f"a zero was missed or doubled: S(T) averages {worst:+.3f} over a block")
    print(f"S(T): {len(averages)} blocks of 10,000 zeros, largest average {worst:+.4f} (must be under 0.2)")
    known = {n: Decimal(v) for n, v in LMFDB.items() if first <= n < first + len(zeros)}
    if not known:
        raise ValueError("no LMFDB reference zero falls in this range")
    for n, v in known.items():
        diff = abs(zeros[n - first] - v)
        print(f"zero {n}: ours {zeros[n - first]:.12f}, differs from LMFDB by {diff:.0e}")
        if diff > Decimal("1e-9"):
            raise ValueError(f"zero {n} does not match LMFDB")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    first, zeros = load(sys.argv[1:])
    print(f"zeros {first} to {first + len(zeros) - 1}")
    check(zeros, first)
    print("all checks pass")
