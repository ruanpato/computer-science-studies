/* The text of a triangle: numbers with a comma between groups of three digits, in aligned columns. */
#ifndef OUTPUT_H
#define OUTPUT_H

#include <stdint.h>

/* The characters of the largest 64-bit number: 20 digits, 6 commas and the end of the string. */
enum { GROUPED_SIZE = 27 };

/* Writes a number in decimal with its commas at the end of a buffer of GROUPED_SIZE characters. Returns
 * the address of the first character. */
char *format_grouped(uint64_t value, char *buffer);

/* Prints rows 1 to `rows` of `triangle`. Each column is as wide as its value in the last row, which is the
 * largest of the column. */
void print_triangle(int32_t rows);

#endif
