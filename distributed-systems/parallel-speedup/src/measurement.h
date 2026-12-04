/* The measurements and the file that keeps them. */
#ifndef MEASUREMENT_H
#define MEASUREMENT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

typedef enum { SEQUENTIAL, OPENMP, OPENMP_DYNAMIC, MPI, METHOD_COUNT } method;

const char *method_name(method m);  /* in the file: sequential, openmp, openmp-dynamic, mpi */
const char *method_title(method m); /* for people */

typedef struct {
    char study[16];   /* kernels, strong, weak or join */
    char problem[16]; /* multiply or scan */
    char variant[16]; /* the kernel, or how the processes join their sums; "-" where there is no choice */
    method method;
    uint64_t size; /* the side of the matrices or the length of the array; 0 for a join */
    int workers;
    int runs;
    double median, fastest, slowest; /* seconds */
    double compute;                  /* the median without the copies between the processes */
    uint64_t busiest; /* work of the busiest worker, in products or additions; messages of a join */
} measurement;

typedef struct {
    char machine[256]; /* a line about where and when the measurements were made */
    measurement *rows;
    size_t count;
    size_t room;
} measurements;

void add_measurement(measurements *all, const measurement *m);
void free_measurements(measurements *all);

/* The file: a comment with the machine, a line with the names of the columns, and a line for each
 * measurement. */
bool write_csv(const char *path, const measurements *all);
/* Prints what is wrong and returns false if the file cannot be read. */
bool read_csv(const char *path, measurements *all);

#endif
