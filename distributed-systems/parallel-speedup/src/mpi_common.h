/* What the two programs with MPI share. */
#ifndef MPI_COMMON_H
#define MPI_COMMON_H

#include <mpi.h>
#include <stddef.h>
#include <stdint.h>

/* What one parallel run did. All processes get the same values. Times are in seconds, seen by process 0,
   which has the input at the start and the result at the end. */
typedef struct {
    double distribute; /* from the start until each process has its part */
    double compute;    /* until each process has its part of the result */
    double collect;    /* until process 0 has the whole result */
    uint64_t total;    /* products or additions, by all processes */
    uint64_t busiest;  /* by the one that did most; for the scan, the sum of the busiest of each step */
} mpi_work;

/* counts[r] and firsts[r]: the part of process r when `items` rows of `width` elements are split. */
void split_counts(size_t items, size_t width, int processes, int *counts, int *firsts);

#endif
