#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

// Exact formula of _correlation_slope, optimized: squared distances,
// radix sort (positive doubles are monotonic in bit pattern), quantiles
// 3%/35%, 18 geomspace radii, log-log slope, clip [0, m+1].
// Returns slope, or NAN. out[0]=q_lo out[1]=q_hi out[2]=n_pairs out[3]=n_radii_ok
static void radix_sort_u64(uint64_t *a, uint64_t *b, size_t n) {
    size_t cnt[65536];
    for (int pass = 0; pass < 4; pass++) {
        memset(cnt, 0, sizeof(cnt));
        int shift = pass * 16;
        for (size_t i = 0; i < n; i++) cnt[(a[i] >> shift) & 0xffff]++;
        size_t sum = 0;
        for (int i = 0; i < 65536; i++) { size_t c = cnt[i]; cnt[i] = sum; sum += c; }
        for (size_t i = 0; i < n; i++) b[cnt[(a[i] >> shift) & 0xffff]++] = a[i];
        uint64_t *tmp = a; a = b; b = tmp;
    }
    // 4 passes: result back in original a
}
static double quantile_sorted(const uint64_t *bits, size_t n, double q) {
    double pos = q * (double)(n - 1);
    size_t lo = (size_t)floor(pos);
    double frac = pos - (double)lo;
    double vlo, vhi;
    uint64_t blo = bits[lo];
    memcpy(&vlo, &blo, 8);
    if (lo + 1 >= n) return sqrt(vlo);
    uint64_t bhi = bits[lo + 1];
    memcpy(&vhi, &bhi, 8);
    // numpy quantile interpolates on distances, not squared distances
    return sqrt(vlo) + frac * (sqrt(vhi) - sqrt(vlo));
}
double slope_fast(const double *emb, int64_t n, int64_t m, int64_t theiler, double *out) {
    if (n < 24) return NAN;
    size_t cap = (size_t)n * (size_t)(n - 1) / 2;
    uint64_t *a = malloc(cap * sizeof(uint64_t));
    uint64_t *b = malloc(cap * sizeof(uint64_t));
    if (!a || !b) { free(a); free(b); return NAN; }
    size_t k = 0;
    int64_t th = theiler > 0 ? theiler : 0;
    for (int64_t i = 0; i < n; i++) {
        const double *ei = emb + i * m;
        for (int64_t j = i + th + 1; j < n; j++) {
            const double *ej = emb + j * m;
            double s = 0.0;
            for (int64_t d = 0; d < m; d++) { double df = ei[d] - ej[d]; s += df * df; }
            if (isfinite(s) && s > 1e-24) {
                uint64_t bits; memcpy(&bits, &s, 8); a[k++] = bits;
            }
        }
    }
    if (k < 40) { free(a); free(b); return NAN; }
    radix_sort_u64(a, b, k);
    double qlo = quantile_sorted(a, k, 0.03);
    double qhi = quantile_sorted(a, k, 0.35);
    out[0] = qlo; out[1] = qhi; out[2] = (double)k;
    if (qlo <= 1e-12 || qhi <= qlo * 1.15) { free(a); free(b); out[3] = 0; return NAN; }
    double xs[18], ys[18]; int nok = 0;
    for (int r = 0; r < 18; r++) {
        double radius = qlo * pow(qhi / qlo, r / 17.0);
        double r2 = radius * radius;
        uint64_t rbits; memcpy(&rbits, &r2, 8);
        // count dist < radius  <=>  d2 < r2 (monotonic), binary search
        size_t lo = 0, hi = k;
        while (lo < hi) { size_t mid = (lo + hi) / 2; if (a[mid] < rbits) lo = mid + 1; else hi = mid; }
        double corr = (double)lo / (double)k;
        if (corr > 0.0 && corr < 0.8) { xs[nok] = log(radius); ys[nok] = log(corr); nok++; }
    }
    out[3] = (double)nok;
    free(a); free(b);
    if (nok < 5) return NAN;
    double mx = 0, my = 0;
    for (int i = 0; i < nok; i++) { mx += xs[i]; my += ys[i]; }
    mx /= nok; my /= nok;
    double sxy = 0, sxx = 0;
    for (int i = 0; i < nok; i++) { sxy += (xs[i] - mx) * (ys[i] - my); sxx += (xs[i] - mx) * (xs[i] - mx); }
    double slope = sxy / sxx;
    if (slope < 0) slope = 0;
    if (slope > (double)m + 1.0) slope = (double)m + 1.0;
    return slope;
}
