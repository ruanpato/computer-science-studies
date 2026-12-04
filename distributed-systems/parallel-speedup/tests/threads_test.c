/* Tests of the loops and of the programs with OpenMP.
       threads_test            every size with every number of threads
       threads_test --small    a few of them, for the tools that make a program slow */
#include <inttypes.h>
#include <math.h>
#include <omp.h>
#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

#include "check.h"
#include "input.h"
#include "matrix.h"
#include "memory.h"
#include "scan.h"
#include "split.h"
#include "stats.h"

enum { MOST_THREADS = 17 }; /* one more than the processors of many machines */

/* The parts cover the items once, in order, and their sizes differ by one at most. */
static void test_split(void) {
    for (size_t total = 0; total <= 40; total++) {
        for (size_t parts = 1; parts <= 45; parts++) {
            size_t next = 0;
            size_t fewest = total;
            size_t most = 0;
            for (size_t part = 0; part < parts; part++) {
                slice s = split(total, parts, part);
                CHECK(s.first == next, "%zu items, %zu parts, part %zu", total, parts, part);
                next += s.count;
                fewest = s.count < fewest ? s.count : fewest;
                most = s.count > most ? s.count : most;
            }
            CHECK(next == total && most - fewest <= 1, "%zu items, %zu parts", total, parts);
        }
    }
}

/* The three orders of the loops against integer arithmetic, which is exact, on matrices of small integers. */
static void test_kernels_on_integers(size_t n) {
    double *a = allocate(n * n, sizeof *a);
    double *b = allocate(n * n, sizeof *b);
    double *c = allocate(n * n, sizeof *c);
    int64_t *exact = allocate(n * n, sizeof *exact);
    for (size_t i = 0; i < n * n; i++) {
        a[i] = (double)(random_word(7, i) % 201) - 100.0;
        b[i] = (double)(random_word(8, i) % 201) - 100.0;
    }
    /* Written apart from the program: each product goes to its element, in an order that nobody uses. */
    for (size_t j = 0; j < n; j++) {
        for (size_t k = n; k-- > 0;) {
            for (size_t i = 0; i < n; i++) {
                exact[i * n + j] += (int64_t)a[i * n + k] * (int64_t)b[k * n + j];
            }
        }
    }
    for (kernel k = 0; k < KERNEL_COUNT; k++) {
        memset(c, 0xff, n * n * sizeof *c); /* nothing of what was there may stay */
        uint64_t work = multiply_sequential(k, n, a, b, c);
        bool same = true;
        for (size_t i = 0; i < n * n; i++) {
            same = same && (int64_t)c[i] == exact[i];
        }
        CHECK(same, "%s, size %zu", kernel_name(k), n);
        CHECK(work == (uint64_t)n * n * n, "%s, size %zu: %" PRIu64, kernel_name(k), n, work);
    }
    free(exact);
    free(c);
    free(b);
    free(a);
}

/* Random doubles, whose products round: the same bits from every loop, every schedule and every number of
 * threads. */
static void test_multiply(size_t n, int most_threads) {
    double *a = allocate(n * n, sizeof *a);
    double *b = allocate(n * n, sizeof *b);
    double *c = allocate(n * n, sizeof *c);
    double *expected = allocate(n * n, sizeof *expected);
    fill_doubles(n, n * n, a);
    fill_doubles(n + 1000, n * n, b);
    multiply_sequential(KERNEL_TEXTBOOK, n, a, b, expected);
    for (kernel k = 0; k < KERNEL_COUNT; k++) {
        memset(c, 0xff, n * n * sizeof *c);
        multiply_sequential(k, n, a, b, c);
        CHECK(same_doubles(n * n, c, expected), "%s, size %zu", kernel_name(k), n);
        for (int threads = 1; threads <= most_threads; threads++) {
            for (schedule how = SCHEDULE_STATIC; how <= SCHEDULE_DYNAMIC; how++) {
                uint64_t busiest = 0;
                memset(c, 0xff, n * n * sizeof *c);
                uint64_t total = multiply_openmp(k, how, threads, n, a, b, c, &busiest);
                CHECK(same_doubles(n * n, c, expected), "%s, schedule %d, size %zu, %d threads",
                      kernel_name(k), how, n, threads);
                CHECK(total == (uint64_t)n * n * n, "size %zu, %d threads: %" PRIu64, n, threads, total);
                if (how == SCHEDULE_STATIC) {
                    /* Nobody has more rows than the number of rows over that of the threads, rounded up. */
                    uint64_t rows = (n + (size_t)threads - 1) / (size_t)threads;
                    CHECK(busiest == rows * n * n, "size %zu, %d threads: %" PRIu64, n, threads, busiest);
                }
            }
        }
    }
    free(expected);
    free(c);
    free(b);
    free(a);
}

