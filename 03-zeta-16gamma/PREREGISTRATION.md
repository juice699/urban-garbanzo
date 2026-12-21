# Pre-registration: the {16γ} lean, on 1,800,000 new zeros

Written and pushed **before** the test was run on zeros 200,001–2,000,000.
GitHub's record of when this push arrived shows that the predictions came first.
A few of those zeros had already been computed, to time the program. No lean was
measured on them (see "What was already looked at").

## The question

Write γ for a zero's height and {16γ} for the fractional part of 16 × γ. If the
zeros don't care about the scale 16, half of them have {16γ} in the middle half,
[¼, ¾). In chapter 2 slightly more than half did:

| Zeros | Share in the middle half | z |
|---|---|---|
| 2,201–100,000 | 50.67% | +4.16 |
| 100,001–200,000 | 50.21% | +1.32 |

The first row is where the lean was found, by looking at 28 groups after the
fact. The second was a pre-registered retest, which it failed. Both lean the
same way, so a smaller real effect wasn't ruled out. This test is about that.

## The data

Zeros **200,001–2,000,000**: 1,800,000 zeros, between heights 139,502.3 and
1,131,944.7. They are computed by `compute_zeros.py`, which runs chapter 2's
`rs_zeros.c` unchanged. `check_zeros.py` has to pass before anything is measured
on them. The test is then run once, on all of them.

## The control: can this test see a real lean?

Some scales have a lean that is known to be real. For a whole number x, take the
scale ln(x) / 2π. Landau's formula (1911) says the zeros lean there when x is a
prime or a power of a prime, and not otherwise. It also says by how much. For
the n zeros between heights T₁ and T₂, the share in the middle half should be

    1/2 + (T₂ − T₁) · Λ(x) · arctan(1/√x) / (π² · n)

where Λ(x) is ln p if x is a power of the prime p, and 0 if it isn't. For these
zeros, that predicts (`python lean_test.py --predict`):

| x | Predicted share | |
|---|---|---|
| 2 | 52.383% | prime |
| 3 | 53.213% | prime |
| 4 | 51.795% | power of a prime |
| 5 | 53.781% | prime |
| 6 | 50.000% | |
| 7 | 53.928% | prime |
| 8 | 51.316% | power of a prime |
| 9 | 51.975% | power of a prime |
| 10 | 50.000% | |
| 11 | 53.923% | prime |
| 12 | 50.000% | |
| 13 | 53.877% | prime |

**The control passes if all twelve measured shares are within 0.15 points of
these predictions.** That is 4 standard deviations of a share of 1,800,000
coin flips (0.037 points each).

## The test: {16γ}

**The lean replicates if z > 3, one-sided: a share above 50.112%.**

- If chance is all there is, that happens about 1 time in 741.
- If the lean is really 0.21 points, as last seen, it happens 99.6% of the time.
- If it is really 0.16 points, it happens 9 times in 10.

The formula above gives no reason for a lean here. The scale 16 is ln(x) / 2π
for x = e^(32π), a number with 44 digits, and even a prime that size would
produce a lean far too small to see. So the expected result is no lean.

## What the chapter will say

| Control | {16γ} | Verdict |
|---|---|---|
| Fails | either way | No verdict. The computation or the test is faulty, and the chapter says so and finds out why. |
| Passes | z > 3 | The lean replicated. It needs an explanation from someone who knows the theory. |
| Passes | z ≤ 3 | The lean did not replicate. The chapter gives the largest lean the data still allows. |

## What was already looked at

- **The control was tried on zeros 1–200,000** before this was written. All
  twelve numbers matched the formula, and so did every number up to 40.
- **A few of the new zeros have been computed already,** to see how long the run
  would take: 500 units of height starting at each of 139,502, 400,000, 500,000,
  700,000 and 1,131,000. That is about 0.25% of the range. A few were seen on
  screen, but no share was computed from them.
- **Ten of the new zeros were looked up in LMFDB** as reference values. They
  are listed in `check_zeros.py`.
- The scripts were tested only on zeros chapter 2 had already published.

## The commands

    python compute_zeros.py
    python check_zeros.py data/zeta_zeros_*.txt
    python lean_test.py data/zeta_zeros_*.txt --json data/shares.json
    python picture.py data/shares.json leans.svg
