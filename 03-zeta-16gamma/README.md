# Chapter 3: do the zeros lean at 16?

**No. On 1,800,000 zeros the project had never tested, the faint lean from
chapter 2 is gone. The same test, on the same zeros, picks out the prime numbers
almost perfectly.**

![Bar chart. The zeros' share in the middle half is above 50% at 2, 3, 4, 5, 7, 8, 9, 11 and 13, matching the predicted values, and at 50% for 6, 10, 12 and for the question, 16 gamma.](leans.svg)

## The question

The zeros of the Riemann zeta function are an endless list of numbers tied to the
primes. Write γ for the height of a zero. Multiply it by 16 and keep the
fractional part, written {16γ}. By chance, that should land in the middle half,
[¼, ¾), half the time.

[Chapter 2](../02-zeta-rerun/) found slightly more: 50.67% on zeros
2,201–100,000, then 50.21% on zeros 100,001–200,000. The first number was
noticed after looking at 28 different groups, so it needed a retest. The second
was that retest. It failed, but it leaned the same way, so a small real effect
was still possible.

## A test that can prove it works

If a test finds nothing, maybe there was nothing to find. Or maybe the test can't
see. So this one was also pointed at leans that are known to be real.

Every whole number x has a scale of its own, ln(x) / 2π. In 1911 Edmund Landau
published a formula that says the zeros lean at that scale when x is a prime or a
power of a prime, and don't when it isn't. The formula also says by how much.
Nothing in the test knows which numbers are prime. If the zeros point them out
anyway, the test can see.

The predictions, the pass mark and what each outcome would mean were written in
[PREREGISTRATION.md](PREREGISTRATION.md) and pushed to GitHub at 04:43:39 UTC on
2026-12-21, as commit `56ee4b7`. The run started after that.
[GitHub's own record of the push](provenance/github-activity-2026-12-21.json)
is saved here, because a commit's date is only what its author's clock said. It
also shows the results arriving an hour later, at 05:44:05 UTC.

## What happened

**The control passed.** All twelve numbers had to land within 0.15 points of
their prediction. The worst miss was 0.02 points.

| x | Predicted | Measured | |
|---|---|---|---|
| 2 | 52.383% | 52.385% | prime |
| 3 | 53.213% | 53.210% | prime |
| 4 | 51.795% | 51.797% | power of a prime |
| 5 | 53.781% | 53.775% | prime |
| 6 | 50.000% | 50.007% | |
| 7 | 53.928% | 53.933% | prime |
| 8 | 51.316% | 51.316% | power of a prime |
| 9 | 51.975% | 51.966% | power of a prime |
| 10 | 50.000% | 50.004% | |
| 11 | 53.923% | 53.942% | prime |
| 12 | 50.000% | 49.999% | |
| 13 | 53.877% | 53.864% | prime |

**The lean at 16 did not replicate.**

| Test on zeros 200,001–2,000,000 | Replicates if | Result |
|---|---|---|
| Share of zeros with {16γ} in [¼, ¾) | above 50.112% (z > 3) | 49.988%, z = −0.31 |

Chance alone strays this far from 50% about three times in four. If the lean were
really 0.21 points, as chapter 2 last saw it, z should have been near +5.6. The
prime leans shrink slowly as the zeros get higher. If this one did too, z should
still have been near +4.8.

**What that does and doesn't show.** It doesn't prove there is no lean at all. It
says that any lean toward the middle at this scale, over these zeros, is very
likely smaller than 0.05 points (95% confidence). The lean in chapter 2 was
what looking at 28 groups will sometimes give you.

The prime leans are not a discovery. They are Landau's formula at work, and they
are here to show what a real pattern looks like.

## The zeros

`compute_zeros.py` ran chapter 2's `rs_zeros.c`, unchanged, on four cores of a
laptop. It took 42 minutes. Before the test was run, `check_zeros.py` confirmed
three things:

- **The count is exact.** There are 1,800,000 zeros between a point just after
  zero 200,000 and a point just after zero 2,000,000.
- **None is missing or doubled.** S(T), which counts the zeros against a smooth
  formula, averages to zero. One missed zero would shift every later value by
  −1. Over 180 blocks of 10,000 zeros, the largest average was 0.0002.
- **The values are right.** Ten zeros spread over the range match
  [LMFDB](https://www.lmfdb.org/zeros/zeta/) to within 10⁻¹².

These zeros aren't new to mathematics. LMFDB holds about 100 billion. They are
here so that this record stands on its own, in the public domain.

## Reproduce everything

Run these from inside this folder (`cd 03-zeta-16gamma` from the top of the
repo):

    python test_chapter3.py                  # the scripts' own tests, 10 s
    python compute_zeros.py                  # about 40 minutes on a 4-core laptop
    python check_zeros.py data/zeta_zeros_*.txt
    python lean_test.py data/zeta_zeros_*.txt --json data/shares.json
    python picture.py data/shares.json leans.svg

The zeros are already in `data/`, so you can skip the second line. If you do run
it, it can be stopped and started again without losing its place. It keeps its
progress in `zeros_raw/`, which you can delete afterwards. The scripts need
Python 3.9 or newer, gcc, and nothing else.

For an independent check, Andrew Odlyzko publishes a
[table of 2,001,052 zeros](https://www-users.cse.umn.edu/~odlyzko/zeta_tables/)
computed separately. It is his work, so it isn't included here.

## What's in this folder

- `data/zeta_zeros_*.txt`: zeros 200,001–2,000,000 to 12 decimals, 100,000 to a
  file, each line a zero's number and its height
- `data/shares.json`: every number in the tables above, unrounded
- `leans.svg`: the picture, drawn from `shares.json`
- `compute_zeros.py`, `check_zeros.py`, `lean_test.py`, `picture.py`: the four
  steps, in order
- `rs_zeros.c`, `rs_coeffs.py`, `rs_coeffs.h`: the program that finds the zeros,
  copied unchanged from chapter 2
- `test_chapter3.py`: tests for the scripts, using zeros from chapter 2
- `PREREGISTRATION.md`, `provenance/`: the prediction, and the proof that it came
  first
