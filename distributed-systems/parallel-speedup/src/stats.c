#include "stats.h"

#include <stdlib.h>

static int compare(const void *x, const void *y) {
    double a = *(const double *)x;
    double b = *(const double *)y;
    return (a > b) - (a < b);
}

double median(double *values, size_t count) {
    qsort(values, count, sizeof *values, compare);
    return values[count / 2];
}

double speedup(double sequential, double parallel) {
    return sequential / parallel;
}

double efficiency(double speedup, int workers) {
    return speedup / workers;
}

double amdahl(double serial, int workers) {
    return 1.0 / (serial + (1.0 - serial) / workers);
}

double serial_fraction(double speedup, int workers) {
    return (1.0 / speedup - 1.0 / workers) / (1.0 - 1.0 / workers);
}

double fit_amdahl(size_t count, const int *workers, const double *speedups) {
    /* 1/S - 1/p = f (1 - 1/p): a line through the origin, whose slope is f. */
    double xy = 0.0;
    double xx = 0.0;
    for (size_t i = 0; i < count; i++) {
        double x = 1.0 - 1.0 / workers[i];
        double y = 1.0 / speedups[i] - 1.0 / workers[i];
        xy += x * y;
        xx += x * x;
    }
    return xx > 0.0 ? xy / xx : 0.0;
}

double scan_limit_blocks(int workers) {
    return workers == 1 ? 1.0 : workers / 2.0;
}

double scan_limit_extra_block(int workers) {
    return (workers + 1) / 2.0;
}
