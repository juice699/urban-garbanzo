# Chapter 2: pi-lab, part 2

**The zeta-digit anomaly, retested on 197,800 zeros it had never seen. It's
definitively boring, and a second anomaly turned up and died along the way.**

[Chapter 1](../01-pi-lab/) (pi-lab, the original) ended Act III with an open
thread. A chi-square anomaly in the hex
digits of the Riemann zeta zeros (p = 0.004 on the first 300 zeros) had already
died on 1,900 fresh zeros (p = 0.20). Its README asked for a rerun at 100,000
zeros to take it "from 'unremarkable' to 'definitively boring' — or not." This
is that rerun.

## The zeros

Odlyzko's table wasn't reachable from the machine that did this work, so the
zeros were computed from scratch. `rs_zeros.c` evaluates Hardy's Z(t) with the
Riemann–Siegel formula and its five classical correction terms in 80-bit long
double. It steps through t at 1/32 of the average zero spacing and refines
every sign change with Brent's method. All 199,665 zeros between t = 1,000 and
139,700 take about 100 seconds on one core. `verify_zeros.py` runs three checks:

- **Accuracy.** Zeros 650–2,200 match pi-lab's 36-digit mpmath zeros to within
  6.4 × 10⁻¹¹, and the error shrinks with height (7.8 × 10⁻¹² above t = 2,000).
  Each correction term cuts the error the way it should: 4.6 × 10⁻⁴ with one
  term, then 1.0 × 10⁻⁵, 2.8 × 10⁻⁸, 4.3 × 10⁻⁹ and 6.4 × 10⁻¹¹ with all
  five. That checks the formulas. (`rs_zeros`' fourth argument sets the number
  of terms.)
- **Nothing missed.** S(T) = N(T) − θ(T)/π − 1 averages to zero. One missed
  zero would shift every later value by −1. Averaged over each block of 10,000
  zeros, S(T) comes out 0.000 in all 20 blocks.
- **Numbering.** Zeros 99,998–100,002 and 199,998–200,002 agree with
  [LMFDB](https://www.lmfdb.org/zeros/zeta/)'s values to within 2 × 10⁻¹⁴.
  Zero number 100,000 is 74920.827498994…

## Act VI: the rerun

The method is Act III's, unchanged: take the fractional part of each zero,
write it in hex, read the digits off in order, and feed them to pi-lab's
`randomness_tests.py`. The precision supports 7 hex digits per zero. For all
683 zeros between t = 2,000 and 2,724, the first 7 digits match the 36-digit
reference exactly; at 8 digits, 4 zeros differ. Zeros 2,201–100,000 had never
been tested: 97,800 zeros, 684,600 digits.

| Test | Original 300 zeros† | Fresh 1,900 | **Fresh 97,800** |
|---|---|---|---|
| Monobit | 0.28 | 0.53 | 0.072 |
| Runs | 0.76 | 0.26 | **0.0098 fail** |
| Chi-square | **0.004 fail** | 0.20 | 0.25 |

† As reported in pi-lab. These can't be re-derived from its data file (see
the erratum below).

The chi-square anomaly is gone for good. On 7,200 digits, p = 0.004 means
χ² = 33.5, which is 18.5 above the 15 that pure chance predicts. A real
effect's excess grows in proportion to sample size, so this sample should show
χ² near 1,774. It shows 18.3.

## Act VII: the anomaly that showed up instead

The runs test failed instead, though only just: p = 0.0098. Splitting the
runs count by where each pair of adjacent bits sits put the excess in one
place. The first two bits of each zero's second hex digit differ 50.67% of the
time instead of 50% (z = +4.2), and that digit's chi-square was p = 0.011.
Those two bits differ exactly when the fractional part of 16γ falls in
[¼, ¾). So the signal says {16γ} lands in the middle half a little too often.

That signal came from looking at 28 groups after the fact, which is how
Act III's p = 0.004 was born, so it got the same treatment. The predictions
went into [PREREGISTRATION.md](PREREGISTRATION.md) and were pushed to GitHub
(commit `48c2664`, 2026-12-16 05:59 UTC) before zeros 100,001–200,000 were
computed. Then:

| Pre-registered test, zeros 100,001–200,000 | Replicates if | Result |
|---|---|---|
| Runs test | p < 0.01 | p = 0.067 |
| Share of zeros with {16γ} in [¼, ¾) | z > 2.33 | 50.21%, z = +1.32 |
| Second-digit chi-square (reported only) | — | p = 0.66 |

