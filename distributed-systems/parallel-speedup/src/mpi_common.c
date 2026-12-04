#include "mpi_common.h"

#include "split.h"

void split_counts(size_t items, size_t width, int processes, int *counts, int *firsts) {
    for (int r = 0; r < processes; r++) {
        slice s = split(items, (size_t)processes, (size_t)r);
        counts[r] = (int)(s.count * width);
        firsts[r] = (int)(s.first * width);
    }
}
