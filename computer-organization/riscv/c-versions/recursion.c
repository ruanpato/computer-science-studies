#include "recursion.h"

#include "arithmetic.h"

uint32_t fib_calls = 0;

int32_t factorial(int32_t n) {
    if (n <= 1) {
        return 1;
    }
    return multiply(factorial(n - 1), n);
}

int32_t fibonacci(int32_t n) {
    fib_calls++;
    if (n < 2) {
        return n;
    }
    return fibonacci(n - 1) + fibonacci(n - 2);
}
