"""
Nearest-neighbor spacing statistics of the zeta zeros vs GUE.

Takes the imaginary parts of the nontrivial zeros, unfolds the gaps
(rescales by local density log(g/2pi)/2pi so the mean spacing is 1),
and compares the spacing distribution against two models:

  Poisson  p(s) = exp(-s)                      (uncorrelated random points)
  GUE      p(s) = (32/pi^2) s^2 exp(-4s^2/pi)  (random matrix eigenvalues,
                                                Wigner surmise)

Uncorrelated points crowd: small gaps are the MOST likely. Zeta zeros
repel: with 2,199 gaps, Poisson predicts ~486 below 0.25 and the zeros
produce 17. The distribution tracks the GUE curve — the Montgomery-
Odlyzko phenomenon.

Usage:
    python spacings.py data/zeta_zeros_1-2200.txt
"""

import math
import sys


def main(path: str) -> None:
    zs = sorted(float(line.split()[-1]) for line in open(path))
    sp = []
    for a, b in zip(zs, zs[1:]):
        dens = math.log(a / (2 * math.pi)) / (2 * math.pi)
        sp.append((b - a) * dens)
    n = len(sp)
    print(f"{n} spacings, mean = {sum(sp)/n:.4f} (unfolding sanity check, ~1)")
    small = sum(1 for s in sp if s < 0.25)
    print(f"gaps below 0.25: {small}  |  Poisson would predict ~{n*(1-math.exp(-0.25)):.0f}")
    print(f"minimum gap: {min(sp):.3f}\n")
    print(f"{'s':>6} {'measured':>9} {'GUE':>7} {'Poisson':>8}")
    w = 0.25
    bins = [0] * 12
    for s in sp:
        i = int(s / w)
        if i < 12:
            bins[i] += 1
    for i, b in enumerate(bins):
        m = w * (i + 0.5)
        emp = b / (n * w)
        gue = (32 / math.pi**2) * m * m * math.exp(-4 * m * m / math.pi)
        poi = math.exp(-m)
        print(f"{m:>6.3f} {emp:>9.3f} {gue:>7.3f} {poi:>8.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/zeta_zeros_1-2200.txt")
