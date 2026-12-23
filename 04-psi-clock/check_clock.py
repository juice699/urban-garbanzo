"""
Checks the numbers behind clock.html, using a separate copy of the formula.

1. The zeros written into clock.html are the ones in data/, to 6 decimals.
2. Prints what the page should show, so you can compare the two by eye.

Usage:
    python check_clock.py
"""

import math
import os
import re
import sys
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SPOTS = [2.5, 4.5, 6.5, 10.5, 16.5, 20.5, 29.5]   # the page's table
START, SAMPLES = 1.5, 1200                        # the page's curve: 1,200 points from x = 1.5


def load_zeros():
    with open(os.path.join(HERE, "data", "zeta_zeros_1-2200.txt")) as f:
        return [line.split()[1] for line in f]


def step(m):
    """How far the staircase rises at the whole number m: log p if m is a power of a prime p."""
    for p in range(2, m + 1):
        if m % p == 0:
            while m % p == 0:
                m //= p
            return math.log(p) if m == 1 else 0.0
    return 0.0


def staircase(x):
    return sum(step(m) for m in range(2, int(x) + 1))


def from_zeros(x, gammas):
    """The explicit formula, using only the zeros given."""
    log_x = math.log(x)
    waves = sum(math.cos(g * log_x - math.atan2(g, 0.5)) / math.hypot(0.5, g) for g in gammas)
    return x - 2 * math.sqrt(x) * waves - math.log(2 * math.pi) - 0.5 * math.log(1 - x ** -2)


def mean_miss(gammas, top):
    """Average distance between curve and staircase, as the page works it out."""
    xs = [START + (top + 0.9 - START) * i / (SAMPLES - 1) for i in range(SAMPLES)]
    return sum(abs(from_zeros(x, gammas) - staircase(x)) for x in xs) / SAMPLES


if __name__ == "__main__":
    zeros = load_zeros()
    with open(os.path.join(HERE, "clock.html"), encoding="utf-8") as f:
        page = re.search(r"const ZEROS = \[([^\]]*)\]", f.read())[1].replace("\n", "").split(",")
    want = [str(Decimal(z).quantize(Decimal("0.000001"))) for z in zeros]
    if page != want:
        sys.exit("The zeros in clock.html do NOT match data/zeta_zeros_1-2200.txt")
    print(f"The {len(page):,} zeros in clock.html match data/zeta_zeros_1-2200.txt\n")

    gammas = [float(z) for z in zeros]
    counts = [1, 10, 100, 365, 2200]
    print("     x  staircase" + "".join(f"{n:>7} zero{'s' if n > 1 else ' '}" for n in counts))
    for x in SPOTS:
        print(f"{x:>6} {staircase(x):>10.3f}" + "".join(f"{from_zeros(x, gammas[:n]):>13.3f}" for n in counts))
    print(f"{'mean miss':>17}" + "".join(f"{mean_miss(gammas[:n], 30):>13.3f}" for n in counts))
