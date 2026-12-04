/* What is worked out from measured times. */
#ifndef STATS_H
#define STATS_H

#include <stddef.h>

/* Sorts the values and returns the one in the middle. count is odd, so that there is one. */
double median(double *values, size_t count);

/* How many times faster than the sequential program, and which part of `workers` times that is. */
double speedup(double sequential, double parallel);
double efficiency(double speedup, int workers);

/* Amdahl's law: the speedup with a part `serial` of the work, from 0 to 1, that only one worker can do. */
double amdahl(double serial, int workers);

/* Amdahl's law the other way round: the serial part that explains one measured speedup (Karp and Flatt).
   Not defined for one worker. */
double serial_fraction(double speedup, int workers);

/* The serial part that explains several speedups best, by least squares on 1/S = f + (1 - f)/p. */
double fit_amdahl(size_t count, const int *workers, const double *speedups);

/* The most that two steps over the data can gain, whatever the machine: p / 2 when each worker passes twice
   over its own block, and (p + 1) / 2 with a block more than workers. */
double scan_limit_blocks(int workers);      /* MPI: a block for each process */
double scan_limit_extra_block(int workers); /* OpenMP: threads + 1 blocks */

#endif
