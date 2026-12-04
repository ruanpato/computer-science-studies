/* What speedup-mpi measured, as the line of text that it prints and that speedup reads. */
#ifndef MPI_RESULT_H
#define MPI_RESULT_H

#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>

typedef struct {
    char problem[16]; /* multiply, scan or join */
    char variant[16]; /* a kernel or a join */
    uint64_t size;
    int processes;
    int runs;
    double median, fastest, slowest;     /* seconds for a whole run */
    double distribute, compute, collect; /* the phases of the run in the middle */
    uint64_t total, busiest;             /* products or additions; for a join, messages */
    int wrong;                           /* runs whose result is not that of the sequential program */
} mpi_result;

static inline void print_mpi_result(FILE *out, const mpi_result *r) {
    fprintf(out,
            "problem %s variant %s size %" PRIu64
            " processes %d runs %d median %.9f fastest %.9f slowest %.9f "
            "distribute %.9f compute %.9f collect %.9f total %" PRIu64 " busiest %" PRIu64 " wrong %d\n",
            r->problem, r->variant, r->size, r->processes, r->runs, r->median, r->fastest, r->slowest,
            r->distribute, r->compute, r->collect, r->total, r->busiest, r->wrong);
}

static inline bool read_mpi_result(const char *line, mpi_result *r) {
    return sscanf(line,
                  "problem %15s variant %15s size %" SCNu64
                  " processes %d runs %d median %lf fastest %lf slowest %lf "
                  "distribute %lf compute %lf collect %lf total %" SCNu64 " busiest %" SCNu64 " wrong %d",
                  r->problem, r->variant, &r->size, &r->processes, &r->runs, &r->median, &r->fastest,
                  &r->slowest, &r->distribute, &r->compute, &r->collect, &r->total, &r->busiest,
                  &r->wrong) == 14;
}

#endif
