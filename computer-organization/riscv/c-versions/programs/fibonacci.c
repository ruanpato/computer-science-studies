/* Reads n and prints fib(n), computed by the recursive Fibonacci, and how many calls it took. */
#include <stdio.h>

#include "../io.h"
#include "../recursion.h"

int main(void) {
    printf("Recursive Fibonacci. Type n (0 to 24).\n");
    int32_t n = read_int_between(0, 24);
    int32_t result = fibonacci(n);
    printf("fib(%d) = %d, computed in %u calls\n", (int)n, (int)result, (unsigned)fib_calls);
    return 0;
}
