/*
 * rs_zeros.c -- zeros of the Riemann zeta function on the critical line,
 * found as sign changes of Hardy's Z(t), evaluated with the Riemann-Siegel
 * formula (main sum + correction terms C0..C4) in 80-bit long double.
 *
 * Scan: steps of (mean zero spacing)/FRAC; every sign change is refined with
 * Brent's method. Every local minimum of |Z| on the grid that does NOT change
 * sign is searched by golden section, so a close pair of zeros hiding inside
 * one grid step is still found.
 *
 * usage: rs_zeros t_start t_end FRAC [NCORR]   -> one zero per line on stdout
 * build: gcc -O2 -o rs_zeros rs_zeros.c -lm
 */
#include <float.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include "rs_coeffs.h"

#define PI 3.141592653589793238462643383279502884L
#define TWO_PI 6.283185307179586476925286766559005768L
#define NMAX 4096

static long double LOGN[NMAX + 1], RSQ[NMAX + 1];
static int NCORR = 5;
static long evals = 0;

static long double theta(long double t) {
    long double t2 = t * t;
    return 0.5L * t * logl(t / TWO_PI) - 0.5L * t - PI / 8 + 1.0L / (48 * t) +
           7.0L / (5760 * t * t2) + 31.0L / (80640 * t * t2 * t2);
}

static long double horner(const long double *c, int n, long double z) {
    long double s = 0;
    for (int j = n - 1; j >= 0; j--) s = s * z + c[j];
    return s;
}

static long double Z(long double t) {
    static const long double *cs[5] = {RS_C0, RS_C1, RS_C2, RS_C3, RS_C4};
    static const int ns[5] = {RS_N0, RS_N1, RS_N2, RS_N3, RS_N4};
    evals++;
    long double tau = sqrtl(t / TWO_PI);
    int N = (int)floorl(tau);
    long double p = tau - N, th = theta(t), s = 0;
    for (int n = 1; n <= N; n++) s += RSQ[n] * cosl(th - t * LOGN[n]);
    s *= 2;
    long double z = p - 0.5L, inv = 1 / tau, w = 1, corr = 0;
    for (int k = 0; k < NCORR; k++) {
        corr += horner(cs[k], ns[k], z) * w;
        w *= inv;
    }
    corr /= sqrtl(tau);
    if ((N - 1) & 1) corr = -corr;
    return s + corr;
}

/* Brent's root finder (Numerical Recipes zbrent), machine-precision tolerance */
static long double brent(long double a, long double b, long double fa, long double fb) {
    long double c = b, fc = fb, d = 0, e = 0;
    for (int it = 0; it < 300; it++) {
        if ((fb > 0 && fc > 0) || (fb < 0 && fc < 0)) { c = a; fc = fa; e = d = b - a; }
        if (fabsl(fc) < fabsl(fb)) { a = b; b = c; c = a; fa = fb; fb = fc; fc = fa; }
        long double tol1 = 2 * LDBL_EPSILON * fabsl(b), xm = 0.5L * (c - b);
        if (fabsl(xm) <= tol1 || fb == 0) return b;
        if (fabsl(e) >= tol1 && fabsl(fa) > fabsl(fb)) {
            long double s = fb / fa, p, q, r;
            if (a == c) { p = 2 * xm * s; q = 1 - s; }
            else {
                q = fa / fc; r = fb / fc;
                p = s * (2 * xm * q * (q - r) - (b - a) * (r - 1));
                q = (q - 1) * (r - 1) * (s - 1);
            }
            if (p > 0) q = -q;
            p = fabsl(p);
            long double m1 = 3 * xm * q - fabsl(tol1 * q), m2 = fabsl(e * q);
            if (2 * p < (m1 < m2 ? m1 : m2)) { e = d; d = p / q; }
            else { d = xm; e = d; }
        } else { d = xm; e = d; }
        a = b; fa = fb;
        b += (fabsl(d) > tol1) ? d : (xm > 0 ? tol1 : -tol1);
        fb = Z(b);
    }
    fprintf(stderr, "brent: no convergence near %.15Lf\n", b);
    return b;
}

static void emit(long double g) { printf("%.15Lf\n", g); }

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: rs_zeros t0 t1 FRAC [NCORR]\n"); return 1; }
    long double t0 = strtold(argv[1], 0), t1 = strtold(argv[2], 0);
    int frac = atoi(argv[3]);
    if (argc > 4) NCORR = atoi(argv[4]);
    for (int n = 1; n <= NMAX; n++) { LOGN[n] = logl((long double)n); RSQ[n] = 1 / sqrtl((long double)n); }

    long double tp = t0, zp = Z(t0);                 /* previous grid point */
    long double ta = t0 + TWO_PI / logl(t0 / TWO_PI) / frac, za = Z(ta);
    long found = 0, probes = 0, pairs = 0;
    if ((zp > 0) != (za > 0)) { emit(brent(tp, ta, zp, za)); found++; }
    while (ta < t1) {
        long double tb = ta + TWO_PI / logl(ta / TWO_PI) / frac, zb = Z(tb);
        if ((za > 0) != (zb > 0)) {
            emit(brent(ta, tb, za, zb)); found++;
        } else if ((zp > 0) == (za > 0) && fabsl(za) < fabsl(zp) && fabsl(za) < fabsl(zb)) {
            /* |Z| dips without crossing: golden-section minimum of sign(za)*Z on
               [tp, tb]; if that minimum is below zero, a close pair is hiding */
            probes++;
            long double sg = za > 0 ? 1 : -1;
            long double lo = tp, hi = tb, g = (sqrtl(5.0L) - 1) / 2;
            long double x1 = hi - g * (hi - lo), x2 = lo + g * (hi - lo);
            long double v1 = Z(x1), v2 = Z(x2), f1 = sg * v1, f2 = sg * v2;
            int flip = 0; long double tf = 0, zf = 0;
            if (f1 < 0) { flip = 1; tf = x1; zf = v1; }
            else if (f2 < 0) { flip = 1; tf = x2; zf = v2; }
            for (int it = 0; it < 120 && !flip; it++) {
                if (f1 < f2) { hi = x2; x2 = x1; f2 = f1; x1 = hi - g * (hi - lo); v1 = Z(x1); f1 = sg * v1; if (f1 < 0) { flip = 1; tf = x1; zf = v1; } }
                else { lo = x1; x1 = x2; f1 = f2; x2 = lo + g * (hi - lo); v2 = Z(x2); f2 = sg * v2; if (f2 < 0) { flip = 1; tf = x2; zf = v2; } }
                if (hi - lo < 1e-15L * ta) break;
            }
            if (flip) {
                /* pair lies in [tp, tb]: one root on each side of tf */
                pairs++;
                emit(brent(tp, tf, zp, zf)); emit(brent(tf, tb, zf, zb)); found += 2;
                fprintf(stderr, "hidden pair found near t = %.6Lf\n", tf);
            }
        }
        tp = ta; zp = za; ta = tb; za = zb;
    }
    fprintf(stderr, "range [%.3Lf, %.3Lf]: %ld zeros, %ld dips probed, %ld hidden pairs, %ld Z evals\n",
            t0, ta, found, probes, pairs, evals);
    return 0;
}
