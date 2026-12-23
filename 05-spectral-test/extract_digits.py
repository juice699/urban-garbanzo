"""
Takes the first 7 hex digits after the point from each zero, as chapter 2 did,
and writes them out in one line.

Usage:
    python extract_digits.py OUT.txt ZEROS.txt...
"""

import sys


def seven(height):
    """floor(fraction * 16^7) as 7 hex digits, in whole-number arithmetic: no rounding."""
    whole, _, decimals = height.partition(".")
    if not whole.isdigit() or not decimals.isdigit():
        raise ValueError(f"not a height: {height}")
    return format(int(decimals) * 16 ** 7 // 10 ** len(decimals), "07X")


def load(paths):
    """(number, height as text) for each zero, in order, numbered one after another."""
    rows = []
    for path in paths:
        with open(path) as f:
            rows += [(int(n), height) for n, height in map(str.split, f)]
    rows.sort()
    if [n for n, _ in rows] != list(range(rows[0][0], rows[0][0] + len(rows))):
        raise ValueError("the zeros are not numbered one after another")
    return rows


if __name__ == "__main__":
    rows = load(sys.argv[2:])
    with open(sys.argv[1], "w") as f:
        f.write("".join(seven(height) for _, height in rows) + "\n")
    print(f"zeros {rows[0][0]:,} to {rows[-1][0]:,}: {7 * len(rows):,} hex digits")
