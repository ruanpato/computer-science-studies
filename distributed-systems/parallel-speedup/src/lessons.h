/* The commands that measure nothing, and always print the same. */
#ifndef LESSONS_H
#define LESSONS_H

#include <stddef.h>
#include <stdint.h>

enum { EXPLAIN_NUMBERS = 64, EXPLAIN_WORKERS = 8 }; /* what fits into a terminal */

/* The prefix sum of a few small numbers, step by step, with threads and with processes. */
void explain_scan(size_t count, int workers, uint64_t seed);

/* Amdahl's law, and the limits of the two parallel prefix sums. */
void print_limits(void);

/* The prefix sum of doubles with several numbers of blocks. */
void show_rounding(size_t count, uint64_t seed);

#endif
