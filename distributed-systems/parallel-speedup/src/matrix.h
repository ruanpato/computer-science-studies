/* Multiplication of square matrices of doubles, stored by rows: one program, sequential and with OpenMP. The
   version with MPI is in matrix_mpi.h and uses the same loops. */
#ifndef MATRIX_H
#define MATRIX_H

#include <stddef.h>
#include <stdint.h>

/* The three orders of the loops. All of them add the products of an element in the same order, k = 0, 1, ...,
   so that they give the same bits. */
typedef enum {
    KERNEL_TEXTBOOK, /* i, j, k: an element at a time, down the columns of b */
    KERNEL_ROWS,     /* i, k, j: along the rows of b */
    KERNEL_BLOCKED,  /* i, k, j inside of tiles of b that fit in a cache */
    KERNEL_COUNT
} kernel;

const char *kernel_name(kernel k);

/* The side of a tile of KERNEL_BLOCKED: this many rows and TILE_COLUMNS columns of b, 256 KiB. */
enum { TILE_ROWS = 64, TILE_COLUMNS = 512 };

/* How the rows are given to the threads: all at once, or CHUNK_ROWS at a time to whoever is free. */
typedef enum { SCHEDULE_STATIC, SCHEDULE_DYNAMIC } schedule;

enum { CHUNK_ROWS = 8 };

/* c = a * b for `rows` rows of a, which is all that a worker needs: a and c have rows * n elements, b n * n.
   Returns the number of products that were added, rows * n * n. */
uint64_t multiply_rows(kernel k, size_t rows, size_t n, const double *restrict a, const double *restrict b,
                       double *restrict c);

/* The whole product in one thread. */
uint64_t multiply_sequential(kernel k, size_t n, const double *a, const double *b, double *c);

/* The whole product with `threads` threads. busiest receives the products of the thread that added most. */
uint64_t multiply_openmp(kernel k, schedule how, int threads, size_t n, const double *a, const double *b,
                         double *c, uint64_t *busiest);

#endif
