/* The product of two square matrices with MPI. */
#ifndef MATRIX_MPI_H
#define MATRIX_MPI_H

#include "matrix.h"
#include "mpi_common.h"

/* c = a * b. Process 0 has the matrices; the others pass NULL and receive a run of rows of a and all of b.
   n * n has to fit in an int. */
mpi_work multiply_mpi(MPI_Comm comm, kernel k, size_t n, const double *a, const double *b, double *c);

#endif
