# Chapter 4: the ψ(x) clock

**A page you can open in any modern browser and watch the primes appear, one
zeta zero at a time.** It is online at
[psi-clock.vercel.app](https://psi-clock.vercel.app).

That address may not last as long as this record, so the page is also here.
Open [clock.html](clock.html) from your own copy of this folder. (On GitHub,
the link shows the page's code. Use "Download raw file" there, then open the
file you saved.) It is one file. It loads nothing and works without a network.

![Four plots of the same gray staircase with a blue curve. With 1 zero the curve is a gentle ramp, with 10 it ripples, with 100 it has clear steps, and with 2,200 it follows the staircase.](stills.svg)

## What you are looking at

The gray staircase is called ψ(x). It climbs only at prime numbers and their
powers: 2, 3, 4, 5, 7, 8, 9, 11, 13, 16 and so on. At each power of a prime p, it
rises by log p.

The blue curve is made without knowing any primes. It is a sum of waves, one for
each zero of the Riemann zeta function, an endless list of numbers whose heights
start 14.13, 21.02, 25.01. The rule that joins the two is the explicit formula:

    ψ(x) = x − Σ 2√x · cos(γ · log x − θ) / |½ + iγ| − log 2π − ½ log(1 − 1/x²)

The sum has one term for each zero ½ + iγ, and θ is the angle of that number.
With one zero you get a ramp. With 2,200 you get the primes.

This is a demonstration, not a discovery. The formula goes back to Bernhard
Riemann in 1859. [Chapter 1](../01-pi-lab/) worked it out as a table of numbers and
said it "begs to be animated". This is that animation.

## Why it is a clock

Left alone, the page uses as many zeros as there have been days this year: one on
January 1, one more each midnight, and 365 or 366 on December 31. Then it starts
again from one wave.

**Play** runs from 1 zero to 2,200 in 40 seconds. **−** and **+** change one zero at
a time, the slider jumps, and **Today** goes back to the clock. Adding a number to
the address, as in `clock.html#100`, opens the page with that many zeros.

## How close it gets

"Mean miss" is the average distance between the curve and the staircase, over
1,200 evenly spaced points from x = 1.5 to 30.9.

| Zeros | Mean miss | Curve at x = 10.5 (true: 7.832) | Curve at x = 29.5 (true: 28.476) |
|---|---|---|---|
| 1 | 0.590 | 8.227 | 28.186 |
| 10 | 0.366 | 7.702 | 27.570 |
| 100 | 0.117 | 7.835 | 28.733 |
| 365 | 0.057 | 7.822 | 28.558 |
| 2,200 | 0.016 | 7.832 | 28.488 |

More zeros make the curve better on average, but not at every point: at x = 29.5,
100 zeros do no better than 1. With any limited number of zeros, the curve also
shoots a little past each corner.

## Reproduce everything

    python check_clock.py          # the zeros in the page, and the table above
    python picture.py stills.svg   # the picture above

`check_clock.py` has its own copy of the formula, in a different language from the
page's. To compare the two, open `clock.html#1`, `#10`, `#100`, `#365` and `#2200`.
The mean miss and the table under "Check it" should match what the program
prints. If only the number after `#` changes, reload the page.

## What's in this folder

- `clock.html`: the page, with the zeros written into it to 6 decimals.
- `check_clock.py`: the check described above.
- `picture.py`: draws `stills.svg`.
- `data/zeta_zeros_1-2200.txt`: the heights of the first 2,200 zeros, copied
  unchanged from chapter 1. Zeros 201–300 have about 16 digits there and the rest
  about 36, which makes no difference at 6 decimals.