/* Any 64 bits, whose sums wrap around: the prefix sums of every number of threads, and how many additions
 * they took. */
static void test_scan(size_t n, int most_threads) {
    uint64_t *x = allocate(n, sizeof *x);
    uint64_t *y = allocate(n, sizeof *y);
    uint64_t *expected = allocate(n, sizeof *expected);
    fill_words(n, n, x);
    for (size_t i = 0; i < n; i++) {
        expected[i] = x[i] + (i == 0 ? 0 : expected[i - 1]);
    }
    scan_sequential(n, x, y);
    CHECK(same_words(n, y, expected), "sequential, size %zu", n);
    for (int threads = 1; threads <= most_threads; threads++) {
        memset(y, 0xff, n * sizeof *y);
        scan_work work = scan_openmp(threads, n, x, y);
        CHECK(same_words(n, y, expected), "size %zu, %d threads", n, threads);
        /* Every block twice, except for the first and the last one. */
        size_t blocks = (size_t)threads + 1;
        uint64_t once = split(n, blocks, 0).count + split(n, blocks, blocks - 1).count;
        CHECK(work.total == 2 * (uint64_t)n - once, "size %zu, %d threads: %" PRIu64, n, threads, work.total);
        uint64_t second = threads == 0 ? 0 : split(n, blocks, 1).count;
        CHECK(work.longest == split(n, blocks, 0).count + second, "size %zu, %d threads: %" PRIu64, n,
              threads, work.longest);
        if (n % blocks == 0 && n > 0) {
            double limit = (double)n / (double)work.longest;
            CHECK(fabs(limit - scan_limit_extra_block(threads)) < 1e-12, "size %zu, %d threads: %f", n,
                  threads, limit);
        }
    }
    free(expected);
    free(y);
    free(x);
}

/* 1 + 2 + ... + i = i (i + 1) / 2, in place and not. */
static void test_scan_against_a_formula(void) {
    enum { COUNT = 1000 };
    uint64_t x[COUNT], y[COUNT];
    for (uint64_t i = 0; i < COUNT; i++) {
        x[i] = i + 1;
    }
    scan_openmp(3, COUNT, x, y);
    for (uint64_t i = 0; i < COUNT; i++) {
        CHECK(y[i] == (i + 1) * (i + 2) / 2, "%" PRIu64, i);
    }
    scan_openmp(3, COUNT, x, x);
    CHECK(same_words(COUNT, x, y), "in place");
}

/* A team may have fewer threads than were asked for. The result is the same. */
static void test_smaller_team(void) {
    enum { COUNT = 100, SIDE = 9 };
    uint64_t x[COUNT], y[COUNT], expected[COUNT];
    double a[SIDE * SIDE], b[SIDE * SIDE], c[SIDE * SIDE], product[SIDE * SIDE];
    fill_words(1, COUNT, x);
    scan_sequential(COUNT, x, expected);
    fill_doubles(2, SIDE * SIDE, a);
    fill_doubles(3, SIDE * SIDE, b);
    multiply_sequential(KERNEL_ROWS, SIDE, a, b, product);
    int team = 0;
#pragma omp parallel num_threads(2) shared(team)
#pragma omp single
    {
        /* Inside of a parallel region, another one has a single thread here. */
        scan_openmp(8, COUNT, x, y);
        multiply_openmp(KERNEL_ROWS, SCHEDULE_STATIC, 8, SIDE, a, b, c, NULL);
#pragma omp parallel num_threads(8) shared(team)
#pragma omp single
        team = omp_get_num_threads();
    }
    CHECK(team == 1, "%d threads", team);
    CHECK(same_words(COUNT, y, expected), "scan");
    CHECK(same_doubles(SIDE * SIDE, c, product), "multiply");
}

