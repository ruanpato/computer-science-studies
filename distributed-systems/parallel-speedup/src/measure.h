/* Runs and times the programs. Every result, of every run, is compared with the sequential one. */
#ifndef MEASURE_H
#define MEASURE_H

#include <stdbool.h>

#include "measurement.h"
#include "options.h"

typedef struct {
    const char *study; /* the name under which the measurements are kept */
    uint64_t seed;
    int runs;
    kernel kernel;
    join join;
    bool progress; /* say on stderr what is running */
} plan;

/* Each of these adds to `all`. It returns false after a message if a program failed or gave a wrong result.
 */

/* One size: the sequential program, then OpenMP and MPI with each number of workers. */
bool measure_multiply(const plan *p, size_t n, const int *workers, size_t count, measurements *all);
bool measure_scan(const plan *p, size_t n, const int *workers, size_t count, measurements *all);

/* The three loops of the multiplication, in one thread. */
bool measure_kernels(const plan *p, size_t n, measurements *all);

/* The step between the processes, in the three ways, for one number of processes. */
bool measure_join(const plan *p, int processes, measurements *all);

/* The processor, how many of them there are and how busy they are. */
void describe_machine(char *text, size_t size);

#endif
