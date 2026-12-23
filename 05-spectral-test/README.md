# Chapter 5: the spectral test

**NIST's spectral test finds a pattern in the zeros' digits, exactly where it
was predicted to: in the first bit, which follows the zeros' even spacing. The
digits after the first look like chance. All three predictions were right.**

## The question

NIST SP 800-22 is a set of 15 tests that laboratories use to check
random-number generators. Chapters 1 and 2 ran three of them on the zeros'
digits, and every failure they found died on fresh data. This chapter adds a
fourth, the **spectral test**, which looks for repeating patterns.

The digits are made as in chapter 2. Take the fractional part of each zero's
height γ, write it in base 16, and keep the first 7 hex digits. The test turns
each bit into +1 or −1, takes the Fourier transform of a block of 16,384 of
them, and counts how many frequencies are unusually strong. NIST expresses the
difference from random bits as a number d, which is about 0 for random bits.
This chapter averages d over all the blocks of a stream, and compares that with
random bits from SHAKE-256 as a z-score. **A stream fails if |z| > 3**, which
random bits do about 1 time in 370.

## What was known before the test

While the test was being tried out on published zeros, the first bit failed.
That bit says whether a zero's fractional part is below or above ½, and two
zeros in a row shared it only 40.35% of the time for zeros 100,001–200,000,
where chance gives 50%. It isn't a new property of the digits. The zeros keep
their distance from each other (chapter 1, Act IV), so the step from one zero to
the next is usually close to the average gap, about 0.63 there, and that tends
to flip the first bit. NIST's tests never compare one zero with the next, so they
couldn't see it.

So the test was pre-registered. The predictions, everything already looked at,
and what each outcome would mean were written in
[PREREGISTRATION.md](PREREGISTRATION.md) and pushed to GitHub at 07:53:33 UTC on
2026-12-23, as commit `42d65c3`. The test was run once, about a minute later, on
the digits of zeros 200,001–2,000,000. No test of the digits had touched them.
[GitHub's own record of the push](provenance/github-activity-2026-12-23.json) is
saved here, because a commit's date is only what its author's clock said.

## What happened

**The control passed,** so the results count. Random bits gave z = +0.84.

| Stream | Prediction | z | Blocks with p < 0.01 | Result |
|---|---|---|---|---|
| The first bit of each zero | fails | +40.88 | 86 of 109 | fails, as predicted |
| The 6 digits after the first | passes | +0.91 | 37 of 2,636 | passes, as predicted |
| All 7 digits | no prediction | −4.80 | 37 of 3,076 | fails |
| Random bits (control) | passes | +0.84 | 36 of 3,076 | passes |

| | Predicted | Measured |
|---|---|---|
| Two zeros in a row with the same first bit | 33% to 38% | 34.762% |

Pi's 50,000 hex digits, tested as one stream as a side note, pass with
z = +0.22.

**What it shows.** The only difference between the stream of all 7 digits and
the stream of the last 6 is the first digit. The last 6 pass, so the failure of
all 7 comes from the first digit, which holds the first bit. Nothing in the
digits after the first showed a pattern this test can see, over 43 million
bits.

**What it doesn't show.** "Passes" means only that this test found nothing. It
doesn't prove that the later digits are random.

## What the forecasts got wrong

The predictions were kept loose on purpose, and that turned out to be right.

- **The share with the same first bit.** Two forecasts were made. One built
  stand-ins from published zeros, squeezed to the average gap found higher up
  (`stand_ins.py`). It said 34.46%, which is 0.30 points low. The other used the
  Wigner surmise, the usual approximation for the gaps between zeros
  (`share_theory.py`). It said 35.80%, which is 1.04 points high. It had also
  run high on both published ranges.
- **The sign of the first-bit score.** On the published zeros it was negative
  (z = −6.49 and −19.12). On the fresh zeros it is positive. The stand-ins had
  it positive. Why the sign changes with height isn't worked out here. One
  likely reason: as the zeros get higher, the average gap changes more slowly
  from one zero to the next, so within a block the flipping keeps a steadier
  rhythm. That makes a sharper spectrum.
- **All 7 digits.** The stand-ins forecast a failure with z near −8. It failed
  with z = −4.80. The prediction was left open because the stand-ins were shown
  to be biased: copied from lower zeros, they are too orderly at long range.

## Reproduce everything

Run these from inside this folder (`cd 05-spectral-test` from the top of the
repo):

    gcc -O2 -o dft dft.c -lm
    python test_chapter5.py                      # tests on published data, about 1 minute
    python extract_digits.py data/zeta_hex_200001-2000000.txt ../03-zeta-16gamma/data/zeta_zeros_*.txt
    python spectral_test.py data/zeta_hex_200001-2000000.txt --json data/results.json
    python spectral_test.py ../01-pi-lab/data/pi_digits_50k.txt --plain
    python share_theory.py                       # the theory forecast
    python stand_ins.py ../02-zeta-rerun/data    # the stand-in forecast, about a minute

The data is already in `data/`, so you can skip the third line, which rebuilds
the digits from chapter 3's zeros. The fourth line takes about 45 seconds.
On 2026-12-23 these commands were run in a fresh copy of the repository, and
the digits and `results.json` came out byte for byte the same. The
scripts need Python 3.9 or newer, gcc, and nothing else.

## What's in this folder

- `data/zeta_hex_200001-2000000.txt`: the 12,600,000 hex digits tested, 7 for
  each zero, in order
- `data/results.json`: every number in the tables above, unrounded
- `PREREGISTRATION.md`, `provenance/`: the predictions, and the proof that they
  came first
- `dft.c`: the Fourier transform, the slow part, in C
- `spectral_test.py`: the test and its verdicts
- `extract_digits.py`: 7 hex digits from each zero, as chapter 2 took them
- `stand_ins.py`, `share_theory.py`: the two forecasts
- `test_chapter5.py`: tests for the scripts, using only published data
