#include "matrix.h"

#include <omp.h>

#include "split.h"

uint64_t multiply_openmp(kernel k, schedule how, int threads, size_t n, const double *a, const double *b,
                         double *c, uint64_t *busiest) {
    uint64_t total = 0;
    uint64_t most = 0;
#pragma omp parallel num_threads(threads) default(none) shared(k, how, n, a, b, c) reduction(+ : total)      \
    reduction(max : most)
    {
        uint64_t mine = 0;
        if (how == SCHEDULE_STATIC) {
            /* One run of rows for each thread. Nobody else writes to it, and everybody only reads a and b. */
            slice s = split(n, (size_t)omp_get_num_threads(), (size_t)omp_get_thread_num());
            mine = multiply_rows(k, s.count, n, a + s.first * n, b, c + s.first * n);
        } else {
            /* A thread on a slow core takes fewer chunks than one on a fast core. */
#pragma omp for schedule(dynamic)
            for (size_t first = 0; first < n; first += CHUNK_ROWS) {
                size_t rows = n - first < CHUNK_ROWS ? n - first : CHUNK_ROWS;
                mine += multiply_rows(k, rows, n, a + first * n, b, c + first * n);
            }
        }
        total = mine;
        most = mine;
    }
    if (busiest != NULL) {
        *busiest = most;
    }
    return total;
}
