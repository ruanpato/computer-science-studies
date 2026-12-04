#include "scan.h"

#include "split.h"

uint64_t sum_block(size_t count, const uint64_t *x) {
    uint64_t sum = 0;
    for (size_t i = 0; i < count; i++) {
        sum += x[i];
    }
    return sum;
}

uint64_t scan_block(size_t count, const uint64_t *x, uint64_t before, uint64_t *y) {
    uint64_t sum = before;
    for (size_t i = 0; i < count; i++) {
        sum += x[i];
        y[i] = sum;
    }
    return sum;
}

void scan_sequential(size_t count, const uint64_t *x, uint64_t *y) {
    scan_block(count, x, 0, y);
}

void scan_doubles(size_t blocks, size_t count, const double *x, double *y) {
    double before = 0.0; /* the sum of the sums of the blocks before this one */
    for (size_t block = 0; block < blocks; block++) {
        slice s = split(count, blocks, block);
        double sum = 0.0;
        for (size_t i = s.first; i < s.first + s.count; i++) {
            sum += x[i];
        }
        double running = before;
        for (size_t i = s.first; i < s.first + s.count; i++) {
            running += x[i];
            y[i] = running;
        }
        before += sum;
    }
}
