"""
BBP (Bailey-Borwein-Plouffe) digit extraction for pi.

Computes the nth hexadecimal digit of pi WITHOUT computing any of the
digits before it. This is the algorithm that should reshape your intuition:
pi's digits aren't "discovered" sequentially like excavating a tunnel --
you can teleport to digit 1,000,000 directly.

The formula:
    pi = sum_{k=0}^{inf} (1/16^k) * (4/(8k+1) - 2/(8k+4) - 1/(8k+5) - 1/(8k+6))

The trick: to get the digit at position n, multiply by 16^n and keep only
the fractional part. Modular exponentiation (pow(16, n-k, m)) makes this
fast -- O(n log n) per digit, constant memory.

Usage:
    python bbp.py 0          # first hex digit after the point (should be 2)
    python bbp.py 1000000    # the millionth hex digit, in ~a second
    python bbp.py 0 --run 20 # 20 consecutive digits starting at 0
"""

import argparse


def _series(j: int, n: int) -> float:
    """Fractional part of sum_k 16^(n-k) / (8k + j)."""
    # Left sum: k = 0..n, use modular exponentiation to stay small
    s = 0.0
    for k in range(n + 1):
        denom = 8 * k + j
        s = (s + pow(16, n - k, denom) / denom) % 1.0
    # Right tail: k = n+1.., terms shrink geometrically, a few suffice
    t = 0.0
    k = n + 1
    while True:
        term = 16.0 ** (n - k) / (8 * k + j)
        if term < 1e-17:
            break
        t += term
        k += 1
    return (s + t) % 1.0


def hex_digit(n: int) -> int:
    """The nth hex digit of pi's fractional part (n=0 -> first digit, '2')."""
    x = (4 * _series(1, n) - 2 * _series(4, n)
         - _series(5, n) - _series(6, n)) % 1.0
    return int(x * 16)


def hex_digits(start: int, count: int) -> str:
    """A run of hex digits beginning at position `start`."""
    return "".join(f"{hex_digit(start + i):X}" for i in range(count))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Extract hex digits of pi via BBP")
    p.add_argument("position", type=int, help="0-based position after the hex point")
    p.add_argument("--run", type=int, default=1, help="number of consecutive digits")
    args = p.parse_args()

    out = hex_digits(args.position, args.run)
    print(f"pi hex digits @ {args.position}: {out}")
