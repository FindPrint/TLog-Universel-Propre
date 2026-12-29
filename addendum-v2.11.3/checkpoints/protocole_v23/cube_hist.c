/* Comptes exacts pondérés par multiplicité pour bootstrap cube v2.3.
   hist[k] += c[i]*c[j] pour chaque paire i<j de bin k. Entiers 64 bits. */
#include <stdint.h>
void cube_hist(const uint8_t *bin_idx, const int32_t *iu0, const int32_t *iu1,
               const int32_t *c, int64_t npairs, int64_t *hist) {
    for (int k = 0; k < 25; k++) hist[k] = 0;
    for (int64_t p = 0; p < npairs; p++) {
        int32_t ci = c[iu0[p]];
        if (ci == 0) continue;
        int32_t cj = c[iu1[p]];
        if (cj == 0) continue;
        hist[bin_idx[p]] += (int64_t)ci * (int64_t)cj;
    }
}
