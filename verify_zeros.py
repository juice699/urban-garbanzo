"""
Check the zeros computed by rs_zeros, then write the 100,000-zero data file.

  1. Accuracy:  zeros 650-2200 against pi-lab's 36-digit mpmath zeros.
  2. Nothing missed: S(T) = N(T) - theta(T)/pi - 1 at every zero. Its long-run
     average is 0. A missed or doubled zero would shift every later value by
     -1 or +1, so the averages over blocks of 10,000 zeros would jump.
  3. Numbering: zeros 99,998-100,002 and 199,998-200,002 against LMFDB,
     whose zeros (Platt's computation) are accurate to 2.5e-31.

Usage:
    ./rs_zeros 1000 139700 32 > zeros_raw.txt
    python verify_zeros.py data/zeta_zeros_1-2200.txt zeros_raw.txt --write data
"""

import argparse
import math
from decimal import Decimal

# https://www.lmfdb.org/zeros/zeta/list?N=99998&limit=5 and ?N=199998&limit=5
# (retrieved 2026-12-16)
LMFDB = {
    99998: "74919.0751611207705301042570629883081",
    99999: "74920.2597932588914365498488575369451",
    100000: "74920.8274989941867938492009469183467",
    100001: "74921.9297939584143077464583248196660",
    100002: "74922.5941752009198740934269457476480",
    199998: "139500.7324583663681243005592095860344",
    199999: "139501.2211739661446417130113758479742",
    200000: "139501.9690829795591104492636935494413",
    200001: "139502.6435908417829848090640719253428",
    200002: "139503.2465005789200835328096532388067",
}


def theta(t: float) -> float:
    """Riemann-Siegel theta function (asymptotic series, plenty for t > 1000)."""
    return (t / 2 * math.log(t / (2 * math.pi)) - t / 2 - math.pi / 8
            + 1 / (48 * t) + 7 / (5760 * t**3))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("reference")
    ap.add_argument("computed")
    ap.add_argument("--write")
    a = ap.parse_args()

    ref = [Decimal(line.split()[1]) for line in open(a.reference)]
    raw = [Decimal(x) for x in open(a.computed).read().split()]
    first = sum(1 for g in ref if g < 1000) + 1  # rs_zeros starts at t = 1000
    zeros = {first + i: g for i, g in enumerate(raw)}
    print(f"computed: {len(raw)} zeros, numbered {first} to {first + len(raw) - 1}")

    errs = {k: abs(zeros[k] - ref[k - 1]) for k in range(first, len(ref) + 1)}
    print(f"1. accuracy vs pi-lab's 36-digit zeros {first}-{len(ref)}: "
          f"worst difference {float(max(errs.values())):.1e}")
    for lo, hi in [(1000, 1500), (1500, 2000), (2000, 2724)]:
        band = [e for k, e in errs.items() if lo <= ref[k - 1] < hi]
        print(f"   t in [{lo}, {hi}): worst {float(max(band)):.1e}")

    vals = [float(zeros[k]) for k in sorted(zeros)]
    assert all(b > a for a, b in zip(vals, vals[1:])), "zeros out of order"
    S = [(k - 0.5) - theta(float(zeros[k])) / math.pi - 1 for k in sorted(zeros)]
    blocks = [sum(S[i:i + 10000]) / len(S[i:i + 10000]) for i in range(0, len(S), 10000)]
    print(f"2. S(T) at every zero: range [{min(S):.2f}, {max(S):.2f}]; block averages:")
    print("   " + " ".join(f"{m:+.3f}" for m in blocks))
    assert all(abs(m) < 0.2 for m in blocks), "a zero was missed or doubled"

    print("3. LMFDB spot check:")
    for k, v in LMFDB.items():
        print(f"   zero {k}: ours {zeros[k]}  LMFDB {v[:22]}  diff {float(abs(zeros[k] - Decimal(v))):.0e}")
        assert abs(zeros[k] - Decimal(v)) < Decimal("1e-9")

    if a.write:
        q = Decimal("1e-12")
        for lo, hi in [(1, 100000), (100001, 200000)]:
            path = f"{a.write}/zeta_zeros_{lo}-{hi}.txt"
            with open(path, "w") as f:
                for k in range(lo, hi + 1):
                    g = ref[k - 1] if k <= len(ref) else zeros[k]
                    f.write(f"{k} {g.quantize(q)}\n")
            print(f"wrote {path}")
        print(f"(zeros 1-{len(ref)} from pi-lab's file, the rest from rs_zeros; 12 decimals)")


if __name__ == "__main__":
    main()
