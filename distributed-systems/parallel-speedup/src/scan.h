/* The prefix sum, or scan: y[i] = x[0] + x[1] + ... + x[i]. One program, sequential and with OpenMP. The
   version with MPI is in scan_mpi.h and uses the same two loops.

   The numbers are 64-bit integers without a sign, whose sums wrap around modulo 2^64. That addition is
   associative, so that the sums may be grouped in any way. The sum of doubles is not, and scan_doubles shows
   what happens to them. */
#ifndef SCAN_H
#define SCAN_H

#include <stddef.h>
#include <stdint.h>

/* The sum of count numbers. */
uint64_t sum_block(size_t count, const uint64_t *x);

/* y[i] = before + x[0] + ... + x[i]. Returns the last one, or `before` if there is none. */
uint64_t scan_block(size_t count, const uint64_t *x, uint64_t before, uint64_t *y);

/* What a parallel scan did, in additions of elements. */
typedef struct {
    uint64_t total;   /* by all workers */
    uint64_t longest; /* by the busiest worker of the first step plus the busiest of the second: the time */
} scan_work;

/* In one thread, with count additions. */
void scan_sequential(size_t count, const uint64_t *x, uint64_t *y);

/* With `threads` threads and threads + 1 blocks: the threads sum all blocks but the last, one thread adds the
   sums up, and then they scan all blocks but the first, which is ready after the first step. */
scan_work scan_openmp(int threads, size_t count, const uint64_t *x, uint64_t *y);

/* The same algorithm on doubles, with the given number of blocks and in one thread. With one block it is the
   plain loop. */
void scan_doubles(size_t blocks, size_t count, const double *x, double *y);

#endif
