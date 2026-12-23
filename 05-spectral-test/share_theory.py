"""
How often two zeros in a row have the same first bit, from theory alone.

The first bit says whether a zero's fractional part is below or above 1/2. If
that part is spread evenly, and the gap g to the next zero doesn't depend on it,
the next zero lands in the same half with probability 1 - 2 * (distance from g
to the nearest whole number). Gaps are the local mean gap, 2 pi / ln(t / 2 pi),
times a spacing drawn from the Wigner surmise, the usual approximation to the
gaps between zeros (chapter 1, Act IV).

Usage:
    python share_theory.py
"""

import math

from stand_ins import height

STEP = 0.0005
SPACINGS = [(i + 0.5) * STEP for i in range(int(5 / STEP))]
WEIGHTS = [32 / math.pi ** 2 * s * s * math.exp(-4 * s * s / math.pi) * STEP for s in SPACINGS]


def same_given_gap(mean_gap):
    return sum(w * (1 - 2 * abs(mean_gap * s - round(mean_gap * s))) for s, w in zip(SPACINGS, WEIGHTS))


def share(first, last, every):
    t, out = 1000.0, []
    for n in range(first, last + 1, every):
        t = height(n - 0.5, t)
        out.append(same_given_gap(2 * math.pi / math.log(t / (2 * math.pi))))
    return sum(out) / len(out)


if __name__ == "__main__":
    for first, last, every in ((2201, 100000, 500), (100001, 200000, 500), (200001, 2000000, 2000)):
        print(f"zeros {first:,} to {last:,}: {100 * share(first, last, every):.2f}%")
