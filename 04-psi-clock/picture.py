"""
Draws the four stills in README.md: the staircase, and the curve from 1, 10,
100 and 2,200 zeros.

Usage:
    python picture.py stills.svg
"""

import sys

from check_clock import SAMPLES, START, from_zeros, load_zeros, staircase, step

TOP, W, H, GAP = 30, 420, 200, 36
END = TOP + 0.9
PEAK = staircase(TOP) * 1.06


def px(x):
    return (x - START) / (END - START) * W


def py(y):
    return H - y / PEAK * H


def panel(gammas, left, top):
    stairs, y = [(START, 0)], 0.0
    for m in range(2, TOP + 1):
        if step(m):
            stairs += [(m, y), (m, y + step(m))]
            y += step(m)
    stairs += [(END, y), (END, 0)]
    xs = [START + (END - START) * i / (SAMPLES - 1) for i in range(SAMPLES)]
    curve = [(x, from_zeros(x, gammas)) for x in xs]
    path = lambda points: " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in points)
    label = f"{len(gammas):,} zero" + ("s" if len(gammas) > 1 else "")
    return (f'<g transform="translate({left},{top})"><text y="-10">{label}</text>'
            f'<polygon points="{path(stairs)}" fill="#d9dce1"/>'
            f'<polyline points="{path(curve)}" fill="none" stroke="#2563eb" stroke-width="1.8" stroke-linejoin="round"/></g>')


if __name__ == "__main__":
    gammas = [float(z) for z in load_zeros()]
    width, height = 2 * W + 3 * GAP, 2 * H + 3 * GAP + 8
    panels = [panel(gammas[:n], GAP + (i % 2) * (W + GAP), GAP + (i // 2) * (H + GAP + 8))
              for i, n in enumerate([1, 10, 100, 2200])]
    with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
                f'font-family="sans-serif" font-size="16" font-weight="600" fill="#111827">'
                f'<rect width="{width}" height="{height}" fill="#ffffff"/>\n' + "\n".join(panels) + "\n</svg>\n")
    print(f"wrote {sys.argv[1]}")
