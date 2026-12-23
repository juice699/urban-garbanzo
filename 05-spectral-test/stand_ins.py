"""
A forecast of the spectral test on zeros 200,001-2,000,000, made without
looking at them. It turned out to be biased; PREREGISTRATION.md explains how.

The gaps between zeros shrink slowly with height, but once they are measured in
units of the average gap they look the same everywhere. So zeros 100,001-200,000,
published in chapter 2, are squeezed to the average gap found higher up, 18
times over, to make 1,800,000 stand-ins. The real test is then run on those.
Four sets of stand-ins, each slid by another quarter of a gap, steady the numbers.

--rehearse does the same one step lower, where the answer is already published:
from zeros 2,201-100,000 it predicts zeros 100,001-200,000.

Usage:
    python stand_ins.py ../02-zeta-rerun/data [--rehearse]
"""

import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from extract_digits import load
from spectral_test import LIMIT, judge, same_share, streams, yardstick


def place(t):
    """The smooth count of zeros up to height t (Riemann-Siegel theta, over pi, plus 1)."""
    return (t / 2 * math.log(t / (2 * math.pi)) - t / 2 - math.pi / 8 + 1 / (48 * t)) / math.pi + 1


def height(x, t):
    """The height whose place is x. Newton's method, starting from t."""
    for _ in range(50):
        step = (place(t) - x) * 2 * math.pi / math.log(t / (2 * math.pi))
        t -= step
        if abs(step) < 1e-9:
            return t
    raise ArithmeticError("no height found")


def stand_ins(places, shift, copies, slide):
    out, t = [], 1000.0
    for c in range(1, copies + 1):
        for x in places:
            t = height(x + c * shift + slide, t)
            out.append(format(int(t % 1 * 16 ** 7), "07X"))
    return "".join(out)


def one(job):
    places, shift, copies, slide, yard = job
    s = streams(stand_ins(places, shift, copies, slide))
    return {name: judge(stream, yard) for name, stream in s.items()}, same_share(s["first_bits"])


if __name__ == "__main__":
    low = "--rehearse" in sys.argv
    folder = sys.argv[1]
    if low:   # 97,800 zeros moved up by 97,800 places, then 2,200 short of the full range
        rows = [r for r in load([os.path.join(folder, "zeta_zeros_1-100000.txt")]) if r[0] > 2200]
        shift, copies = 97_800, 1
    else:
        rows = load([os.path.join(folder, "zeta_zeros_100001-200000.txt")])
        shift, copies = 100_000, 18
    places = [place(float(h)) for _, h in rows]
    yard = yardstick()
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(one, [(places, shift, copies, q / 4, yard) for q in range(4)]))
    print(f"4 sets of {len(places) * copies:,} stand-ins; a stream fails if |z| > {LIMIT:.0f}\n")
    for name in results[0][0]:
        sets = [r[0][name] for r in results]
        print(f"{name:<22} mean d {sum(s['mean_d'] for s in sets) / 4:+.3f}   z "
              + "  ".join(f"{s['z']:+7.2f}" for s in sets) + f"   average {sum(s['z'] for s in sets) / 4:+.2f}")
    print("\nsame first bit         " + "  ".join(f"{100 * r[1]:.3f}%" for r in results)
          + f"   average {25 * sum(r[1] for r in results):.3f}%")
