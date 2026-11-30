/* The recursive factorial and Fibonacci, as in lib/recursion.s of the RISC-V programs. */
#ifndef RECURSION_H
#define RECURSION_H

#include <stdint.h>

/* The number of calls to fibonacci since the program started, or since a caller set it to 0. */
extern uint32_t fib_calls;

/* n! = n x (n - 1)!, with 0! = 1! = 1, for n from 0 to 12. */
int32_t factorial(int32_t n);

/* fib(n) = fib(n - 1) + fib(n - 2), with fib(0) = 0 and fib(1) = 1, by the two recursive calls. Each
 * call adds 1 to fib_calls. */
int32_t fibonacci(int32_t n);

#endif
