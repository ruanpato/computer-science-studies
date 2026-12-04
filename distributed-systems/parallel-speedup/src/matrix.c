#include "matrix.h"

#include <string.h>

const char *kernel_name(kernel k) {
    static const char *const names[KERNEL_COUNT] = {"textbook", "rows", "blocked"};
    return names[k];
}

static void textbook(size_t rows, size_t n, const double *restrict a, const double *restrict b,
                     double *restrict c) {
    for (size_t i = 0; i < rows; i++) {
        for (size_t j = 0; j < n; j++) {
            double sum = 0.0;
            for (size_t k = 0; k < n; k++) {
                sum += a[i * n + k] * b[k * n + j];
            }
            c[i * n + j] = sum;
        }
    }
}

/* Adds to c the products with the rows [k_first, k_last) and the columns [j_first, j_last) of b. */
static void add_tile(size_t rows, size_t n, size_t k_first, size_t k_last, size_t j_first, size_t j_last,
                     const double *restrict a, const double *restrict b, double *restrict c) {
    for (size_t i = 0; i < rows; i++) {
        for (size_t k = k_first; k < k_last; k++) {
            double factor = a[i * n + k];
            for (size_t j = j_first; j < j_last; j++) {
                c[i * n + j] += factor * b[k * n + j];
            }
        }
    }
}

static size_t smaller(size_t x, size_t y) {
    return x < y ? x : y;
}

uint64_t multiply_rows(kernel k, size_t rows, size_t n, const double *restrict a, const double *restrict b,
                       double *restrict c) {
    if (rows == 0 || n == 0) {
        return 0;
    }
    if (k == KERNEL_TEXTBOOK) {
        textbook(rows, n, a, b, c);
        return (uint64_t)rows * n * n;
    }
    memset(c, 0, rows * n * sizeof *c);
    if (k == KERNEL_ROWS) {
        add_tile(rows, n, 0, n, 0, n, a, b, c);
        return (uint64_t)rows * n * n;
    }
    /* Tiles from left to right, and from top to bottom in each strip: for an element of c, k still grows. */
    for (size_t j = 0; j < n; j += TILE_COLUMNS) {
        for (size_t top = 0; top < n; top += TILE_ROWS) {
            add_tile(rows, n, top, smaller(top + TILE_ROWS, n), j, smaller(j + TILE_COLUMNS, n), a, b, c);
        }
    }
    return (uint64_t)rows * n * n;
}

uint64_t multiply_sequential(kernel k, size_t n, const double *a, const double *b, double *c) {
    return multiply_rows(k, n, n, a, b, c);
}
