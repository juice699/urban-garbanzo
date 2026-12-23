# Chapter 5: the spectral test

**Not finished. The prediction was published before the test was run.**

NIST SP 800-22 is a set of 15 tests that laboratories use to check
random-number generators. Chapters 1 and 2 ran three of them on the digits of
the zeta zeros. This chapter adds a fourth, the spectral test, which looks for
repeating patterns. It runs on the 7 hex digits after the point of zeros
200,001–2,000,000, which no test of the digits has touched.

While trying the test out on published zeros, one pattern showed up: the first
bit, which says whether a zero's fractional part is below or above ½, tends to
flip from one zero to the next. That follows from the zeros' even spacing
(chapter 1, Act IV), so it isn't a new property of the digits. Everything that
was looked at, what is predicted, and what each outcome will mean are in
[PREREGISTRATION.md](PREREGISTRATION.md).

## Run it

Run these from inside this folder (`cd 05-spectral-test` from the top of the
repo):

    gcc -O2 -o dft dft.c -lm
    python test_chapter5.py                      # tests on published data, about 1 minute
    python extract_digits.py data/zeta_hex_200001-2000000.txt ../03-zeta-16gamma/data/zeta_zeros_*.txt
    python spectral_test.py data/zeta_hex_200001-2000000.txt --json data/results.json
    python spectral_test.py ../01-pi-lab/data/pi_digits_50k.txt --plain

The scripts need Python 3.9 or newer, gcc, and nothing else.

## What's in this folder

- `PREREGISTRATION.md`: the predictions
- `dft.c`: the Fourier transform, the slow part, in C
- `spectral_test.py`: the test and its verdicts
- `extract_digits.py`: 7 hex digits from each zero, as chapter 2 took them
- `stand_ins.py`, `share_theory.py`: the two forecasts, one of them biased, as
  PREREGISTRATION.md explains
- `test_chapter5.py`: tests for the scripts, using only published data
