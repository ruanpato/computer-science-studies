/* Input and output shared by the programs, as in lib/io.s of the RISC-V programs. */
#ifndef IO_H
#define IO_H

#include <stdint.h>

/* Reads one integer from standard input. When it is outside [low, high], prints the range it expected
 * and ends the program with exit status 1. */
int32_t read_int_between(int32_t low, int32_t high);

/* Reads one integer from standard input, of any value. */
int32_t read_int(void);

/* The number of characters of value written in decimal, with its minus sign. */
int digit_count(int32_t value);

/* Prints value with spaces before it, so that it takes at least width characters. */
void print_padded(int32_t value, int width);

#endif
