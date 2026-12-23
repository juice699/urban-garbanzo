/* The slow part of the spectral test (NIST SP 800-22 Rev. 1a, section 2.6).
 *
 * Reads '0' and '1' characters from standard input, cuts them into blocks of n
 * (a power of two; a last, incomplete block is dropped), and prints for each
 * block how many of the first n/2 Fourier peaks lie below NIST's threshold
 * sqrt(n * ln(1/0.05)). spectral_test.py turns those counts into p-values.
 *
 *   gcc -O2 -o dft dft.c -lm
 *   ./dft 16384 < bits.txt
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 0;
    if (n < 4 || (n & (n - 1))) { fprintf(stderr, "usage: dft N   (N a power of two)\n"); return 1; }
    double *re = malloc(n * sizeof *re), *im = malloc(n * sizeof *im);
    double *c = malloc(n * sizeof *c), *s = malloc(n * sizeof *s);
    char *in = malloc(n);
    if (!re || !im || !c || !s || !in) return 1;
    const double pi = acos(-1.0), limit = n * log(1 / 0.05);
    /* The twiddle factors of the stage of length 2h sit at h ... 2h-1. */
    for (int h = 1; h < n; h *= 2)
        for (int k = 0; k < h; k++) { c[h + k] = cos(pi * k / h); s[h + k] = -sin(pi * k / h); }

    while (fread(in, 1, n, stdin) == (size_t)n) {
        for (int i = 0, j = 0; i < n; i++) {          /* bit-reversed order */
            if (in[i] != '0' && in[i] != '1') { fprintf(stderr, "not a bit: %d\n", in[i]); return 1; }
            re[j] = in[i] == '1' ? 1 : -1;
            im[j] = 0;
            int b = n >> 1;
            for (; j & b; b >>= 1) j ^= b;
            j |= b;
        }
        for (int h = 1; h < n; h *= 2)
            for (int i = 0; i < n; i += 2 * h)
                for (int k = 0; k < h; k++) {
                    int a = i + k, b = a + h;
                    double x = re[b] * c[h + k] - im[b] * s[h + k];
                    double y = re[b] * s[h + k] + im[b] * c[h + k];
                    re[b] = re[a] - x; im[b] = im[a] - y;
                    re[a] += x;        im[a] += y;
                }
        int below = 0;
        for (int i = 0; i < n / 2; i++) below += re[i] * re[i] + im[i] * im[i] < limit;
        printf("%d\n", below);
    }
    return 0;
}
