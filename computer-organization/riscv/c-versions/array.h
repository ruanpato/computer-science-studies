/* Arrays of 32-bit integers, as in lib/array.s of the RISC-V programs. */
#ifndef ARRAY_H
#define ARRAY_H

#include <stdint.h>

/* Reads n integers from standard input into values. */
void read_values(int32_t *values, int n);

/* Prints the values separated by spaces and ends the line; "(empty)" when n is 0. */
void print_array(const int32_t *values, int n);

/* The index of the smallest of n values, at least 1; of equal values, the first one wins. Its value
 * goes to *minimum. */
int min_index(const int32_t *values, int n, int32_t *minimum);

/* Exchanges the values at positions i and j. */
void swap(int32_t *values, int i, int j);

/* Sorts n values in ascending order: position i receives the smallest of positions i to n - 1, found by
 * min_index and moved there by swap. */
void selection_sort(int32_t *values, int n);

#endif
