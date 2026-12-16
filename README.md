# pi-lab

**An open-ended, public-domain search for hidden structure in pi and the
Riemann zeta zeros. It is written so that anyone who finds it can follow it,
check it, and keep it going.**

## What this is

It started with a bad idea. Pi's digits look perfectly random, and anyone can
compute trillions of them, so I wanted to use them as a secret key. That idea
died in the first chapter, and it died in an interesting way. Checking it led
to the zeros of the Riemann zeta function. Their digits look random, but their
positions are rigid, and that rigidity encodes the prime numbers.

The method never changes. When something looks unusual, it's a hypothesis, not
a finding. I write down what it predicts, then test it on fresh data it has
never touched. Since chapter 2, I commit the prediction publicly before running
the test, so anyone can check that it came first. Most anomalies die this way.
Their deaths are recorded here as carefully as everything else.

These numbers never end, so this project has no last chapter. It stops
wherever I stop. Everything here, every chapter, script and data file,
rebuilds from this one repository. It is in the public domain, so whoever
comes next can pick it up without asking anyone.

— A. Veritas

## Chapters

**Before you run anything:**
- Each chapter's commands run from inside that chapter's folder. Start with
  `cd 01-pi-lab` or `cd 02-zeta-rerun`. Run from the top of the repo, they'll
  stop with "file not found".
- The commands say `python`. If your system doesn't have that, type `python3`
  instead. Nothing needs more than Python 3's standard library, plus gcc for
  chapter 2's C program.
- Chapter 2 computes its zeros with 80-bit `long double` arithmetic. Only an
  x86-64 machine (an ordinary Intel or AMD PC) rebuilds them exactly. On
  Apple Silicon or other ARM machines the numbers come out slightly
  different. The computed zeros are already in `data/`, so you can skip the
  rebuild.

| # | Question | Answer | Status | Folder | Permanent copy |
|---|---|---|---|---|---|
| 1 | Can pi's digits work as a cryptographic key? (Sept 2026, Acts I–V) | No. They look random but anyone can compute them. Along the way: a zeta-digit anomaly (p = 0.004) died on fresh data, the zeros' spacing matches random-matrix theory, and the primes were rebuilt from 2,200 zeros. | Closed | [01-pi-lab](01-pi-lab/) | Added after release |
| 2 | Does the zeta-digit anomaly survive 197,800 more zeros? (Dec 2026, Acts VI–VII) | No (p = 0.25). A second anomaly turned up, was pre-registered, and did not replicate. | Closed | [02-zeta-rerun](02-zeta-rerun/) | Added after release |

Each chapter's README tells its part of the story, ends with "Reproduce
everything", and explains each file in `data/`. Chapter 1's README begins with
an erratum added in December 2026.

## Where things stand

*As of 2026-12-16.*

**Known so far:**
- The hex digits of the zeta zeros' fractional parts pass every test tried
  here, through the first 200,000 zeros.
- The zeros' spacing follows the GUE curve of random-matrix theory, and the
  fit tightens with more zeros.
- One faint lean remains. The share of zeros with {16γ} in [¼, ¾) was
  50.67% for zeros 2,201–100,000, then 50.21% for zeros 100,001–200,000.
  Both lean the same way, but the second isn't significant. A much smaller
  real effect isn't ruled out. Chapter 2, Act VII has the details.

**Open threads, any of which could be chapter 3:**
1. **Test the {16γ} lean at scale.** Andrew Odlyzko publishes 2,001,052 zeros
   precise enough for the second hex digit at
   [https://www-users.cse.umn.edu/~odlyzko/zeta_tables/](https://www-users.cse.umn.edu/~odlyzko/zeta_tables/).
   - Commit your prediction and your pass/fail threshold before you look.
   - That table is Odlyzko's work, not part of this public-domain record.
     Download it, record its checksum, and don't commit it.
2. **Port the spectral (DFT) test from NIST SP 800-22.** `randomness_tests.py`
   covers 3 of its 15 tests, and this is the natural next one.
3. **Animate ψ(x) sharpening, zero by zero,** from a smooth ramp into the
   prime staircase. Chapter 1's `explicit_formula.py` already has the math.
4. **Close a known gap.** Nothing here regenerates zeros 1–649. Chapter 2's
   program starts at height t = 1,000, and chapter 1 computed its zeros with
   mpmath but doesn't include the script. This one line does it in a few
   minutes (`pip install mpmath` first):

       python3 -c "import mpmath; mpmath.mp.dps = 40; [print(n, mpmath.zetazero(n).imag) for n in range(1, 650)]"

## How to continue

Fork this repository and keep going in your copy. There may be nobody left
here to accept changes, and that's fine: a fork is a continuation.

To keep the record trustworthy:
- **Give each new chapter its own folder** (`03-short-name/`), with its own
  code, its own data, and a README that ends in "Reproduce everything".
  Copy files from earlier chapters rather than sharing them, so later changes
  can never alter an old result.
- **Stick to the standard library where you can.** Anything that needs a
  download to run will eventually stop running.
- **Pre-register.** When something looks unusual, commit the prediction and
  the threshold, then test it on data it has never seen. If you looked at
  many groups before finding it, say so.
- **Freeze a chapter when its question is answered.** Never edit a frozen
  chapter's code or data. If it has a mistake, add a dated erratum note at
  the top of its README, as chapter 1 does.
- **Only add what you have the right to give away** under CC0.

## Permanence

**License:** everything here is dedicated to the public domain under
[CC0 1.0](LICENSE). You can copy, change, publish and build on any of it, for
any purpose, without asking and without giving credit.

**Copies kept outside this repository:**
- Each closed chapter has a GitHub release with a .zip of the chapter as it
  stood. Chapter 1's release also holds the original file from
  September 7, 2026.
- Zenodo, run by CERN, keeps a permanent copy of each release under a
  citable DOI.
- Software Heritage preserves the code itself.

If GitHub ever goes away, look for "pi-lab" and "A. Veritas" in those
archives.

## About the name

GitHub's random name generator picked "urban-garbanzo" for this repo and
"shiny-octo-succotash" for the original. In a project about telling
randomness from structure, we kept both. The original is now archived and
points here.
