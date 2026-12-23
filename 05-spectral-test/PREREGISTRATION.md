# Pre-registration: the spectral test on 1,800,000 zeros

Written and pushed **before** the spectral test was run on the digits of zeros
200,001–2,000,000. GitHub's record of when this push arrived shows that the
predictions came first.

## The question

NIST SP 800-22 is a set of 15 tests that laboratories use to check
random-number generators. Chapters 1 and 2 ran three of them on the zeros'
digits. Every failure they found died on fresh data.

This chapter adds a fourth, the **spectral test**. It turns each bit into +1 or
−1, takes the Fourier transform of a block of them, and counts how many of the
frequencies are unusually strong. Random bits have a known count. A repeating
pattern changes it. NIST expresses the difference as a number d, which is about
0 for random bits and lies between −3 and +3 about 99.7% of the time.

The digits are made as in chapter 2. Take the fractional part of each zero's
height γ, write it in base 16, and keep the first 7 hex digits.

## What was already looked at

While trying the test out on published data, something showed up. It is the
reason for the predictions below, and it was found by looking, so this list is
complete.

- **Data looked at:** the digits of zeros 2,201–200,000 (chapter 2) and pi's
  50,000 hex digits (chapter 1), plus random bits from SHAKE-256.
- **Ways of reading the digits tried:** all 7 digits, the first digit alone, the
  second digit alone, the digits without the first, and the first bit alone. The
  correlations between each of the first 7 bits of a zero and the same bit 1 to
  12 zeros later were also measured.
- **Block sizes tried:** 1,024, 16,384, 65,536 and 1,048,576 bits. **16,384 was
  chosen after looking,** because larger blocks leave the first-bit stream of
  100,000 zeros with only one block or none.
- **What showed up:** the first bit fails badly. It says whether a zero's
  fractional part is below or above ½, and two zeros in a row share it only
  44.86% of the time for zeros 2,201–100,000, and 40.35% for 100,001–200,000.
  Chance says 50%. The digits after the first looked like chance.
- **Attempts to forecast the fresh zeros:** two methods (below). Both are
  reported with their errors.
- **The fresh zeros:** chapter 3 computed them and published their leans at
  other scales, and their heights have been seen. **No statistic in this chapter
  has been computed on them.**

## Why the first bit fails

The zeros keep their distance from each other: they almost never come close,
and their gaps vary less than random points' would (chapter 1, Act IV). Around
zero 150,000 the average gap is about 0.63, so stepping to the next zero usually
moves the fractional part by about 0.63, and the first bit tends to flip. This
follows from what is already known about the gaps. It is not a new property of
the digits. NIST's tests simply never compare a zero with the next one, so
they couldn't see it.

The average gap shrinks slowly with height, from 0.63 to 0.52 over the fresh
range. A gap near 0.5 flips the first bit almost every time, so the effect
should grow stronger.

## The data

Zeros 200,001–2,000,000, as published in chapter 3's `data/` folder at release
`ch3-zeta-16gamma`. `extract_digits.py` takes 7 hex digits from each, to
`data/zeta_hex_200001-2000000.txt`: 12,600,000 hex digits. Its arithmetic is
exact. On zeros 100,001–200,000 it reproduces chapter 2's digits byte for byte
(`test_chapter5.py`).

## The test

`spectral_test.py` reads the digits four ways:

| Stream | What it is | Bits | Blocks of 16,384 |
|---|---|---|---|
| all | all 7 digits of each zero, in order | 50,400,000 | 3,076 |
| first_bits | the first bit of each zero | 1,800,000 | 109 |
| without_first_digit | the other 6 digits of each zero | 43,200,000 | 2,636 |
| control | random bits from SHAKE-256 | 50,397,184 | 3,076 |

For each stream it averages d over the blocks and compares that with the
average over 8,192 blocks of other random bits. NIST's own formula is slightly
off, so it isn't used. The comparison gives a z-score. **A stream fails if
|z| > 3.** Random bits do that about 1 time in 370.

It also counts how often two zeros in a row share the first bit.

## The predictions

| What | Prediction | Counts as right if |
|---|---|---|
| first_bits | fails | \|z\| > 3, either sign |
| without_first_digit | passes | \|z\| ≤ 3 |
| same first bit in a row | between 33% and 38% | inside that range |
| all | **no prediction** | reported as it comes |
| control | passes | if it fails, there is no verdict: the test itself is faulty |

Pi's 50,000 digits are also tested, as one stream (`--plain`). They were looked
at already and passed. They are reported, not predicted.

**What the chapter will say.** If the control fails, nothing else counts and the
chapter finds out why. Otherwise each prediction is reported as right or wrong,
and a wrong one is explained as far as possible. "Passes" will mean only that
this test found nothing. It does not mean the digits are random.

## Why these predictions, and why so loose

**first_bits fails.** It failed on both published ranges, with z = −6.49 and
−19.12. The fresh stream is 18 times longer, and the effect should be stronger.
The sign of z isn't predicted: the forecasts below got it wrong in rehearsal.

**without_first_digit passes.** It passed on both published ranges, with
z = −0.32 and +0.82. The bits after the first digit showed no link between one
zero and the next. Chapter 3 found real but tiny leans in the zeros, tied to
the primes. They are far too small to move this test.

**Same first bit, 33% to 38%.** Two methods forecast it:

- **Stand-ins** (`stand_ins.py`): zeros 100,001–200,000, squeezed to the
  average gap found higher up. In rehearsal, made from zeros 2,201–100,000, it
  forecast 40.24% for zeros 100,001–200,000, where the real share is 40.35%. For
  the fresh zeros it says 34.46%.
- **Theory** (`share_theory.py`): if the gaps follow the Wigner surmise, the
  standard approximation for gaps between zeros, the share follows from the
  average gap alone. It gave 45.13% where the truth is 44.86%, and 41.26% where
  it is 40.35%. It runs high, by more as the zeros get higher. For the fresh
  zeros it says 35.80%.

The range covers both forecasts with room for their errors.

**No prediction for "all".** It passed on both published ranges (z = −1.05
and −1.38). But it includes the first digit, whose pattern grows stronger with
height, and the stand-ins forecast a clear failure (z ≈ −8). Those stand-ins are
biased. Copied from lower zeros, they are too orderly at long range: compared
with the real zeros 100,001–200,000, their first bits agree at lags 1 to 4, but
are about a third more correlated 9 and 10 zeros apart. That bias made their
first-bit forecast wrong in rehearsal: they predicted d = +1.2 where the real
zeros gave −8.1, in every placement of the blocks. With one method biased and
no other, this stream is left open.

## The commands

    gcc -O2 -o dft dft.c -lm
    python test_chapter5.py                      # tests on published data, about 1 minute
    python extract_digits.py data/zeta_hex_200001-2000000.txt ../03-zeta-16gamma/data/zeta_zeros_*.txt
    python spectral_test.py data/zeta_hex_200001-2000000.txt --json data/results.json
    python spectral_test.py ../01-pi-lab/data/pi_digits_50k.txt --plain

The third and fourth lines run only after this document is public.
