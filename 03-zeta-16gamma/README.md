# Chapter 3: do the zeros lean at 16?

**Status: open. The prediction is published and the test has not been run yet.**

[Chapter 2](../02-zeta-rerun/) ended with one loose thread. Take the height γ of
each zero of the Riemann zeta function, multiply it by 16, and keep the
fractional part. By chance, it should land in the middle half, [¼, ¾), half the
time. On zeros 2,201–100,000 it did so 50.67% of the time, and on the next
100,000 it did so 50.21% of the time. The second lean is small enough to be
chance, but it points the same way.

This chapter settles it with 1,800,000 zeros the project has never tested. Next
to that question it puts leans that are known to be real: at scales tied to
whole numbers, the zeros lean at the primes and their powers, and nowhere else.
If the test can see those, its verdict on 16 can be trusted.

The prediction, the pass mark, and what each outcome will mean are in
[PREREGISTRATION.md](PREREGISTRATION.md). They were written and pushed before the
test was run.

## If you found this unfinished

If this page still says the test has not been run, then I never got to finish it.
You can. Run these from inside this folder, then compare what you see with the
tables in [PREREGISTRATION.md](PREREGISTRATION.md):

    python test_chapter3.py                  # the scripts' own tests, 10 s
    python compute_zeros.py                  # about 40 minutes on a 4-core laptop
    python check_zeros.py data/zeta_zeros_*.txt
    python lean_test.py data/zeta_zeros_*.txt --json data/shares.json
    python picture.py data/shares.json leans.svg

They need Python 3.9 or newer, gcc, and nothing else.
`compute_zeros.py` can be stopped and started again without losing its place.

## What's here

- `compute_zeros.py`: computes the zeros, several stretches at a time
- `rs_zeros.c`, `rs_coeffs.py`, `rs_coeffs.h`: the program that finds them,
  copied unchanged from chapter 2
- `check_zeros.py`: checks that no zero is missing, doubled or wrong
- `lean_test.py`: the test and its predictions
- `picture.py`: draws the result
- `test_chapter3.py`: tests for all of these, using zeros from chapter 2
