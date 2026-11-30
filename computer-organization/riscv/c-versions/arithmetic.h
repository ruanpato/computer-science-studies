/* Multiplication by shifts and adds, as in lib/arithmetic.s of the RISC-V programs. */
#ifndef ARITHMETIC_H
#define ARITHMETIC_H

#include <stdint.h>

/* a x b modulo 2^32: for each bit k of b that is 1, adds a shifted left by k bits. */
int32_t multiply(int32_t a, int32_t b);

#endif
