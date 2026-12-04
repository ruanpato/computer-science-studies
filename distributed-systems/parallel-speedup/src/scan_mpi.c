#include "scan_mpi.h"

#include <stdlib.h>

#include "memory.h"
#include "split.h"

enum { TAG_JOIN = 7 };

static uint64_t chain(MPI_Comm comm, uint64_t mine, uint64_t *messages) {
    int me, processes;
    MPI_Comm_rank(comm, &me);
    MPI_Comm_size(comm, &processes);
    uint64_t sum = 0;
    if (me > 0) {
        MPI_Recv(&sum, 1, MPI_UINT64_T, me - 1, TAG_JOIN, comm, MPI_STATUS_IGNORE);
    }
    sum += mine;
    if (me + 1 < processes) {
        MPI_Send(&sum, 1, MPI_UINT64_T, me + 1, TAG_JOIN, comm);
        (*messages)++;
    }
    return sum;
}

static uint64_t doubling(MPI_Comm comm, uint64_t mine, uint64_t *messages) {
    int me, processes;
    MPI_Comm_rank(comm, &me);
    MPI_Comm_size(comm, &processes);
    /* Before the round with this distance, sum covers the `distance` processes that end in this one, or all
       from process 0 on if there are not that many. */
    uint64_t sum = mine;
    for (int distance = 1; distance < processes; distance *= 2) {
        int right = me + distance < processes ? me + distance : MPI_PROC_NULL;
        int left = me >= distance ? me - distance : MPI_PROC_NULL;
        uint64_t before = 0; /* stays 0 when there is nobody on the left */
        MPI_Sendrecv(&sum, 1, MPI_UINT64_T, right, TAG_JOIN, &before, 1, MPI_UINT64_T, left, TAG_JOIN, comm,
                     MPI_STATUS_IGNORE);
        sum += before;
        *messages += right != MPI_PROC_NULL;
    }
    return sum;
}

uint64_t join_scan(MPI_Comm comm, join how, uint64_t mine, uint64_t *messages) {
    if (how == JOIN_CHAIN) {
        return chain(comm, mine, messages);
    }
    if (how == JOIN_DOUBLING) {
        return doubling(comm, mine, messages);
    }
    uint64_t sum = 0;
    MPI_Scan(&mine, &sum, 1, MPI_UINT64_T, MPI_SUM, comm);
    return sum;
}

mpi_work scan_mpi(MPI_Comm comm, join how, size_t count, const uint64_t *x, uint64_t *y) {
    int me, processes;
    MPI_Comm_rank(comm, &me);
    MPI_Comm_size(comm, &processes);
    int *counts = allocate((size_t)processes, sizeof *counts);
    int *firsts = allocate((size_t)processes, sizeof *firsts);
    split_counts(count, 1, processes, counts, firsts);
    size_t mine = (size_t)counts[me];
    uint64_t *my_x = allocate(mine, sizeof *my_x);
    uint64_t *my_y = allocate(mine, sizeof *my_y);

    MPI_Barrier(comm);
    double start = MPI_Wtime();
    MPI_Scatterv(x, counts, firsts, MPI_UINT64_T, my_x, counts[me], MPI_UINT64_T, 0, comm);
    MPI_Barrier(comm);
    double ready = MPI_Wtime();

    /* Step 1. Process 0 has nothing to its left and scans at once. The last one has nobody to its right who
       would want its sum, and waits. */
    uint64_t steps[2] = {0, 0}; /* additions of this process in each step */
    uint64_t sum = 0;
    if (me == 0) {
        sum = scan_block(mine, my_x, 0, my_y);
        steps[0] = mine;
    } else if (me < processes - 1) {
        sum = sum_block(mine, my_x);
        steps[0] = mine;
    }
    /* Between the steps: the sum of all that is to the left, without this process. */
    uint64_t messages = 0;
    uint64_t before = join_scan(comm, how, sum, &messages) - sum;
    /* Step 2. */
    if (me > 0) {
        scan_block(mine, my_x, before, my_y);
        steps[1] = mine;
    }
    MPI_Barrier(comm);
    double done = MPI_Wtime();
    MPI_Gatherv(my_y, counts[me], MPI_UINT64_T, y, counts, firsts, MPI_UINT64_T, 0, comm);
    double end = MPI_Wtime();

    mpi_work work = {ready - start, done - ready, end - done, 0, 0};
    uint64_t all = steps[0] + steps[1];
    uint64_t busiest[2];
    MPI_Allreduce(&all, &work.total, 1, MPI_UINT64_T, MPI_SUM, comm);
    MPI_Allreduce(steps, busiest, 2, MPI_UINT64_T, MPI_MAX, comm);
    work.busiest = busiest[0] + busiest[1];
    free(my_y);
    free(my_x);
    free(firsts);
    free(counts);
    return work;
}
