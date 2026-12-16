"""
Riemann's explicit formula: reconstruct the primes from the zeta zeros.

The Chebyshev function psi(x) is a staircase that jumps by log(p) at every
prime power p^k (so it jumps at 2, 3, 4, 5, 7, 8, 9, 11, 13, 16, ...).
The explicit formula says this staircase equals a sum of smooth waves:

    psi(x) = x - sum_rho x^rho / rho - log(2*pi) - (1/2) log(1 - x^-2)

where rho = 1/2 + i*gamma runs over the nontrivial zeros. Pairing each zero
with its conjugate turns the sum into real oscillations:

    x^rho/rho + conj = 2*sqrt(x) * cos(gamma*log(x) - phase) / |rho|

Each zero contributes one wave. With few zeros you get a smooth ramp;
add more and corners sharpen at EXACTLY the prime powers. The primes are
interference fringes of the zeta zeros.

Usage:
    python explicit_formula.py zeta_zeros_1-2200.txt
"""

import math
import sys


def true_psi(x: float) -> float:
    """Chebyshev psi(x) = sum of log(p) over prime powers p^k <= x."""
    total = 0.0
    n = int(x)
    # von Mangoldt: Lambda(m) = log p if m = p^k
    for m in range(2, n + 1):
        # find if m is a prime power
        p = smallest_prime_factor(m)
        q = m
        while q % p == 0:
            q //= p
        if q == 1:
            total += math.log(p)
    return total


def smallest_prime_factor(m: int) -> int:
    i = 2
    while i * i <= m:
        if m % i == 0:
            return i
        i += 1
    return m


def psi_from_zeros(x: float, gammas: list[float]) -> float:
    """Explicit-formula approximation of psi(x) using the given zeros."""
    if x <= 1:
        return 0.0
    lx = math.log(x)
    sq = math.sqrt(x)
    osc = 0.0
    for g in gammas:
        mod = math.hypot(0.5, g)          # |1/2 + i*gamma|
        phase = math.atan2(g, 0.5)        # arg(1/2 + i*gamma)
        osc += math.cos(g * lx - phase) / mod
    return x - 2 * sq * osc - math.log(2 * math.pi) - 0.5 * math.log(1 - x**-2)


def load_gammas(path: str) -> list[float]:
    out = []
    for line in open(path):
        parts = line.split()
        out.append(float(parts[-1]))
    return sorted(out)


if __name__ == "__main__":
    zeros_file = sys.argv[1] if len(sys.argv) > 1 else "zeta_zeros_1-2200.txt"
    gammas = load_gammas(zeros_file)
    print(f"loaded {len(gammas)} zeros\n")
    print(f"{'x':>6} {'true psi':>10} {'10 zeros':>10} {'100 zeros':>10} {'all zeros':>10}")
    for x in [2.5, 4.5, 6.5, 10.5, 16.5, 20.5, 29.5]:
        t = true_psi(x)
        a = psi_from_zeros(x, gammas[:10])
        b = psi_from_zeros(x, gammas[:100])
        c = psi_from_zeros(x, gammas)
        print(f"{x:>6} {t:>10.3f} {a:>10.3f} {b:>10.3f} {c:>10.3f}")
