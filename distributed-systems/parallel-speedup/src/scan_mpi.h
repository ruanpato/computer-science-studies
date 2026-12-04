/* The prefix sum with MPI. */
#ifndef SCAN_MPI_H
#define SCAN_MPI_H

#include "join.h"
#include "mpi_common.h"
#include "scan.h"

/* The sum of the numbers of the processes 0 to me, this one included. Adds what it sent to *messages. */
uint64_t join_scan(MPI_Comm comm, join how, uint64_t mine, uint64_t *messages);

/* y = the prefix sums of x. Process 0 has the arrays; the others pass NULL and receive a block of x.
   count has to fit in an int. */
mpi_work scan_mpi(MPI_Comm comm, join how, size_t count, const uint64_t *x, uint64_t *y);

#endif