static void test_scan_of_doubles(void) {
    /* 2^53 + 1 + 1 is 2^53 from left to right, and 2^53 + 2 when the ones meet first. */
    const double x[] = {0x1.0p53, 1.0, 1.0, 0.0};
    double y[4];
    scan_doubles(1, 4, x, y);
    CHECK(y[3] == 0x1.0p53, "%f", y[3]);
    const double z[] = {0x1.0p53, 0.0, 1.0, 1.0, 0.0, 0.0};
    double w[6];
    scan_doubles(1, 6, z, w);
    CHECK(w[5] == 0x1.0p53, "%f", w[5]);
    scan_doubles(3, 6, z, w); /* the blocks are 2^53 0 | 1 1 | 0 0 */
    CHECK(w[5] == 0x1.0p53 + 2.0, "%f", w[5]);
}

static bool close_to(double x, double y) {
    return fabs(x - y) < 1e-9;
}

static void test_stats(void) {
    double values[] = {5.0, 1.0, 9.0, 3.0, 4.0};
    CHECK(median(values, 5) == 4.0, "median");
    CHECK(close_to(speedup(10.0, 2.5), 4.0) && close_to(efficiency(4.0, 8), 0.5), "speedup and efficiency");
    CHECK(close_to(amdahl(0.0, 7), 7.0) && close_to(amdahl(1.0, 7), 1.0), "the ends of Amdahl's law");
    CHECK(close_to(amdahl(0.1, 9), 5.0), "1 / (0.1 + 0.9 / 9) is %f", amdahl(0.1, 9));
    for (int p = 2; p <= 64; p++) {
        /* Going there and back, and the parts that the README names for the prefix sum. */
        CHECK(close_to(serial_fraction(amdahl(0.07, p), p), 0.07), "%d workers", p);
        CHECK(close_to(serial_fraction(scan_limit_extra_block(p), p), 1.0 / (p + 1)), "%d threads", p);
        CHECK(close_to(serial_fraction(scan_limit_blocks(p), p), 1.0 / (p - 1)), "%d processes", p);
    }
    const int workers[] = {2, 4, 8, 16};
    double speedups[4];
    for (int i = 0; i < 4; i++) {
        speedups[i] = amdahl(0.035, workers[i]);
    }
    CHECK(close_to(fit_amdahl(4, workers, speedups), 0.035), "a fit of exact values");
    /* The fit is the least squares: moving away from it in either direction is worse. */
    speedups[1] *= 1.1;
    speedups[3] *= 0.8;
    double best = fit_amdahl(4, workers, speedups);
    double errors[3];
    for (int e = 0; e < 3; e++) {
        errors[e] = 0.0;
        for (int i = 0; i < 4; i++) {
            errors[e] += pow(1.0 / speedups[i] - 1.0 / amdahl(best + 1e-4 * (e - 1), workers[i]), 2.0);
        }
    }
    CHECK(errors[1] < errors[0] && errors[1] < errors[2], "%g %g %g", errors[0], errors[1], errors[2]);
}

int main(int argc, char **argv) {
    bool small = argc > 1 && strcmp(argv[1], "--small") == 0;
    /* Sizes around the numbers of threads, the chunk of 8 rows and the tile of 64 rows. The last one has more
       than a tile of 512 columns. */
    static const size_t sides[] = {0, 1, 2, 3, 5, 7, 8, 9, 15, 16, 17, 31, 63, 64, 65, 100};
    static const size_t lengths[] = {0, 1, 2, 3, 4, 5, 16, 17, 18, 19, 97, 720, 1000, 4096, 12345};
    static const size_t small_sides[] = {0, 1, 3, 9, 20};
    static const size_t small_lengths[] = {0, 1, 4, 60, 101};
    test_split();
    test_stats();
    test_scan_of_doubles();
    test_scan_against_a_formula();
    if (small) {
        for (size_t i = 0; i < sizeof small_sides / sizeof *small_sides; i++) {
            test_multiply(small_sides[i], 5);
        }
        for (size_t i = 0; i < sizeof small_lengths / sizeof *small_lengths; i++) {
            test_scan(small_lengths[i], 6);
        }
    } else {
        test_smaller_team();
        for (size_t i = 0; i < sizeof sides / sizeof *sides; i++) {
            test_kernels_on_integers(sides[i]);
            test_multiply(sides[i], MOST_THREADS);
        }
        test_kernels_on_integers(TILE_COLUMNS + 3);
        for (size_t i = 0; i < sizeof lengths / sizeof *lengths; i++) {
            test_scan(lengths[i], MOST_THREADS);
        }
    }
    printf("%d of %d checks passed\n", checks_done - checks_failed, checks_done);
    return checks_failed == 0 ? 0 : 1;
}
