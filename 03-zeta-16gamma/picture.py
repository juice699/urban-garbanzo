"""
Draw how far the zeros lean at each number's scale, next to {16 * gamma}.

Usage:
    python picture.py data/shares.json leans.svg
"""

import json
import math
import sys

INK, SOFT, HAIR, PAPER = "#191919", "#666666", "#dddddd", "#ffffff"
BLUE, ORANGE = "#257de0", "#f47230"
WIDTH, LEFT, RIGHT = 720, 190, 70  # the plot runs from LEFT to WIDTH - RIGHT
TOP, ROW, BAR = 118, 27, 16


def draw(result: dict) -> str:
    rows = [(str(r["x"]), r["kind"], r["measured"], r["predicted"], BLUE) for r in result["numbers"]]
    sixteen = ("{16\u03b3}", "the question", result["sixteen"]["measured"], None, ORANGE)
    top_lean = math.ceil(100 * max(max(m, p or 0) - 0.5 for _, _, m, p, _ in rows + [sixteen]))
    per_point = (WIDTH - LEFT - RIGHT) / top_lean
    bottom = TOP + ROW * len(rows)
    height = bottom + 14 + ROW + 44
    out = []

    def text(x, y, s, size=13, fill=INK, anchor="start", weight="normal"):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
                   f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')

    def line(x1, y1, x2, y2, stroke, width=1):
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{stroke}" stroke-width="{width}"/>')

    def row(y, label, kind, measured, predicted, colour, digits):
        mid = y + ROW / 2
        text(56, mid + 4.5, label, 14, anchor="end", weight="bold")
        text(68, mid + 4.5, kind, 12, SOFT)
        length = 100 * (measured - 0.5) * per_point
        x0, w = (LEFT + min(length, 0), abs(length))
        out.append(f'<rect x="{x0:.1f}" y="{mid - BAR / 2:.1f}" width="{w:.1f}" height="{BAR}" '
                   f'rx="{min(3, w / 2):.1f}" fill="{colour}"/>')
        end = LEFT + max(length, 0)
        if predicted is not None and predicted > 0.5:
            tick = LEFT + 100 * (predicted - 0.5) * per_point
            line(tick, mid - BAR / 2 - 3, tick, mid + BAR / 2 + 3, INK, 2)
            end = max(end, tick)
        text(end + 8, mid + 4.5, f"{100 * measured:.{digits}f}%", 12)

    text(20, 30, "The zeros lean at primes and their powers", 18, weight="bold")
    text(20, 51, f"Share of zeros {result['first']:,} to {result['last']:,} that land in the middle half "
                 "at each number\u2019s scale.", 13, SOFT)
    out.append(f'<rect x="20" y="66" width="14" height="10" rx="2" fill="{BLUE}"/>')
    text(40, 75, "measured", 12, SOFT)
    line(113, 63, 113, 79, INK, 2)
    text(121, 75, "predicted by Landau\u2019s formula (1911)", 12, SOFT)

    for point in range(top_lean + 1):
        x = LEFT + point * per_point
        line(x, TOP - 4, x, bottom + 14 + ROW + 4, SOFT if point == 0 else HAIR)
        text(x, TOP - 11, "50% (chance)" if point == 0 else f"{50 + point}%", 11, SOFT, "middle")
    for i, r in enumerate(rows):
        row(TOP + i * ROW, *r, digits=1)
    line(20, bottom + 7, WIDTH - 20, bottom + 7, HAIR)
    row(bottom + 14, *sixteen, digits=2)
    text(20, height - 14, "Bars start at 50%, not at zero: they show the lean, not the whole share.", 11, SOFT)

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
            f'viewBox="0 0 {WIDTH} {height}" font-family="system-ui, sans-serif">\n'
            f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>\n' + "\n".join(out) + "\n</svg>\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1]) as f:
        svg = draw(json.load(f))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(svg)
