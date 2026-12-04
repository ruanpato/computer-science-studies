#include "matrix_mpi.h"

#include <stdlib.h>

#include "memory.h"
#include "split.h"

mpi_work multiply_mpi(MPI_Comm comm, kernel k, size_t n, const double *a, const double *b, double *c) {
    int me, processes;
    MPI_Comm_rank(comm, &me);
    MPI_Comm_size(comm, &processes);
    int *counts = allocate((size_t)processes, sizeof *counts);
    int *firsts = allocate((size_t)processes, sizeof *firsts);
    split_counts(n, n, processes, counts, firsts);
    size_t rows = split(n, (size_t)processes, (size_t)me).count;
    double *my_a = allocate(rows * n, sizeof *my_a);
    double *my_b = me == 0 ? NULL : allocate(n * n, sizeof *my_b);
    double *my_c = allocate(rows * n, sizeof *my_c);

    MPI_Barrier(comm);
    double start = MPI_Wtime();
    MPI_Scatterv(a, counts, firsts, MPI_DOUBLE, my_a, counts[me], MPI_DOUBLE, 0, comm);
    if (me == 0) {
        /* MPI_Bcast takes a pointer without const for all, and only reads from process 0. */
        MPI_Bcast((void *)b, (int)(n * n), MPI_DOUBLE, 0, comm);
    } else {
        MPI_Bcast(my_b, (int)(n * n), MPI_DOUBLE, 0, comm);
    }
    MPI_Barrier(comm);
    double ready = MPI_Wtime();
    uint64_t mine = multiply_rows(k, rows, n, my_a, me == 0 ? b : my_b, my_c);
    MPI_Barrier(comm);
    double done = MPI_Wtime();
    MPI_Gatherv(my_c, counts[me], MPI_DOUBLE, c, counts, firsts, MPI_DOUBLE, 0, comm);
    double end = MPI_Wtime();

    mpi_work work = {ready - start, done - ready, end - done, 0, 0};
    MPI_Allreduce(&mine, &work.total, 1, MPI_UINT64_T, MPI_SUM, comm);
    MPI_Allreduce(&mine, &work.busiest, 1, MPI_UINT64_T, MPI_MAX, comm);
    free(my_c);
    free(my_b);
    free(my_a);
    free(firsts);
    free(counts);
    return work;
}
