"""
Compute zeros 200,001 to 2,000,000 of the Riemann zeta function.

Runs chapter 2's rs_zeros.c (copied unchanged) on stretches of height, several
at a time, then joins them, numbers the zeros and writes them to data/, 100,000
to a file.

  - Each stretch is scanned from a little before its start to a little past its
    end, and only the zeros inside it are kept. So a close pair of zeros sitting
    right at a join is still seen whole.
  - A finished stretch is saved in zeros_raw/. If the run is interrupted, start
    it again and it carries on from there.
  - The range begins just after zero 200,000 and ends just after zero 2,000,000.
    If it doesn't hold exactly 1,800,000 zeros, nothing is written.

Usage:
    python compute_zeros.py [--jobs 4]      # about 40 minutes on a 4-core laptop
"""

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST, LAST = 200_001, 2_000_000
# Between zeros 200,000 (139501.969...) and 200,001 (139502.643...), and between
# zeros 2,000,000 (1131944.471...) and 2,000,001 (1131944.928...), per LMFDB.
T_START, T_END = Decimal("139502.3"), Decimal("1131944.7")
STRETCH = Decimal(10_000)  # height covered by one stretch
OVERLAP = Decimal(2)       # extra height scanned at each end
STEPS = 8                  # scan steps per average gap between zeros
PER_FILE = 100_000


def build() -> str:
    exe, src = os.path.join(HERE, "rs_zeros"), os.path.join(HERE, "rs_zeros.c")
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.run(["gcc", "-O2", "-o", exe, src, "-lm"], check=True)
    return exe


def run_stretch(exe: str, lo: Decimal, hi: Decimal, raw_dir: str) -> str:
    """Scan one stretch, unless that is already done. Returns its file."""
    path = os.path.join(raw_dir, f"zeros_raw_{lo:012.3f}-{hi:012.3f}.txt")
    if not os.path.exists(path):
        with open(path + ".part", "w") as f:
            r = subprocess.run([exe, str(lo - OVERLAP), str(hi + OVERLAP), str(STEPS)],
                               stdout=f, stderr=subprocess.PIPE, text=True)
        if r.returncode or "no convergence" in r.stderr:
            raise RuntimeError(f"rs_zeros failed on {lo}-{hi}: {r.stderr}")
        os.replace(path + ".part", path)  # only a complete stretch gets this name
    return path


def compute(t_start: Decimal, t_end: Decimal, count: int, jobs: int, raw_dir: str,
            stretch: Decimal = STRETCH) -> list:
    """All zeros with t_start <= height < t_end. There must be exactly count."""
    exe = build()
    os.makedirs(raw_dir, exist_ok=True)
    edges = [t_start]
    while edges[-1] + stretch < t_end:
        edges.append(edges[-1] + stretch)
    edges.append(t_end)
    spans = list(zip(edges, edges[1:]))

    began = time.time()
    with ThreadPoolExecutor(jobs) as pool:
        # highest stretches first: they are the slowest
        work = [pool.submit(run_stretch, exe, lo, hi, raw_dir) for lo, hi in reversed(spans)]
        for i, w in enumerate(as_completed(work), 1):
            w.result()
            print(f"\r{i} of {len(spans)} stretches, {(time.time() - began) / 60:.1f} min",
                  end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)

    zeros = []
    for lo, hi in spans:
        with open(run_stretch(exe, lo, hi, raw_dir)) as f:
            zeros += [g for g in map(Decimal, f) if lo <= g < hi]
    if len(zeros) != count:
        raise ValueError(f"expected {count} zeros between {t_start} and {t_end}, found {len(zeros)}")
    return zeros


def write(zeros: list, first: int, out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    for i in range(0, len(zeros), PER_FILE):
        part = zeros[i:i + PER_FILE]
        path = os.path.join(out_dir, f"zeta_zeros_{first + i}-{first + i + len(part) - 1}.txt")
        with open(path, "w") as f:
            f.writelines(f"{first + i + k} {g:.12f}\n" for k, g in enumerate(part))
        print(f"wrote {os.path.relpath(path)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1))
    a = ap.parse_args()
    zeros = compute(T_START, T_END, LAST - FIRST + 1, a.jobs, os.path.join(HERE, "zeros_raw"))
    write(zeros, FIRST, os.path.join(HERE, "data"))


if __name__ == "__main__":
    main()
