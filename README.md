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
wherever I stop. Every command in each chapter's "Reproduce everything"
section reruns from this one repository, with nothing to download. (A few of
chapter 1's inputs were made by scripts it doesn't include; "Where things
stand" lists them.) It is all in the public domain, so whoever comes next can
pick it up without asking anyone.

— A. Veritas

## Chapters

**Before you run anything:**
- Each chapter's commands run from inside that chapter's folder. Start with
  `cd 01-pi-lab`, `cd 02-zeta-rerun`, `cd 03-zeta-16gamma`,
  `cd 04-psi-clock` or `cd 05-spectral-test`. Run from the top of the repo, they stop with "No such
  file or directory".
- The scripts need **Python 3.9 or newer**, with nothing beyond its standard
  library, plus gcc for the C programs in chapters 2, 3 and 5. The commands say
  `python`. If your system doesn't have that, or if `python --version` reports
  2.x, type `python3` instead.
- Chapters 2 and 3 compute their zeros with 80-bit `long double` arithmetic. The
  rebuild has only been checked on x86-64 Linux with gcc. Elsewhere,
  including Windows compilers, Apple Silicon and other ARM machines, the
  numbers may come out slightly different. The computed zeros are already in each
  chapter's `data/` folder, so you can skip the rebuild: each README says how.
- Chapter 2's rebuild overwrites files that are already committed:
  `rs_coeffs.h` and the files in `02-zeta-rerun/data/`. If it stops partway
  (for example, without a working `python` its first command leaves
  `rs_coeffs.h` empty), or if your machine produces different numbers, run
  `git checkout -- .` inside `02-zeta-rerun` to restore the committed
  versions.
- **Last checked 2026-12-21** on x86-64 Linux with Python 3.15.3, gcc 16.2.1
  and glibc 2.44, from a fresh copy of this repository. Every command in
  chapters 1 to 3 reproduced the numbers in its README, and the zeros rebuilt in
  chapters 2 and 3 matched the committed data byte for byte.

| # | Question | Answer | Status | Folder | Permanent copy |
|---|---|---|---|---|---|
| 1 | Can pi's digits work as a cryptographic key? (Sept 2026, Acts I–V) | No. They look random but anyone can compute them. Along the way: a zeta-digit anomaly (p = 0.004 as reported; see erratum) died on fresh data, the zeros' spacing matches random-matrix theory, and the primes were rebuilt from 2,200 zeros. | Closed | [01-pi-lab](01-pi-lab/) | [10.5281/zenodo.25278000](https://doi.org/10.5281/zenodo.25278000) |
| 2 | Does the zeta-digit anomaly survive 197,800 more zeros? (Dec 2026, Acts VI–VII) | No: chi-square p = 0.25 on the first 97,800 new zeros, and 0.74 on the next 100,000. A second anomaly turned up, was pre-registered, and did not replicate. | Closed | [02-zeta-rerun](02-zeta-rerun/) | [10.5281/zenodo.25278082](https://doi.org/10.5281/zenodo.25278082) |
| 3 | Is the faint {16γ} lean real? (Dec 2026) | No. On 1,800,000 new zeros the share is 49.99%, where chance gives 50%. The same test picks out the primes from 2 to 13, so it can see a real lean. | Closed | [03-zeta-16gamma](03-zeta-16gamma/) | [10.5281/zenodo.25474307](https://doi.org/10.5281/zenodo.25474307) |
| 4 | Can you watch the primes appear from the zeros? (Dec 2026) | Yes. A web page adds the zeros one at a time, and the curve they make sharpens from a ramp into the prime staircase. With 2,200 zeros it misses by 0.016 on average, up to x = 30. | Open | [04-psi-clock](04-psi-clock/) | Not released yet |
| 5 | Does NIST's spectral test find a pattern in the zeros' digits? (Dec 2026) | Only in the first bit, as predicted: it follows the zeros' even spacing (z = +40.88). The digits after the first pass (z = +0.91) on 1,800,000 new zeros. | Closed | [05-spectral-test](05-spectral-test/) | [10.5281/zenodo.25557964](https://doi.org/10.5281/zenodo.25557964) |

All chapters, as one citable record:
[10.5281/zenodo.25277999](https://doi.org/10.5281/zenodo.25277999).

Each chapter's README tells its part of the story, has a "Reproduce
everything" section, and explains each file in `data/`. Chapter 1's README
begins with an erratum added in December 2026. Inside chapter 2, "pi-lab"
means chapter 1: that was the original repository's name, before the whole
project took it.

## Where things stand

*As of 2026-12-23.*

**Known so far:**
- Apart from the first bit (below), no departure from randomness in the digits
  of the zeros has survived a retest on fresh data. Three of NIST's tests
  covered the first 200,000 zeros, and its spectral test covered zeros
  200,001–2,000,000. Two apparent failures did not replicate: chi-square p = 0.004 on zeros 1–300 (as
  reported in chapter 1; see its erratum), and runs p = 0.0098 on zeros
  2,201–100,000.
- The zeros' spacing follows the GUE curve of random-matrix theory, and the
  fit tightens with more zeros.
- The faint lean chapter 2 left open is gone. Write γ for a zero's height (its
  imaginary part) and {16γ} for the fractional part of 16 × γ. The share of
  zeros with {16γ} in [¼, ¾) was 50.67% for zeros 2,201–100,000, then 50.21% for
  zeros 100,001–200,000. For zeros 200,001–2,000,000 it was 49.99%. Any lean
  still hiding there is very likely smaller than 0.05 points.
- The zeros do lean at scales tied to the primes, by the amounts Landau's
  formula of 1911 predicts. Chapter 3 uses that to show its test works.
- The first bit after the point does not behave like a coin. It says whether a
  zero's fractional part is below or above ½, and two zeros in a row share it
  only 40.35% of the time for zeros 100,001–200,000, and 34.76% for zeros
  200,001–2,000,000, where chance gives 50%. It follows from the zeros' even
  spacing, not from anything new in the digits. Chapter 5 found it while trying
  out NIST's spectral test, predicted it, and confirmed it on the new zeros.

**Open threads,** any of which could be the next chapter:
1. **Explain the sign of chapter 5's first-bit score.** NIST's spectral test
   gave the first bit a negative score on zeros up to 200,000 and a strongly
   positive one higher up. No one has worked out why, and a good explanation
   would predict where the sign turns over.
2. **Close the known gaps.** Chapter 1 doesn't include the scripts that made
   two of its inputs: its 36-digit zeros (computed with mpmath) with the hex
   digits taken from them, and its 50,000 hex digits of pi (a Machin-formula
   computation; `bbp.py` can spot-check any of them). Nothing here
   regenerates zeros 1–649, because chapter 2's program starts at height
   t = 1,000. This one line does, in a few minutes:

       python3 -c "import mpmath; mpmath.mp.dps = 40; [print(n, mpmath.zetazero(n).imag) for n in range(1, 650)]"

   Install mpmath first with `pip install mpmath`. If your system refuses
   (many Linux distributions do), make a private environment instead:
   `python3 -m venv venv && venv/bin/pip install mpmath`, then run the line
   with `venv/bin/python` in place of `python3`.

## How to continue

Fork this repository and keep going in your copy. There may be nobody left
here to accept changes, and that's fine: a fork is a continuation.

To keep the record trustworthy:
- **Give each new chapter its own folder** (`05-short-name/`), with its own
  code, its own data, and a README with a "Reproduce everything" section.
  Copy files from earlier chapters rather than sharing them, so later changes
  can never alter an old result.
- **Stick to the standard library where you can.** Anything that needs a
  download to run will eventually stop running.
- **Pre-register.** When something looks unusual, commit the prediction and
  the threshold and push it to a public repository before you test it on
  data it has never seen. A commit's date on your own machine proves
  nothing; the public push time is the evidence. If you looked at many
  groups before finding it, say so.
- **Freeze a chapter when its question is answered.** Never edit a frozen
  chapter's code or data. If it has a mistake, add a dated erratum note at
  the top of its README, as chapter 1 does.
- **Only add what you have the right to give away** under CC0.

## Permanence

**License:** everything here is dedicated to the public domain under
[CC0 1.0](LICENSE). You can copy, change, publish and build on any of it, for
any purpose, without asking and without giving credit.

**Copies kept outside this repository:**
- Each closed chapter has a GitHub release with a .zip of the repository as
  it stood when that chapter closed. Chapter 1's GitHub release also holds the
  original file from September 7, 2026.
- Zenodo, run by CERN, keeps a permanent copy of each release under a
  citable DOI (the chapter table above lists them). Its chapter 1 record
  holds the original file's SHA-256 fingerprint, so any copy of it can be
  checked.
- Software Heritage preserves the code itself.

If GitHub ever goes away, search Zenodo for "pi-lab" or "A. Veritas". At
[Software Heritage](https://archive.softwareheritage.org), look the code up by
its old address:
[https://github.com/juice699/urban-garbanzo](https://github.com/juice699/urban-garbanzo)
and, for the original,
[https://github.com/juice699/shiny-octo-succotash](https://github.com/juice699/shiny-octo-succotash).

## About the name

GitHub's random name generator picked "urban-garbanzo" for this repo and
"shiny-octo-succotash" for the original. In a project about telling
randomness from structure, we kept both. The original is now archived and
points here.
