"""
The spectral (DFT) test of NIST SP 800-22, on the digits of the zeta zeros.

The test turns each bit into +1 or -1 and takes the Fourier transform of a
block of them. A repeating pattern makes some frequencies too strong and others
too weak. In random bits, 95% of the peaks lie below a known height. NIST
measures how far the count is from 95%, in standard deviations, and calls that d.

One block says little, so this averages d over all the blocks of a stream.
NIST's formula for d is slightly off even on random bits, so the average is
compared with what 8,192 blocks of random bits give, not with NIST's formula.
The random bits come from SHAKE-256, a cryptographic function, so everyone gets
the same ones.

The zeros' digits are read three ways, as PREREGISTRATION.md explains, and a
stream of random bits as long as the first is tested beside them.

Usage:
    gcc -O2 -o dft dft.c -lm
    python spectral_test.py data/zeta_hex_200001-2000000.txt --json data/results.json
    python spectral_test.py ../01-pi-lab/data/pi_digits_50k.txt --plain
"""

import argparse
import hashlib
import json
import math
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK = 16384          # bits in a block
RANDOM_BLOCKS = 8192   # blocks of random bits that set the yardstick
LIMIT = 3.0            # a stream fails if |z| is above this
PER_ZERO = 7           # hex digits kept of each zero, as in chapter 2

# Written before the test was run on zeros 200,001-2,000,000 (PREREGISTRATION.md)
PREDICTED = {"first_bits": "fails", "without_first_digit": "passes", "control": "passes"}
SHARE_BAND = (0.33, 0.38)


def bits(digits):
    return format(int(digits, 16), f"0{4 * len(digits)}b")


def random_bits(name, blocks):
    return bits(hashlib.shake_256(f"pi-lab chapter 5: {name}".encode()).hexdigest(blocks * BLOCK // 8))


def d_value(below, n):
    """NIST's d: the peaks below the threshold, against the 95% expected."""
    return (below - 0.95 * n / 2) / math.sqrt(n * 0.95 * 0.05 / 4)


def p_value(d):
    return math.erfc(abs(d) / math.sqrt(2))


def blocks_d(stream, n=BLOCK):
    """d for each whole block of n bits. The slow part is dft.c."""
    with tempfile.TemporaryFile() as f:
        f.write(stream.encode())
        f.seek(0)
        out = subprocess.run([os.path.join(HERE, "dft"), str(n)], stdin=f, capture_output=True, text=True, check=True)
    return [d_value(int(line), n) for line in out.stdout.split()]


def mean_sd(values):
    m = sum(values) / len(values)
    return m, math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1))


def first_bits(digits):
    """One bit for each zero: 1 if its fractional part is at least 1/2."""
    return "".join("1" if c in "89ABCDEF" else "0" for c in digits[::PER_ZERO])


def streams(digits):
    """The three ways the zeros' digits are read, from one string of 7 hex digits per zero."""
    return {
        "all": bits(digits),
        "first_bits": first_bits(digits),
        "without_first_digit": bits("".join(digits[i + 1:i + PER_ZERO] for i in range(0, len(digits), PER_ZERO))),
    }


def judge(stream, yardstick):
    ds = blocks_d(stream)
    if len(ds) < 2:
        raise ValueError(f"a stream of {len(stream):,} bits has fewer than 2 blocks of {BLOCK:,}")
    mean, _ = mean_sd(ds)
    base, sd = yardstick
    z = (mean - base) / (sd * math.sqrt(1 / len(ds) + 1 / RANDOM_BLOCKS))
    return {"bits": len(stream), "blocks": len(ds), "mean_d": mean, "z": z, "fails": abs(z) > LIMIT,
            "blocks_below_1_percent": sum(p_value(d) < 0.01 for d in ds)}


def same_share(bits_):
    """How often two zeros in a row have the same first bit. Chance says 50%."""
    return sum(a == b for a, b in zip(bits_, bits_[1:])) / (len(bits_) - 1)


def yardstick():
    return mean_sd(blocks_d(random_bits("yardstick", RANDOM_BLOCKS)))


def run(digits, yard):
    if len(digits) % PER_ZERO:
        raise ValueError(f"the digits are not {PER_ZERO} to a zero")
    s = streams(digits)
    s["control"] = random_bits("control", len(s["all"]) // BLOCK)
    return {"zeros": len(digits) // PER_ZERO, "yardstick": {"mean_d": yard[0], "sd": yard[1]},
            "streams": {name: judge(stream, yard) for name, stream in s.items()},
            "same_first_bit": same_share(s["first_bits"])}


def verdicts(r):
    """Each pre-registered prediction, right or wrong. None if the control failed."""
    if r["streams"]["control"]["fails"]:
        return None
    out = {name: (r["streams"][name]["fails"] == (want == "fails")) for name, want in PREDICTED.items() if name != "control"}
    out["same_first_bit"] = SHARE_BAND[0] <= r["same_first_bit"] <= SHARE_BAND[1]
    return out


def show(r):
    print(f"{r['zeros']:,} zeros. Random bits: mean d = {r['yardstick']['mean_d']:+.4f}, sd = {r['yardstick']['sd']:.4f}\n")
    print(f"{'stream':<22}{'blocks':>7}{'mean d':>9}{'z':>9}   {'p < 0.01':<12} {'result':<8} predicted")
    for name, s in r["streams"].items():
        print(f"{name:<22}{s['blocks']:>7}{s['mean_d']:>+9.3f}{s['z']:>+9.2f}   {s['blocks_below_1_percent']:>4} blocks   "
              f"{'FAILS' if s['fails'] else 'passes':<8} {PREDICTED.get(name, 'no prediction')}")
    lo, hi = SHARE_BAND
    print(f"\nTwo zeros in a row have the same first bit: {100 * r['same_first_bit']:.3f}% "
          f"(predicted {100 * lo:.0f}% to {100 * hi:.0f}%)")
    v = verdicts(r)
    if v is None:
        print("\nThe random control FAILED, so there is no verdict: the test itself is faulty.")
    else:
        print("\nPredictions right: " + ", ".join(f"{k} {'yes' if ok else 'NO'}" for k, ok in v.items()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("digits")
    ap.add_argument("--plain", action="store_true", help="test the hex digits as one stream, as for pi")
    ap.add_argument("--json")
    a = ap.parse_args()
    with open(a.digits) as f:
        digits = "".join(f.read().split())
    yard = yardstick()
    if a.plain:
        s = judge(bits(digits), yard)
        print(f"{len(digits):,} hex digits, {s['blocks']} blocks: mean d {s['mean_d']:+.3f}, z {s['z']:+.2f}, "
              f"{'FAILS' if s['fails'] else 'passes'}")
    else:
        result = run(digits, yard)
        show(result)
        if a.json:
            with open(a.json, "w") as f:
                json.dump({**result, "verdicts": verdicts(result)}, f, indent=1)
                f.write("\n")
