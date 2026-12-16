# Pre-registration: the runs-test signal

Written and pushed **before** zeros 100,001–200,000 were computed, so the
commit timestamp on GitHub shows the predictions came first.

## What happened

The 100,000-zero rerun of pi-lab's Act III (zeros 2,201–100,000, 7 hex digits
per zero, 684,600 digits, pi-lab's unchanged `randomness_tests.py`) gave:

| Test | p |
|---|---|
| Monobit | 0.0715 |
| Runs | **0.0098** (fails the 0.01 line) |
| Chi-square | 0.2490 |

Breaking the runs count down by where each adjacent bit pair sits, the excess
is in one place: the first two bits of the **second hex digit** differ more
often than they should. They differ in 50.67% of zeros against 50% expected
(z = +4.16). Those two bits differ exactly when the fractional part of 16γ
lies in [1/4, 3/4). So the signal reads: **{16γ} lands in the middle half of
[0, 1) a little too often.** The same digit's chi-square was p = 0.011.

That signal was found by looking at 28 groups after the fact. It is a
hypothesis, not a finding.

## The test

Fresh data: zeros **100,001–200,000**, computed by the same `rs_zeros.c` and
checked the same way (no missed zeros; LMFDB spot check at zero 200,000).
Same extraction: 7 hex digits per zero.

1. **Runs test** (pi-lab's `randomness_tests.py`, unchanged) on the
   700,000-digit stream. The signal replicates if p < 0.01.
2. **Share of zeros with {16γ} in [1/4, 3/4)**, one-sided. If the effect is
   real at the size seen, expect about 50.67% (z ≈ +4.2 at 100,000 zeros).
   The signal replicates if z > 2.33 (p < 0.01).
3. **Chi-square on the second hex digit alone.** Reported, not decisive.

If neither test 1 nor test 2 replicates, the signal was a fluctuation, the
same fate as Act III's p = 0.004. If test 2 replicates, someone who knows the
distribution of {αγ} (Ford–Zaharescu and successors) should look at it.