Neither test replicated. At the size first seen, the effect should have given
z ≈ +4.2; the fresh zeros gave +1.32. Monobit (0.73) and chi-square (0.74)
pass too, so the second anomaly was a fluctuation like the first. It does lean
the same way, so a much smaller effect isn't ruled out. Odlyzko's
2,001,052-zero table, precise enough for the second hex digit, could settle
that.

> `PREREGISTRATION.md` was moved into this folder on 2026-12-16 when the
> project was gathered into one repo. Its text is unchanged from commit
> `48c2664`, where it was
> [first published](https://github.com/juice699/urban-garbanzo/blob/48c2664/PREREGISTRATION.md).
>
> A commit's own date is whatever its author's clock said, so the evidence
> is GitHub's record of when each push arrived. That record was saved on
> 2026-12-16 from GitHub's repository activity API to
> [provenance/github-activity-2026-12-16.json](provenance/github-activity-2026-12-16.json).
> It shows the branch created at `48c2664` at 05:59:25 UTC, and the results
> (`58c7991`) pushed at 06:04:26 UTC.

## Bonus: Act IV at 100,000 zeros

`spacings.py`, unchanged, on the first 100,000 zeros:

```
99999 spacings, mean = 1.0000 (unfolding sanity check, ~1)
gaps below 0.25: 1204  |  Poisson would predict ~22120
minimum gap: 0.022

     s  measured     GUE  Poisson
 0.125     0.048   0.050    0.882
 0.375     0.335   0.381    0.687
 0.625     0.760   0.770    0.535
 0.875     0.993   0.936    0.417
 1.125     0.856   0.819    0.325
 1.375     0.552   0.552    0.253
 1.625     0.280   0.297    0.197
 1.875     0.118   0.130    0.153
 2.125     0.043   0.047    0.119
```

With more zeros, the fit to the GUE curve tightens. At 2,200 zeros these bins
missed it by as much as 38%. At 100,000 the worst miss is 12% (near s = 0.4),
and every other bin is within 10%. Some leftover mismatch is expected at these
heights: the zeros behave like random matrices of a modest, finite size rather
than the infinite limit (Bogomolny, Bohigas, Leboeuf & Monastra,
[J. Phys. A 39, 10743 (2006)](https://arxiv.org/abs/math/0602270)).

## Erratum for pi-lab

In pi-lab's `data/zeta_zeros_1-2200.txt`, zeros 201–300 were saved with 15–17
significant digits (ordinary float precision) instead of ~36. Their hex digits
past about the 10th are artifacts of that rounding. Rerunning the original-300
test on that file gives monobit 0.86, runs 0.20 and chi-square **0.017**, not
the reported 0.28, 0.76 and 0.004. All 2,200 zeros together give chi-square
0.076, not 0.07. Nothing else is affected: every command in pi-lab's "Reproduce
everything" section still reproduces, and the 1,900-zero replication used only
full-precision zeros. A note saying so sits at the top of
[chapter 1's README](../01-pi-lab/README.md).

## Reproduce everything

Run these from inside this folder (`cd 02-zeta-rerun` from the top of the
repo):

    python rs_coeffs.py > rs_coeffs.h        # Riemann–Siegel correction terms
    gcc -O2 -o rs_zeros rs_zeros.c -lm
    ./rs_zeros 1000 139700 32 > zeros_raw.txt    # ~100 s
    python verify_zeros.py data/zeta_zeros_1-2200.txt zeros_raw.txt --write data
    python digit_test.py data/zeta_zeros_1-100000.txt --out data/zeta_hex_100k.txt
    python digit_test.py data/zeta_zeros_100001-200000.txt --first 100001 --out data/zeta_hex_200k.txt
    python spacings.py data/zeta_zeros_1-100000.txt

The data files are already in `data/`, so you can start from the fifth line.
The first four rebuild and check the zeros from nothing. Python needs nothing
beyond the standard library; the C needs only gcc and libm.

## What's in data/

- `zeta_zeros_1-2200.txt`: pi-lab's 36-digit mpmath zeros, unchanged (with the
  201–300 caveat above)
- `zeta_zeros_1-100000.txt`: zeros 1–2,200 from that file and 2,201–100,000
  from `rs_zeros`, all to 12 decimals
- `zeta_zeros_100001-200000.txt`: from `rs_zeros`, to 12 decimals
- `zeta_hex_100k.txt`: the 684,600 hex digits tested in Act VI
- `zeta_hex_200k.txt`: the 700,000 hex digits of the pre-registered test

`randomness_tests.py` and `spacings.py` are copied unchanged from chapter 1
([`../01-pi-lab/`](../01-pi-lab/)).
